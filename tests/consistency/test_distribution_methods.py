"""Contract and reference tests of cumulants, expectiles and kernel densities.

The references follow the definitions with rational numbers or plain loops,
independently of NumPy, SciPy and the code under test.
"""

import math
import random
import subprocess
import sys
from collections.abc import Callable
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from axilentra.errors import (
    BackendUnavailableError,
    UnknownBackendError,
    UnsupportedCapabilityError,
)
from axilentra.registry import get_method, list_methods
from axilentra.statistics import (
    cumulant,
    expectile,
    heptosis,
    hexosis,
    kernel_density,
    kurtosis,
    mean,
    octosis,
    pentosis,
    skewness,
)
from axilentra.vectorization_checks import assert_vectorized

pytestmark = pytest.mark.consistency

UNIT_ROUNDOFF = 2.0**-53
REDUCTIONS: dict[str, Callable[..., Any]] = {
    "statistics.cumulant": lambda values, **options: cumulant(values, 3, **options),
    "statistics.expectile": lambda values, **options: expectile(values, 0.8, **options),
    "statistics.skewness": skewness,
    "statistics.kurtosis": kurtosis,
    "statistics.pentosis": pentosis,
    "statistics.hexosis": hexosis,
    "statistics.heptosis": heptosis,
    "statistics.octosis": octosis,
}
ALL: dict[str, Callable[..., Any]] = {
    **REDUCTIONS,
    "statistics.kernel_density": lambda values, **options: kernel_density(
        values, [[0.0, 1.0]] if np.ndim(values) == 2 else [0.0, 1.0], **options
    ),
}


