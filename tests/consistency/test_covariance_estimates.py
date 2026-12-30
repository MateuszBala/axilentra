"""Contract and reference tests of the robust and regularized covariance matrices.

The references use rational numbers, all subsets of a small table, closed
formulas, or the conditions that a minimum satisfies.
"""

import itertools
import math
import random
import subprocess
import sys
import warnings
from collections.abc import Callable
from dataclasses import fields
from fractions import Fraction
from typing import Any

import numpy as np
import pytest
import sklearn.covariance

import axilentra.statistics._minimum_covariance_determinant_scipy as determinant_backend
from axilentra.errors import (
    BackendUnavailableError,
    ConvergenceError,
    UnknownBackendError,
    UnsupportedCapabilityError,
)
from axilentra.registry import get_method
from axilentra.statistics import (
    covariance_matrix,
    graphical_lasso,
    ledoit_wolf_covariance,
    minimum_covariance_determinant,
)
from axilentra.vectorization_checks import assert_vectorized, check_interpreter_scaling

pytestmark = pytest.mark.consistency

METHODS: dict[str, Callable[..., Any]] = {
    "statistics.ledoit_wolf_covariance": ledoit_wolf_covariance,
    "statistics.minimum_covariance_determinant": minimum_covariance_determinant,
    "statistics.graphical_lasso": lambda values, **options: graphical_lasso(values, 0.1, **options),
}


