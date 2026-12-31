"""Contract and reference tests of the methods for matrices of low rank.

The references are calculated by hand, follow from the conditions of a minimum, or come
from the quadrature of SciPy. They do not use the code under test.
"""

import math
import sys
from collections.abc import Callable
from typing import Any

import numpy as np
import pytest
import scipy.integrate

from axilentra import vectorization_checks as checks
from axilentra.errors import (
    BackendUnavailableError,
    ConvergenceError,
    UnknownBackendError,
    UnsupportedCapabilityError,
)
from axilentra.registry import get_method
from axilentra.statistics import (
    low_rank_approximation,
    nonnegative_matrix_factorization,
    optimal_singular_value_threshold,
    principal_component_analysis,
    robust_principal_component_analysis,
    singular_value_decomposition,
    singular_value_shrinkage,
)

pytestmark = pytest.mark.consistency


def approximate(values: Any, **options: Any) -> Any:
    return low_rank_approximation(values, 1, **options)


def separate(values: Any, **options: Any) -> Any:
    result = robust_principal_component_analysis(values, **options)
    return np.stack((result.low_rank, result.sparse))


def factorize(values: Any, **options: Any) -> Any:
    result = nonnegative_matrix_factorization(values, 2, **options)
    return result.scores @ result.components.T


METHODS: dict[str, Callable[..., Any]] = {
    "statistics.low_rank_approximation": approximate,
    "statistics.optimal_singular_value_threshold": optimal_singular_value_threshold,
    "statistics.singular_value_shrinkage": singular_value_shrinkage,
    "statistics.robust_principal_component_analysis": separate,
    "statistics.nonnegative_matrix_factorization": factorize,
}
TABLE = [[4.0, 1.0, 0.0], [1.0, 3.0, 1.0], [0.0, 1.0, 5.0], [2.0, 2.0, 2.0]]