@pytest.fixture(params=REDUCTIONS.values(), ids=REDUCTIONS.keys())
def reduction(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


@pytest.fixture(params=ALL.values(), ids=ALL.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def exact_cumulants(values: list[float], highest: int) -> list[Fraction]:
    """Compute cumulants from raw moments; the index is the order minus 1."""
    numbers = [Fraction(x) for x in values]
    moments = [sum(x**n for x in numbers) / len(numbers) for n in range(highest + 1)]
    result: list[Fraction] = []
    for n in range(1, highest + 1):
        lower = sum(math.comb(n - 1, k - 1) * result[k - 1] * moments[n - k] for k in range(1, n))
        result.append(moments[n] - lower)
    return result


def exact_expectile(values: list[float], level: float) -> Fraction:
    """Solve the equation on each interval between neighboring values."""
    numbers = sorted(Fraction(x) for x in values)
    up = Fraction(level)
    for k in range(1, len(numbers) + 1):
        below, above = numbers[:k], numbers[k:]
        weight = (1 - up) * len(below) + up * len(above)
        solution = ((1 - up) * sum(below) + up * sum(above)) / weight
        if below[-1] <= solution and (not above or solution <= above[0]):
            return solution
    raise AssertionError("the equation always has a solution")


def build_samples() -> dict[str, list[float]]:
    generator = random.Random(20261230)
    return {
        "single": [3.5],
        "pair": [-1.0, 2.0],
        "ties": [1.0, 1.0, 2.0, 2.0, 2.0, 7.0],
        "normal": [generator.gauss(0, 1) for _ in range(50)],
        "skewed": [generator.expovariate(1) ** 2 for _ in range(200)],
        "shifted": [1e6 + generator.gauss(0, 1) for _ in range(50)],
        "small": [1e-30 * generator.gauss(0, 1) for _ in range(20)],
        "large": [1e30 * generator.gauss(0, 1) for _ in range(20)],
    }


SAMPLES = build_samples()


@pytest.mark.parametrize("name", SAMPLES)
@pytest.mark.parametrize("order", range(1, 9))
def test_cumulant_matches_exact_reference(name: str, order: int) -> None:
    """Bound the error by the size of the terms, not of their difference.

    All moments are at most a power of the largest deviation, and the sum of the
    coefficients is below the factorial of the order. Each scaled deviation has
    a rounding error relative to the values divided by the largest deviation.
    """
    # Arrange
    values = SAMPLES[name]
    expected = exact_cumulants(values, order)[-1]
    center = sum(map(Fraction, values)) / len(values)
    largest = max(abs(Fraction(x) - center) for x in values)
    peak = max(abs(Fraction(x)) for x in values)

    # Act
    result = cumulant(values, order)

    # Assert
    roundings = len(values) + 20
    if order == 1:
        tolerance = Fraction(roundings * UNIT_ROUNDOFF) * peak
    else:
        shift = float(peak / largest) if largest else 0
        factor = (roundings + 4 * order * shift) * UNIT_ROUNDOFF * math.factorial(order)
        tolerance = Fraction(factor) * largest**order
    assert isinstance(result, float)
    assert abs(Fraction(result) - expected) <= tolerance


def test_cumulants_of_a_fair_coin() -> None:
    """Compare with the series of ``log(cosh(t))``, whose coefficients are known."""
    # Act
    result = [cumulant([-1, 1], order) for order in range(1, 9)]

    # Assert
    assert result == [0, 1, 0, -2, 0, 16, 0, -272]


@pytest.mark.parametrize("order", range(1, 7))
def test_cumulants_of_independent_sums_add_up(order: int) -> None:
    # Arrange: all pairs of values represent independent variables.
    first, second = [0.0, 1.0, 5.0], [2.0, 2.0, 3.0, 9.0]
    sums = [x + y for x in first for y in second]

    # Act & Assert
    expected = cumulant(first, order) + cumulant(second, order)
    assert cumulant(sums, order) == pytest.approx(expected, rel=1e-12, abs=1e-9)


@pytest.mark.parametrize("name", SAMPLES)
@pytest.mark.parametrize("level", [1e-9, 0.1, 0.5, 0.8, 1 - 1e-9])
def test_expectile_matches_exact_reference(name: str, level: float) -> None:
    # Arrange
    values = SAMPLES[name]

    # Act
    result = expectile(values, level)

    # Assert: the result is a weighted mean, so its error is bounded by the
    # number of roundings in two sums, relative to the largest value.
    tolerance = Fraction((len(values) + 10) * UNIT_ROUNDOFF) * max(abs(Fraction(x)) for x in values)
    assert isinstance(result, float)
    assert abs(Fraction(result) - exact_expectile(values, level)) <= tolerance


def test_expectile_generalizes_the_mean() -> None:
    # Arrange
    values = SAMPLES["skewed"]

    # Act
    results = [expectile(values, level) for level in (0.001, 0.3, 0.5, 0.7, 0.999)]

    # Assert
    assert results[2] == pytest.approx(mean(values), rel=1e-14)
    assert min(values) < results[0] < results[1] < results[2] < results[3] < results[4]
    assert results[4] < max(values)


def reference_density(sample: list[list[float]], point: list[float], factor: float) -> float:
    """Average the normal densities with loops, for one or two variables."""
    n, d = len(sample), len(sample[0])
    centers = [math.fsum(row[j] for row in sample) / n for j in range(d)]
    h = [
        [
            factor**2
            * math.fsum((r[j] - centers[j]) * (r[k] - centers[k]) for r in sample)
            / (n - 1)
            for k in range(d)
        ]
        for j in range(d)
    ]
    if d == 1:
        determinant, inverse = h[0][0], [[1 / h[0][0]]]
    else:
        determinant = h[0][0] * h[1][1] - h[0][1] ** 2
        inverse = [
            [h[1][1] / determinant, -h[0][1] / determinant],
            [-h[0][1] / determinant, h[0][0] / determinant],
        ]
    total = 0.0
    for row in sample:
        step = [p - x for p, x in zip(point, row, strict=True)]
        form = sum(step[j] * inverse[j][k] * step[k] for j in range(d) for k in range(d))
        total += math.exp(-form / 2)
    return total / (n * math.sqrt((2 * math.pi) ** d * determinant))


@pytest.mark.parametrize("columns", [1, 2])
@pytest.mark.parametrize("factor", [None, 0.1, 1, 3.5])
def test_density_matches_the_definition(columns: int, factor: float | None) -> None:
    # Arrange
    generator = random.Random(columns)
    sample = [[generator.gauss(3, 2) for _ in range(columns)] for _ in range(30)]
    points = [[generator.gauss(3, 4) for _ in range(columns)] for _ in range(12)]
    scott = 30 ** (-1 / (columns + 4))
    expected = [reference_density(sample, p, factor or scott) for p in points]

    # Act
    if columns == 1:
        result = kernel_density(
            [row[0] for row in sample], [p[0] for p in points], bandwidth_factor=factor
        )
    else:
        result = kernel_density(sample, points, bandwidth_factor=factor)

    # Assert: an exponent of size e turns its relative error into e times more,
    # so far points have larger relative errors.
    assert result.dtype == np.float64
    np.testing.assert_allclose(result, expected, rtol=1e-11, atol=1e-300)


def exact_density(sample: np.ndarray, point: np.ndarray) -> float:
    """Evaluate the definition with rational numbers, for any number of variables."""
    rows = [[Fraction(float(value)) for value in row] for row in sample]
    target = [Fraction(float(value)) for value in point]
    n, d = len(rows), len(target)
    centers = [sum(column) / n for column in zip(*rows, strict=True)]
    centered = [[x - c for x, c in zip(row, centers, strict=True)] for row in rows]
    matrix = [
        [sum(row[j] * row[k] for row in centered) / (n - 1) for k in range(d)] for j in range(d)
    ]
    # Gaussian elimination turns the right-hand sides into H^-1 (point - row).
    steps = [[p - x for p, x in zip(target, row, strict=True)] for row in rows]
    table = [matrix[j] + [step[j] for step in steps] for j in range(d)]
    determinant = Fraction(1)
    for j in range(d):
        pivot = table[j][j]
        determinant *= pivot
        table[j] = [value / pivot for value in table[j]]
        for k in range(d):
            if k != j:
                table[k] = [a - table[k][j] * b for a, b in zip(table[k], table[j], strict=True)]
    factor = n ** (-1 / (d + 4))
    total = math.fsum(
        math.exp(-float(sum(step[j] * table[j][d + i] for j in range(d))) / (2 * factor**2))
        for i, step in enumerate(steps)
    )
    # The square root of a rational number, also if it exceeds the range of floats.
    exponent = (determinant.numerator.bit_length() - determinant.denominator.bit_length()) // 2
    root = math.sqrt(determinant / Fraction(4) ** exponent)
    volume = Fraction(root) * Fraction(2) ** exponent * Fraction(factor**d)
    return float(Fraction(total / (n * math.sqrt((2 * math.pi) ** d))) / volume)


@pytest.mark.parametrize("difference", [1e-3, 1e-5, 1e-7])
def test_density_of_strongly_related_variables(difference: float) -> None:
    # Arrange
    generator = random.Random(4)
    first = np.array([generator.gauss(0, 1) for _ in range(30)])
    second = np.array([generator.gauss(0, 1) for _ in range(30)])
    sample = np.column_stack([first, first + difference * second])

    # Act
    result = kernel_density(sample, sample[:4])

    # Assert: rounding errors grow with the inverse of the difference.
    expected = [exact_density(sample, point) for point in sample[:4]]
    np.testing.assert_allclose(result, expected, rtol=1e-14 / difference)


def test_density_of_one_quantity_in_two_units() -> None:
    # Arrange: times in seconds and in whole milliseconds differ only by rounding.
    seconds = 1.7e9 + np.arange(30) * 1.37
    sample = np.column_stack([seconds, np.round(seconds * 1000)])

    # Act
    result = kernel_density(sample, sample[:3])

    # Assert
    expected = [exact_density(sample, point) for point in sample[:3]]
    np.testing.assert_allclose(result, expected, rtol=1e-5)


@pytest.mark.parametrize(
    "units",
    [
        (1e200, 1e200, 1e-200, 1e-200),
        (1e-200, 1e-200, 1e200, 1e200),
        (1e200, 1e-200, 1e200, 1e-200),
    ],
)
def test_density_does_not_depend_on_the_order_of_extreme_units(units: tuple[float, ...]) -> None:
    # Arrange
    generator = random.Random(2)
    sample = np.array([[generator.gauss(0, 1) for _ in range(4)] for _ in range(20)])

    # Act
    result = kernel_density(sample * units, sample[:2] * units)

    # Assert: the product of the units is 1.
    np.testing.assert_allclose(result, kernel_density(sample, sample[:2]), rtol=1e-11)
    np.testing.assert_allclose(result, [exact_density(sample, p) for p in sample[:2]], rtol=1e-11)


def test_density_integrates_to_one() -> None:
    # Arrange
    line = np.linspace(-40, 50, 9001)
    grid = np.linspace(-15, 15, 301)
    plane = np.stack(np.meshgrid(grid, grid), axis=-1).reshape(-1, 2)

    # Act
    in_one = kernel_density([1, 2, 4, 9], line).sum() * 0.01
    in_two = kernel_density([[0, 0], [1, 2], [2, 1], [-1, 1]], plane).sum() * 0.1**2

    # Assert: the sums over a regular grid converge very fast for these smooth
    # functions, and the parts outside are negligible.
    assert in_one == pytest.approx(1, abs=1e-10)
    assert in_two == pytest.approx(1, abs=1e-10)


@pytest.mark.parametrize("scale", [1e-200, 1e-9, 1e9, 1e200])
def test_density_follows_the_units(scale: float) -> None:
    # Arrange
    values = np.array([1.0, 2.0, 4.0, 4.5])
    points = np.array([0.0, 2.5, 7.0])
    table = np.column_stack([values, values**2])

    # Act
    result = kernel_density(values * scale, points * scale)
    both = kernel_density(table * [scale, 1 / scale], [[2 * scale, 5 / scale]])

    # Assert
    np.testing.assert_allclose(result * scale, kernel_density(values, points), rtol=1e-12)
    np.testing.assert_allclose(both, kernel_density(table, [[2, 5]]), rtol=1e-12)


def test_density_at_a_point_whose_distance_from_the_mean_overflows() -> None:
    # Arrange: 1.7e308 minus the mean, -0.4e308, exceeds double precision.
    values, points = [-1.7, 1.3, -0.8], [1.7]

    # Act
    result = kernel_density([1e308 * x for x in values], [1e308 * x for x in points])

    # Assert: the density in the usual unit, about 0.118, divided by 1e308. The result is
    # a subnormal number, which has fewer digits.
    np.testing.assert_allclose(
        result, kernel_density(values, points) / 1e154 / 1e154, rtol=1e-12, atol=1e-322
    )


def test_density_far_from_the_values_is_zero(recwarn: pytest.WarningsRecorder) -> None:
    # Act
    result = kernel_density([1, 2, 4], [1e4, -1.7e308, 1.7e308])
    farther = kernel_density([1e-10, 2e-10, 4e-10], [1.7e308, -1.7e308])
    empty = kernel_density([1, 2, 4], [])

    # Assert
    np.testing.assert_array_equal(result, [0, 0, 0])
    np.testing.assert_array_equal(farther, [0, 0])
    np.testing.assert_array_equal(empty, np.empty(0), strict=True)
    assert len(recwarn) == 0


@pytest.mark.parametrize(
    ("values", "points", "message"),
    [
        ([1.0, math.nan], [1.0], "finite"),
        ([1.0, math.inf], [1.0], "finite"),
        ([1.0, 2.0], [math.nan], "finite"),
        ([], [1.0], "at least one observation"),
        (np.empty((3, 0)), np.empty((1, 0)), "at least one observation"),
        ([5.0], [1.0], "vary in every direction"),
        ([0.1, 0.1, 0.1], [1.0], "vary in every direction"),
        ([[1, 3], [2, 6], [4, 12]], [[1, 2]], "vary in every direction"),
        ([[1, 3], [2, 5]], [[1, 2]], "vary in every direction"),
        ([1.0, 2.0], [[1.0]], "1 dimension,"),
        ([1.0, 2.0], 1.5, "1 dimension,"),
        ([[1, 3], [2, 5], [4, 4]], [[1, 2, 3]], "2 columns"),
    ],
)
def test_unsuitable_density_input_raises(values: Any, points: Any, message: str) -> None:
    # Act & Assert
    with pytest.raises((ValueError, TypeError), match=message):
        kernel_density(values, points)


@pytest.mark.parametrize("factor", [0, -1, math.nan, math.inf])
def test_unsuitable_bandwidth_raises(factor: float) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="bandwidth_factor"):
        kernel_density([1, 2], [1], bandwidth_factor=factor)


@pytest.mark.parametrize("factor", [1e155, 1e300])
def test_huge_bandwidth_raises_a_helpful_error(factor: float) -> None:
    with pytest.raises(OverflowError, match="bandwidth_factor"):
        kernel_density([1, 2, 4], [2], bandwidth_factor=factor)


def test_tiny_bandwidth_gives_the_peak_of_one_kernel() -> None:
    # The value at an observation is 1/3 of the peak of its normal density.
    result = kernel_density([1, 2, 4], [2], bandwidth_factor=1e-170)
    peak = 1 / (1e-170 * math.sqrt(7 / 3) * math.sqrt(2 * math.pi))
    np.testing.assert_allclose(result, peak / 3, rtol=1e-14)


def test_density_overflow_raises() -> None:
    # Act & Assert
    with pytest.raises(OverflowError, match="density"):
        kernel_density([0.0, 1e-310], [0.0])


@pytest.mark.parametrize("level", [0, 1, -0.1, 1.5, math.nan])
def test_unsuitable_level_raises(level: float) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="level"):
        expectile([1, 2], level)


