"""Contract and reference tests of Gaussian mixtures and independent components.

The references are closed solutions, the conditions that a maximum satisfies,
or the known parameters and sources of simulated data.
"""

import itertools
import math
import random
import subprocess
import sys
import warnings
from collections.abc import Callable
from dataclasses import fields
from functools import partial
from typing import Any

import numpy as np
import pytest

import axilentra.statistics._gaussian_mixture_sklearn as mixture_backend
import axilentra.statistics._independent_component_analysis_numpy as component_backend
import axilentra.statistics._independent_component_analysis_picard as picard_backend
from axilentra.errors import (
    BackendUnavailableError,
    ConvergenceError,
    UnknownBackendError,
    UnsupportedCapabilityError,
)
from axilentra.registry import get_method
from axilentra.statistics import gaussian_mixture, independent_component_analysis
from axilentra.vectorization_checks import check_interpreter_scaling

pytestmark = pytest.mark.consistency

METHODS: dict[str, Callable[..., Any]] = {
    "statistics.gaussian_mixture": lambda values, **options: gaussian_mixture(values, 2, **options),
    "statistics.independent_component_analysis": independent_component_analysis,
}


# Every backend must satisfy the same contract.
BACKENDS = {
    f"{name}-{backend.name}": partial(function, backend=backend.name)
    for name, function in METHODS.items()
    for backend in get_method(name).backends
}