@pytest.fixture(params=METHODS.values(), ids=METHODS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def rotate(size: int, seed: int) -> np.ndarray:
    """Return a random matrix with perpendicular columns of length 1."""
    return np.linalg.qr(np.random.default_rng(seed).normal(size=(size, size)))[0]


def compose(rows: int, columns: int, sizes: list[float]) -> np.ndarray:
    """Build a matrix from its singular values."""
    count = len(sizes)
    return (rotate(rows, 1)[:, :count] * sizes) @ rotate(columns, 2)[:, :count].T


# Approximation of low rank


def test_approximation_by_hand() -> None:
    # Act
    result = low_rank_approximation([[2, 1], [1, 2]], 1)

    # Assert: the singular values are 3 and 1, so the length of the error is 1.
    np.testing.assert_allclose(result, np.full((2, 2), 1.5), rtol=1e-14, strict=True)


@pytest.mark.parametrize("shape", [(9, 5), (5, 9), (5, 5)])
@pytest.mark.parametrize("rank", range(6))
def test_approximation_has_the_smallest_possible_error(shape: Any, rank: int) -> None:
    # Arrange
    sizes = [16.0, 9.0, 5.0, 2.0, 0.5]
    table = compose(*shape, sizes)
    generator = np.random.default_rng(3)

    # Act
    result = low_rank_approximation(table, rank)

    # Assert
    smallest = math.sqrt(sum(size**2 for size in sizes[rank:]))
    assert np.linalg.norm(table - result) == pytest.approx(smallest, rel=1e-12, abs=1e-13)
    assert np.linalg.matrix_rank(result, tol=1e-10) == rank
    np.testing.assert_allclose(low_rank_approximation(table.T, rank), result.T, atol=1e-13)
    for _ in range(50):
        other = np.linalg.qr(generator.normal(size=(shape[0], max(rank, 1))))[0][:, :rank]
        assert np.linalg.norm(table - other @ (other.T @ table)) >= smallest - 1e-12


def test_rank_must_fit_the_matrix() -> None:
    # Act & Assert
    np.testing.assert_array_equal(low_rank_approximation(TABLE, 0), np.zeros((4, 3)))
    np.testing.assert_allclose(low_rank_approximation(TABLE, np.int8(3)), TABLE, atol=1e-14)
    np.testing.assert_allclose(low_rank_approximation([[1, 2, 3]], 1), [[1, 2, 3]], rtol=1e-15)
    with pytest.raises(ValueError, match="at most 3 for 4 rows and 3 columns, not 4"):
        low_rank_approximation(TABLE, 4)
    with pytest.raises(ValueError, match="rank must be at least 0"):
        low_rank_approximation(TABLE, -1)
    for rank in (True, 1.0, "1", None):
        with pytest.raises(TypeError, match="rank must be an integer"):
            low_rank_approximation(TABLE, rank)  # type: ignore[arg-type]


def test_truncated_decomposition_is_an_alias() -> None:
    # Arrange
    parts = singular_value_decomposition(TABLE)

    # Act & Assert
    assert "E0284" in get_method("statistics.singular_value_decomposition").catalog_ids
    for rank in range(4):
        first = parts.left_vectors[:, :rank] * parts.singular_values[:rank]
        expected = first @ parts.right_vectors[:, :rank].T
        np.testing.assert_allclose(low_rank_approximation(TABLE, rank), expected, atol=1e-14)


def test_reconstruction_from_principal_components_is_an_alias() -> None:
    # Arrange: the deviations from the mean (10, 20) are (2, 1), (1, 2) and (-3, -3).
    table = np.array([[12, 21], [11, 22], [7, 17]])

    # Act
    result = principal_component_analysis(table)
    rebuilt = result.mean + result.scores[:, :1] @ result.components[:, :1].T

    # Assert
    assert "E0281" in get_method("statistics.principal_component_analysis").catalog_ids
    np.testing.assert_allclose(rebuilt, [[11.5, 21.5], [11.5, 21.5], [7, 17]], rtol=1e-14)
    direct = result.mean + low_rank_approximation(table - result.mean, 1)
    np.testing.assert_allclose(rebuilt, direct, rtol=1e-14)
    # The squared errors belong to the variances that were left out.
    assert np.square(table - rebuilt).sum() == pytest.approx(2 * result.variances[1])


# Optimal threshold


@pytest.mark.parametrize(
    ("shape", "noise", "expected"),
    [
        ((6, 36), 1, 10),
        ((36, 6), 1, 10),
        ((6, 36), 0.25, 2.5),
        ((4, 4), 1, 8 / math.sqrt(3)),
        ((1, 4), 3, 6 * math.sqrt((5 + 2 * math.sqrt(1 / 16 + 14 / 4 + 1)) / 3)),
    ],
)
def test_threshold_for_known_noise(shape: Any, noise: float, expected: float) -> None:
    # Act
    result = optimal_singular_value_threshold(np.ones(shape), noise_level=noise)

    # Assert
    assert type(result) is float
    assert result == pytest.approx(expected, rel=1e-15)


@pytest.mark.parametrize(
    ("ratio", "published"),
    [(1, 1.5066), (4, 1.7048), (10, 1.9786), (15, 2.1561), (19, 2.2802), (20, 2.3094)],
)
def test_threshold_matches_the_published_table(ratio: int, published: float) -> None:
    # Act: Gavish and Donoho (2014), table I, for the ratio of the shape in twentieths.
    result = optimal_singular_value_threshold(np.ones((ratio, 20)), noise_level=1)

    # Assert
    assert result / math.sqrt(20) == pytest.approx(published, abs=5.1e-5)


@pytest.mark.parametrize("shape", [(2, 2000), (2, 7), (6, 12), (9, 10), (30, 30), (50, 5)])
def test_estimated_noise_uses_the_median_of_the_noise_distribution(shape: Any) -> None:
    # Arrange
    smaller, larger = sorted(shape)
    ratio = smaller / larger
    sizes = list(range(smaller, 0, -1))
    table = compose(*shape, [float(size) for size in sizes])

    # Act: solve for the median that the function used.
    result = optimal_singular_value_threshold(table)
    known = optimal_singular_value_threshold(table, noise_level=1) / math.sqrt(larger)
    median = (known * np.median(sizes) / result) ** 2

    # Assert: half of the distribution is above it.
    low, high = (1 - math.sqrt(ratio)) ** 2, (1 + math.sqrt(ratio)) ** 2

    def density(t: float) -> float:
        return math.sqrt(max((high - t) * (t - low), 0)) / (2 * math.pi * ratio * t)

    share, _ = scipy.integrate.quad(density, median, high, epsabs=1e-13, limit=500)
    assert share == pytest.approx(0.5, abs=1e-11 / math.sqrt(ratio))


def test_threshold_by_hand_for_unknown_noise() -> None:
    # Act & Assert: the published factor for square matrices is 2.858.
    assert optimal_singular_value_threshold(np.diag([10, 1, 1])) == pytest.approx(
        2.8583624, abs=1e-7
    )
    # With an even number of singular values, the median is the mean of two.
    even = optimal_singular_value_threshold(np.diag([9, 4, 2, 1]))
    assert even == pytest.approx(3 * 2.8583624, abs=3e-7)
    assert optimal_singular_value_threshold(np.zeros((3, 4))) == 0


@pytest.mark.parametrize("function", [optimal_singular_value_threshold, singular_value_shrinkage])
def test_noise_level_must_be_suitable(function: Callable[..., Any]) -> None:
    # Act & Assert
    for noise in (0, -1, math.nan, math.inf):
        with pytest.raises(ValueError, match="noise_level must be finite and above 0"):
            function(TABLE, noise_level=noise)
    for noise in (True, "1", 1j, [1]):
        with pytest.raises(TypeError, match="noise_level must be a real number"):
            function(TABLE, noise_level=noise)
    for table in ([[1, 2, 3]], [[1], [2]], [[5]]):
        with pytest.raises(ValueError, match="one row or one column; give noise_level"):
            function(table)
        assert np.isfinite(function(table, noise_level=0.1)).all()


# Optimal shrinkage


def test_shrinkage_by_hand() -> None:
    # Act: the unit is 2 and the limit 4. A singular value of 5 becomes 3.
    result = singular_value_shrinkage(np.diag([5, 3, 1, 0]), noise_level=1)

    # Assert
    np.testing.assert_allclose(result, np.diag([3.0, 0, 0, 0]), atol=1e-14, strict=True)


@pytest.mark.parametrize("shape", [(6, 36), (36, 6), (10, 10), (3, 50)])
@pytest.mark.parametrize("noise", [1e-3, 1.0, 40.0])
def test_shrinkage_follows_the_published_formula(shape: Any, noise: float) -> None:
    # Arrange: values on both sides of the limit.
    smaller, larger = sorted(shape)
    ratio, unit = smaller / larger, math.sqrt(larger) * noise
    limit = 1 + math.sqrt(ratio)
    sizes = np.array([50, 1.01, 0.99]) * limit * unit
    table = compose(*shape, sizes.tolist())

    # Act
    result = singular_value_shrinkage(table, noise_level=noise)

    # Assert: Gavish and Donoho (2017), equation (7).
    y = sizes[:2] / unit
    shrunk = unit * np.sqrt((y**2 - ratio - 1) ** 2 - 4 * ratio) / y
    np.testing.assert_allclose(result, compose(*shape, shrunk.tolist()), atol=1e-12 * sizes[0])


def test_shrinkage_halves_a_value_at_the_optimal_threshold() -> None:
    # Arrange
    for shape in ((6, 36), (7, 7), (2, 90)):
        size = optimal_singular_value_threshold(np.ones(shape), noise_level=1)

        # Act
        result = singular_value_shrinkage(compose(*shape, [size]), noise_level=1)

        # Assert
        assert np.linalg.norm(result) == pytest.approx(size / 2, rel=1e-12)


def test_shrinkage_estimates_the_noise() -> None:
    # Act & Assert
    result = singular_value_shrinkage(np.diag([10, 1, 1]))
    np.testing.assert_allclose(result, np.diag([9.68877305, 0, 0]), atol=1e-8)
    # The threshold for estimated and for known noise gives the same noise level.
    known = optimal_singular_value_threshold(TABLE, noise_level=1)
    noise = optimal_singular_value_threshold(TABLE) / known
    np.testing.assert_allclose(
        singular_value_shrinkage(TABLE), singular_value_shrinkage(TABLE, noise_level=noise)
    )
    # Without estimated noise, the data stay the same.
    np.testing.assert_allclose(singular_value_shrinkage(np.ones((5, 4))), np.ones((5, 4)))
    np.testing.assert_array_equal(singular_value_shrinkage(np.zeros((5, 4))), np.zeros((5, 4)))


def test_shrinkage_with_extreme_noise() -> None:
    # Act & Assert
    np.testing.assert_array_equal(
        singular_value_shrinkage(np.full((3, 3), 1e-300), noise_level=1e300), np.zeros((3, 3))
    )
    table = np.array(TABLE) * 1e300
    np.testing.assert_allclose(
        singular_value_shrinkage(table, noise_level=1e-300), table, atol=1e286
    )


def test_shrinkage_is_closer_to_the_signal_than_the_best_rank() -> None:
    # Arrange
    generator = np.random.default_rng(4)
    signal = 40 * np.outer(rotate(60, 5)[:, 0], rotate(40, 6)[:, 0])
    signal += 13 * np.outer(rotate(60, 5)[:, 1], rotate(40, 6)[:, 1])
    errors = []

    # Act
    for _ in range(20):
        data = signal + generator.normal(size=signal.shape)
        estimates = [singular_value_shrinkage(data)]
        estimates += [low_rank_approximation(data, rank) for rank in range(5)]
        errors.append([np.square(estimate - signal).sum() for estimate in estimates])

    # Assert
    shrunk, *truncated = np.mean(errors, axis=0)
    assert shrunk < 0.95 * min(truncated)


# Robust principal component analysis


def measure_gap(table: np.ndarray, sparse: np.ndarray, penalty: float) -> float:
    """Bound the distance to the minimum with multipliers built from the solution.

    The multipliers are the projection of the signs onto the conditions of a minimum, by
    alternating projections. Every matrix that satisfies the conditions is a lower bound.
    """
    low_rank = table - sparse
    left, sizes, rows = np.linalg.svd(low_rank, full_matrices=False)
    rank = int((sizes > 1e-4 * sizes[0]).sum())
    left, rows = left[:, :rank], rows[:rank]
    signs = penalty * np.sign(np.where(np.abs(sparse) > 1e-4 * np.abs(table).max(), sparse, 0))
    y = left @ rows
    for _ in range(3000):
        y = np.where(signs != 0, signs, np.clip(y, -penalty, penalty))
        rest = y - left @ (left.T @ y)
        rest -= rest @ rows.T @ rows
        u, s, v = np.linalg.svd(rest, full_matrices=False)
        y = left @ rows + (u * np.minimum(s, 1)) @ v
    y /= max(np.linalg.norm(y, 2), np.abs(y).max() / penalty)
    value = sizes.sum() + penalty * np.abs(sparse).sum()
    return float((value - (table * y).sum()) / value)


def test_separation_by_hand() -> None:
    # Arrange: multipliers with exact fractions prove that this is the only solution.
    table = np.ones((4, 4))
    table[0, 0] = 11

    # Act
    result = robust_principal_component_analysis(table)

    # Assert
    np.testing.assert_allclose(result.low_rank, np.ones((4, 4)), atol=1e-4, strict=True)
    assert result.sparse[0, 0] == pytest.approx(10, abs=1e-4)
    assert np.count_nonzero(result.sparse) == 1


@pytest.mark.parametrize("transposed", [False, True])
@pytest.mark.parametrize("scale", [1.0, 1e-9, -3e150])
def test_known_parts_are_separated(transposed: bool, scale: float) -> None:
    # Arrange
    generator = np.random.default_rng(1)
    low_rank = generator.normal(size=(40, 2)) @ generator.normal(size=(2, 20))
    errors = np.where(generator.random((40, 20)) < 0.05, 8.0, 0.0)
    if transposed:
        low_rank, errors = low_rank.T, errors.T
    table = scale * (low_rank + errors)

    # Act
    result = robust_principal_component_analysis(table)

    # Assert
    limit = 1e-5 * np.linalg.norm(table)
    assert np.linalg.norm(result.low_rank - scale * low_rank) < limit
    assert np.linalg.norm(result.sparse - scale * errors) < limit
    np.testing.assert_array_equal(result.sparse != 0, errors != 0)
    assert np.linalg.norm(table - result.low_rank - result.sparse) <= 1.01e-6 * np.linalg.norm(
        table
    )
    assert measure_gap(table / scale, result.sparse / scale, 1 / math.sqrt(40)) < 1e-4


def test_separation_of_difficult_tables() -> None:
    # Arrange: smooth tables have no clear rank, and unequal columns need other steps.
    times = np.arange(30.0)
    kernel = np.exp(-0.05 * np.abs(times[:, np.newaxis] - times))
    noise = np.random.default_rng(2).normal(size=(30, 10))

    def measure(table: np.ndarray, sparse: np.ndarray) -> float:
        size = np.linalg.svd(table - sparse, compute_uv=False).sum()
        return float(size + np.abs(sparse).sum() / math.sqrt(30))

    for table in (kernel, 1000 + noise, noise * np.logspace(0, -6, 10)):
        # Act
        result = robust_principal_component_analysis(table)

        # Assert: small changes of the solution do not reduce the minimized quantity.
        smallest = measure(table, result.sparse)
        assert smallest <= (1 + 1e-9) * measure(table, table)
        for factor in (0, 0.98, 0.999, 1.001, 1.02):
            assert measure(table, factor * result.sparse) >= (1 - 2e-6) * smallest


@pytest.mark.parametrize("kind", ["kernel", "large mean", "small", "errors", "unequal units"])
def test_separation_reaches_the_documented_accuracy(
    kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    from axilentra.statistics import _robust_principal_component_analysis_numpy as backend

    noise = np.random.default_rng(2).normal(size=(20, 12))
    generator = np.random.default_rng(521)
    generator.normal(size=(13, 4))
    table = {
        "kernel": np.exp(-0.02 * np.subtract.outer(np.arange(20.0), np.arange(20.0)) ** 2),
        "errors": np.outer(generator.normal(size=13), generator.normal(size=4))
        + 5 * (generator.random((13, 4)) < 0.1),
        "large mean": 100 + np.random.default_rng(10).normal(size=(12, 5)),
        "small": 100 + np.random.default_rng(4500).normal(size=(6, 4)),
        "unequal units": noise * np.logspace(0, -4, 12),
    }[kind]

    def measure(sparse: np.ndarray) -> float:
        size = np.linalg.svd(table - sparse, compute_uv=False).sum()
        return float(size + np.abs(sparse).sum() / math.sqrt(max(table.shape)))

    # Act
    result = robust_principal_component_analysis(table)

    # Assert
    difference = table - result.low_rank - result.sparse
    assert np.linalg.norm(difference) <= 1e-6 * (1 + 1e-9) * np.linalg.norm(table)
    monkeypatch.setattr(backend, "_TOLERANCE", 1e-8)
    monkeypatch.setattr(backend, "_STEPS", 200_000)
    smallest = measure(robust_principal_component_analysis(table).sparse)
    assert measure(result.sparse) <= (1 + 1e-6) * smallest


def test_separation_with_extreme_penalties() -> None:
    # Arrange
    table = np.random.default_rng(3).normal(size=(6, 4))

    # Act & Assert
    for penalty in (1.0, 7, 1e300):
        result = robust_principal_component_analysis(table, penalty=penalty)
        np.testing.assert_array_equal(result.low_rank, table)
        assert not result.sparse.any()
    for penalty in (1 / math.sqrt(24), 1e-3, 1e-300):
        result = robust_principal_component_analysis(table, penalty=penalty)
        np.testing.assert_array_equal(result.sparse, table)
        assert not result.low_rank.any()
    # Close to these limits, the algorithm gives the same solutions.
    result = robust_principal_component_analysis(table, penalty=0.9999)
    np.testing.assert_allclose(result.low_rank, table, atol=1e-3)
    result = robust_principal_component_analysis(table, penalty=1.0001 / math.sqrt(24))
    np.testing.assert_allclose(result.sparse, table, atol=1e-3)
    # A larger penalty never increases the sum of the errors.
    totals = [
        np.abs(robust_principal_component_analysis(table, penalty=penalty).sparse).sum()
        for penalty in (0.25, 0.35, 0.45, 0.6, 0.8)
    ]
    assert all(b <= a + 1e-3 for a, b in zip(totals, totals[1:], strict=False))
    assert totals[0] > totals[-1] + 0.1


def test_separation_of_simple_tables() -> None:
    # Act & Assert
    result = robust_principal_component_analysis(np.zeros((3, 2)))
    assert not result.low_rank.any()
    assert not result.sparse.any()
    result = robust_principal_component_analysis(np.full((6, 4), 3.0))
    np.testing.assert_allclose(result.low_rank, np.full((6, 4), 3.0), rtol=1e-5)
    assert not result.sparse.any()
    result = robust_principal_component_analysis([[1, 2, 3, 4]])
    np.testing.assert_array_equal(result.sparse, [[1, 2, 3, 4]])


def test_results_are_new_arrays() -> None:
    # Arrange: the parts of a solution without calculation must not share memory.
    table = np.array(TABLE)

    # Act & Assert
    for penalty in (0.01, 2):
        result = robust_principal_component_analysis(table, penalty=penalty)
        assert not np.shares_memory(result.low_rank, table)
        assert not np.shares_memory(result.sparse, table)


def test_invalid_penalties_raise() -> None:
    # Act & Assert
    for penalty in (0, -1, math.nan, math.inf):
        with pytest.raises(ValueError, match="penalty must be finite and above 0"):
            robust_principal_component_analysis(TABLE, penalty=penalty)
    with pytest.raises(TypeError, match="penalty must be a real number"):
        robust_principal_component_analysis(TABLE, penalty=True)


def test_separation_without_convergence_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    from axilentra.statistics import _robust_principal_component_analysis_numpy as backend

    monkeypatch.setattr(backend, "_STEPS", 5)

    # Act & Assert
    with pytest.raises(ConvergenceError, match="after 5 steps"):
        robust_principal_component_analysis(TABLE)


# Nonnegative matrix factorization


def check_minimum(
    table: np.ndarray, scores: np.ndarray, components: np.ndarray, limit: float = 1e-7
) -> None:
    """Check the conditions of a minimum with components of length 1."""
    assert scores.min() >= 0
    assert components.min() >= 0
    used = scores.any(axis=0)
    np.testing.assert_allclose(np.linalg.norm(components, axis=0), used, atol=1e-14)
    assert (np.diff(np.linalg.norm(scores, axis=0)) <= 0).all()
    difference = scores @ components.T - table
    size = max(np.linalg.norm(difference), 1e-4 * np.linalg.norm(table))
    gradient = difference @ components / size
    assert gradient.min() > -limit
    assert np.abs(gradient[scores > 1e-4 * np.linalg.norm(table)]).max() < limit
    other = difference.T @ (scores / np.maximum(np.linalg.norm(scores, axis=0), 1e-300)) / size
    assert other.min() > -limit
    assert np.abs(other[components > 1e-3]).max() < limit


def test_unique_factorization_by_hand() -> None:
    # Act
    result = nonnegative_matrix_factorization([[3, 4, 0], [0, 0, 2], [6, 8, 1]], 2)

    # Assert
    np.testing.assert_allclose(result.components, [[0.6, 0], [0.8, 0], [0, 1]], atol=1e-8)
    np.testing.assert_allclose(result.scores, [[5, 0], [0, 2], [10, 1]], atol=1e-7)


@pytest.mark.parametrize("seed", [0, 5])
@pytest.mark.parametrize("components", [2, 3, 5])
def test_factorization_satisfies_the_conditions_of_a_minimum(components: int, seed: int) -> None:
    # Arrange
    table = np.random.default_rng(6).random((30, 12)) * 7

    # Act
    result = nonnegative_matrix_factorization(table, components, seed=seed)

    # Assert
    assert result.scores.shape == (30, components)
    assert result.components.shape == (12, components)
    check_minimum(table, result.scores, result.components)
    # Without the condition on the signs, the error can only be smaller.
    error = np.linalg.norm(table - result.scores @ result.components.T)
    smallest = np.linalg.norm(table - low_rank_approximation(table, components))
    assert smallest * (1 - 1e-12) <= error < 1.2 * smallest


def test_one_component_is_the_first_singular_vector() -> None:
    # Arrange
    table = np.random.default_rng(7).random((20, 8))

    # Act
    result = nonnegative_matrix_factorization(table, 1)

    # Assert
    check_minimum(table, result.scores, result.components)
    np.testing.assert_allclose(
        result.scores @ result.components.T, low_rank_approximation(table, 1), rtol=1e-12
    )
    # For equal singular values, a vector can have different signs.
    result = nonnegative_matrix_factorization([[0, 2], [2, 0]], 1)
    error = np.linalg.norm([[0, 2], [2, 0]] - result.scores @ result.components.T)
    assert error == pytest.approx(2)
    np.testing.assert_array_equal(
        nonnegative_matrix_factorization([[0, 5, 0]], 1).components, [[0], [1], [0]]
    )
    # Rounding gives tiny negative elements for variables without a relation.
    for seed in range(20):
        blocks = np.zeros((9, 7))
        blocks[:5, :4] = np.random.default_rng(seed).random((5, 4))
        blocks[5:, 4:] = 0.9 * np.random.default_rng(seed + 50).random((4, 3))
        result = nonnegative_matrix_factorization(blocks, 1)
        assert min(result.scores.min(), result.components.min()) >= 0


def test_factorization_needs_more_components_than_the_rank() -> None:
    # Arrange: distances of the corners of a regular hexagon from the lines of its sides.
    angles = np.pi / 3 * np.subtract.outer(np.arange(6), np.arange(6)) - np.pi / 6
    table = np.abs(math.cos(math.pi / 6) - np.cos(angles)).round(15)
    assert np.linalg.matrix_rank(table) == 3

    # Act
    errors = []
    for components in (3, 4, 5):
        result = nonnegative_matrix_factorization(table, components)
        errors.append(np.linalg.norm(table - result.scores @ result.components.T))

    # Assert
    np.testing.assert_allclose(errors / np.linalg.norm(table), [0.198, 0.094, 0], atol=1e-3)
    assert errors[2] < 1e-7


@pytest.mark.parametrize("scale", [2.0**500, 2.0**-500, 1e8, 3.0])
def test_factorization_does_not_depend_on_units(scale: float) -> None:
    # Arrange: several solutions have the same error up to rounding.
    table = np.random.default_rng(18).random((20, 8))
    expected = nonnegative_matrix_factorization(table, 3)

    # Act
    result = nonnegative_matrix_factorization(table * scale, 3)

    # Assert
    np.testing.assert_allclose(result.scores / scale, expected.scores, atol=1e-9)
    np.testing.assert_allclose(result.components, expected.components, atol=1e-9)


def test_rows_and_columns_of_zeros_stay_zero() -> None:
    # Arrange
    table = np.pad(np.random.default_rng(9).random((9, 5)), ((0, 1), (0, 1)))

    # Act
    result = nonnegative_matrix_factorization(table, 2)

    # Assert
    assert not result.scores[-1].any()
    assert not result.components[-1].any()
    empty = nonnegative_matrix_factorization(np.zeros((4, 3)), 2)
    np.testing.assert_array_equal(empty.scores, np.zeros((4, 2)))
    np.testing.assert_array_equal(empty.components, np.zeros((3, 2)))


def test_more_components_than_needed_give_an_exact_solution() -> None:
    # Act: the table has rank 1, so a second component is not needed.
    table = np.outer([1.0, 2, 3], [1, 1, 2])
    result = nonnegative_matrix_factorization(table, 2)

    # Assert
    np.testing.assert_allclose(result.scores @ result.components.T, table, atol=1e-7)
    lengths = np.linalg.norm(result.components, axis=0)
    assert np.all((np.abs(lengths - 1) < 1e-14) | (lengths == 0))


@pytest.mark.parametrize("turned", [False, True])
def test_as_many_components_as_columns_give_an_exact_solution(turned: bool) -> None:
    # Arrange: coordinate descent does not converge for columns of such different sizes.
    table = np.random.default_rng(6).random((10, 6)) * np.logspace(3, -2, 6)
    table = table.T if turned else table

    # Act
    result = nonnegative_matrix_factorization(table, 6)

    # Assert
    np.testing.assert_allclose(result.scores @ result.components.T, table, rtol=1e-10, atol=1e-9)
    assert (result.scores >= 0).all()
    assert (result.components >= 0).all()


@pytest.mark.parametrize("turned", [False, True])
@pytest.mark.parametrize("seed", range(4))
def test_an_exact_solution_keeps_columns_with_small_values(seed: int, turned: bool) -> None:
    # Arrange: flags next to amounts. The total error does not show that the flags are lost.
    table = np.array([[1, 0, 2e4], [0, 1, 3e4], [1, 1, 1e4], [0, 0, 2.5e4], [1, 0, 5e3]])
    table = table.T if turned else table

    # Act
    result = nonnegative_matrix_factorization(table, 3, seed=seed)

    # Assert
    np.testing.assert_allclose(result.scores @ result.components.T, table, atol=1e-5)


@pytest.mark.parametrize("turned", [False, True])
def test_an_exact_solution_keeps_columns_whose_squares_vanish(turned: bool) -> None:
    # Arrange
    table = np.array([[1, 0, 1], [0, 1, 1], [1, 1, 1], [1, 2, 3.0]]) * [1e-170, 1e-170, 1]
    table = table.T if turned else table

    # Act
    result = nonnegative_matrix_factorization(table, 3)

    # Assert
    np.testing.assert_allclose(result.scores @ result.components.T, table, rtol=1e-6)


@pytest.mark.parametrize("components", [1, 2, 12])
def test_factorization_does_not_depend_on_the_handling_of_underflow(components: int) -> None:
    # Arrange: the products of the smallest elements are below the range.
    distances = np.subtract.outer(np.arange(40.0), np.linspace(0, 40, 12))
    table = np.exp(-0.5 * distances**2)

    # Act
    expected = nonnegative_matrix_factorization(table, components)
    with np.errstate(all="raise"):
        result = nonnegative_matrix_factorization(table, components)

    # Assert
    np.testing.assert_array_equal(result.scores, expected.scores)
    np.testing.assert_array_equal(result.components, expected.components)


def test_an_inaccurate_factorization_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: the scores are too large by one part in ten thousand.
    from axilentra.statistics import _nonnegative_matrix_factorization_sklearn as backend

    table = np.random.default_rng(1).random((8, 2)) @ np.random.default_rng(2).random((2, 5))
    exact = nonnegative_matrix_factorization(table / table.max(), 2)
    factors = 1.0001 * exact.scores, np.ascontiguousarray(exact.components.T)
    monkeypatch.setattr(backend, "_search", lambda *_: factors)

    # Act & Assert
    with pytest.raises(ConvergenceError, match="divide each column"):
        nonnegative_matrix_factorization(table, 2)


@pytest.mark.parametrize("improves", [False, True])
def test_the_best_start_is_continued(improves: bool, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: without the later steps, the starts have different errors.
    from axilentra.statistics import _nonnegative_matrix_factorization_sklearn as backend

    table = np.random.default_rng(3).random((30, 12))
    solution = nonnegative_matrix_factorization(table, 5)
    better = solution.scores / table.max(), np.ascontiguousarray(solution.components.T)
    errors = []
    continued = []
    measure = backend._measure_error

    def record(*arguments: Any) -> float:
        errors.append(measure(*arguments))
        return errors[-1]

    monkeypatch.setattr(backend, "_measure_error", record)
    monkeypatch.setattr(backend, "_find_smallest_error", lambda *_: None)

    def improve_the_third(_: Any, factors: Any, *__: Any) -> Any:
        continued.append(factors)
        return better if improves and len(continued) == 3 else factors

    monkeypatch.setattr(backend, "_continue", improve_the_third)
    monkeypatch.setattr(backend, "_LARGEST_VIOLATION", np.inf)

    # Act
    result = nonnegative_matrix_factorization(table, 5)

    # Assert
    error = np.linalg.norm(table - result.scores @ result.components.T) / table.max()
    assert max(errors) > 1.001 * min(errors)
    assert error == pytest.approx(min(errors), rel=1e-8)


@pytest.mark.parametrize("factor", [0.96, 1.04])
def test_penalties_near_the_limits_have_known_solutions(factor: float) -> None:
    # Arrange: below 1, a diagonal matrix is sparse. Above the lower limit, a constant one
    # has rank 1.
    table = np.diag([3.0, 2, 1]) if factor < 1 else np.ones((4, 6))
    penalty = factor if factor < 1 else factor / math.sqrt(24)

    # Act
    result = robust_principal_component_analysis(table, penalty=penalty)

    # Assert
    part = result.sparse if factor < 1 else result.low_rank
    np.testing.assert_allclose(part, table, atol=1e-4)


def test_numpy_integers_are_accepted_as_numbers_of_components() -> None:
    # Arrange: such integers result from counting singular values.
    table = np.random.default_rng(1).random((5, 4))
    count = np.int64(2)

    # Act
    result = nonnegative_matrix_factorization(table, count, seed=np.uint8(0))

    # Assert
    expected = nonnegative_matrix_factorization(table, 2)
    np.testing.assert_array_equal(result.scores, expected.scores)
    np.testing.assert_array_equal(
        low_rank_approximation(table, count), low_rank_approximation(table, 2)
    )


def test_unused_component_with_a_remaining_error_is_a_violation() -> None:
    # Arrange: the gradients of a component of zeros are 0, but it could still help.
    from axilentra.statistics._nonnegative_matrix_factorization_sklearn import (
        _measure_violation,
    )

    table = np.eye(4)
    scores = np.zeros((4, 2))
    scores[0, 0] = 1

    # Act & Assert
    assert _measure_violation(table, (scores, scores.T.copy())) > 0.5


@pytest.mark.parametrize("kind", ["large mean", "more rows", "rank 2"])
def test_factorization_reaches_the_lower_bound(kind: str) -> None:
    # Arrange: coordinate descent alone needs more than 100,000 steps for such tables.
    generator = np.random.default_rng(1)
    if kind == "large mean":
        table = 1000 + generator.normal(size=(40, 10))
    elif kind == "more rows":
        table = np.outer(generator.random(2000), [1.0, 2, 3]) + 0.1 * generator.random((2000, 3))
    else:
        table = generator.random((40, 2)) @ generator.random((2, 30))

    # Act
    result = nonnegative_matrix_factorization(table, 2)

    # Assert: no matrix of rank 2 is closer, with or without negative elements.
    check_minimum(table, result.scores, result.components)
    np.testing.assert_allclose(
        result.scores @ result.components.T, low_rank_approximation(table, 2), rtol=1e-9
    )


def test_factorization_without_convergence_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    from axilentra.statistics import _nonnegative_matrix_factorization_sklearn as backend

    monkeypatch.setattr(backend, "_SHORT_RUN", 2)
    monkeypatch.setattr(backend, "_MIDDLE_RUN", 2)
    monkeypatch.setattr(backend, "_LONG_RUN", 2)

    # Act & Assert
    with pytest.raises(ConvergenceError, match="subtract the minimum of each column"):
        nonnegative_matrix_factorization(np.random.default_rng(10).random((12, 6)), 3)


@pytest.mark.parametrize("shape", [(4, 9), (9, 4), (6, 6), (12, 60)])
def test_factorization_accepts_tables_of_every_shape(shape: tuple[int, int]) -> None:
    # Arrange: the oldest supported scikit-learn rejects its own start for wide tables.
    table = np.random.default_rng(6).random(shape)

    # Act
    result = nonnegative_matrix_factorization(table, 3)
    turned = nonnegative_matrix_factorization(table.T, 3)

    # Assert: both have the same smallest error.
    errors = [
        np.linalg.norm(table - result.scores @ result.components.T),
        np.linalg.norm(table.T - turned.scores @ turned.components.T),
    ]
    assert errors[0] == pytest.approx(errors[1], rel=1e-8)


def test_equal_seeds_give_equal_factorizations() -> None:
    # Arrange: this table has several exact solutions.
    table = [[0, 1, 1, 1], [1, 0, 1, 1], [1, 1, 0, 1]]
    np.random.seed(1)
    before = np.random.get_state()[1].copy()  # type: ignore[index, union-attr]

    # Act
    results = [nonnegative_matrix_factorization(table, 3, seed=s) for s in (0, 0, *range(1, 9))]

    # Assert
    np.testing.assert_array_equal(results[0].components, results[1].components)
    np.testing.assert_array_equal(results[0].scores, results[1].scores)
    distances = [np.abs(r.components - results[0].components).max() for r in results[2:]]
    assert max(distances) > 0.1
    for result in results:
        np.testing.assert_allclose(result.scores @ result.components.T, table, atol=1e-6)
    np.testing.assert_array_equal(np.random.get_state()[1], before)  # type: ignore[index]


def test_invalid_factorizations_raise() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="values must not be negative"):
        nonnegative_matrix_factorization([[1, -1e-300], [2, 3]], 1)
    with pytest.raises(ValueError, match="at most 3 for 4 rows and 3 columns, not 4"):
        nonnegative_matrix_factorization(TABLE, 4)
    with pytest.raises(ValueError, match="components must be at least 1"):
        nonnegative_matrix_factorization(TABLE, 0)
    with pytest.raises(ValueError, match="seed must be at least 0"):
        nonnegative_matrix_factorization(TABLE, 1, seed=-1)
    for wrong in (True, 2.0, "2"):
        with pytest.raises(TypeError, match="components must be an integer"):
            nonnegative_matrix_factorization(TABLE, wrong)  # type: ignore[arg-type]
        with pytest.raises(TypeError, match="seed must be an integer"):
            nonnegative_matrix_factorization(TABLE, 1, seed=wrong)  # type: ignore[arg-type]


def test_missing_package_gives_an_actionable_error(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    name = "axilentra.statistics._nonnegative_matrix_factorization_sklearn"
    monkeypatch.delitem(sys.modules, name, raising=False)
    monkeypatch.setitem(sys.modules, "sklearn", None)

    # Act & Assert
    with pytest.raises(BackendUnavailableError, match=r"axilentra\[scikit-learn\]"):
        nonnegative_matrix_factorization(TABLE, 1)


# All methods


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_values_must_be_finite(method: Callable[..., Any], bad: float) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="values must be finite"):
        method([[1, 2], [3, bad], [4, 4]])


@pytest.mark.parametrize(
    ("table", "error"),
    [
        ([1.0, 2.0], UnsupportedCapabilityError),
        (np.zeros((2, 2, 2)), UnsupportedCapabilityError),
        (np.empty((0, 2)), ValueError),
        (np.empty((3, 0)), ValueError),
        ([[1, 2], [3]], ValueError),
        ([["1", "2"]] * 3, TypeError),
        ([[1j, 2]] * 3, TypeError),
        ([[None, 2]] * 3, TypeError),
        (np.ones((3, 2), dtype=object), TypeError),
        (np.ones((3, 2), dtype="m8[s]"), TypeError),
        (np.ma.masked_array(np.ones((3, 2)), mask=np.eye(3, 2)), TypeError),
        ([[10**400, 1], [1, 2], [2, 5]], OverflowError),
    ],
)
def test_unsupported_tables_raise(method: Callable[..., Any], table: Any, error: Any) -> None:
    # Act & Assert
    with pytest.raises(error):
        method(table)


def test_unknown_backend_raises(method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(UnknownBackendError, match="torch"):
        method(TABLE, backend="torch")


@pytest.mark.parametrize("exponent", [-1000, 1000])
def test_extreme_units(method: Callable[..., Any], exponent: int) -> None:
    # Act
    with np.errstate(all="raise"):
        result = method(np.ldexp(TABLE, exponent))

    # Assert: powers of 2 are exact.
    np.testing.assert_array_equal(result, np.ldexp(method(TABLE), exponent))


def test_results_beyond_double_precision_raise() -> None:
    # Arrange
    largest = np.finfo(np.float64).max

    # Act & Assert
    with pytest.raises(OverflowError):
        optimal_singular_value_threshold(np.full((2, 2), largest), noise_level=largest)
    with pytest.raises(OverflowError):
        optimal_singular_value_threshold(np.diag([largest, largest]))
    with pytest.raises(OverflowError):
        nonnegative_matrix_factorization(np.full((3, 3), largest), 1)
    # The best approximation can contain larger magnitudes than the data.
    table = np.array([[1, 1, 1], [1, 1, 1], [1, 1, 0.5]])
    peak = low_rank_approximation(table, 1).max()
    assert peak > 1
    with pytest.raises(OverflowError):
        low_rank_approximation(table * largest, 1)
    assert singular_value_shrinkage(table, noise_level=0.12).max() > 1
    with pytest.raises(OverflowError):
        singular_value_shrinkage(table * largest, noise_level=0.12 * largest)


@pytest.mark.parametrize("identifier", METHODS)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    run = METHODS[identifier]
    table = [[0, 1, 1], [1, 0, 1], [1, 1, 0], [0, 1, 1], [1, 1, 1]]
    expected = run(np.array(table, dtype=float))

    # Act & Assert
    for dtype in get_method(identifier).backends[0].capabilities.dtypes:
        result = run(np.array(table, dtype=dtype))
        np.testing.assert_array_equal(result, expected, strict=isinstance(result, np.ndarray))


def test_input_is_not_modified_and_layout_does_not_matter(method: Callable[..., Any]) -> None:
    # Arrange
    table = np.array(TABLE)
    expected = method(TABLE)
    table.flags.writeable = False
    strided = np.repeat(np.repeat(table, 2, axis=0), 2, axis=1)[::2, ::2]

    # Act & Assert
    for values in (table, np.asfortranarray(table), strided):
        np.testing.assert_allclose(method(values), expected, rtol=0, atol=1e-6)
    np.testing.assert_array_equal(table, TABLE)


def test_failed_iteration_raises_a_convergence_error(
    method: Callable[..., Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    if method is factorize:
        pytest.skip("scikit-learn has its own decomposition")

    def fail(*args: Any, **options: Any) -> None:
        raise np.linalg.LinAlgError("SVD did not converge")

    monkeypatch.setattr(np.linalg, "svd", fail)

    # Act & Assert
    with pytest.raises(ConvergenceError, match="did not converge"):
        method(TABLE)


def test_methods_are_vectorized(method: Callable[..., Any]) -> None:
    # Arrange
    def make_args(n: int) -> tuple[np.ndarray]:
        generator = np.random.default_rng(5)
        return (np.outer(generator.random(n), [1.0, 2, 3]) + 0.1 * generator.random((n, 3)),)

    # Act
    results = [
        checks.check_source(method),
        checks.check_output_type(method, make_args),
        checks.check_no_input_mutation(method, make_args),
    ]
    if method not in (separate, factorize):
        # The number of steps of the other methods depends on the values.
        results.append(checks.check_interpreter_scaling(method, make_args, sizes=(64, 4096)))

    # Assert
    assert all(result.passed for result in results), checks.format_report(results)


def test_pandas_tables_are_accepted(method: Callable[..., Any]) -> None:
    # Arrange
    pandas = pytest.importorskip("pandas")
    frame = pandas.DataFrame(TABLE, columns=["a", "b", "c"]).astype({"b": "Int64"})

    # Act & Assert
    np.testing.assert_array_equal(method(frame), method(TABLE))
