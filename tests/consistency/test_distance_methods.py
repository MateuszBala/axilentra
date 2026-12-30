"""Contract and reference tests of the methods based on distances.

The references follow the definitions with rational numbers or plain loops,
independently of NumPy and of the code under test.
"""

import math
import random
import tracemalloc
from collections.abc import Callable
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from axilentra import vectorization_checks as checks
from axilentra.errors import UnknownBackendError, UnsupportedCapabilityError
from axilentra.registry import get_method
from axilentra.statistics import (
    distance_correlation,
    distance_correlation_matrix,
    energy_distance,
)

pytestmark = pytest.mark.consistency

PAIRS: dict[str, Callable[..., Any]] = {
    "statistics.energy_distance": energy_distance,
    "statistics.distance_correlation": distance_correlation,
}


def compare_with_itself(values: Any, **options: Any) -> float:
    """Pass one table as both samples."""
    return energy_distance(values, values, **options)


def correlate_with_itself(values: Any, **options: Any) -> float:
    """Pass one table as both data sets."""
    return distance_correlation(values, values, **options)


# Every method as a function of one table.
ALL: dict[str, Callable[..., Any]] = {
    "statistics.energy_distance": compare_with_itself,
    "statistics.distance_correlation": correlate_with_itself,
    "statistics.distance_correlation_matrix": distance_correlation_matrix,
}


@pytest.fixture(params=PAIRS.values(), ids=PAIRS.keys())
def pair_method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


