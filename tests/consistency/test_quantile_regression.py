"""Contract and exact reference tests of quantile regression.

The reference tries every model that passes through as many observations as it
has parameters, with rational numbers. One of them has the smallest loss.
"""

import itertools
import math
import random
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import FrozenInstanceError
from fractions import Fraction
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest

from axilentra.errors import (
    BackendUnavailableError,
    ConvergenceError,
    UnknownBackendError,
    UnsupportedCapabilityError,
)
from axilentra.registry import get_method
from axilentra.results import QuantileRegression
from axilentra.statistics import quantile, quantile_regression
from axilentra.vectorization_checks import assert_vectorized

pytestmark = pytest.mark.consistency

LEVELS = [0.01, 0.25, 0.5, 0.9]


def solve(rows: list[list[Fraction]], values: list[Fraction]) -> list[Fraction] | None:
    """Solve linear equations by elimination; return None if they are dependent."""
    size = len(rows)
    table = [[*row, value] for row, value in zip(rows, values, strict=True)]
    for k in range(size):
        pivot = next((i for i in range(k, size) if table[i][k]), None)
        if pivot is None:
            return None
        table[k], table[pivot] = table[pivot], table[k]
        table[k] = [cell / table[k][k] for cell in table[k]]
        for i in range(size):
            if i != k:
                factor = table[i][k]
                table[i] = [a - factor * b for a, b in zip(table[i], table[k], strict=True)]
    return [row[-1] for row in table]


def exact_loss(
    parameters: Sequence[float | Fraction], x: list[list[float]], y: list[float], level: float
) -> Fraction:
    """Add the weighted distances between the model and the response."""
    up, total = Fraction(level), Fraction(0)
    intercept, *slopes = (Fraction(parameter) for parameter in parameters)
    for row, value in zip(x, y, strict=True):
        fit = intercept + sum(b * Fraction(cell) for b, cell in zip(slopes, row, strict=True))
        residual = Fraction(value) - fit
        total += max(up * residual, (up - 1) * residual)
    return total


def exact_models(
    x: list[list[float]], y: list[float], level: float
) -> tuple[Fraction, list[list[Fraction]]]:
    """Return the smallest loss and all interpolating models that reach it."""
    design = [[Fraction(1), *map(Fraction, row)] for row in x]
    losses: dict[tuple[Fraction, ...], Fraction] = {}
    for chosen in itertools.combinations(range(len(x)), len(design[0])):
        model = solve([design[i] for i in chosen], [Fraction(y[i]) for i in chosen])
        if model is not None and tuple(model) not in losses:
            losses[tuple(model)] = exact_loss(model, x, y, level)
    smallest = min(losses.values())
    return smallest, [list(model) for model, loss in losses.items() if loss == smallest]


def parameters(result: QuantileRegression) -> list[float]:
    return [result.intercept, *result.coefficients.tolist()]


def sample(seed: int, count: int, variables: int) -> tuple[list[list[float]], list[float]]:
    generator = random.Random(seed)
    x = [[generator.gauss(0, 1) for _ in range(variables)] for _ in range(count)]
    y = [sum(row) + generator.expovariate(1) for row in x]
    return x, y


@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("variables", [1, 2])
def test_result_agrees_with_all_interpolating_models(variables: int, level: float) -> None:
    for seed in range(8):
        # Arrange
        x, y = sample(seed, 9, variables)
        _, models = exact_models(x, y, level)
        assert len(models) == 1

        # Act
        result = quantile_regression(x, y, level)

        # Assert
        assert type(result.intercept) is float
        assert result.coefficients.shape == (variables,)
        assert result.coefficients.dtype == np.float64
        expected = [float(value) for value in models[0]]
        assert parameters(result) == pytest.approx(expected, rel=1e-12, abs=1e-12)


@pytest.mark.parametrize("level", LEVELS)
def test_loss_is_minimal_for_repeated_values(level: float) -> None:
    """Several models can be optimal here, so compare the loss."""
    generator = random.Random(3)
    for _ in range(15):
        # Arrange
        x = [[float(generator.randrange(3)), float(generator.randrange(3))] for _ in range(9)]
        x[:3] = [[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]]
        y = [float(generator.randrange(4)) for _ in range(9)]
        smallest, _ = exact_models(x, y, level)

        # Act
        result = quantile_regression(x, y, level)

        # Assert
        loss = exact_loss(parameters(result), x, y, level)
        assert float(loss) == pytest.approx(float(smallest), rel=1e-12, abs=1e-12)


