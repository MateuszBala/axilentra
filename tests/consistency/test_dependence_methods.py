"""Contract and reference tests of correlations of two tables, lags and T-squared.

The references follow the definitions with rational numbers and loops,
independently of NumPy and of the code under test.
"""

import math
import random
from collections.abc import Callable, Sequence
from fractions import Fraction
from typing import Any

import numpy as np
import pytest
import scipy.stats

from axilentra import vectorization_checks as checks
from axilentra.array_tools import normalize_deviations
from axilentra.errors import UnknownBackendError, UnsupportedCapabilityError
from axilentra.registry import get_method
from axilentra.statistics import (
    conditional_quantile,
    correlation_matrix,
    covariance_matrix,
    cross_correlation_matrix,
    distance_correlation,
    energy_distance,
    hotelling_t_squared,
    lagged_correlation_matrix,
    quantile_regression,
)

pytestmark = pytest.mark.consistency


def cross(values: Any, **options: Any) -> Any:
    """Use the same table twice, so that all methods have the same arguments."""
    return cross_correlation_matrix(values, values, **options)


def lagged(values: Any, **options: Any) -> Any:
    return lagged_correlation_matrix(values, 1, **options)


def hotelling(values: Any, **options: Any) -> Any:
    return hotelling_t_squared(values, [0, 0], **options)


METHODS: dict[str, Callable[..., Any]] = {
    "statistics.cross_correlation_matrix": cross,
    "statistics.lagged_correlation_matrix": lagged,
    "statistics.hotelling_t_squared": hotelling,
}
# Two variables whose sums of squared deviations are 10.
TABLE = [[1, 5], [2, 2], [3, 1], [4, 4], [5, 3]]