@pytest.mark.parametrize(("order", "error"), [(0, ValueError), (-1, ValueError), (2.0, TypeError)])
def test_unsuitable_order_raises(order: Any, error: type[Exception]) -> None:
    # Act & Assert
    with pytest.raises(error, match="order"):
        cumulant([1, 2], order)


def test_special_values_affect_only_their_own_sample(recwarn: pytest.WarningsRecorder) -> None:
    # Arrange
    inf, nan = math.inf, math.nan
    table = [[1.0, 2.0, 9.0], [1.0, nan, 9.0], [1.0, inf, 9.0], [-inf, 1.0, 2.0], [-inf, inf, 1.0]]

    # Act
    with np.errstate(all="raise"):
        expectiles = expectile(table, 0.8, axis=1)
        first = cumulant(table, 1, axis=1)
        third = cumulant(table, 3, axis=1)

    # Assert
    np.testing.assert_array_equal(expectiles[1:], [nan, inf, -inf, nan])
    np.testing.assert_array_equal(first[1:], [nan, inf, -inf, nan])
    np.testing.assert_array_equal(third[1:], [nan] * 4)
    assert expectiles[0] == expectile(table[0], 0.8)
    assert third[0] == pytest.approx(cumulant(table[0], 3))
    assert len(recwarn) == 0