def test_level_limits_the_shares_of_observations_on_each_side() -> None:
    # Arrange
    x, y = np.array(sample(1, 500, 3)[0]), np.array(sample(1, 500, 3)[1])

    for level in LEVELS:
        # Act
        result = quantile_regression(x, y, level)

        # Assert: the model passes through one observation per parameter.
        residuals = y - result.intercept - x @ result.coefficients
        on_model = np.abs(residuals) < 1e-12
        assert on_model.sum() == 4
        assert (residuals[~on_model] < 0).sum() <= 500 * level
        assert (residuals[~on_model] > 0).sum() <= 500 * (1 - level)


def test_two_groups_give_their_quantiles() -> None:
    # Arrange: with one variable of two values, the groups are independent.
    first, second = [3.0, 1.0, 2.0, 9.0, 5.0], [10.0, 40.0, 20.0, 30.0, 0.0]

    # Act
    result = quantile_regression([0] * 5 + [1] * 5, first + second, 0.3)

    # Assert: 0.3 * 5 is not an integer, so each quantile is one observation.
    assert result.intercept == pytest.approx(2, abs=1e-13)
    assert result.intercept + result.coefficients[0] == pytest.approx(10, abs=1e-13)
    assert quantile(first, 0.25) == 2 and quantile(second, 0.25) == 10


@pytest.mark.parametrize("size", [1e3, 1e8, 1e15, 1e200])
def test_distance_of_an_outlier_does_not_matter(size: float) -> None:
    # Arrange
    x, y = sample(4, 30, 1)
    before = quantile_regression(x, y, 0.5)
    fit = [before.intercept + before.coefficients[0] * row[0] for row in x]
    largest = max(range(30), key=lambda i: y[i] - fit[i])

    # Act
    y[largest] = size
    after = quantile_regression(x, y, 0.5)

    # Assert
    assert parameters(after) == pytest.approx(parameters(before), rel=1e-10)


@pytest.mark.parametrize("variables", [1, 2])
def test_loss_is_minimal_for_widely_different_magnitudes(variables: int) -> None:
    for seed in range(12):
        # Arrange: the model can also have to pass through a huge value.
        x, y = sample(seed, 9, variables)
        generator = random.Random(seed)
        y = [value * 10 ** generator.uniform(0, 12) for value in y]
        y[0] = 10 ** generator.uniform(3, 30)
        y[1] = -(10 ** generator.uniform(3, 30))
        level = generator.choice([0.1, 0.5, 0.9])
        smallest, _ = exact_models(x, y, level)

        # Act
        result = quantile_regression(x, y, level)

        # Assert
        loss = exact_loss(parameters(result), x, y, level)
        assert float(loss / smallest - 1) == pytest.approx(0, abs=1e-8)


def test_small_deviations_from_a_steep_model_count() -> None:
    # Arrange: the response is a million times larger than the deviations.
    x, noise = sample(8, 9, 1)
    y = [1e6 * row[0] + value for row, value in zip(x, noise, strict=True)]
    smallest, _ = exact_models(x, y, 0.3)

    # Act
    result = quantile_regression(x, y, 0.3)

    # Assert
    loss = exact_loss(parameters(result), x, y, 0.3)
    assert float(loss) == pytest.approx(float(smallest), rel=1e-8)


def test_other_values_stay_accurate_next_to_a_huge_variable() -> None:
    # Arrange
    x, y = sample(9, 9, 1)
    x[0] = [1e12]
    smallest, _ = exact_models(x, y, 0.5)

    # Act
    result = quantile_regression(x, y, 0.5)

    # Assert
    loss = exact_loss(parameters(result), x, y, 0.5)
    assert float(loss) == pytest.approx(float(smallest), rel=1e-12)


@pytest.mark.parametrize("x_unit", [1e-150, 1e-5, 1e5, 1e150])
@pytest.mark.parametrize("y_unit", [1e-150, 1e-9, 1e9, 1e150])
def test_units_only_scale_the_result(x_unit: float, y_unit: float) -> None:
    # Arrange
    x, y = (np.array(part) for part in sample(5, 40, 2))
    expected = quantile_regression(x, y, 0.3)

    # Act
    result = quantile_regression(x * x_unit, y * y_unit, 0.3)

    # Assert
    assert result.intercept / y_unit == pytest.approx(expected.intercept, rel=1e-12)
    np.testing.assert_allclose(
        result.coefficients / y_unit * x_unit, expected.coefficients, rtol=1e-12
    )