@pytest.fixture(params=METHODS.values(), ids=METHODS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def deviate(column: Sequence[float]) -> list[Fraction]:
    values = [Fraction(value) for value in column]
    return [value - sum(values) / len(values) for value in values]


def divide_by_root(product: Fraction, square: Fraction) -> float:
    """Divide by a root; the squared quotient is in the range of `float`."""
    return math.copysign(math.sqrt(product**2 / square), product)


def correlate(later: Sequence[float], earlier: Sequence[float], lag: int = 0) -> float:
    """Follow the definition for a lag that is not negative."""
    a, b = deviate(later), deviate(earlier)
    product = sum((a[t + lag] * b[t] for t in range(len(a) - lag)), Fraction(0))
    return divide_by_root(product, sum(x * x for x in a) * sum(x * x for x in b))


def solve(matrix: list[list[Fraction]], right: list[Fraction]) -> list[Fraction]:
    """Solve a system of equations by exact elimination."""
    size = len(right)
    rows = [[*row, value] for row, value in zip(matrix, right, strict=True)]
    for i in range(size):
        pivot = next(k for k in range(i, size) if rows[k][i])
        rows[i], rows[pivot] = rows[pivot], rows[i]
        rows[i] = [value / rows[i][i] for value in rows[i]]
        for k in range(size):
            if k != i:
                rows[k] = [a - rows[k][i] * b for a, b in zip(rows[k], rows[i], strict=True)]
    return [row[-1] for row in rows]


def compute_t_squared(table: Any, mean: Any) -> float:
    columns = [deviate(column) for column in zip(*table, strict=True)]
    count = len(table)
    covariance = [
        [sum(map(Fraction.__mul__, a, b), Fraction(0)) / (count - 1) for b in columns]
        for a in columns
    ]
    difference = [
        sum(map(Fraction, column), Fraction(0)) / count - Fraction(target)
        for column, target in zip(zip(*table, strict=True), mean, strict=True)
    ]
    solution = solve(covariance, difference)
    return float(count * sum(map(Fraction.__mul__, difference, solution), Fraction(0)))


def draw(rows: int, scales: Sequence[float], seed: int, shift: float = 0.0) -> list[list[float]]:
    """Draw related variables with the given units."""
    generator = random.Random(seed)
    result = []
    for _ in range(rows):
        common = generator.random()
        result.append([scale * (common + generator.random()) + shift for scale in scales])
    return result


# Correlations of two tables


@pytest.mark.parametrize("rows", [2, 3, 60])
@pytest.mark.parametrize("shift", [0.0, 1e6])
def test_cross_correlation_matches_rational_numbers(rows: int, shift: float) -> None:
    # Arrange
    x, y = draw(rows, [1.0, 2.0, 3.0], 1, shift), draw(rows, [1.0, 5.0], 2, shift)

    # Act
    result = cross_correlation_matrix(x, y)

    # Assert: a shift costs no digits, because the numbers are centered twice.
    expected = [[correlate(a, b) for b in zip(*y, strict=True)] for a in zip(*x, strict=True)]
    np.testing.assert_allclose(result, expected, rtol=0, atol=1e-14, strict=True)


def test_cross_correlation_by_hand() -> None:
    # Arrange
    other = [[b, 10 - 2 * a] for a, b in TABLE]

    # Act
    result = cross_correlation_matrix(TABLE, other)

    # Assert
    np.testing.assert_allclose(result, [[-1 / 5, -1], [1, 1 / 5]], rtol=1e-15)


def test_cross_correlation_is_a_block_of_the_correlation_matrix() -> None:
    # Arrange
    generator = np.random.default_rng(2)
    x = generator.normal(size=(200, 3))
    y = x @ generator.normal(size=(3, 4)) + generator.normal(size=(200, 4))

    # Act
    result = cross_correlation_matrix(x, y)

    # Assert
    assert result.shape == (3, 4)
    whole = correlation_matrix(np.hstack((x, y)))
    np.testing.assert_allclose(result, whole[:3, 3:], rtol=0, atol=1e-14)
    np.testing.assert_allclose(cross_correlation_matrix(y, x), result.T, rtol=0, atol=1e-14)
    np.testing.assert_allclose(cross_correlation_matrix(x, x), whole[:3, :3], rtol=0, atol=1e-14)
    # A change of units changes only the sign, exactly for powers of 2.
    np.testing.assert_array_equal(cross_correlation_matrix(-1024 * x, y), -result)


def test_rounding_does_not_leave_the_interval() -> None:
    # Arrange: without a limit, some products are above 1.
    generator = np.random.default_rng(12)
    beyond = 0

    for _ in range(50):
        column = generator.normal(size=(7, 1))
        table = np.hstack((column, 3 * column, -column))

        # Act & Assert
        assert np.abs(cross_correlation_matrix(table, table)).max() <= 1
        assert np.abs(lagged_correlation_matrix(table, 0)).max() <= 1
        unit = normalize_deviations(table)
        beyond += np.abs(unit.T @ unit).max() > 1
    assert beyond > 0


def test_rounding_does_not_leave_the_interval_for_a_lag() -> None:
    # Arrange: the second column contains the values of the first one four rows earlier.
    generator = np.random.default_rng(13)
    beyond = 0

    for _ in range(50):
        a, c = generator.normal(size=2)
        b, d = -a, -c
        table = np.array([[0, a], [0, b], [0, c], [0, d], [a, 0], [b, 0], [c, 0], [d, 0]])

        # Act & Assert
        assert np.abs(lagged_correlation_matrix(table, 4)).max() <= 1
        unit = normalize_deviations(table)
        beyond += abs(unit[4:, 0] @ unit[:-4, 1]) > 1
    assert beyond > 0


def test_undefined_columns_affect_only_their_row_or_column(
    recwarn: pytest.WarningsRecorder,
) -> None:
    # Arrange
    x = [[1, 0.1, math.nan], [2, 0.1, 1], [4, 0.1, 2]]
    y = [[1, 2, 5], [math.inf, 3, 5], [2, 7, 5]]

    # Act
    result = cross_correlation_matrix(x, y)

    # Assert
    np.testing.assert_array_equal(
        np.isnan(result), [[True, False, True], [True, True, True], [True, True, True]]
    )
    assert result[0, 1] == cross_correlation_matrix([[1], [2], [4]], [[2], [3], [7]])[0, 0]
    assert np.isnan(cross_correlation_matrix([[1, 2]], [[3]])).all()
    assert not recwarn


def test_cross_correlation_requires_matching_rows() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="same number of rows, not 5 and 4"):
        cross_correlation_matrix(TABLE, TABLE[:4])
    with pytest.raises(UnsupportedCapabilityError, match="y must have two dimensions, not 1"):
        cross_correlation_matrix(TABLE, [1, 2, 3, 4, 5])
    with pytest.raises(UnsupportedCapabilityError, match="x must have two dimensions, not 1"):
        cross_correlation_matrix([1, 2, 3, 4, 5], TABLE)
    with pytest.raises(ValueError, match="y must contain at least one"):
        cross_correlation_matrix(TABLE, np.empty((5, 0)))
    for wrong in ([["a"]] * 5, [[None]] * 5, np.ones((5, 1), dtype=complex)):
        with pytest.raises(TypeError, match="^y must be real numbers"):
            cross_correlation_matrix(TABLE, wrong)