def test_extreme_magnitudes(recwarn: pytest.WarningsRecorder) -> None:
    # Act & Assert
    assert expectile([1.7e308, 1.7e308, -1.7e308], 0.5) == pytest.approx(1.7e308 / 3)
    assert expectile([5e-324, 5e-324], 0.7) == 5e-324
    assert expectile([1.7e308, 1.7e308, -math.inf], 0.7) == -math.inf
    assert cumulant([-1e155, 1e155], 3) == 0
    assert cumulant([-1e150, 1e150], 2) == pytest.approx(1e300)
    # The square of the largest deviation overflows, but the variance does not.
    assert cumulant([1.5e155] + [0.0] * 9999, 2) == pytest.approx(2.25e306, rel=1e-3)
    assert cumulant([0.1] * 3, 4) == 0
    with np.errstate(under="raise"):
        assert cumulant([5e-324, 0], 1) == 0
    with pytest.raises(OverflowError):
        cumulant([-1e160, 1e160], 2)
    with pytest.raises(OverflowError):
        cumulant([1.6e308, 1.6e308], 1)
    assert len(recwarn) == 0


@pytest.mark.parametrize("axis", [0, 1, 2, -1])
def test_axis_matches_separate_samples(reduction: Callable[..., Any], axis: int) -> None:
    # Arrange
    values = np.random.default_rng(3).normal(size=(3, 4, 5))
    expected = np.apply_along_axis(reduction, axis, values)

    # Act
    result = reduction(values, axis=axis)

    # Assert
    np.testing.assert_allclose(result, expected, rtol=0, atol=1e-13)
    assert result.shape == expected.shape
    assert isinstance(reduction(values), float)
    assert isinstance(reduction(values[0, 0], axis=0), float)