def test_opposite_response_has_the_opposite_level() -> None:
    # Arrange
    x, y = sample(6, 40, 2)

    # Act
    low = quantile_regression(x, y, 0.2)
    high = quantile_regression(x, [-value for value in y], 0.8)

    # Assert
    assert parameters(high) == pytest.approx([-b for b in parameters(low)], rel=1e-12)


def test_model_of_exact_data_is_exact() -> None:
    # Act
    line = quantile_regression([1, 2, 3, 4], [5, 7, 9, 11], 0.7)
    constant = quantile_regression([1, 2, 3], [0.1, 0.1, 0.1], 0.7)
    fewest = quantile_regression([[0, 0], [1, 0], [0, 1]], [1, 3, 6], 0.2)

    # Assert
    assert parameters(line) == pytest.approx([3, 2], rel=1e-14)
    assert parameters(constant) == pytest.approx([0.1, 0], rel=1e-15, abs=0)
    assert parameters(fewest) == pytest.approx([1, 2, 5], rel=1e-14)


def test_sample_equals_a_table_with_one_column() -> None:
    # Act
    flat = quantile_regression((1, 2, 4, 7), (True, 3, 2, 9), 0.4)
    table = quantile_regression(np.array([[1], [2], [4], [7]], dtype="int8"), [1.0, 3, 2, 9], 0.4)

    # Assert
    assert parameters(flat) == parameters(table)


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_values_must_be_finite(bad: float) -> None:
    for x, y in (([1, 2, bad], [1, 2, 4]), ([1, 2, 3], [1, bad, 4])):
        with pytest.raises(ValueError, match="finite"):
            quantile_regression(x, y, 0.5)