@pytest.mark.parametrize(
    "call",
    [
        lambda wrong: energy_distance([1.0, 2.0], wrong),
        lambda wrong: distance_correlation([1.0, 2.0], wrong),
        lambda wrong: quantile_regression([1.0, 2.0], wrong, 0.5),
        lambda wrong: conditional_quantile([1.0, 2.0], wrong, 1.0, 0.5, radius=1),
    ],
)
@pytest.mark.parametrize("wrong", [["a", "b"], np.array(["a", "b"]), [None, 1.0]])
def test_type_errors_name_the_wrong_argument(call: Any, wrong: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="^y must be real numbers"):
        call(wrong)


# Correlations with a lag


@pytest.mark.parametrize("lag", [0, 1, 4, 11])
def test_lagged_correlation_matches_rational_numbers(lag: int) -> None:
    # Arrange
    table = draw(12, [1.0, 1e-3, 1e5], 3)
    columns = list(zip(*table, strict=True))

    # Act
    result = lagged_correlation_matrix(table, lag)

    # Assert
    expected = [[correlate(a, b, lag) for b in columns] for a in columns]
    np.testing.assert_allclose(result, expected, rtol=0, atol=1e-14, strict=True)
    np.testing.assert_array_equal(lagged_correlation_matrix(table, -lag), result.T)


def test_lagged_correlation_by_hand() -> None:
    # Act
    result = lagged_correlation_matrix(TABLE, [1, 2, -1])

    # Assert: the row is later for a positive lag.
    expected = [
        [[2 / 5, -1 / 5], [2 / 5, -1 / 5]],
        [[-1 / 10, -1 / 2], [3 / 10, -1 / 2]],
        [[2 / 5, 2 / 5], [-1 / 5, -1 / 5]],
    ]
    np.testing.assert_allclose(result, expected, rtol=1e-14, strict=True)


def test_lag_zero_is_identical_to_the_correlation_matrix() -> None:
    # Arrange
    table = np.random.default_rng(3).normal(size=(100, 5))

    # Act & Assert
    np.testing.assert_array_equal(
        lagged_correlation_matrix(table, 0), correlation_matrix(table), strict=True
    )


def test_delayed_copy_gives_one_only_without_the_other_rows() -> None:
    # Arrange: the second variable repeats the first one two rows later.
    special = [[2, 1], [0, 1], [1, 2], [1, 0]]
    usual = [[3, 5], [1, 3], [4, 3], [1, 1], [5, 4], [9, 1], [2, 5], [6, 9]]

    # Act & Assert: the rows without a partner equal the mean in the special case.
    assert lagged_correlation_matrix(special, 2)[1, 0] == pytest.approx(1, abs=1e-15)
    copy, original = zip(*[(b, a) for a, b in usual], strict=True)
    expected = correlate(copy, original, 2)
    assert expected == pytest.approx(0.90075, abs=1e-5)
    assert lagged_correlation_matrix(usual, 2)[1, 0] == pytest.approx(expected, rel=1e-14, abs=0)
    overlap = cross_correlation_matrix(usual[2:], usual[:-2])
    assert overlap[1, 0] == pytest.approx(1, abs=1e-15)