@pytest.mark.parametrize("values", [[], np.empty((0, 3)), [[], []]])
def test_empty_samples_raise(reduction: Callable[..., Any], values: Any) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="at least one value"):
        reduction(values)


@pytest.mark.parametrize(
    "values",
    [
        3.0,
        None,
        ["1", "2"],
        [1.0, None],
        [1j, 2.0],
        np.array([1, 2], dtype=object),
        np.ma.array([1.0, 2.0], mask=[False, True]),
        [[1.0, 2.0], np.ma.array([1.0, 999.0], mask=[False, True])],
        np.array([1, 3], dtype="timedelta64[ns]"),
    ],
    ids=repr,
)
def test_unsupported_values_raise_type_error(method: Callable[..., Any], values: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError):
        method(values)


def test_unsupported_parameters_raise_type_error() -> None:
    # Act & Assert
    for bad in ("0.5", None, True, 1j, [0.5]):
        with pytest.raises(TypeError, match="level"):
            expectile([1, 2], bad)  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="bandwidth_factor"):
        kernel_density([1, 2], [1], bandwidth_factor="scott")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        kernel_density([1, 2], ["1"])


def test_other_invalid_arguments_raise(method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="inhomogeneous"):
        method([[1.0], [2.0, 3.0]])
    with pytest.raises(OverflowError):
        method([10**400, 1])
    with pytest.raises(UnknownBackendError, match="available backends"):
        method([1.0, 2.0], backend="native")


