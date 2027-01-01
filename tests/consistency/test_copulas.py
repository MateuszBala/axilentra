"""Contract and reference tests of the methods for copulas."""

import itertools
import math
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from axilentra import vectorization_checks as checks
from axilentra._dispatch import resolve_backend
from axilentra.errors import UnknownBackendError, UnsupportedCapabilityError
from axilentra.probability import empirical_copula
from axilentra.registry import get_method

pytestmark = pytest.mark.consistency

# Ranks 4, 2, 5, 1, 3 and 5, 1, 4, 2, 3.
WINES = [[4.9, 9.9], [4.4, 8.5], [5.1, 9.6], [4.3, 8.8], [4.7, 9.1]]


def count_directly(values: Any, points: Any) -> list[float]:
    """Compute the empirical copula from the definition with rational numbers."""
    columns = list(zip(*values, strict=True))
    positions = [
        [
            Fraction(
                sum(other < value for other in column) * 2
                + sum(other == value for other in column)
                + 1,
                2 * (len(values) + 1),
            )
            for value, column in zip(row, columns, strict=True)
        ]
        for row in values
    ]
    # The function compares numbers in double precision, so the reference does the same.
    return [
        sum(all(float(p) <= u for p, u in zip(row, point, strict=True)) for row in positions)
        / len(values)
        for point in points
    ]


def test_exact_values() -> None:
    # Arrange
    points = [[0.5, 0.5], [0, 0.5], [1, 0.5], [1, 1], [1 / 6, 1], [0.16, 1], [0.34, 0.34]]

    # Act
    result = empirical_copula(WINES, points)

    # Assert
    assert result.tolist() == [3 / 5, 0, 3 / 5, 1, 1 / 5, 0, 2 / 5]
    assert result.dtype == np.float64


def test_equal_values_get_the_mean_rank() -> None:
    # Arrange: the positions are 0.3 and 0.7.
    values = list(itertools.product((1, 2), repeat=2))

    # Act
    result = empirical_copula(values, [[0.29, 1], [0.35, 0.35], [0.69, 1], [0.75, 0.75]])

    # Assert
    assert result.tolist() == [0, 1 / 4, 1 / 2, 1]


@pytest.mark.parametrize(("rows", "columns"), [(1, 2), (2, 3), (17, 2), (40, 3), (30, 5)])
def test_results_match_the_definition(rows: int, columns: int) -> None:
    # Arrange: rounded values contain many equal ones.
    rng = np.random.default_rng(rows)
    values = rng.normal(size=(rows, columns)).round(1)
    grid = np.arange(rows + 2) / (rows + 1)
    points = np.concatenate([rng.random((50, columns)), rng.choice(grid, (50, columns))])

    # Act & Assert
    assert empirical_copula(values, points).tolist() == count_directly(
        values.tolist(), points.tolist()
    )


def test_limits_for_equal_and_opposite_variables() -> None:
    # Arrange
    n = 99
    x = np.random.default_rng(1).normal(size=n)
    k, m = (np.ravel(grid) for grid in np.meshgrid(np.arange(n + 2), np.arange(n + 2)))
    points = np.column_stack([k, m]) / (n + 1)

    # Act & Assert
    equal = empirical_copula(np.column_stack([x, x]), points)
    np.testing.assert_array_equal(equal, np.minimum(np.minimum(k, m), n) / n)
    opposite = empirical_copula(np.column_stack([x, -x]), points)
    expected = np.maximum(np.minimum(k, n) + np.minimum(m, n) - n, 0) / n
    np.testing.assert_array_equal(opposite, expected)


def test_only_the_order_matters() -> None:
    # Arrange
    rng = np.random.default_rng(2)
    values = rng.normal(size=(200, 3))
    points = rng.random((100, 3))
    expected = empirical_copula(values, points)

    # Act & Assert
    changed = np.column_stack([np.exp(values[:, 0]), 1e300 * values[:, 1], values[:, 2] ** 3])
    np.testing.assert_array_equal(empirical_copula(changed, points), expected)
    np.testing.assert_array_equal(empirical_copula(rng.permutation(values), points), expected)
    np.testing.assert_array_equal(empirical_copula(values[:, ::-1], points[:, ::-1]), expected)
    infinite = values.copy()
    infinite[infinite[:, 0].argmax(), 0] = np.inf
    infinite[infinite[:, 1].argmin(), 1] = -np.inf
    np.testing.assert_array_equal(empirical_copula(infinite, points), expected)