def test_sign_of_the_lag_in_the_example_of_noble() -> None:
    # Arrange: example 6.1; the second variable contains the first one 10 steps earlier.
    noise = np.random.default_rng(9).normal(size=200_010)
    table = np.column_stack((noise[10:], noise[10:] + 0.75 * noise[:-10]))

    # Act
    result = lagged_correlation_matrix(table, [10, 0, -10])

    # Assert: random errors are about 0.002.
    later = np.array([[0, 0], [0.6, 0.48]])
    np.testing.assert_allclose(result, [later, [[1, 0.8], [0.8, 1]], later.T], rtol=0, atol=0.01)


def test_matrix_of_all_lags_has_no_negative_eigenvalue() -> None:
    # Arrange: random walks, for which other divisors give negative eigenvalues.
    generator = np.random.default_rng(4)

    for _ in range(50):
        table = generator.normal(size=(8, 2)).cumsum(axis=0)

        # Act
        blocks = lagged_correlation_matrix(table, range(-3, 4))
        whole = np.block([[blocks[3 + i - j] for j in range(4)] for i in range(4)])

        # Assert
        assert np.linalg.eigvalsh(whole).min() > -1e-14


def test_missing_values_affect_a_variable_for_every_lag(recwarn: pytest.WarningsRecorder) -> None:
    # Arrange: the last row is not part of the later or earlier rows for each lag.
    table = [[1, 3, 0.1], [2, 1, 0.1], [4, 2, 0.1], [math.nan, 5, 0.1]]

    # Act
    result = lagged_correlation_matrix(table, [0, 1, -1, 3])

    # Assert
    undefined = np.ones((3, 3), dtype=bool)
    undefined[1, 1] = False
    np.testing.assert_array_equal(np.isnan(result), [undefined] * 4)
    assert np.isnan(lagged_correlation_matrix([[1, 2]], 0)).all()
    assert not recwarn


@pytest.mark.parametrize(
    ("lag", "expected"),
    [
        (2, 2),
        (np.int8(-3), -3),
        (np.array(2), 2),
        ([1, 1, 0], [1, 1, 0]),
        (range(-1, 2), [-1, 0, 1]),
        (np.array([1, 2], dtype=np.uint8), [1, 2]),
        (np.array([-3], dtype=np.int8), [-3]),
    ],
)
def test_accepted_lags(lag: Any, expected: Any) -> None:
    # Act
    result = lagged_correlation_matrix(TABLE, lag)

    # Assert
    if isinstance(expected, int):
        assert result.shape == (2, 2)
        np.testing.assert_array_equal(result, lagged_correlation_matrix(TABLE, [0, expected])[1])
    else:
        singles = [lagged_correlation_matrix(TABLE, step) for step in expected]
        np.testing.assert_array_equal(result, singles, strict=True)


def test_small_integer_types_do_not_overflow() -> None:
    # Arrange: abs(np.int8(-128)) is -128.
    table = np.random.default_rng(5).normal(size=(200, 2))

    # Act & Assert
    for lag in (np.int8(-128), np.array([-128], dtype=np.int8)):
        result = lagged_correlation_matrix(table, lag)
        np.testing.assert_array_equal(result.reshape(2, 2), lagged_correlation_matrix(table, 128).T)


@pytest.mark.parametrize("lag", [[], np.array([]), ()])
def test_no_lags_give_no_matrices(lag: Any) -> None:
    # Act & Assert
    assert lagged_correlation_matrix(TABLE, lag).shape == (0, 2, 2)