def test_density_rejects_more_dimensions() -> None:
    # Act & Assert
    with pytest.raises(UnsupportedCapabilityError, match="dimension"):
        kernel_density(np.ones((2, 2, 2)), np.ones((2, 2, 2)))


@pytest.mark.parametrize("identifier", ALL)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    (backend,) = get_method(identifier).backends
    expected = ALL[identifier]([0, 1, 1, 0, 1])

    # Act & Assert
    for dtype in backend.capabilities.dtypes:
        result = ALL[identifier](np.array([0, 1, 1, 0, 1], dtype=dtype), backend=backend.name)
        np.testing.assert_array_equal(result, expected)


def test_input_is_not_modified(method: Callable[..., Any]) -> None:
    # Arrange
    values = np.array([[3.0, 1.0], [9.0, 7.0], [2.0, 8.0]])
    original = values.copy()
    values.flags.writeable = False

    # Act
    method(values)

    # Assert
    np.testing.assert_array_equal(values, original)


def make_table(dtype: str, strided: bool, n: int) -> tuple[np.ndarray]:
    """Build a table with ``n`` columns that repeat five different ones."""
    step = 2 if strided else 1
    columns = np.array([[1, 5, 2], [7, 7, 3], [4, 9, 9], [0, 1, 8], [6, 2, 2]]).T
    table = columns[:, np.arange(n * step) % 5].astype(dtype)
    return (table[:, ::step],)