@pytest.mark.parametrize(
    ("x", "y", "message"),
    [
        ([1, 2, 3], [1, 2], "same number"),
        ([1, 2, 3], [[1], [2], [3]], "y must have one dimension"),
        ([1, 2, 3], 5, "y must have one dimension"),
        ([2, 2, 2], [1, 2, 3], "vary in every direction"),
        ([[1, 2], [2, 4], [3, 6]], [1, 2, 3], "vary in every direction"),
        ([[1, 2], [2, 5]], [1, 2], "too few observations"),
        ([1], [1], "too few observations"),
        ([], [], "at least one"),
        ([[[1.0]]], [1], "dimension"),
    ],
)
def test_unsuitable_data_are_rejected(x: Any, y: Any, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        quantile_regression(x, y, 0.5)


@pytest.mark.parametrize("bad", [["a", "b", "c"], [1j, 2, 3], np.ma.array([1, 2, 3]), iter([1])])
def test_unsupported_types_are_rejected(bad: Any) -> None:
    with pytest.raises(TypeError):
        quantile_regression(bad, [1, 2, 3], 0.5)
    with pytest.raises((TypeError, ValueError)):
        quantile_regression([1, 2, 3], bad, 0.5)


def test_more_than_two_dimensions_are_rejected() -> None:
    """The variables form a sample or a table, and nothing else."""
    # Arrange: three dimensions.
    x = np.ones((2, 2, 2))

    # Act and Assert: the error names the limit.
    with pytest.raises(UnsupportedCapabilityError, match="3 dimension"):
        quantile_regression(x, [1, 2], 0.5)


@pytest.mark.parametrize("level", [0, 1, -0.1, 1.5, math.nan])
def test_level_must_lie_between_0_and_1(level: float) -> None:
    with pytest.raises(ValueError, match="level"):
        quantile_regression([1, 2, 3], [1, 2, 4], level)
    with pytest.raises(TypeError, match="level"):
        quantile_regression([1, 2, 3], [1, 2, 4], str(level))  # type: ignore[arg-type]


def test_results_beyond_double_precision_are_rejected() -> None:
    with pytest.raises(OverflowError):
        quantile_regression([0, 1e-200, 2e-200], [0, 1e200, 2e200], 0.5)
    with pytest.raises(OverflowError):
        quantile_regression([1, 2, 10**400], [1, 2, 3], 0.5)


def test_failed_solver_raises_a_convergence_error(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    optimize = pytest.importorskip("scipy.optimize")
    failure = SimpleNamespace(success=False, message="Iteration limit reached.")
    monkeypatch.setattr(optimize, "linprog", lambda *args, **options: failure)

    # Act & Assert
    with pytest.raises(ConvergenceError, match="Iteration limit reached"):
        quantile_regression([1, 2, 3], [1, 2, 4], 0.5)


def test_inaccurate_solution_raises_a_convergence_error(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: a solver that claims success but always returns the same model.
    optimize = pytest.importorskip("scipy.optimize")
    wrong = SimpleNamespace(
        success=True, x=np.full(4, 0.5), eqlin=SimpleNamespace(marginals=np.zeros(2))
    )
    monkeypatch.setattr(optimize, "linprog", lambda *args, **options: wrong)

    # Act & Assert
    with pytest.raises(ConvergenceError, match="did not reach its minimum"):
        quantile_regression([1, 2, 3, 4], [1, 2, 4, 1], 0.5)


def test_backend_is_selected_by_name() -> None:
    # Act & Assert
    result = quantile_regression([1, 2, 3], [1, 2, 4], 0.5, backend="scipy")
    assert parameters(result) == parameters(quantile_regression([1, 2, 3], [1, 2, 4], 0.5))
    with pytest.raises(UnknownBackendError):
        quantile_regression([1, 2, 3], [1, 2, 4], 0.5, backend="numpy")
    assert get_method("statistics.quantile_regression").catalog_ids == ("C0536", "C0502")


def test_missing_scipy_gives_an_actionable_error(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: None makes the import fail as if SciPy were not installed.
    monkeypatch.setitem(sys.modules, "scipy", None)

    # Act & Assert
    with pytest.raises(BackendUnavailableError, match=r"axilentra\[scipy\]") as caught:
        quantile_regression([1, 2, 3], [1, 2, 4], 0.5)
    assert isinstance(caught.value.__cause__, ModuleNotFoundError)
    # Wrong types are reported first, because installing SciPy would not help.
    words = np.array(["a", "b", "c"])
    for x, y in ((words, [1, 2, 4]), ([1, 2, 3], words)):
        with pytest.raises(TypeError):
            quantile_regression(x, y, 0.5)


def test_scipy_is_imported_only_when_needed() -> None:
    # Arrange: a new process, because this one has imported SciPy.
    code = (
        "import sys; from axilentra.statistics import quantile_regression; "
        "assert 'scipy' not in sys.modules; quantile_regression([1, 2, 3], [1, 2, 4], 0.5); "
        "assert 'scipy' in sys.modules"
    )

    # Act & Assert
    subprocess.run([sys.executable, "-c", code], check=True)


def test_result_fields_cannot_be_reassigned() -> None:
    # Act
    result = quantile_regression([1, 2, 3], [1, 2, 4], 0.5)

    # Assert
    with pytest.raises(FrozenInstanceError):
        result.intercept = 0.0  # type: ignore[misc]


def test_calculation_around_the_solver_is_vectorized(monkeypatch: pytest.MonkeyPatch) -> None:
    """SciPy copies the solution of its solver in a Python loop, so replace it."""
    # Arrange
    optimize = pytest.importorskip("scipy.optimize")

    def solve_exact_model(costs: np.ndarray, **options: Any) -> SimpleNamespace:
        marginals = np.linalg.lstsq(options["A_eq"].T, costs, rcond=None)[0]
        return SimpleNamespace(
            success=True, x=np.full(len(costs), 0.5), eqlin=SimpleNamespace(marginals=marginals)
        )

    monkeypatch.setattr(optimize, "linprog", solve_exact_model)

    def make_args(n: int) -> tuple[np.ndarray, np.ndarray]:
        x = np.random.default_rng(0).uniform(size=(n, 2))
        return x, x.sum(axis=1)

    # Act & Assert: fewer than three observations are not enough.
    assert_vectorized(
        lambda x, y: quantile_regression(x, y, 0.5).coefficients,
        make_args,
        edge_sizes=(3,),
    )
    assert not get_method("statistics.quantile_regression").backends[0].supports_vectorization


@pytest.mark.parametrize("dtype", ["float64", "Int64"])
def test_pandas_data_are_accepted(dtype: str) -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    table = pd.DataFrame({"a": [0, 1, 5, 2], "b": [1, 0, 2, 7]}, dtype=dtype)
    response = pd.Series([1, 4, 2, 8], dtype=dtype, index=list("wxyz"))

    # Act
    result = quantile_regression(table, response, 0.5)

    # Assert: the order of the rows counts, not the index.
    expected = quantile_regression([[0, 1], [1, 0], [5, 2], [2, 7]], [1, 4, 2, 8], 0.5)
    assert parameters(result) == parameters(expected)


@pytest.mark.parametrize("variables", range(1, 8))
def test_as_many_observations_as_variables_are_rejected(variables: int) -> None:
    # Arrange: the intercept is one more parameter than there are variables.
    for seed in range(20):
        x = np.random.default_rng(seed).normal(size=(variables, variables))

        # Act and assert
        with pytest.raises(ValueError, match="too few observations"):
            quantile_regression(x, np.arange(variables), 0.5)


@pytest.mark.parametrize("categories", [2, 3, 4, 7])
def test_one_column_per_category_is_rejected(categories: int) -> None:
    # Arrange: the columns add up to 1, so they contain the intercept.
    x = np.eye(categories)[np.arange(100) % categories]
    y = np.random.default_rng(0).normal(size=100)

    # Act and assert: without one of the columns, the model is determined.
    with pytest.raises(ValueError, match="depends linearly"):
        quantile_regression(x, y, 0.5)
    assert np.isfinite(quantile_regression(x[:, 1:], y, 0.5).coefficients).all()


@pytest.mark.parametrize("difference", [1e-3, 1e-5, 1e-6])
def test_strongly_related_variables_give_the_smallest_loss(difference: float) -> None:
    for seed in range(20):
        # Arrange: both tables describe the same models.
        first, second, y = np.random.default_rng(seed).normal(size=(3, 60))
        simple = np.column_stack([first, second])
        related = np.column_stack([first, first + difference * second])

        # Act
        results = [quantile_regression(x, y, 0.3) for x in (simple, related)]

        # Assert
        losses = []
        for x, result in zip((simple, related), results, strict=True):
            residuals = y - result.intercept - x @ result.coefficients
            losses.append(np.maximum(0.3 * residuals, -0.7 * residuals).sum())
        assert losses[1] == pytest.approx(losses[0], rel=1e-9)


@pytest.mark.parametrize("difference", [1e-8, 1e-9, 1e-11, 1e-13])
def test_almost_dependent_variables_are_rejected(difference: float) -> None:
    for seed in range(20):
        first, second, y = np.random.default_rng(seed).normal(size=(3, 60))
        with pytest.raises(ValueError, match="depends linearly"):
            quantile_regression(np.column_stack([first, first + difference * second]), y, 0.3)


def test_variable_and_the_mean_of_others_are_rejected() -> None:
    # Arrange: rounding hides the exact dependence.
    for seed in range(50):
        generator = np.random.default_rng(seed)
        pressures = generator.normal(1013, 5, size=(8, 3))
        x = np.column_stack([pressures, pressures.mean(axis=1)])
        with pytest.raises(ValueError, match="depends linearly"):
            quantile_regression(x, generator.normal(size=8), 0.5)


def test_code_for_missing_data_in_several_variables_is_named() -> None:
    x, y = np.random.default_rng(0).normal(size=(60, 2)), np.arange(60)
    x[7] = -99999999
    with pytest.raises(ValueError, match="missing data"):
        quantile_regression(x, y, 0.5)


def test_powers_of_a_centered_year_are_accepted() -> None:
    # Arrange: the model is exact.
    year = np.arange(1990, 2025)
    centered = (year - 2007)[:, np.newaxis] ** np.arange(1, 5)

    # Act
    result = quantile_regression(centered, 3 + centered @ [1, 0.5, 0, 0], 0.5)

    # Assert
    np.testing.assert_allclose(result.coefficients, [1, 0.5, 0, 0], atol=1e-9)


def test_one_predictor_is_the_simplified_catalog_entry() -> None:
    # Arrange: an optimal line passes through two observations, so all pairs are compared.
    x, y, level = [0, 1, 2, 3, 4], [1, 2, 4, 4, 20], Fraction(1, 4)

    def loss(intercept: Fraction, slope: Fraction) -> Fraction:
        residuals = [b - intercept - slope * a for a, b in zip(x, y, strict=True)]
        return sum((max(level * r, (level - 1) * r) for r in residuals), Fraction(0))

    lines = []
    for i in range(5):
        for j in range(i):
            slope = Fraction(y[i] - y[j], x[i] - x[j])
            lines.append((loss(y[i] - slope * x[i], slope), y[i] - slope * x[i], slope))
    smallest, intercept, slope = min(lines)

    # Act
    result = quantile_regression(x, y, 0.25)
    table = quantile_regression([[value] for value in x], y, 0.25)

    # Assert
    assert (smallest, intercept, slope) == (4, 1, 1)
    assert result.coefficients.shape == (1,)
    assert result.intercept == pytest.approx(1, abs=1e-6)
    np.testing.assert_allclose(result.coefficients, [1], atol=1e-6)
    np.testing.assert_array_equal(table.coefficients, result.coefficients)