@pytest.mark.parametrize(
    "lag",
    [
        True,
        2.0,
        "3",
        None,
        [True, 2],
        [1, 2.0],
        np.array([1.0, 2.0]),
        {1, 2},
        iter([1]),
        np.array([1, 2], dtype=object),
        np.array([1, 2], dtype="m8[ns]"),
        np.timedelta64(1, "ns"),
        [np.timedelta64(1, "ns")],
        np.ma.masked_array([1, 2], mask=[0, 1]),
        [1, np.ma.masked_array(2, mask=True)],
    ],
)
def test_lags_of_another_type_raise(lag: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="^lag"):
        lagged_correlation_matrix(TABLE, lag)


@pytest.mark.parametrize(
    ("lag", "message"),
    [
        (5, "at most 4 for 5 rows, not 5"),
        (-5, "at least -4, not -5"),
        ([0, 5], "at most 4"),
        (10**30, "at most 4"),
        ([[1, 2]], "one-dimensional"),
        ([[1, 2], [3]], "inhomogeneous"),
    ],
)
def test_impossible_lags_raise(lag: Any, message: str) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=message):
        lagged_correlation_matrix(TABLE, lag)


# Hotelling's T-squared


@pytest.mark.parametrize(
    ("mean", "expected"),
    [((1, 1), 4), ((1, 3), 12), ((1, 2), 4), ((1.75, 2), 0.25), ((2, 2), 0)],
)
def test_t_squared_by_hand(mean: Any, expected: float) -> None:
    # Act
    result = hotelling_t_squared([[1, 1], [2, 3], [3, 2]], mean)

    # Assert
    assert type(result) is float
    assert result == pytest.approx(expected, rel=1e-14, abs=1e-15)


@pytest.mark.parametrize("rows", [4, 12, 40])
@pytest.mark.parametrize("scales", [(1.0, 1.0, 1.0), (1e-150, 1.0, 1e150), (1.0, 1e-9, 1e12)])
def test_t_squared_matches_rational_numbers(rows: int, scales: Any) -> None:
    # Arrange
    table = draw(rows, scales, rows)
    mean = [0.7 * scale for scale in scales]

    # Act & Assert
    expected = compute_t_squared(table, mean)
    assert hotelling_t_squared(table, mean) == pytest.approx(expected, rel=1e-12, abs=0)


@pytest.mark.parametrize("noise", [1e-2, 1e-4, 1e-6, 1e-8, 1e-9])
def test_t_squared_of_almost_dependent_variables(noise: float) -> None:
    # Arrange
    generator = np.random.default_rng(6)
    table = generator.normal(size=(20, 3))
    table[:, 2] = table[:, 0] + table[:, 1] + noise * table[:, 2]
    mean = [0.1, 0.2, 0.3]

    # Act & Assert: the error grows with the first power of the ratio of the lengths.
    expected = compute_t_squared(table.tolist(), mean)
    assert hotelling_t_squared(table, mean) == pytest.approx(expected, rel=1e-13 / noise, abs=0)


def test_t_squared_rejects_variables_below_the_documented_ratio() -> None:
    # Arrange: the singular values of the normalized columns have the ratio noise / 2.
    first = np.array([1.0, -1, 1, -1, 1, -1, 1, -1])
    second = np.array([1.0, 1, -1, -1, 1, 1, -1, -1])

    # Act & Assert
    accepted = np.column_stack((first, first + 2.1e-10 * second))
    expected = compute_t_squared(accepted.tolist(), [0.1, 0.1])
    assert hotelling_t_squared(accepted, [0.1, 0.1]) == pytest.approx(expected, rel=1e-6, abs=0)
    with pytest.raises(ValueError, match="every direction"):
        hotelling_t_squared(np.column_stack((first, first + 1.9e-10 * second)), [0.1, 0.1])


@pytest.mark.parametrize(
    ("table", "mean", "expected"),
    [([[0], [1], [0]], [0], 1), ([[0, 3], [1, 1], [3, 2]], [1, 1], 4)],
)
def test_t_squared_of_the_smallest_numbers(table: Any, mean: Any, expected: float) -> None:
    # Arrange
    smallest = 5e-324

    # Act
    result = hotelling_t_squared(np.array(table) * smallest, np.array(mean) * smallest)

    # Assert
    assert result == pytest.approx(expected, rel=1e-14, abs=0)