@pytest.mark.parametrize("dtype", ["float64", "float32", "int64"])
@pytest.mark.parametrize("strided", [False, True])
def test_cumulant_is_vectorized(dtype: str, strided: bool) -> None:
    # Arrange
    def reference(values: np.ndarray) -> np.ndarray:
        return np.array([float(exact_cumulants(row, 3)[-1]) for row in values.T.tolist()])

    # Act & Assert
    assert_vectorized(
        lambda values: cumulant(values, 3, axis=0),
        lambda n: make_table(dtype, strided, n),
        reference=reference,
    )


@pytest.mark.parametrize("dtype", ["float64", "float32", "int64"])
@pytest.mark.parametrize("strided", [False, True])
def test_expectile_is_vectorized(dtype: str, strided: bool) -> None:
    # Arrange: SciPy solves in steps, and their number depends on the values. The
    # tables of all sizes repeat the same columns, so the number stays the same.
    def reference(values: np.ndarray) -> np.ndarray:
        return np.array([float(exact_expectile(row, 0.8)) for row in values.T.tolist()])

    # Act & Assert
    assert_vectorized(
        lambda values: expectile(values, 0.8, axis=0),
        lambda n: make_table(dtype, strided, n),
        reference=reference,
    )


def test_density_is_vectorized() -> None:
    # Arrange
    sample = [1.0, 2.0, 4.0]

    def reference(points: np.ndarray) -> np.ndarray:
        factor = 3 ** (-1 / 5)
        rows = [[x] for x in sample]
        return np.array([reference_density(rows, [p], factor) for p in points.tolist()])

    # Act & Assert
    assert_vectorized(
        lambda points: kernel_density(sample, points),
        lambda n: (np.arange(n) % 7.0,),
        reference=reference,
    )


@pytest.mark.parametrize("dtype", ["int64", "Int64"])
def test_pandas_series_are_accepted(method: Callable[..., Any], dtype: str) -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    series = pd.Series([0, 1, 5], dtype=dtype, index=["x", "y", "z"])
    missing = pd.DataFrame({"a": [1.0, 2.0], "b": pd.Series([1, None], dtype="Int64")})

    # Act
    result = method(series)

    # Assert
    np.testing.assert_array_equal(result, method([0, 1, 5]))
    with pytest.raises((TypeError, ValueError)):
        method(missing)


def test_missing_scipy_gives_an_actionable_error(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: None makes the import fail as if SciPy were not installed.
    monkeypatch.setitem(sys.modules, "scipy", None)

    # Act & Assert
    for identifier in ("statistics.expectile", "statistics.kernel_density"):
        with pytest.raises(BackendUnavailableError, match=r"axilentra\[scipy\]") as caught:
            ALL[identifier]([1.0, 2.0])
        assert isinstance(caught.value.__cause__, ModuleNotFoundError)
    assert cumulant([1, 3], 2) == 1


def test_scipy_is_imported_only_when_needed() -> None:
    # Arrange: a new process, because this one has imported SciPy.
    code = (
        "import sys; from axilentra.registry import list_methods; "
        "from axilentra.statistics import cumulant, expectile; "
        "list_methods(); cumulant([1, 2], 3); assert 'scipy' not in sys.modules; "
        "expectile([1, 2], 0.5); assert 'scipy' in sys.modules"
    )

    # Act & Assert
    subprocess.run([sys.executable, "-c", code], check=True)


def test_catalog_alias_belongs_to_one_method() -> None:
    # Act
    owners = [method.id for method in list_methods() if "C0301" in method.catalog_ids]

    # Assert
    assert owners == ["statistics.kernel_density"]
    assert "C0303" in get_method(owners[0]).catalog_ids