@pytest.fixture(params=METHODS.values(), ids=METHODS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def sample(observations: int, variables: int, seed: int = 0) -> np.ndarray:
    """Create normal data in which neighboring variables are related."""
    generator = random.Random(seed)
    table = np.array(
        [[generator.gauss(0, 1) for _ in range(variables)] for _ in range(observations)]
    )
    table[:, 1:] += 0.7 * table[:, :-1]
    return table


def exact_ledoit_wolf(table: list[list[float]]) -> tuple[list[list[Fraction]], Fraction]:
    """Follow equation 14 of Ledoit and Wolf with rational numbers."""
    rows = [[Fraction(x) for x in row] for row in table]
    n, p = len(rows), range(len(rows[0]))
    means = [sum(row[j] for row in rows) / n for j in p]
    rows = [[row[j] - means[j] for j in p] for row in rows]
    s = [[sum(row[j] * row[k] for row in rows) / n for k in p] for j in p]
    m = sum(s[j][j] for j in p) / len(p)
    target = [[m if j == k else Fraction(0) for k in p] for j in p]
    d2 = sum((s[j][k] - target[j][k]) ** 2 for j in p for k in p)
    b2 = sum((row[j] * row[k] - s[j][k]) ** 2 for row in rows for j in p for k in p) / n**2
    weight = min(b2, d2) / d2
    return [[weight * target[j][k] + (1 - weight) * s[j][k] for k in p] for j in p], weight


@pytest.mark.parametrize(("observations", "variables"), [(2, 3), (4, 9), (30, 4), (200, 2)])
def test_ledoit_wolf_matches_exact_reference(observations: int, variables: int) -> None:
    # Arrange: the mean is large compared with the spread.
    table = sample(observations, variables) + 1000
    expected, weight = exact_ledoit_wolf(table.tolist())

    # Act
    result = ledoit_wolf_covariance(table)

    # Assert
    size = float(max(expected[j][j] for j in range(variables)))
    np.testing.assert_allclose(
        result.covariance, np.array(expected, dtype=float), rtol=0, atol=1e-11 * size
    )
    assert result.shrinkage == pytest.approx(float(weight), rel=1e-10)


@pytest.mark.parametrize("unit", [2.0**-500, 2.0**-60, 2.0**400])
def test_ledoit_wolf_works_in_any_common_unit(unit: float) -> None:
    # Arrange
    table = sample(20, 3)
    reference = ledoit_wolf_covariance(table)

    # Act
    result = ledoit_wolf_covariance(table * unit)

    # Assert
    np.testing.assert_allclose(result.covariance / unit / unit, reference.covariance, rtol=1e-14)
    assert result.shrinkage == pytest.approx(reference.shrinkage, rel=1e-14)


def test_ledoit_wolf_of_special_tables() -> None:
    # Act
    constant = ledoit_wolf_covariance(np.full((5, 2), 0.1))
    single = ledoit_wolf_covariance([[1], [2], [6]])

    # Assert: neither estimate depends on the weight.
    assert constant.covariance.tolist() == [[0, 0], [0, 0]]
    assert single.covariance.item() == pytest.approx(14 / 3)
    with pytest.raises(ValueError, match="two observations"):
        ledoit_wolf_covariance([[1, 2]])


def test_ledoit_wolf_is_invertible_with_few_observations() -> None:
    # Arrange
    table = sample(5, 20)

    # Act
    result = ledoit_wolf_covariance(table)

    # Assert
    assert 0 < result.shrinkage <= 1
    assert np.linalg.eigvalsh(result.covariance).min() > 0.01


def closest_share_factor(share: float) -> float:
    """Compute the consistency factor for two variables from its closed formula."""
    outside = 1 - share
    return share / (1 - outside * (1 - math.log(outside)))


def exact_determinant_estimate(table: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Try all subsets of a table with two variables, then reweight."""
    n = len(table)
    size = (n + 3) // 2
    subset = min(
        (list(c) for c in itertools.combinations(range(n), size)),
        key=lambda c: np.linalg.det(np.cov(table[c].T, bias=True)),
    )
    center = table[subset].mean(axis=0)
    covariance = np.cov(table[subset].T, bias=True) * closest_share_factor(size / n)
    deviations = table - center
    squares = np.sum(deviations @ np.linalg.inv(covariance) * deviations, axis=1)
    support = squares <= -2 * math.log(0.025)
    return (
        table[support].mean(axis=0),
        np.cov(table[support].T, bias=True) * closest_share_factor(0.975),
        support,
    )


@pytest.mark.parametrize("seed", range(6))
@pytest.mark.parametrize("observations", [12, 13])
def test_determinant_estimate_matches_all_subsets(observations: int, seed: int) -> None:
    # Arrange
    table = sample(observations, 2, seed)
    table[:3] += 9
    center, covariance, support = exact_determinant_estimate(table)

    # Act
    result = minimum_covariance_determinant(table)

    # Assert
    assert result.support.tolist() == support.tolist()
    np.testing.assert_allclose(result.location, center, rtol=1e-12, atol=1e-14)
    np.testing.assert_allclose(result.covariance, covariance, rtol=1e-11)
    deviations = table - center
    squares = np.sum(deviations @ np.linalg.inv(covariance) * deviations, axis=1)
    np.testing.assert_allclose(result.distances, np.sqrt(squares), rtol=1e-10)


@pytest.mark.parametrize("distance", [1e2, 1e5, 1e9, 1e200])
@pytest.mark.parametrize(("observations", "variables"), [(200, 1), (200, 8), (1600, 5)])
def test_clustered_outliers_are_ignored(observations: int, variables: int, distance: float) -> None:
    # Arrange: searches that start from random halves fail for 40% of outliers.
    table = sample(observations, variables)
    outliers = observations * 2 // 5
    clean = minimum_covariance_determinant(table[outliers:])
    table[:outliers] += distance

    # Act
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        result = minimum_covariance_determinant(table)

    # Assert
    assert not result.support[:outliers].any()
    assert result.support[outliers:].mean() > 0.9
    assert result.distances[:outliers].min() > 10
    np.testing.assert_allclose(result.location, clean.location, atol=0.2)
    np.testing.assert_allclose(result.covariance, clean.covariance, atol=0.5)


@pytest.mark.parametrize("observations", [400, 3000])
def test_determinant_estimate_is_consistent_for_normal_data(observations: int) -> None:
    # Arrange
    table = sample(observations, 3)

    # Act
    result = minimum_covariance_determinant(table)

    # Assert
    assert result.support.mean() == pytest.approx(0.975, abs=1.2 / math.sqrt(observations))
    np.testing.assert_allclose(
        result.covariance, covariance_matrix(table), atol=6 / math.sqrt(observations)
    )


def test_determinant_estimate_follows_linear_transformations() -> None:
    # Arrange
    table = sample(60, 3)
    table[:10] += 20
    matrix = np.array([[2.0, 1, 0], [0, 1, -3], [1, 0, 1]])
    reference = minimum_covariance_determinant(table)

    # Act
    mixed = minimum_covariance_determinant(table @ matrix.T + [5, 0, -7])
    units = np.array([2.0**-400, 1, 2.0**450])
    scaled = minimum_covariance_determinant(table * units)

    # Assert
    assert mixed.support.tolist() == scaled.support.tolist() == reference.support.tolist()
    np.testing.assert_allclose(
        mixed.covariance, matrix @ reference.covariance @ matrix.T, rtol=1e-9
    )
    np.testing.assert_allclose(scaled.location / units, reference.location, rtol=1e-12)
    np.testing.assert_allclose(
        scaled.covariance / units / units[:, np.newaxis], reference.covariance, rtol=1e-12
    )


def test_seed_makes_the_search_repeatable() -> None:
    # Arrange: no majority stands out, so different searches end differently.
    table = sample(300, 12)

    # Act
    results = [minimum_covariance_determinant(table, seed=seed) for seed in (0, 0, 1, 10**30)]

    # Assert
    assert results[0].covariance.tolist() == results[1].covariance.tolist()
    assert (
        results[0].covariance.tolist() == minimum_covariance_determinant(table).covariance.tolist()
    )
    assert results[0].covariance.tolist() != results[2].covariance.tolist()


def test_repeated_values_do_not_stop_the_search() -> None:
    # Arrange: most small random subsets have no spread in one of the directions.
    generator = random.Random(0)
    table = [[int(generator.random() < 0.3), int(generator.random() < 0.3)] for _ in range(40)]
    table += [[0.5, 2.5], [2.5, 0.5], [50, 50]]

    # Act
    try:
        result = minimum_covariance_determinant(table)
    except ValueError as error:
        # Half of the observations can also be equal.
        assert "depend linearly" in str(error)
    else:
        assert not result.support[-1]


@pytest.mark.parametrize(
    "table",
    [
        [[1, x] for x in range(9)],
        [[1, x] for x in range(9)] + [[x, x * x] for x in range(5)],
        [[x, 3 * x] for x in range(9)] + [[x, x * x] for x in range(5)],
        [[0.1 * x, 0.3 * x, x * x] for x in range(9)],
    ],
)
def test_data_without_volume_are_rejected(table: Any) -> None:
    with pytest.raises(ValueError, match="determinant is 0"):
        minimum_covariance_determinant(table)


@pytest.mark.parametrize("relation", ["equal", "collinear"])
def test_large_table_with_a_degenerate_minority(relation: str) -> None:
    # Arrange: 49.5% of the rows have no volume. More than half of the random part
    # that is searched first can consist of them.
    table = np.random.default_rng(0).normal(size=(10_000, 2)) + [3, 0]
    table[:4950, 0] = 0 if relation == "equal" else 2 * table[:4950, 1]

    # Act and assert: no seed gives an error.
    for seed in range(12):
        result = minimum_covariance_determinant(table, seed=seed)
        assert np.linalg.det(result.covariance) > 0


def test_large_table_with_a_degenerate_majority_is_rejected() -> None:
    table = np.random.default_rng(0).normal(size=(10_000, 2)) + [3, 0]
    table[:5100, 0] = 0
    for seed in range(5):
        with pytest.raises(ValueError, match="determinant is 0"):
            minimum_covariance_determinant(table, seed=seed)


def test_exactly_half_equal_values_give_a_true_message() -> None:
    # Arrange: 100 of 200 values are equal, one less than the smallest majority.
    table = np.random.default_rng(0).normal(3, 1, size=(200, 1))
    table[:100] = 0

    # Act and assert
    with pytest.raises(ValueError, match="the 100 observations closest to the center"):
        minimum_covariance_determinant(table)


def test_rounded_linear_relations_are_rejected() -> None:
    # The rounding errors give the subsets a tiny, meaningless volume.
    for seed in range(20):
        table = sample(30, 3, seed)
        table[:, 2] = 0.3 * table[:, 0] + 0.7 * table[:, 1]
        with pytest.raises(ValueError, match="determinant is 0"):
            minimum_covariance_determinant(table)


def test_determinant_estimate_needs_more_observations_than_variables() -> None:
    with pytest.raises(ValueError, match="at least 4 observations"):
        minimum_covariance_determinant(np.eye(3))
    assert minimum_covariance_determinant([[0, 0], [1, 0], [0, 1]]).support.all()


@pytest.mark.parametrize(("seed", "error"), [(-1, ValueError), (0.5, TypeError), (True, TypeError)])
def test_invalid_seeds_are_rejected(seed: Any, error: type[Exception]) -> None:
    with pytest.raises(error, match="seed"):
        minimum_covariance_determinant(sample(9, 2), seed=seed)


def check_minimum(table: np.ndarray, penalty: float, result: Any) -> None:
    """Check the conditions that the minimum, and nothing else, satisfies."""
    s = np.cov(table.T, bias=True)
    unit = np.sqrt(np.outer(s.diagonal(), s.diagonal()))
    precision = result.precision
    np.testing.assert_allclose(result.covariance @ precision, np.eye(len(s)), atol=1e-8)
    assert np.linalg.eigvalsh(precision).min() > 0
    difference = result.covariance - s
    outside = ~np.eye(len(s), dtype=bool)
    assert np.abs(difference.diagonal() / s.diagonal()).max() < 2e-6
    signed = outside & (precision != 0)
    errors = (difference - penalty * np.sign(precision))[signed] / unit[signed]
    assert np.abs(errors).max(initial=0) < 2e-6
    assert ((np.abs(difference) - penalty) / unit)[outside].max(initial=0) < 2e-6


@pytest.mark.parametrize("penalty", [0.02, 0.1, 0.3])
@pytest.mark.parametrize(("observations", "variables"), [(100, 4), (200, 30), (10, 20)])
def test_graphical_lasso_satisfies_the_optimality_conditions(
    observations: int, variables: int, penalty: float
) -> None:
    # Arrange: with few observations, the solver can fail for small penalties.
    table = sample(observations, variables)
    if observations < variables:
        penalty *= 5

    # Act
    result = graphical_lasso(table, penalty)

    # Assert
    check_minimum(table, penalty, result)
    assert (result.precision == 0).any() or penalty < 0.1


def test_difficult_problems_give_a_minimum_or_an_error() -> None:
    # Arrange
    solved = 0
    for seed in range(10):
        table = sample(8, 15, seed)

        # Act
        try:
            result = graphical_lasso(table, 0.02)
        except ConvergenceError:
            continue

        # Assert
        check_minimum(table, 0.02, result)
        solved += 1
    assert solved > 0


@pytest.mark.parametrize("sign", [1, -1])
@pytest.mark.parametrize("penalty", [1e-9, 0.1, 0.4, 0.5, 7.0, 1e300])
def test_graphical_lasso_of_two_variables_has_a_closed_solution(penalty: float, sign: int) -> None:
    # Arrange: the variances are 1 and 1/2 and the covariance is 1/2 or -1/2.
    table = np.array([[1, sign], [-1, -sign], [1, 0], [-1, 0]])
    covariance = sign * max(0.5 - penalty, 0)
    expected = np.array([[1, covariance], [covariance, 0.5]])

    # Act
    result = graphical_lasso(table, penalty)

    # Assert
    np.testing.assert_allclose(result.covariance, expected, atol=1e-10)
    np.testing.assert_allclose(result.precision, np.linalg.inv(expected), atol=1e-9)
    assert (result.precision[0, 1] == 0) == (penalty >= 0.5)


def test_graphical_lasso_of_one_variable_is_the_variance() -> None:
    result = graphical_lasso([[1], [2], [6]], 0.1)
    assert result.covariance.item() == pytest.approx(14 / 3)
    assert result.precision.item() == pytest.approx(3 / 14)


@pytest.mark.parametrize("unit", [2.0**-300, 2.0**-30, 2.0**300])
def test_graphical_lasso_works_in_any_common_unit(unit: float) -> None:
    # Arrange
    table = sample(50, 4)
    reference = graphical_lasso(table, 0.1)

    # Act
    result = graphical_lasso(table * unit, 0.1 * unit * unit)

    # Assert
    np.testing.assert_allclose(result.covariance / unit / unit, reference.covariance, rtol=1e-12)
    np.testing.assert_allclose(result.precision * unit * unit, reference.precision, rtol=1e-12)


def test_graphical_lasso_without_a_solution_raises() -> None:
    # Arrange: without a penalty, the minimum does not exist for equal variables.
    table = np.repeat(sample(20, 1), 3, axis=1)

    # Act and assert
    with pytest.raises(ConvergenceError, match="accuracy"):
        graphical_lasso(table, 1e-14)
    with pytest.raises(ConvergenceError, match="standardize"):
        graphical_lasso(sample(20, 2) * [1, 1e-200], 0.1)


@pytest.mark.parametrize(
    "change",
    [
        lambda sample, precision: precision * (1 + 1e-5),
        lambda sample, precision: np.linalg.inv(
            np.linalg.inv(precision) + 1e-4 * np.eye(len(sample))
        ),
        lambda sample, precision: np.diag(1 / sample.diagonal()),
        lambda sample, precision: -precision,
    ],
    ids=["scaled", "wrong variances", "too many zeros", "not positive definite"],
)
def test_inaccurate_solution_raises_a_convergence_error(
    change: Callable[..., np.ndarray], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    table = sample(50, 3)
    solve = sklearn.covariance.graphical_lasso

    def solve_roughly(sample: np.ndarray, *args: Any, **options: Any) -> Any:
        covariance, precision = solve(sample, *args, **options)
        return covariance, change(sample, precision)

    monkeypatch.setattr(sklearn.covariance, "graphical_lasso", solve_roughly)

    # Act and assert
    with pytest.raises(ConvergenceError):
        graphical_lasso(table, 0.1)


@pytest.mark.parametrize(
    ("penalty", "error"),
    [(0, ValueError), (-1, ValueError), (math.nan, ValueError), (math.inf, ValueError)]
    + [("1", TypeError), (None, TypeError)],
)
def test_invalid_penalties_are_rejected(penalty: Any, error: type[Exception]) -> None:
    with pytest.raises(error, match="penalty"):
        graphical_lasso(sample(9, 2), penalty)


def test_constant_variables_have_no_graphical_lasso() -> None:
    with pytest.raises(ValueError, match="two different values"):
        graphical_lasso([[1, 0.1], [2, 0.1], [4, 0.1]], 0.1)


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_values_must_be_finite(method: Callable[..., Any], bad: float) -> None:
    table = sample(20, 2)
    table[3, 1] = bad
    with pytest.raises(ValueError, match="finite"):
        method(table)


@pytest.mark.parametrize("values", [np.empty((0, 3)), np.empty((3, 0)), [[], []]])
def test_empty_tables_raise(method: Callable[..., Any], values: Any) -> None:
    with pytest.raises(ValueError, match="at least one"):
        method(values)


@pytest.mark.parametrize("values", [[1.0, 2.0], [], np.ones((2, 2, 2))])
def test_other_dimensions_raise(method: Callable[..., Any], values: Any) -> None:
    with pytest.raises(UnsupportedCapabilityError):
        method(values)


@pytest.mark.parametrize(
    "values",
    [
        np.ma.masked_array(np.eye(9)),
        np.eye(9, dtype=complex),
        np.eye(9, dtype=object),
        np.full((9, 2), "a"),
        np.zeros((9, 2), dtype="datetime64[s]"),
        [["a", "b"], ["c", "d"]],
        [[1, None], [2, 3]],
    ],
)
def test_unsupported_values_raise_type_error(method: Callable[..., Any], values: Any) -> None:
    with pytest.raises(TypeError):
        method(values)


def test_results_beyond_double_precision_are_rejected(method: Callable[..., Any]) -> None:
    with pytest.raises(OverflowError):
        method(sample(20, 2) * 1e200)
    with pytest.raises(OverflowError):
        method([[10**400, 1], [2, 3], [4, 4], [5, 1]])


def test_input_is_not_modified_and_layout_does_not_matter(method: Callable[..., Any]) -> None:
    # Arrange
    table = sample(30, 3)
    table.setflags(write=False)

    # Act
    expected = method(table)
    result = method(np.asfortranarray(table)[::-1][::-1])

    # Assert
    for field in fields(expected):
        np.testing.assert_allclose(
            getattr(result, field.name), getattr(expected, field.name), rtol=1e-9, atol=1e-12
        )


def test_results_are_exactly_symmetric(method: Callable[..., Any]) -> None:
    result = method(sample(40, 7))
    assert result.covariance.dtype == np.float64
    assert (result.covariance == result.covariance.T).all()
    if hasattr(result, "precision"):
        assert (result.precision == result.precision.T).all()


@pytest.mark.parametrize("name", METHODS)
def test_backend_is_selected_by_name(name: str) -> None:
    # Arrange
    table, function = sample(20, 2), METHODS[name]
    backend = get_method(name).default_backend

    # Act and assert
    np.testing.assert_array_equal(
        function(table, backend=backend).covariance, function(table).covariance
    )
    with pytest.raises(UnknownBackendError):
        function(table, backend="other")


@pytest.mark.parametrize("name", METHODS)
def test_missing_package_gives_an_actionable_error(
    name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    backend = get_method(name).backends[0]
    assert backend.dependency is not None
    monkeypatch.setitem(sys.modules, backend.dependency.import_name, None)
    monkeypatch.delitem(sys.modules, backend.implementation.partition(":")[0], raising=False)

    # Act and assert
    with pytest.raises(BackendUnavailableError) as caught:
        METHODS[name](sample(20, 2))
    assert f'pip install "axilentra[{backend.dependency.extra}]"' in str(caught.value)


def test_optional_packages_are_imported_only_when_needed() -> None:
    code = (
        "import sys, axilentra.statistics as s; s.covariance_matrix([[1, 2], [3, 5]]); "
        "assert not {'sklearn', 'scipy'} & set(sys.modules)"
    )
    subprocess.run([sys.executable, "-c", code], check=True)


@pytest.mark.parametrize(
    "name", ["statistics.ledoit_wolf_covariance", "statistics.graphical_lasso"]
)
def test_methods_are_vectorized(name: str) -> None:
    data = sample(200_000, 2)
    assert get_method(name).backends[0].supports_vectorization
    assert_vectorized(
        lambda table: METHODS[name](table).covariance,
        lambda n: (data[:n],),
        edge_sizes=(5,),
        reference_sizes=(5, 100),
    )


def test_determinant_search_is_vectorized(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: a short search, because the number of steps until the search ends
    # differs between tables and hides the effect of the number of rows.
    monkeypatch.setattr(determinant_backend, "_STARTS", 5)
    monkeypatch.setattr(determinant_backend, "_CANDIDATES", 1)
    data = np.random.default_rng(0).normal(size=(500_000, 2))

    # Act
    result = check_interpreter_scaling(
        lambda table: minimum_covariance_determinant(table).covariance,
        lambda n: (data[:n],),
        sizes=(2000, 500_000),
    )

    # Assert
    assert (
        get_method("statistics.minimum_covariance_determinant").backends[0].supports_vectorization
    )
    assert result.passed, result


@pytest.mark.parametrize("dtypes", [("int64", "float64"), ("Int64", "Float64")])
def test_pandas_tables_are_accepted(method: Callable[..., Any], dtypes: tuple[str, str]) -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    table = np.round(sample(30, 2) * 10)
    frame = pd.DataFrame({"a": table[:, 0], "b": table[:, 1]}).astype(
        {"a": dtypes[0], "b": dtypes[1]}
    )

    # Act and assert
    np.testing.assert_array_equal(method(frame).covariance, method(table).covariance)