def test_t_squared_with_a_large_common_shift() -> None:
    # Arrange: the spread is about 1e-4 of the last digits before the point.
    table = (2.0**30 + np.random.default_rng(7).integers(0, 999, size=(15, 2)) / 2**22).tolist()
    mean = [2.0**30, 2.0**30 + 2.0**-13]

    # Act & Assert
    expected = compute_t_squared(table, mean)
    assert hotelling_t_squared(table, mean) == pytest.approx(expected, rel=1e-12, abs=0)


def test_t_squared_of_one_variable_is_the_squared_t_statistic() -> None:
    # Arrange
    values = np.random.default_rng(8).normal(size=25)

    # Act & Assert
    expected = scipy.stats.ttest_1samp(values, 0.3).statistic ** 2
    result = hotelling_t_squared(values[:, np.newaxis], [0.3])
    assert result == pytest.approx(expected, rel=1e-12, abs=0)


def test_t_squared_does_not_change_with_the_coordinates() -> None:
    # Arrange
    generator = np.random.default_rng(9)
    table, mean = generator.normal(size=(30, 3)), np.array([0.2, -0.1, 0.4])
    matrix, shift = np.array([[1, 2, 0], [0, 1, -3], [4, 0, 1]]), np.array([5, -7, 1])

    # Act
    result = hotelling_t_squared(table, mean)

    # Assert
    changed = hotelling_t_squared(table @ matrix + shift, mean @ matrix + shift)
    assert changed == pytest.approx(result, rel=1e-12, abs=0)
    difference = table.mean(axis=0) - mean
    direct = 30 * difference @ np.linalg.solve(covariance_matrix(table), difference)
    assert result == pytest.approx(direct, rel=1e-12, abs=0)
    # The regression of ones on the differences is another way to the same number.
    rows = table - mean
    share = rows.sum(axis=0) @ np.linalg.solve(rows.T @ rows, rows.sum(axis=0)) / 30
    assert result == pytest.approx(29 * share / (1 - share), rel=1e-12, abs=0)


@pytest.mark.parametrize(
    ("table", "mean", "message"),
    [
        (TABLE, 5, "one number per variable, 2"),
        ([[1], [2], [3]], 5, "one number per variable, 1"),
        (TABLE, [], "one number per variable"),
        (TABLE, [1], "one number per variable"),
        (TABLE, [[1, 2]], "one number per variable"),
        (TABLE, [[1, 2], [3]], "inhomogeneous"),
        (TABLE, [1, math.nan], "mean must be finite"),
        (TABLE, [1, math.inf], "mean must be finite"),
        (TABLE[:2], [1, 2], "at least 3 observations"),
        ([[1, math.nan], [1, 2], [1, 3]], [1, 2], "values must be finite"),
        ([[1, math.inf], [2, 2], [1, 3]], [1, 2], "values must be finite"),
        ([[1, 0.1], [2, 0.1], [4, 0.1]], [1, 2], "every direction"),
        ([[1, 9], [2, 8], [4, 6], [7, 3]], [1, 2], "every direction"),
        ([[0.1, 0.2, 0.7], [0.3, 0.3, 0.4], [0.5, 0.1, 0.4], [0.2, 0.7, 0.1]], [0] * 3, "every"),
    ],
)
def test_unsuitable_data_for_t_squared_raise(table: Any, mean: Any, message: str) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=message):
        hotelling_t_squared(table, mean)


@pytest.mark.parametrize(
    "mean",
    [
        "12",
        ["1", "2"],
        [None, 1],
        None,
        [1j, 1],
        np.array([1, 2], dtype=object),
        np.array([1, 2], dtype="m8[s]"),
        np.ma.masked_array([1.0, 2.0], mask=[0, 1]),
    ],
)
def test_mean_of_another_type_raises(mean: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="^mean"):
        hotelling_t_squared(TABLE, mean)