@pytest.fixture(params=ALL.values(), ids=ALL.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def as_points(values: list[Any]) -> list[list[float]]:
    return [value if isinstance(value, list) else [value] for value in values]


def measure(a: list[float], b: list[float]) -> Fraction:
    """Measure a distance, exactly for one variable."""
    if len(a) == 1:
        return abs(Fraction(a[0]) - Fraction(b[0]))
    return Fraction(math.dist(a, b))


def square_root(value: Fraction) -> float:
    """Round the root of a number that may be outside the range of `float`."""
    if value <= 0:
        return 0.0
    exponent = (value.numerator.bit_length() - value.denominator.bit_length()) // 2
    return math.ldexp(math.sqrt(value / Fraction(4) ** exponent), exponent)


def reference_energy(x: list[Any], y: list[Any]) -> float:
    """Average the distances of all pairs."""
    first, second = as_points(x), as_points(y)

    def average(a: list[list[float]], b: list[list[float]]) -> Fraction:
        return sum((measure(p, q) for p in a for q in b), Fraction(0)) / (len(a) * len(b))

    return square_root(2 * average(first, second) - average(first, first) - average(second, second))


def reference_correlation(x: list[Any], y: list[Any]) -> float:
    """Subtract the means from both distance matrices and correlate them."""
    count = len(x)
    centered = []
    for points in (as_points(x), as_points(y)):
        distances = [[measure(a, b) for b in points] for a in points]
        means = [sum(row) / count for row in distances]
        overall = sum(means) / count
        centered.append(
            [
                distances[k][m] - means[k] - means[m] + overall
                for k in range(count)
                for m in range(count)
            ]
        )
    a, b = centered
    products = [sum(map(Fraction.__mul__, u, v)) for u, v in ((a, b), (a, a), (b, b))]
    if products[1] * products[2] == 0:
        return 0.0
    return math.sqrt(square_root(products[0] ** 2 / (products[1] * products[2])))


def build_samples() -> dict[str, tuple[list[Any], list[Any]]]:
    generator = random.Random(20261230)

    def points(count: int, variables: int, scale: float = 1.0, shift: float = 0.0) -> list[Any]:
        return [
            [scale * generator.gauss(0, 1) + shift for _ in range(variables)] for _ in range(count)
        ]

    def values(count: int, scale: float = 1.0, shift: float = 0.0) -> list[Any]:
        return [scale * generator.gauss(0, 1) + shift for _ in range(count)]

    curve = values(25)
    return {
        "one value each": ([1.5], [4.0]),
        "ties": ([1.0, 1.0, 2.0, 5.0], [2.0, 2.0, 1.0, 1.0]),
        "normal": (values(30), values(30, shift=0.5)),
        "curve": (curve, [x * x for x in curve]),
        "shifted": (values(20, shift=1e6), values(20, shift=1e6)),
        "small": (values(20, 1e-200), values(20, 1e-200)),
        "large": (values(20, 1e200), values(20, 1e200)),
        "one column": (points(15, 1), points(15, 1)),
        "two variables": (points(20, 2), points(20, 2, shift=0.3)),
        "many variables": (points(6, 40), points(6, 40)),
        "large points": (points(12, 3, 1e200), points(12, 3, 1e200)),
        "small points": (points(12, 3, 1e-200), points(12, 3, 1e-200)),
    }


SAMPLES = build_samples()


@pytest.mark.parametrize("name", SAMPLES)
def test_energy_distance_matches_reference(name: str) -> None:
    """Compare the squares, whose rounding error is relative to the distances."""
    # Arrange
    x, y = SAMPLES[name]
    expected = reference_energy(x, y)
    largest = max(float(measure(a, b)) for a in as_points(x + y) for b in as_points(x + y))
    size = max(abs(number) for point in as_points(x + y) for number in point)

    # Act
    result = energy_distance(x, y)

    # Assert: the distances have rounding errors relative to the values.
    root = math.sqrt(largest)
    assert (result / root) ** 2 == pytest.approx(
        (expected / root) ** 2, rel=0, abs=1e-14 + 1e-15 * size / largest
    )


@pytest.mark.parametrize(
    "name", ["ties", "normal", "curve", "shifted", "small", "large", "one column"]
)
def test_energy_distance_of_one_variable_is_accurate(name: str) -> None:
    # Arrange
    x, y = SAMPLES[name]
    y = [x[0]] * 3 + x[1:]

    # Act & Assert
    assert energy_distance(x, y) == pytest.approx(reference_energy(x, y), rel=1e-13, abs=0)


@pytest.mark.parametrize("name", SAMPLES)
def test_distance_correlation_matches_reference(name: str) -> None:
    # Arrange
    x, y = SAMPLES[name]
    tolerance = 1e-8 if name == "shifted" else 1e-12

    # Act
    result = distance_correlation(x, y)

    # Assert
    assert type(result) is float
    assert result == pytest.approx(reference_correlation(x, y), rel=tolerance, abs=0)


def test_correlation_of_different_numbers_of_variables() -> None:
    # Arrange
    x, y = SAMPLES["two variables"][0], SAMPLES["normal"][0][:20]

    # Act & Assert
    assert distance_correlation(x, y) == pytest.approx(reference_correlation(x, y), rel=1e-12)
    assert distance_correlation(y, x) == distance_correlation(x, y)


def test_matrix_matches_the_pairs() -> None:
    # Arrange: the scales would overflow or underflow without scaling each column.
    generator = random.Random(3)
    scales = [1.0, 1e-200, 1e200, 5.0]
    columns = [[scale * generator.gauss(0, 1) for _ in range(30)] for scale in scales]
    columns.append([x * x for x in columns[0]])

    # Act
    result = distance_correlation_matrix(np.array(columns).T)

    # Assert
    expected = [[reference_correlation(a, b) for b in columns] for a in columns]
    np.testing.assert_allclose(result, expected, rtol=1e-12, atol=0)
    np.testing.assert_array_equal(result, result.T)
    np.testing.assert_array_equal(np.diagonal(result), 1)


@pytest.mark.parametrize("size", [1, 100])
def test_results_do_not_depend_on_the_blocks(size: int, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    x, y = SAMPLES["two variables"]
    table = np.array(x[:17])
    before = energy_distance(x, y), distance_correlation(x, y), distance_correlation_matrix(table)

    # Act: a block of 100 differences holds a few rows, and the last one fewer. A
    # block that is too small for one row still takes one.
    for name in ("_energy_distance_numpy", "_distance_correlation_matrix_numpy"):
        monkeypatch.setattr(f"axilentra.statistics.{name}._BLOCK_SIZE", size)
    after = energy_distance(x, y), distance_correlation(x, y), distance_correlation_matrix(table)

    # Assert
    for old, new in zip(before, after, strict=True):
        np.testing.assert_allclose(new, old, rtol=1e-13)


@pytest.mark.parametrize("variables", [1, 2])
def test_memory_does_not_grow_with_the_number_of_pairs(variables: int) -> None:
    # Arrange: all distances of 3000 observations need 69 MiB per data set.
    table = np.random.default_rng(1).normal(size=(3000, variables))
    distance_correlation(table[:5], table[:5])

    # Act
    tracemalloc.start()
    try:
        energy_distance(table, table[::-1])
        distance_correlation(table, table[::-1])
        distance_correlation_matrix(table)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    # Assert
    assert peak < 16 * 2**20


def test_energy_distance_is_zero_for_equal_distributions() -> None:
    # Act & Assert: the sizes differ, but the shares of the values are equal.
    assert energy_distance([1, 2], [2, 1, 1, 2]) == 0
    assert energy_distance([[0.1, 1.7], [3.3, 0.7]], [[0.1, 1.7], [3.3, 0.7]]) == 0


def test_small_energy_distance_of_one_variable_is_accurate() -> None:
    """Averages of the distances would lose most digits of this result."""
    # Arrange: one of 15 values changes a little.
    generator = random.Random(5)
    for _ in range(10):
        x = [generator.gauss(0, 1) for _ in range(15)]
        y = [*x[:-1], x[-1] + 1e-9]

        # Act & Assert
        assert energy_distance(x, y) == pytest.approx(reference_energy(x, y), rel=1e-13, abs=0)


@pytest.mark.parametrize(
    ("x", "y"),
    [
        ([1e-20, 1e308], [2e-20, 1e308]),
        ([1e-200, 1e150], [2e-200, 1e150]),
        ([5e-324, 1.7e308], [0.0, 1.7e308]),
        ([-1.7e308, 1.0], [1.7e308, 1.0]),
    ],
)
def test_small_differences_next_to_huge_values(
    x: list[float], y: list[float], recwarn: pytest.WarningsRecorder
) -> None:
    # Act & Assert
    assert energy_distance(x, y) == pytest.approx(reference_energy(x, y), rel=1e-13, abs=0)
    assert not recwarn


def test_rounding_does_not_leave_the_range() -> None:
    # Arrange
    generator = np.random.default_rng(9)

    for _ in range(50):
        table = generator.normal(size=(7, 3))
        groups, steps = np.divmod(np.arange(9), 3)
        scale = generator.uniform(1, 2)

        # Act & Assert: equal distributions in another order.
        assert 0 <= energy_distance(table, table[::-1]) < 1e-7
        # Every combination occurs once, so there is no dependence.
        assert 0 <= distance_correlation(scale * groups, scale**2 * steps) < 1e-7
        # Equal data except for the scale.
        assert 1 - 1e-14 < distance_correlation(table, scale * table) <= 1


def test_energy_distance_is_a_metric() -> None:
    # Arrange
    generator = np.random.default_rng(7)
    a, b, c = (generator.normal(size=(10, 2)) + shift for shift in (0, 1, 3))

    # Act & Assert
    assert energy_distance(a, b) == pytest.approx(energy_distance(b, a), rel=1e-14)
    assert energy_distance(a, c) <= energy_distance(a, b) + energy_distance(b, c)


def test_one_column_equals_one_dimension(pair_method: Callable[..., Any]) -> None:
    # Arrange
    x, y = SAMPLES["normal"]

    # Act
    result = pair_method([[a] for a in x], [[b] for b in y])

    # Assert
    assert result == pytest.approx(pair_method(x, y), rel=1e-14)


def test_rotation_and_scaling_do_not_change_the_correlation() -> None:
    """Check property (iii) of theorem 3 of Székely, Rizzo and Bakirov."""
    # Arrange
    x = np.array(SAMPLES["two variables"][0])
    rotation = np.array([[0.6, -0.8], [0.8, 0.6]])

    # Act & Assert
    assert distance_correlation(x, 5 - 3 * x @ rotation) == pytest.approx(1, rel=1e-14)


def test_correlation_of_normal_variables() -> None:
    """Compare with theorem 7 (ii) of Székely, Rizzo and Bakirov."""
    # Arrange
    rho = 0.6
    generator = np.random.default_rng(11)
    x, noise = generator.normal(size=(2, 4000))
    y = rho * x + math.sqrt(1 - rho**2) * noise
    numerator = rho * math.asin(rho) + math.sqrt(1 - rho**2)
    numerator += 1 - rho * math.asin(rho / 2) - math.sqrt(4 - rho**2)
    expected = math.sqrt(numerator / (1 + math.pi / 3 - math.sqrt(3)))

    # Act & Assert: the random error is of the order of 1 / sqrt(4000).
    assert distance_correlation(x, y) == pytest.approx(expected, abs=0.04)


@pytest.mark.parametrize("constant", [7.0, 0.1, 0.0, 1e300 / 7])
def test_constant_data_have_no_correlation(
    constant: float, recwarn: pytest.WarningsRecorder
) -> None:
    # Arrange
    x = [1.0, 2.0, 4.0]

    # Act & Assert
    assert distance_correlation(x, [constant] * 3) == 0
    assert distance_correlation(x, [[constant, 1.0]] * 3) == 0
    np.testing.assert_array_equal(
        distance_correlation_matrix([[a, constant] for a in x]), [[1, 0], [0, 0]]
    )
    assert distance_correlation([1], [2]) == 0
    assert not recwarn


@pytest.mark.parametrize("special", [math.nan, math.inf, -math.inf])
def test_special_values_give_nan(special: float, recwarn: pytest.WarningsRecorder) -> None:
    # Arrange
    table = np.array([[1.0, 2.0, 0.5], [2.0, special, 0.1], [4.0, 1.0, 0.7]])

    # Act
    matrix = distance_correlation_matrix(table)

    # Assert
    for function in PAIRS.values():
        assert math.isnan(function(table[:, 0], table[:, 1]))
        assert math.isnan(function(table[:, 1], table[:, 0]))
        assert math.isnan(function(table, table))
    assert np.isnan(matrix[1]).all()
    assert np.isnan(matrix[:, 1]).all()
    np.testing.assert_array_equal(
        matrix[np.ix_([0, 2], [0, 2])], distance_correlation_matrix(table[:, [0, 2]])
    )
    assert not recwarn


def test_extreme_magnitudes(recwarn: pytest.WarningsRecorder) -> None:
    # Arrange
    largest, smallest = np.finfo(float).max, 5e-324

    # Act & Assert
    assert energy_distance([largest], [-largest]) == pytest.approx(2 * math.sqrt(largest))
    assert energy_distance([[largest, 0]], [[-largest, 0]]) == pytest.approx(2 * math.sqrt(largest))
    assert energy_distance([smallest], [0]) == pytest.approx(math.sqrt(2) * math.sqrt(smallest))
    assert distance_correlation([largest, -largest, 0], [smallest, -smallest, 0]) == pytest.approx(
        1
    )
    assert not recwarn


@pytest.mark.parametrize(
    ("x", "y"), [([], [1.0]), ([1.0], []), (np.empty((0, 2)), [[1.0, 2.0]]), ([[]], [[]])]
)
def test_empty_samples_raise(pair_method: Callable[..., Any], x: Any, y: Any) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=r"at least one|same number"):
        pair_method(x, y)


@pytest.mark.parametrize(
    ("x", "y"), [([1.0, 2.0], [[1.0], [2.0]]), ([[1.0, 2.0]], [[1.0, 2.0, 3.0]])]
)
def test_energy_distance_needs_the_same_variables(x: Any, y: Any) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="same number of dimensions and columns"):
        energy_distance(x, y)