@pytest.fixture(params=BACKENDS.values(), ids=BACKENDS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def groups(
    sizes: tuple[int, ...], centers: np.ndarray, spreads: np.ndarray, seed: int = 0
) -> tuple[np.ndarray, np.ndarray]:
    """Create normal groups and the number of the group of each row."""
    generator = random.Random(seed)
    labels = np.repeat(np.arange(len(sizes)), sizes)
    noise = np.array([[generator.gauss(0, 1) for _ in range(centers.shape[1])] for _ in labels])
    return centers[labels] + spreads[labels] * noise, labels


def three_groups(seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    centers = np.array([[0.0, 0.0], [6.0, 1.0], [2.0, 8.0]])
    spreads = np.array([[1.0, 2.0], [0.5, 1.0], [1.5, 0.7]])
    return groups((150, 100, 50), centers, spreads, seed)


def independent_sources(observations: int, seed: int = 0) -> np.ndarray:
    """Create a uniform, a two-sided exponential, and a one-sided exponential source."""
    generator = random.Random(seed)
    return np.array(
        [
            [
                generator.uniform(-1, 1),
                generator.expovariate(1) * generator.choice([-1, 1]),
                generator.expovariate(1),
            ]
            for _ in range(observations)
        ]
    )


MIXING = np.array([[2.0, 1.0, 0.5], [-1.0, 1.0, 1.0], [0.5, -1.0, 2.0]])


def direct_density(table: np.ndarray, result: Any) -> np.ndarray:
    """Compute the weighted density of each row in each component from the definition."""
    return np.array(
        [
            [
                weight
                * math.prod(
                    math.exp(-((x - m) ** 2) / (2 * v)) / math.sqrt(2 * math.pi * v)
                    for x, m, v in zip(row, mean, variance, strict=True)
                )
                for weight, mean, variance in zip(
                    result.weights, result.means, result.variances, strict=True
                )
            ]
            for row in table
        ]
    )


@pytest.mark.parametrize("components", [1, 2, 3, 5])
def test_mixture_satisfies_the_conditions_of_a_maximum(components: int) -> None:
    # Arrange
    table, _ = three_groups()

    # Act
    result = gaussian_mixture(table, components)

    # Assert: likelihood and responsibilities follow from the parameters.
    densities = direct_density(table, result)
    totals = densities.sum(axis=1, keepdims=True)
    np.testing.assert_allclose(result.responsibilities, densities / totals, atol=1e-9)
    assert result.log_likelihood == pytest.approx(math.fsum(np.log(totals[:, 0])), rel=1e-10)
    # At a maximum, another step does not change the parameters. The search ends
    # when a step improves the mean log-likelihood by less than a tolerance. Near
    # the maximum, the parameters are then still off by about its square root.
    counts = result.responsibilities.sum(axis=0)
    means = result.responsibilities.T @ table / counts[:, None]
    squares = (table[:, None] - means) ** 2
    variances = (result.responsibilities[:, :, None] * squares).sum(axis=0) / counts[:, None]
    np.testing.assert_allclose(result.weights, counts / len(table), atol=1e-4)
    np.testing.assert_allclose(result.means, means, atol=2e-3)
    np.testing.assert_allclose(result.variances, variances, rtol=5e-3)
    assert (np.diff(result.weights) <= 1e-9).all()
    assert result.weights.sum() == pytest.approx(1)


def test_one_component_has_the_mean_and_the_variance() -> None:
    result = gaussian_mixture([[1, 5], [2, 9], [6, 4]], 1)
    np.testing.assert_allclose(result.means, [[3, 6]])
    np.testing.assert_allclose(result.variances, [[14 / 3, 14 / 3]])
    assert result.weights.tolist() == [1]
    assert result.responsibilities.tolist() == [[1], [1], [1]]


def test_mixture_finds_known_groups() -> None:
    # Arrange
    table, labels = three_groups()

    # Act
    result = gaussian_mixture(table, 3)

    # Assert: the sizes of the groups fall, so the order is known.
    assert (result.responsibilities.argmax(axis=1) == labels).mean() > 0.97
    np.testing.assert_allclose(result.weights, [1 / 2, 1 / 3, 1 / 6], atol=0.02)
    np.testing.assert_allclose(result.means, [[0, 0], [6, 1], [2, 8]], atol=0.5)


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_mixture_finds_the_best_of_many_local_maxima(seed: int) -> None:
    # Arrange: single runs often end with two centers in one of the eight groups.
    centers = np.array([[x, y] for x in (0.0, 6, 12, 18) for y in (0.0, 6)])
    table, labels = groups((40,) * 8, centers, np.ones((8, 2)), seed)

    # Act
    result = gaussian_mixture(table, 8, seed=seed)

    # Assert
    distances = np.linalg.norm(result.means[:, None] - centers, axis=2)
    assert sorted(distances.argmin(axis=1).tolist()) == list(range(8))
    assert distances.min(axis=1).max() < 1


@pytest.mark.parametrize("units", [(1, 1e6), (1e-150, 1e-150), (1e140, 1e140), (1e-90, 1e90)])
def test_mixture_does_not_depend_on_units(units: tuple[float, float]) -> None:
    # Arrange
    table, _ = three_groups()
    reference = gaussian_mixture(table, 3)

    # Act
    result = gaussian_mixture(table * units, 3)

    # Assert
    np.testing.assert_allclose(result.means / units, reference.means, atol=1e-8)
    np.testing.assert_allclose(result.variances / units / units, reference.variances, rtol=1e-8)
    np.testing.assert_allclose(result.responsibilities, reference.responsibilities, atol=1e-8)
    shift = len(table) * sum(math.log(unit) for unit in units)
    assert result.log_likelihood == pytest.approx(reference.log_likelihood - shift, rel=1e-9)


@pytest.mark.parametrize(
    "table",
    [
        np.repeat([[0.0, 0], [5, 1], [9, 9]], 20, axis=0),
        np.vstack([three_groups()[0], np.full((100, 2), -10.0)]),
        np.vstack([three_groups()[0][:100], [[1e6, 1e6]]]),
    ],
    ids=["only equal rows", "many equal rows", "one distant row"],
)
def test_collapsed_components_raise(table: np.ndarray) -> None:
    with pytest.raises(ValueError, match="collapsed"):
        gaussian_mixture(table, 3)


def test_collapsed_attempts_are_not_used() -> None:
    # Arrange: two almost equal values would give a very large likelihood.
    table, _ = groups((30, 30), np.array([[0.0], [8.0]]), np.ones((2, 1)))
    table = np.vstack([table, [[4.0], [4.0 + 1e-9]]])

    # Act
    result = gaussian_mixture(table, 3)

    # Assert
    assert result.variances.min() > 1e-6
    assert (result.weights * len(table)).min() >= 2.5


def test_large_tables_are_searched_in_a_part_and_fitted_completely() -> None:
    # Arrange
    centers = np.array([[0.0], [10.0]])
    table, _ = groups((9000, 3000), centers, np.ones((2, 1)))

    # Act
    result = gaussian_mixture(table, 2)

    # Assert: with distant groups, the result is that of each group.
    np.testing.assert_allclose(result.weights, [0.75, 0.25], atol=1e-4)
    np.testing.assert_allclose(
        result.means[:, 0], [table[:9000].mean(), table[9000:].mean()], atol=1e-3
    )
    assert result.responsibilities.shape == (12000, 2)


def test_mixture_without_convergence_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(mixture_backend, "_SHORT_RUN", 1)
    monkeypatch.setattr(mixture_backend, "_LONG_RUN", 2)
    with pytest.raises(ConvergenceError, match="2 steps"):
        gaussian_mixture(three_groups()[0], 5)


@pytest.mark.parametrize(
    ("components", "error"), [(0, ValueError), (-1, ValueError), (1.5, TypeError), ("2", TypeError)]
)
def test_invalid_numbers_of_components_are_rejected(
    components: Any, error: type[Exception]
) -> None:
    with pytest.raises(error, match="components"):
        gaussian_mixture(three_groups()[0], components)


def test_mixture_needs_observations_and_variation() -> None:
    with pytest.raises(ValueError, match="three observations per component"):
        gaussian_mixture([[1], [2], [3]], 2)
    with pytest.raises(ValueError, match="two different values"):
        gaussian_mixture([[x, 0.1] for x in (1, 2, 4, 7, 8, 9)], 2)


def test_independent_components_recover_known_sources() -> None:
    # Arrange
    sources = independent_sources(4000)
    table = sources @ MIXING.T + [5, -3, 100]

    # Act
    result = independent_component_analysis(table)

    # Assert: each known source belongs to exactly one estimate.
    correlations = np.abs(np.corrcoef(result.sources.T, sources.T)[:3, 3:])
    assert sorted(correlations.argmax(axis=1).tolist()) == [0, 1, 2]
    assert correlations.max(axis=1).min() > 0.99


def test_independent_components_reproduce_the_table() -> None:
    # Arrange
    table = independent_sources(500) @ MIXING.T + [5, -3, 100]

    # Act
    result = independent_component_analysis(table)

    # Assert
    np.testing.assert_allclose(
        result.mean + result.sources @ result.mixing.T, table, rtol=0, atol=1e-11
    )
    np.testing.assert_allclose((table - result.mean) @ result.unmixing.T, result.sources, atol=1e-9)
    np.testing.assert_allclose(result.unmixing @ result.mixing, np.eye(3), atol=1e-12)
    np.testing.assert_allclose(result.sources.mean(axis=0), 0, atol=1e-12)
    np.testing.assert_allclose(result.sources.T @ result.sources / 500, np.eye(3), atol=1e-12)
    relative = result.mixing / table.std(axis=0)[:, None]
    assert (relative[np.abs(relative).argmax(axis=0), range(3)] > 0).all()


def negentropy(sources: np.ndarray) -> np.ndarray:
    """Equation 9 of Hyvarinen (1998)."""
    bells = np.exp(-(sources**2) / 2)
    asymmetry = 36 / (8 * 3**0.5 - 9) * (sources * bells).mean(axis=0) ** 2
    return asymmetry + 24 / (16 * 3**0.5 - 27) * (bells.mean(axis=0) - 0.5**0.5) ** 2


def likelihood(sources: np.ndarray) -> np.ndarray:
    return abs(np.log(np.cosh(sources)).mean(axis=0) - 0.3745672075)


@pytest.mark.parametrize("kind", ["exponential", "laplace", "uniform", "normal"])
@pytest.mark.parametrize("observations", [30, 100, 1000])
@pytest.mark.parametrize(("backend", "contrast"), [("numpy", negentropy), ("picard", likelihood)])
def test_rotation_has_the_largest_contrast(
    kind: str, observations: int, backend: str, contrast: Callable[[np.ndarray], np.ndarray]
) -> None:
    # Arrange: try all rotations of two variables; a quarter turn swaps the sources.
    if (backend, kind) == ("picard", "normal"):
        pytest.skip("the two forms of the likelihood differ for nearly normal sources")
    angles = np.arange(1000) / 1000 * np.pi / 2
    for seed in range(10):
        data = getattr(np.random.default_rng(seed), kind)(size=(observations, 2))
        table = data @ np.array([[2.0, 1.0], [1.0, 1.0]])
        white = np.linalg.svd(table - table.mean(axis=0), full_matrices=False)[0]
        first, second = white.T[:, :, np.newaxis] * math.sqrt(observations)
        sums = contrast(first * np.cos(angles) + second * np.sin(angles))
        sums += contrast(second * np.cos(angles) - first * np.sin(angles))

        # Act
        result = independent_component_analysis(table, backend=backend)

        # Assert
        found = contrast(result.sources)
        assert found.sum() >= sums.max() * (1 - 1e-12)
        assert found[0] >= found[1]


@pytest.mark.parametrize("kind", ["poisson", "rare event", "count"])
def test_discrete_sources_are_separated(kind: str) -> None:
    # Arrange: a contrast with log(cosh(x)) alone prefers a rotation by 45 degrees here.
    generator = np.random.default_rng(0)
    size = (20_000, 2)
    sources = {
        "poisson": lambda: generator.poisson(1, size),
        "rare event": lambda: (generator.random(size) < 0.2).astype(float),
        "count": lambda: generator.binomial(10, 0.1, size),
    }[kind]()

    # Act
    result = independent_component_analysis(sources @ np.array([[2.0, 1.0], [1.0, 1.0]]))

    # Assert
    relations = np.abs(np.corrcoef(sources.T, result.sources.T)[:2, 2:])
    np.testing.assert_allclose(relations.max(axis=1), 1, atol=1e-3)
    np.testing.assert_allclose(relations.min(axis=1), 0, atol=0.05)


def test_picard_without_convergence_is_an_error(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    monkeypatch.setattr(picard_backend, "_STEPS", 1)
    table = np.random.default_rng(0).exponential(size=(100, 3))

    # Act and assert: no warning of the package reaches the caller.
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        with pytest.raises(ConvergenceError):
            independent_component_analysis(table, backend="picard")


def test_contrast_constant_belongs_to_the_normal_distribution() -> None:
    grid = np.linspace(-12, 12, 200_001)
    density = np.exp(-(grid**2) / 2) / math.sqrt(2 * math.pi)
    value = float((np.log(np.cosh(grid)) * density).sum() * (grid[1] - grid[0]))
    assert picard_backend._NORMAL_CONTRAST == pytest.approx(value, abs=1e-9)


@pytest.mark.parametrize("units", [(1, 1e8, 1e-8), (1e-200,) * 3, (1e200,) * 3])
def test_components_do_not_depend_on_units(units: tuple[float, float, float]) -> None:
    # Arrange
    table = independent_sources(500) @ MIXING.T
    reference = independent_component_analysis(table)

    # Act
    result = independent_component_analysis(table * units)

    # Assert
    np.testing.assert_allclose(result.sources, reference.sources, atol=1e-7)
    np.testing.assert_allclose(result.mixing.T / units, reference.mixing.T, atol=1e-7)


@pytest.mark.parametrize(
    "table",
    [
        np.column_stack([independent_sources(50), np.full(50, 0.1)]),
        independent_sources(50) @ np.array([[1, 0, 0, 1], [0, 1, 0, 1], [0, 0, 1, 1]]),
        independent_sources(3),
        [[1.0]],
    ],
    ids=["constant", "sum of others", "too few rows", "one value"],
)
def test_dependent_variables_have_no_components(table: Any) -> None:
    with pytest.raises(ValueError, match="principal_component_analysis"):
        independent_component_analysis(table)


def test_one_variable_is_its_own_source() -> None:
    result = independent_component_analysis([[1], [2], [6]])
    assert result.mixing.item() == pytest.approx(math.sqrt(14 / 3))
    np.testing.assert_allclose(result.sources[:, 0], np.array([-2, -1, 3]) / math.sqrt(14 / 3))


def test_components_without_convergence_raise(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(component_backend, "_STEPS", 0)
    with pytest.raises(ConvergenceError, match="normal sources"):
        independent_component_analysis(independent_sources(100))


@pytest.mark.parametrize("seed", [0, 1, 7, 2**70])
def test_equal_seeds_give_equal_results(method: Callable[..., Any], seed: int) -> None:
    # Arrange
    table = three_groups()[0]

    # Act
    results = [method(table, seed=seed) for _ in range(2)]

    # Assert: clear data give nearly the same result for every seed.
    for field in fields(results[0]):
        first, second = (getattr(result, field.name) for result in results)
        np.testing.assert_array_equal(first, second)
        np.testing.assert_allclose(first, getattr(method(table), field.name), rtol=0.01, atol=0.01)


@pytest.mark.parametrize(("seed", "error"), [(-1, ValueError), (0.5, TypeError)])
def test_invalid_seeds_are_rejected(
    method: Callable[..., Any], seed: Any, error: type[Exception]
) -> None:
    with pytest.raises(error, match="seed"):
        method(three_groups()[0], seed=seed)


def test_global_random_state_is_not_used(method: Callable[..., Any]) -> None:
    before = np.random.get_state()[1].copy()
    method(three_groups()[0])
    np.testing.assert_array_equal(np.random.get_state()[1], before)


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_values_must_be_finite(method: Callable[..., Any], bad: float) -> None:
    table = three_groups()[0]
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
        method([[10**400, 1], [2, 3], [4, 4], [5, 1], [3, 3]])
    with pytest.raises(OverflowError):
        gaussian_mixture(three_groups()[0] * 1e200, 2)


def test_input_is_not_modified_and_layout_does_not_matter(method: Callable[..., Any]) -> None:
    # Arrange
    table = three_groups()[0]
    table.setflags(write=False)

    # Act
    expected = method(table)
    result = method(np.asfortranarray(table))

    # Assert
    for field in fields(expected):
        np.testing.assert_allclose(
            getattr(result, field.name), getattr(expected, field.name), rtol=1e-6, atol=1e-6
        )


@pytest.mark.parametrize("name", METHODS)
def test_backend_is_selected_by_name(name: str) -> None:
    # Arrange
    table, function = three_groups()[0], METHODS[name]

    # Act
    expected, result = function(table), function(table, backend=get_method(name).default_backend)

    # Assert
    for field in fields(expected):
        np.testing.assert_array_equal(getattr(result, field.name), getattr(expected, field.name))
    with pytest.raises(UnknownBackendError):
        function(table, backend="other")


@pytest.mark.parametrize(
    ("name", "backend"),
    [
        ("statistics.gaussian_mixture", "sklearn"),
        ("statistics.independent_component_analysis", "picard"),
    ],
)
def test_missing_package_gives_an_actionable_error(
    name: str, backend: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    info = next(item for item in get_method(name).backends if item.name == backend)
    assert info.dependency is not None
    monkeypatch.setitem(sys.modules, info.dependency.import_name, None)
    monkeypatch.delitem(sys.modules, info.implementation.partition(":")[0], raising=False)

    # Act and assert
    with pytest.raises(BackendUnavailableError) as caught:
        METHODS[name](three_groups()[0], backend=backend)
    assert f'pip install "axilentra[{info.dependency.extra}]"' in str(caught.value)


def test_optional_packages_are_imported_only_when_needed() -> None:
    code = "import sys, axilentra.statistics; assert not {'sklearn', 'picard'} & set(sys.modules)"
    subprocess.run([sys.executable, "-c", code], check=True)


@pytest.mark.parametrize("dtypes", list(itertools.product(("float64", "Float64"), repeat=2)))
def test_pandas_tables_are_accepted(method: Callable[..., Any], dtypes: tuple[str, str]) -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    table = three_groups()[0]
    frame = pd.DataFrame({"a": table[:, 0], "b": table[:, 1]}).astype(
        {"a": dtypes[0], "b": dtypes[1]}
    )

    # Act
    expected, result = method(table), method(frame)

    # Assert
    for field in fields(expected):
        np.testing.assert_allclose(getattr(result, field.name), getattr(expected, field.name))


@pytest.mark.parametrize("case", BACKENDS)
def test_backends_are_vectorized(case: str, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: each search stops after the first steps, because their number differs
    # between tables and hides the effect of the number of rows.
    monkeypatch.setattr(mixture_backend, "_SHORT_TOLERANCE", 1e9)
    monkeypatch.setattr(mixture_backend, "_LONG_TOLERANCE", 1e9)
    monkeypatch.setattr(component_backend, "_SMALLEST_ANGLE", 1e9)
    monkeypatch.setattr(picard_backend, "_TOLERANCE", 1e9)
    generator = np.random.default_rng(0)
    data = generator.exponential(size=(50_000, 2)) @ np.array([[2.0, 1.0], [1.0, 1.0]])
    data[::2] += [12, 3]

    name, _, backend = case.partition("-")
    field = "log_likelihood" if name.endswith("mixture") else "mixing"

    # Act
    result = check_interpreter_scaling(
        lambda table: getattr(BACKENDS[case](table), field),
        lambda n: (data[:n],),
        sizes=(2000, 50_000),
    )

    # Assert
    info = next(item for item in get_method(name).backends if item.name == backend)
    assert info.supports_vectorization
    assert result.passed, result