def test_copula_joins_the_distributions_of_the_variables() -> None:
    # Arrange: Sklar's theorem for the data, which is the meaning of the entry C0096
    rng = np.random.default_rng(3)
    values = rng.multivariate_normal([0, 0], [[1, 0.7], [0.7, 1]], 80).round(1)
    n = len(values)
    shares = np.array([(values <= row).mean(axis=0) for row in values])

    # Act
    result = empirical_copula(values, shares * n / (n + 1))

    # Assert
    expected = [(values <= row).all(axis=1).mean() for row in values]
    np.testing.assert_array_equal(result, expected)
    assert get_method("probability.empirical_copula").catalog_ids == ("C0170", "C0096")


def test_random_error_for_independent_variables() -> None:
    # Arrange: the count follows a hypergeometric distribution.
    n, k, m = 99, 50, 30
    rng = np.random.default_rng(4)

    # Act
    results = [empirical_copula(rng.random((n, 2)), [[k / 100, m / 100]])[0] for _ in range(4000)]

    # Assert
    assert np.mean(results) == pytest.approx(k * m / n**2, abs=0.002)
    variance = k * m * (n - k) * (n - m) / (n**4 * (n - 1))
    assert np.std(results) == pytest.approx(math.sqrt(variance), rel=0.05)


def test_special_data() -> None:
    # Arrange
    missing = [[1.0, 2.0], [math.nan, 3.0]]

    # Act & Assert
    assert np.isnan(empirical_copula(missing, [[0.5, 0.5], [0, 0]])).tolist() == [True, True]
    assert empirical_copula([[1, 2]], [[0.5, 0.5], [0.49, 1]]).tolist() == [1, 0]
    constant = [[1, 5], [2, 5], [3, 5]]
    assert empirical_copula(constant, [[1, 0.49], [1, 0.5]]).tolist() == [0, 1]
    for empty in (np.empty((0, 2)), np.empty((0, 2), dtype=int)):
        assert empirical_copula(WINES, empty).shape == (0,)
    assert empirical_copula([[2**70, True], [0, False]], [[0.34, 0.34]]).tolist() == [0.5]


def test_blocks_do_not_change_the_result(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    rng = np.random.default_rng(5)
    values, points = rng.random((50, 3)), rng.random((31, 3))
    expected = empirical_copula(values, points)

    # Act & Assert
    from axilentra.probability import _empirical_copula_numpy

    for size in (1, 200):
        monkeypatch.setattr(_empirical_copula_numpy, "_BLOCK_SIZE", size)
        np.testing.assert_array_equal(empirical_copula(values, points), expected)


@pytest.mark.parametrize(
    ("values", "points", "error", "message"),
    [
        (WINES, [[4.9, 9.9]], ValueError, "from 0 to 1, not 4.9: give the position"),
        (WINES, [[0.5, -0.1]], ValueError, "from 0 to 1, not -0.1"),
        (WINES, [[0.5, math.nan]], ValueError, "from 0 to 1, not nan"),
        (WINES, [[0.5, 0.5, 0.5]], ValueError, "points must have 2 columns"),
        ([[1], [2]], [[0.5]], ValueError, "at least two columns"),
        (np.empty((0, 2)), [[0.5, 0.5]], ValueError, "observation"),
        (WINES, [0.5, 0.5], UnsupportedCapabilityError, r"\[\[0.5, 0.5\]\]"),
        ([1, 2, 3], [[0.5, 0.5]], UnsupportedCapabilityError, "one variable per column"),
        ([["a", "b"]], [[0.5, 0.5]], TypeError, "values must be real numbers"),
        (WINES, [[0.5, None]], TypeError, "points must be real numbers"),
    ],
)
def test_invalid_input_raises(
    values: Any, points: Any, error: type[Exception], message: str
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        empirical_copula(values, points)


def test_backend_is_checked_and_vectorized() -> None:
    # Arrange
    run = resolve_backend("probability.empirical_copula")
    points = np.random.default_rng(6).random((20, 2))

    # Act & Assert
    with pytest.raises(UnknownBackendError):
        empirical_copula(WINES, [[0.5, 0.5]], backend="missing")
    checks.assert_vectorized(
        run,
        lambda n: (np.random.default_rng(n).random((n, 2)), points),
        edge_sizes=(1,),
    )