def test_correlation_needs_the_same_observations() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="same number of observations, not 2 and 3"):
        distance_correlation([1, 2], [1, 2, 3])


@pytest.mark.parametrize(
    ("values", "error"), [(3.0, TypeError), (np.ones((2, 2, 2)), UnsupportedCapabilityError)]
)
def test_other_dimensions_raise(
    pair_method: Callable[..., Any], values: Any, error: type[Exception]
) -> None:
    # Act & Assert: check both arguments.
    with pytest.raises(error):
        pair_method(values, [1.0, 2.0])
    with pytest.raises(error):
        pair_method([1.0, 2.0], values)


def test_matrix_needs_a_table() -> None:
    # Act & Assert
    with pytest.raises(UnsupportedCapabilityError):
        distance_correlation_matrix([1.0, 2.0])
    with pytest.raises(ValueError, match="at least one"):
        distance_correlation_matrix(np.empty((0, 2)))


@pytest.mark.parametrize(
    "values",
    [
        [["1", "2"], ["3", "4"]],
        [[1j, 2.0], [3.0, 4.0]],
        [[None, 2.0], [3.0, 4.0]],
        np.array([[1, 2], [3, 4]], dtype=object),
        np.ma.masked_array([[1.0, 2.0], [3.0, 4.0]], mask=[[0, 1], [0, 0]]),
    ],
)
def test_unsupported_values_raise_type_error(method: Callable[..., Any], values: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError):
        method(values)