def test_t_squared_that_overflows_raises() -> None:
    # Act & Assert
    with pytest.raises(OverflowError):
        hotelling_t_squared([[0], [1], [3]], [1e200])
    with pytest.raises(OverflowError):
        hotelling_t_squared([[1.7e308], [1.6e308], [1.5e308]], [-1.7e308])


# All methods


def test_large_and_small_units(method: Callable[..., Any]) -> None:
    # Arrange
    table = np.array(draw(9, [1.0, 1.0], 11))

    # Act & Assert: powers of 2 are exact.
    expected = method(table)
    for exponents in ([600, -600], [-1000, 1000]):
        np.testing.assert_array_equal(method(np.ldexp(table, exponents)), expected)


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
        ([[1.7e308, 1], [-1.7e308, 2], [-1.7e308, 5]], OverflowError),
    ],
)
def test_unsupported_tables_raise(method: Callable[..., Any], table: Any, error: Any) -> None:
    # Act & Assert
    with pytest.raises(error):
        method(table)


def test_unknown_backend_raises(method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(UnknownBackendError, match="scipy"):
        method(TABLE, backend="scipy")
    np.testing.assert_array_equal(method(TABLE, backend="numpy"), method(TABLE))


@pytest.mark.parametrize("identifier", METHODS)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    run = METHODS[identifier]
    table = [[0, 1], [1, 0], [1, 1], [0, 1], [1, 1]]
    expected = run(np.array(table, dtype=float))

    # Act & Assert
    for dtype in get_method(identifier).backends[0].capabilities.dtypes:
        result = run(np.array(table, dtype=dtype))
        np.testing.assert_array_equal(result, expected, strict=isinstance(result, np.ndarray))


def test_catalog_aliases() -> None:
    # Act & Assert
    assert get_method("statistics.lagged_correlation_matrix").catalog_ids == ("C0316", "C0349")


def test_floating_point_errors_stay_inside(method: Callable[..., Any]) -> None:
    # Arrange: a tiny deviation underflows when it is squared, and the mean of tiny
    # numbers when it is calculated.
    tables = [
        [[1.0, -1.0], [2.0, 1.0], [4.0, 1e-200], [3.0, 0.0]],
        [[1e-310, 1.0], [3e-310, 2.0], [2e-310, 5.0], [4.1e-310, 4.0]],
    ]

    # Act & Assert
    with np.errstate(all="raise"):
        for table in tables:
            assert np.isfinite(method(table)).all()
        assert np.isfinite(correlation_matrix(tables[1])).all()


@pytest.mark.parametrize("dtype", ["float64", "float32", "int64"])
@pytest.mark.parametrize("strided", [False, True])
def test_methods_are_vectorized(method: Callable[..., Any], dtype: str, strided: bool) -> None:
    # Arrange
    def make_args(n: int) -> tuple[np.ndarray]:
        step = 2 if strided else 1
        table = np.random.default_rng(5).integers(-500, 500, size=(n * step, 2 * step))
        return (table.astype(dtype)[::step, ::step],)

    # Act
    results = [
        checks.check_source(method),
        checks.check_interpreter_scaling(method, make_args, sizes=(64, 4096)),
        checks.check_output_type(method, make_args),
        checks.check_no_input_mutation(method, make_args),
        checks.check_edge_sizes(method, make_args, sizes=(3,)),
    ]

    # Assert
    assert all(result.passed and not result.skipped for result in results), checks.format_report(
        results
    )


def test_pandas_tables_are_accepted(method: Callable[..., Any]) -> None:
    # Arrange
    pandas = pytest.importorskip("pandas")
    frame = pandas.DataFrame(TABLE, columns=["a", "b"]).astype({"b": "Int64"})

    # Act & Assert
    np.testing.assert_array_equal(method(frame), method(TABLE))
    steps = lagged_correlation_matrix(frame, pandas.Series([1, 2]))
    np.testing.assert_array_equal(steps, lagged_correlation_matrix(TABLE, [1, 2]))
    assert hotelling_t_squared(frame, pandas.Series([1, 2])) == hotelling_t_squared(TABLE, [1, 2])