def test_second_argument_is_checked(pair_method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(TypeError):
        pair_method([1.0, 2.0], np.array([1, 2], dtype=object))


def test_other_invalid_arguments_raise(method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(UnknownBackendError):
        method([[1.0, 2.0], [3.0, 4.0]], backend="missing")
    with pytest.raises(ValueError, match="inhomogeneous"):
        method([[1.0, 2.0], [3.0]])


@pytest.mark.parametrize("identifier", ALL)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    table = [[1, 0], [0, 1], [1, 1]]
    expected = ALL[identifier](np.array(table, dtype="float64"))

    # Act & Assert
    for dtype in get_method(identifier).backends[0].capabilities.dtypes:
        np.testing.assert_array_equal(ALL[identifier](np.array(table, dtype=dtype)), expected)


def test_input_is_not_modified(method: Callable[..., Any]) -> None:
    # Arrange
    table = np.array([[1.0, 5.0], [2.0, 3.0], [9.0, 4.0]])
    copy = table.copy()
    table.flags.writeable = False

    # Act
    method(table)

    # Assert
    np.testing.assert_array_equal(table, copy)


@pytest.mark.parametrize("dtype", ["float64", "float32", "int64"])
@pytest.mark.parametrize("strided", [False, True])
@pytest.mark.parametrize("variables", [1, 3])
def test_methods_are_vectorized(
    method: Callable[..., Any],
    dtype: str,
    strided: bool,
    variables: int,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Look for loops over pairs, observations or variables inside a block.

    The number of blocks grows with the number of pairs, which is not a loop over
    elements. All pairs of this test therefore fit into one block.
    """

    # Arrange
    def make_args(n: int) -> tuple[np.ndarray]:
        step = 2 if strided else 1
        table = np.random.default_rng(5).integers(-50, 50, size=(n * step, variables))
        return (table.astype(dtype)[::step],)

    for name in ("_energy_distance_numpy", "_distance_correlation_matrix_numpy"):
        monkeypatch.setattr(f"axilentra.statistics.{name}._BLOCK_SIZE", 2**24)

    # Act
    results = [
        checks.check_source(method),
        checks.check_interpreter_scaling(method, make_args, sizes=(64, 1024)),
        checks.check_output_type(method, make_args),
        checks.check_no_input_mutation(method, make_args),
        checks.check_edge_sizes(method, make_args, sizes=(1,)),
    ]

    # Assert
    assert all(result.passed and not result.skipped for result in results), checks.format_report(
        results
    )


def test_blocks_hold_many_distances(method: Callable[..., Any]) -> None:
    """Limit the interpreter work per pair of observations with the real blocks."""
    # Arrange
    size = 2000

    # Act
    result = checks.check_interpreter_scaling(
        method,
        lambda n: np.random.default_rng(5).normal(size=(n, 2)),
        sizes=(64, size),
        max_ops_per_element=0.02 * size,
    )

    # Assert
    assert result.passed, result.details


@pytest.mark.parametrize("dtypes", [("int64", "float64"), ("Int64", "Int64")])
def test_pandas_tables_are_accepted(method: Callable[..., Any], dtypes: tuple[str, str]) -> None:
    # Arrange
    pandas = pytest.importorskip("pandas")
    table = [[1, 2], [3, 5], [4, 1]]
    frame = pandas.DataFrame(table, columns=["a", "b"]).astype(dict(zip("ab", dtypes, strict=True)))

    # Act & Assert
    np.testing.assert_array_equal(method(frame), method(table))


def test_one_column_is_compared_as_accurately_as_one_dimension() -> None:
    # Arrange: pairs of distances would lose most digits of this small difference.
    x = 1e8 + np.arange(50.0)
    y = x.copy()
    y[20] += 1e-7

    # Act & Assert
    assert energy_distance(x[:, np.newaxis], y[:, np.newaxis]) == energy_distance(x, y) > 0
