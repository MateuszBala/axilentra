"""Contract and reference tests of the expansions of a density.

The references follow the published definitions with rational numbers or high precision,
without the recursions of the code under test.
"""

import math
from collections.abc import Callable, Iterator
from decimal import Decimal, localcontext
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from axilentra.errors import UnknownBackendError, UnsupportedCapabilityError
from axilentra.probability import (
    edgeworth_expansion,
    gauss_hermite_series,
    gram_charlier_expansion,
)
from axilentra.registry import get_method
from axilentra.statistics import cumulant, moment_cumulant_conversion
from axilentra.vectorization_checks import assert_vectorized

pytestmark = pytest.mark.consistency

EXPANSIONS: dict[str, Callable[..., Any]] = {
    "edgeworth": edgeworth_expansion,
    "gram_charlier": gram_charlier_expansion,
}
# Cumulants of a sum of four waiting times with the mean 1. The standard deviation is 2,
# so that the normalized cumulants are rational numbers.
WAITING = [4, 4, 8, 24, 96, 480]


@pytest.fixture(params=EXPANSIONS.values(), ids=EXPANSIONS.keys())
def expansion(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def evaluate_from_cumulants(function: Callable[..., Any]) -> Callable[..., Any]:
    """Fix the cumulants, so that all methods have the points as the first argument."""

    def evaluate(points: Any, **options: Any) -> Any:
        return function(points, WAITING, **options)

    return evaluate


def evaluate_series(points: Any, **options: Any) -> Any:
    """Fix the values and the degree of the Gauss-Hermite series."""
    return gauss_hermite_series([1, 2, 4, 4], points, 3, **options)


METHODS: dict[str, Callable[..., Any]] = {
    "probability.edgeworth_expansion": evaluate_from_cumulants(edgeworth_expansion),
    "probability.gram_charlier_expansion": evaluate_from_cumulants(gram_charlier_expansion),
    "probability.gauss_hermite_series": evaluate_series,
}


@pytest.fixture(params=METHODS.values(), ids=METHODS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def hermite(degree: int, z: Fraction) -> Fraction:
    """Evaluate the Hermite polynomial for the weight exp(-z^2/2) from its explicit sum."""
    total = Fraction(0)
    for k in range(degree // 2 + 1):
        count = math.factorial(degree) // (math.factorial(k) * math.factorial(degree - 2 * k))
        total += Fraction((-1) ** k * count, 2**k) * z ** (degree - 2 * k)
    return total


def partitions(total: int, part: int = 1) -> Iterator[dict[int, int]]:
    """Yield how often each part occurs, for all sums of ``part`` or more that give the total."""
    if total == 0:
        yield {}
        return
    if part > total:
        return
    for count in range(total // part + 1):
        for rest in partitions(total - part * count, part + 1):
            yield ({part: count} if count else {}) | rest


def edgeworth_factor(normalized: dict[int, Fraction], last: int, z: Fraction) -> Fraction:
    """Sum equation (43) of Blinnikov and Moessner (1998) for ``last`` cumulants."""
    total = Fraction(1)
    for number in range(1, last - 1):
        for counts in partitions(number):
            term = hermite(number + 2 * sum(counts.values()), z)
            for part, count in counts.items():
                term *= (normalized[part + 2] / math.factorial(part + 2)) ** count
                term /= math.factorial(count)
            total += term
    return total


def gram_charlier_factor(normalized: dict[int, Fraction], last: int, z: Fraction) -> Fraction:
    """Sum the polynomials with their averages, computed from the moments."""
    cumulants = {1: Fraction(0), 2: Fraction(1)} | normalized
    moments = [Fraction(1)]
    for n in range(1, last + 1):
        moments.append(
            sum(
                (math.comb(n - 1, k - 1) * cumulants[k] * moments[n - k] for k in range(1, n + 1)),
                Fraction(0),
            )
        )
    total = Fraction(0)
    for n in range(last + 1):
        average = Fraction(0)
        for k in range(n // 2 + 1):
            count = math.factorial(n) // (math.factorial(k) * math.factorial(n - 2 * k))
            average += Fraction((-1) ** k * count, 2**k) * moments[n - 2 * k]
        total += average * hermite(n, z) / math.factorial(n)
    return total


FACTORS = {"edgeworth": edgeworth_factor, "gram_charlier": gram_charlier_factor}


@pytest.mark.parametrize("name", EXPANSIONS)
@pytest.mark.parametrize("last", [2, 3, 4, 5, 6])
@pytest.mark.parametrize("normalized", [(1, 1.5, 3, 7.5), (-0.5, 0.25, 1, -2), (0, 5, 0, -5)])
def test_expansion_matches_the_definition(
    name: str, last: int, normalized: tuple[float, ...]
) -> None:
    # Arrange: the mean is 3 and the standard deviation 2.
    distances = [Fraction(z, 4) for z in range(-32, 33, 3)]
    exact = {order: Fraction(value) for order, value in enumerate(normalized, start=3)}
    cumulants = [3.0, 4.0] + [value * 2.0**order for order, value in enumerate(normalized, 3)]
    expected = [
        float(FACTORS[name](exact, last, z))
        * math.exp(-(float(z) ** 2) / 2)
        / math.sqrt(8 * math.pi)
        for z in distances
    ]

    # Act
    result = EXPANSIONS[name]([float(3 + 2 * z) for z in distances], cumulants[:last])

    # Assert: independent trials used at most 7 % of this tolerance.
    assert result.dtype == np.float64
    np.testing.assert_allclose(result, expected, rtol=1e-13, atol=5e-15)


@pytest.mark.parametrize(
    ("name", "last", "center", "side"),
    [
        ("edgeworth", 3, Fraction(1), Fraction(2, 3)),
        ("edgeworth", 4, Fraction(47, 48), Fraction(55, 72)),
        ("edgeworth", 6, Fraction(4513, 4608), Fraction(115337, 155520)),
        ("gram_charlier", 3, Fraction(1), Fraction(2, 3)),
        ("gram_charlier", 4, Fraction(19, 16), Fraction(13, 24)),
        ("gram_charlier", 6, Fraction(79, 96), Fraction(389, 360)),
    ],
)
def test_expansion_by_hand(name: str, last: int, center: Fraction, side: Fraction) -> None:
    # Arrange: factors of the normal density at the mean and one deviation above it.
    peak = 1 / math.sqrt(8 * math.pi)

    # Act
    result = EXPANSIONS[name]([4, 6], WAITING[:last])

    # Assert
    np.testing.assert_allclose(
        result, [float(center) * peak, float(side) * peak * math.exp(-0.5)], rtol=1e-14
    )


def gamma_cumulants(shape: float, scale: int, count: int) -> list[float]:
    return [shape * scale**order * math.factorial(order - 1) for order in range(1, count + 1)]


@pytest.mark.parametrize(
    ("name", "shape", "scale", "count", "points", "expected", "error"),
    [
        (
            "edgeworth", 4, 1, 14, [4, 6, 10],
            [0.1953668083117393, 0.08923556806040665, 0.01023837164067624], 4.4e-9,
        ),
        (
            "edgeworth", 4, 1, 19, [4, 6, 10],
            [0.1953668153638058, 0.08923506989686737, -0.001362503854478018], 2.9e-5,
        ),
        ("edgeworth", 2.5, 2, 14, [5, 8], [0.1220414234151252, 0.05511752241590840], 7e-8),
        ("gram_charlier", 2.5, 2, 12, [5, 8], [6.320512849454131, -4.547414897091323], 2.8e-12),
        ("gram_charlier", 2.5, 2, 20, [5, 8], [18395.60199415694, -1445.106869341926], 1.2e-8),
        ("gram_charlier", 2.5, 2, 27, [5, 8], [-19836302.80772970, 49507868.22095583], 5.6e-5),
    ],
)  # fmt: skip
def test_many_cumulants_stay_within_the_estimated_error(
    name: str,
    shape: float,
    scale: int,
    count: int,
    points: list[float],
    expected: list[float],
    error: float,
) -> None:
    # Arrange: the references were computed with 200 digits.
    cumulants = gamma_cumulants(shape, scale, count)
    peak = 1 / math.sqrt(2 * math.pi * cumulants[1])

    # Act
    result = EXPANSIONS[name](points, cumulants)

    # Assert
    np.testing.assert_allclose(result, expected, rtol=1e-13, atol=error * peak)


@pytest.mark.parametrize(
    ("name", "shape", "scale", "largest"), [("edgeworth", 4, 1, 19), ("gram_charlier", 2.5, 2, 27)]
)
def test_too_many_cumulants_raise(name: str, shape: float, scale: int, largest: int) -> None:
    # Act & Assert: one cumulant fewer is accepted.
    EXPANSIONS[name]([4], gamma_cumulants(shape, scale, largest))
    with pytest.raises(ValueError, match="give fewer cumulants"):
        EXPANSIONS[name]([4], gamma_cumulants(shape, scale, largest + 1))


@pytest.mark.parametrize("largest", [1e26, -1e26])
def test_rounding_check_does_not_depend_on_the_points(largest: float) -> None:
    # Arrange: at this root of a polynomial, the terms look small, but not their error.
    cumulants = [0.0, 1.0] + [0.0] * 17 + [largest]

    # Act & Assert
    for points in ([7.619], [0.0], []):
        with pytest.raises(ValueError, match="rounding errors"):
            gram_charlier_expansion(points, cumulants)


@pytest.mark.parametrize("last", [2, 3, 4, 5, 6])
def test_expansion_keeps_the_integral_and_the_moments(
    expansion: Callable[..., Any], last: int
) -> None:
    # Arrange: the trapezoidal rule is exact in double precision for such functions.
    points = np.linspace(-46, 54, 4001)

    # Act
    density = expansion(points, WAITING[:last]) * (points[1] - points[0])

    # Assert
    assert density.sum() == pytest.approx(1, abs=1e-12)
    moments = [float((points**order * density).sum()) for order in range(1, last + 1)]
    np.testing.assert_allclose(
        moments, moment_cumulant_conversion(WAITING[:last], "moments"), rtol=1e-11
    )


def test_two_cumulants_give_the_normal_density(expansion: Callable[..., Any]) -> None:
    # Act
    result = expansion([-1, 1, 3], [1, 4])

    # Assert: further cumulants of a normal distribution are 0 and change nothing.
    side = math.exp(-0.5) / math.sqrt(8 * math.pi)
    np.testing.assert_allclose(result, [side, 1 / math.sqrt(8 * math.pi), side], rtol=1e-15)
    np.testing.assert_array_equal(expansion([-1, 1, 3], [1, 4, 0, 0, 0]), result)


def test_expansions_agree_until_the_square_of_the_skewness() -> None:
    # Arrange
    points = np.linspace(-4, 12, 9)

    # Act & Assert
    np.testing.assert_array_equal(
        edgeworth_expansion(points, WAITING[:3]), gram_charlier_expansion(points, WAITING[:3])
    )
    symmetric = [4, 4, 0, 24, 0]
    np.testing.assert_allclose(
        edgeworth_expansion(points, symmetric),
        gram_charlier_expansion(points, symmetric),
        rtol=1e-14,
    )
    assert edgeworth_expansion([4], WAITING[:4]) != gram_charlier_expansion([4], WAITING[:4])


def test_expansion_can_be_negative() -> None:
    # Act & Assert
    assert edgeworth_expansion([-0.5], WAITING[:4])[0] == pytest.approx(-0.00737, abs=5e-6)


@pytest.mark.parametrize("unit", [-1.0, 2.0**-60, 2.0**60, 1e-50, 1e50])
def test_expansion_follows_the_units(expansion: Callable[..., Any], unit: float) -> None:
    # Arrange
    points = np.linspace(-4, 12, 9)
    cumulants = [value * unit**order for order, value in enumerate(WAITING, start=1)]

    # Act
    result = expansion(points * unit, cumulants)

    # Assert: a negative unit also changes the sign of the odd cumulants.
    np.testing.assert_allclose(result * abs(unit), expansion(points, WAITING), rtol=1e-12)


def test_normalized_cumulants_of_subnormal_numbers_keep_their_digits() -> None:
    # Arrange: the third cumulant is the smallest positive number, the normalized one 3.6.
    variance, third = 1.243970676296805e-216, 5e-324
    with localcontext() as context:
        context.prec = 50
        exact = Decimal(third) / Decimal(variance) ** Decimal("1.5")
    deviation = math.sqrt(variance)

    # Act: He_3(1) = -2.
    result = edgeworth_expansion([deviation], [0, variance, third])

    # Assert
    expected = (1 - float(exact) / 3) * math.exp(-0.5) / math.sqrt(2 * math.pi)
    assert result[0] * deviation == pytest.approx(expected, rel=1e-13)


def test_tails_reach_the_smallest_numbers(
    expansion: Callable[..., Any], recwarn: pytest.WarningsRecorder
) -> None:
    # Act & Assert: exp(-45^2 / 2) is 0 in double precision, but not the density.
    with localcontext() as context:
        context.prec = 40
        exact = (Decimal(-1012.5).exp() * Decimal(10) ** 150) / Decimal(2 * math.pi).sqrt()
    result = expansion([4.5e-149], [0, 1e-300])[0]
    assert result == pytest.approx(float(exact), rel=1e-12, abs=0)
    # For the second list, the polynomial is negative at the mean, which stands for far points.
    for cumulants in (WAITING, [0, 1, 0, -30]):
        far = expansion([1e10, -1.7e308, 1.7e308], cumulants)
        assert far.tolist() == [0, 0, 0]
        assert not np.signbit(far).any()
    assert not recwarn.list


@pytest.mark.parametrize(
    ("cumulants", "error", "message"),
    [
        ([], ValueError, "at least the mean and the variance"),
        ([1], ValueError, "at least the mean and the variance"),
        ([0, 1] + [0] * 89, ValueError, "at most 90 numbers, not 91.*not the data"),
        ([0, 1, 1e13], ValueError, "one is too large for the variance"),
        ([1, 0], ValueError, "positive"),
        ([1, -1], ValueError, "positive"),
        ([1, 1, math.nan], ValueError, "cumulants"),
        ([math.inf, 1], ValueError, "cumulants"),
        ([0, 1e-300, 1], OverflowError, "normalized cumulant"),
        ([0, 1, 1e200, 0, 0, 0], OverflowError, "coefficient"),
        ([0, 10**400], OverflowError, "too large"),
        ([[0, 1]], UnsupportedCapabilityError, "cumulants must have one dimension"),
        (3, TypeError, "cumulants"),
        ([0, "1"], TypeError, "real numbers"),
        ([0, 1j], TypeError, "real numbers"),
    ],
)
def test_unsuitable_cumulants_raise(
    expansion: Callable[..., Any], cumulants: Any, error: type[Exception], message: str
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        expansion([0.0], cumulants)


def exact_gram_charlier(normalized: dict[int, float], last: int, z: int) -> float:
    """Sum the expansion relative to the peak of the normal density with 80 digits."""
    with localcontext() as context:
        context.prec, context.Emin, context.Emax = 80, -(10**6), 10**6
        terms = {k: Decimal(value) / math.factorial(k) for k, value in normalized.items()}
        coefficients = [Decimal(1)]
        for n in range(1, last + 1):
            parts = (k * x * coefficients[n - k] for k, x in terms.items() if k <= n)
            coefficients.append(sum(parts, Decimal(0)) / n)
        previous, current, total = Decimal(1), Decimal(z), Decimal(1)
        for n in range(1, last + 1):
            total += coefficients[n] * current
            previous, current = current, z * current - n * previous
        return float(total * (Decimal(-z * z) / 2).exp())


@pytest.mark.parametrize("sign", [1, -1])
@pytest.mark.parametrize(
    ("name", "order", "value"),
    [
        ("edgeworth", 3, 0.2),
        ("edgeworth", 40, 1e20),
        ("edgeworth", 90, 1e76),
        ("gram_charlier", 3, 0.6),
        ("gram_charlier", 40, 1e20),
        ("gram_charlier", 90, 1e76),
    ],
)
def test_largest_number_of_cumulants_is_accurate(
    name: str, order: int, value: float, sign: int
) -> None:
    # Arrange: with a single cumulant after the variance, the terms of the Edgeworth
    # expansion have the degrees order, 2 * order, and so on.
    cumulants = [0.0, 1.0] + [0.0] * 88
    cumulants[order - 1] = sign * value
    last = order * (88 // (order - 2)) if name == "edgeworth" else 90
    points = [0, 2, 9]
    expected = [exact_gram_charlier({order: sign * value}, last, z) for z in points]

    # Act
    result = EXPANSIONS[name](points, cumulants) * math.sqrt(2 * math.pi)

    # Assert: the terms matter, and the error stays below the documented limit.
    assert max(abs(x - math.exp(-z * z / 2)) for x, z in zip(expected, points, strict=True)) > 1e-3
    np.testing.assert_allclose(result, expected, rtol=1e-12, atol=1e-4)


@pytest.mark.parametrize(
    ("name", "order", "value"),
    [
        ("edgeworth", 3, 0.3),
        ("edgeworth", 90, 1e85),
        ("gram_charlier", 3, 1.2),
        ("gram_charlier", 90, 1e85),
    ],
)
def test_rounding_errors_of_high_degrees_raise(name: str, order: int, value: float) -> None:
    # Arrange: without the check, the error would be 0.2 to 1.7 times the peak.
    cumulants = [0.0, 1.0] + [0.0] * 88
    cumulants[order - 1] = value

    # Act & Assert
    with pytest.raises(ValueError, match="rounding errors"):
        EXPANSIONS[name]([0], cumulants)


def reference_series(values: list[float], point: float, degree: int) -> float:
    """Sum the series with 60 digits and the explicit sums of the Hermite polynomials."""
    with localcontext() as context:
        context.prec = 60
        pi = Decimal("3.14159265358979323846264338327950288419716939937510582097494")
        sample = [Decimal(x) for x in values]
        mean = sum(sample) / len(sample)
        deviation = (sum((x - mean) ** 2 for x in sample) / len(sample)).sqrt()

        def function(n: int, z: Decimal) -> Decimal:
            total = sum(
                (
                    Decimal((-1) ** k * math.factorial(n))
                    / (math.factorial(k) * math.factorial(n - 2 * k))
                    * (2 * z) ** (n - 2 * k)
                    for k in range((n - 1) // 2 + 1)
                ),
                Decimal(0),
            )
            if n % 2 == 0:
                total += Decimal((-1) ** (n // 2) * math.factorial(n)) / math.factorial(n // 2)
            size = (2**n * math.factorial(n) * pi.sqrt()).sqrt()
            return total * (-z * z / 2).exp() / size

        z = (Decimal(point) - mean) / deviation
        standardized = [(x - mean) / deviation for x in sample]
        total = sum(
            (
                sum(function(n, x) for x in standardized) / len(sample) * function(n, z)
                for n in range(degree + 1)
            ),
            Decimal(0),
        )
        return float(total / deviation)


@pytest.mark.parametrize("degree", [0, 1, 2, 5, 12, 40])
def test_series_matches_the_definition(degree: int) -> None:
    # Arrange
    values = [1.0, 2.5, 2.5, 4.0, 9.0]
    points = [-3.0, 1.0, 3.8, 6.5, 12.0]

    # Act
    result = gauss_hermite_series(values, points, degree)

    # Assert
    assert result.dtype == np.float64
    expected = [reference_series(values, point, degree) for point in points]
    np.testing.assert_allclose(result, expected, rtol=1e-13, atol=1e-14)


def test_series_by_hand() -> None:
    # Arrange: the values are already standardized.
    size = math.sqrt(math.pi * math.e)

    # Act & Assert: odd functions have the average 0.
    for degree in (0, 1):
        assert gauss_hermite_series([-1, 1], [0], degree)[0] == pytest.approx(1 / size, rel=1e-15)
    np.testing.assert_allclose(
        gauss_hermite_series([-1, 1], [0, 1], 2),
        [1 / (2 * size), 3 / (2 * math.e * math.sqrt(math.pi))],
        rtol=1e-14,
    )


@pytest.mark.parametrize(("degree", "integral"), [(0, 1), (2, 1.5)])
def test_integral_of_the_series_is_not_one(degree: int, integral: float) -> None:
    # Act
    points = np.linspace(-20, 20, 2001)
    result = gauss_hermite_series([-1, 1], points, degree).sum() * 0.02

    # Assert
    assert result == pytest.approx(integral * math.sqrt(2 / math.e), rel=1e-12)


def test_high_degree_is_accurate() -> None:
    # Arrange: the value at 40 deviations matters only for a high degree. For 1601 values,
    # 0 repeated 1600 times and 1, the last value has the distance 40.
    values = [0.0] * 1600 + [1.0]

    # Act
    result = gauss_hermite_series(values, [1.0], 900)

    # Assert
    small, large = -1 / 40, 40.0
    functions = [exact_functions(z, 900) for z in (small, large)]
    expected = sum((1600 * a + b) / 1601 * b for a, b in zip(*functions, strict=True))
    assert result[0] == pytest.approx(expected / (40 / 1601), rel=1e-11)
    assert max(map(abs, functions[1])) > 0.1


def exact_functions(z: float, degree: int) -> list[float]:
    """Compute the Hermite functions with a recursion in high precision."""
    with localcontext() as context:
        context.prec = 60
        pi = Decimal("3.14159265358979323846264338327950288419716939937510582097494")
        point = Decimal(z)
        previous, current = Decimal(0), (-point * point / 2).exp() / pi.sqrt().sqrt()
        result = [float(current)]
        for n in range(1, degree + 1):
            previous, current = (
                current,
                (Decimal(2) / n).sqrt() * point * current - (Decimal(n - 1) / n).sqrt() * previous,
            )
            result.append(float(current))
        return result


@pytest.mark.parametrize("unit", [-1.0, 1e-300, 1e-160, 1e150, 1e306])
def test_series_follows_the_units(unit: float) -> None:
    # Arrange
    values, points = np.array([1.0, 2.5, 2.5, 4.0, 9.0]), np.array([-3.0, 1.0, 6.5, 12.0])

    # Act
    result = gauss_hermite_series(values * unit, points * unit, 8)

    # Assert: products of extreme numbers are formed in two steps.
    root = math.sqrt(abs(unit))
    np.testing.assert_allclose(
        result * root * root, gauss_hermite_series(values, points, 8), rtol=1e-12
    )


def test_series_approaches_a_density_it_can_represent() -> None:
    # Arrange: quantiles of the sum of two independent uniform variables.
    levels = (np.arange(20_000) + 0.5) / 20_000
    values = np.where(levels < 0.5, np.sqrt(2 * levels), 2 - np.sqrt(2 * (1 - levels)))
    points = np.linspace(0, 2, 41)

    # Act
    errors = [
        np.abs(gauss_hermite_series(values, points, degree) - (1 - np.abs(points - 1))).max()
        for degree in (2, 8, 40)
    ]

    # Assert
    assert errors[0] > errors[1] > errors[2]


def test_series_far_from_the_values_is_zero(recwarn: pytest.WarningsRecorder) -> None:
    # Act
    result = gauss_hermite_series([1, 2, 4], [1e10, -1.7e308, 1.7e308], 30)

    # Assert
    assert result.tolist() == [0, 0, 0]
    assert not recwarn.list


@pytest.mark.parametrize(
    ("values", "points", "error", "message"),
    [
        ([], [0], ValueError, "at least one observation"),
        ([3], [0], ValueError, "two different numbers"),
        ([0.1, 0.1, 0.1], [0], ValueError, "two different numbers"),
        ([1, math.nan], [0], ValueError, "values"),
        ([1, math.inf], [0], ValueError, "values"),
        ([1, 2], [math.nan], ValueError, "points"),
        ([1, 2], [[0]], ValueError, "one|1 dimension"),
        ([1, 2], 0, ValueError, "one|1 dimension"),
        (["1", "2"], [0], TypeError, "values"),
        ([1j, 2], [0], TypeError, "real numbers"),
        (np.ma.masked_array([1.0, 2.0], [True, False]), [0], TypeError, "values"),
        ([[1, 2]], [[0, 1]], UnsupportedCapabilityError, "one dimension, not 2: select one column"),
        ([0, 5e-324], [0], OverflowError, "density"),
        ([1e308, 1.1e308, 1.2e308], [0], OverflowError, "sum"),
    ],
)
def test_unsuitable_samples_raise(
    values: Any, points: Any, error: type[Exception], message: str
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        gauss_hermite_series(values, points, 4)


@pytest.mark.parametrize(
    ("degree", "error"),
    [(-1, ValueError), (2.0, TypeError), (True, TypeError), (None, TypeError), ("2", TypeError)],
)
def test_unsuitable_degree_raises(degree: Any, error: type[Exception]) -> None:
    # Act & Assert
    with pytest.raises(error, match="degree"):
        gauss_hermite_series([1, 2], [0], degree)


def test_expansions_and_series_agree_for_nearly_normal_data() -> None:
    # Arrange: averages of 12 uniform numbers. All methods use the divisor n.
    generator = np.random.default_rng(4)
    values = generator.random((200_000, 12)).mean(axis=1)
    cumulants = [values.mean()] + [cumulant(values, order) for order in (2, 3, 4)]
    points = np.linspace(0.3, 0.7, 9)

    # Act
    results = [
        edgeworth_expansion(points, cumulants),
        gram_charlier_expansion(points, cumulants),
        gauss_hermite_series(values, points, 4),
    ]

    # Assert: the peak is about 4.8.
    np.testing.assert_allclose(results[0], results[1], atol=0.01)
    np.testing.assert_allclose(results[0], results[2], atol=0.05)


def test_points_of_unsupported_types_raise(method: Callable[..., Any]) -> None:
    # Act & Assert
    for points in (["1"], [1j], [None], np.ma.masked_array([1.0], [True])):
        with pytest.raises(TypeError):
            method(points)
    with pytest.raises(OverflowError):
        method([10**400])
    with pytest.raises(ValueError, match="points"):
        method([math.inf])
    with pytest.raises(ValueError, match="points must have .* dimension"):
        method([[1.0]])
    with pytest.raises(UnknownBackendError, match="available backends"):
        method([1.0], backend="native")


@pytest.mark.parametrize("identifier", METHODS)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    (backend,) = get_method(identifier).backends
    expected = METHODS[identifier]([0, 1, 1])

    # Act & Assert
    for dtype in backend.capabilities.dtypes:
        result = METHODS[identifier](np.array([0, 1, 1], dtype=dtype), backend=backend.name)
        assert result.dtype == np.float64
        np.testing.assert_array_equal(result, expected)


def test_strict_floating_point_settings_have_no_effect(method: Callable[..., Any]) -> None:
    # Arrange: far points overflow or underflow in an intermediate step.
    points = [-1.7e308, 1e200, 80.0, 0.0, 1.7e308]
    expected = method(points)

    # Act
    with np.errstate(all="raise"):
        result = method(points)

    # Assert
    np.testing.assert_array_equal(result, expected)


def test_cumulants_and_values_can_have_every_type() -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    functions: list[Callable[..., Any]] = [
        lambda numbers: edgeworth_expansion([0, 5], numbers),
        lambda numbers: gram_charlier_expansion([0, 5], numbers),
        lambda numbers: gauss_hermite_series(numbers, [0, 5], 3),
    ]

    for function in functions:
        expected = function([4.0, 4.0, 8.0, 24.0])

        # Act & Assert
        for dtype in ("int8", "uint64", "float16", "float32"):
            np.testing.assert_array_equal(function(np.array([4, 4, 8, 24], dtype)), expected)
        np.testing.assert_array_equal(
            function(pd.Series([4, 4, 8, 24], index=list("dcba"))), expected
        )


def test_input_is_not_modified() -> None:
    # Arrange
    points, cumulants = np.linspace(-1, 9, 5), np.array(WAITING, dtype=float)
    copies = points.copy(), cumulants.copy()

    # Act
    edgeworth_expansion(points, cumulants)
    gram_charlier_expansion(points, cumulants)
    gauss_hermite_series(cumulants, points, 5)

    # Assert
    np.testing.assert_array_equal(points, copies[0])
    np.testing.assert_array_equal(cumulants, copies[1])


def test_no_points_give_no_results(method: Callable[..., Any]) -> None:
    # Act
    result = method([])

    # Assert
    assert result.shape == (0,)
    assert result.dtype == np.float64


def test_methods_are_vectorized_over_the_points(method: Callable[..., Any]) -> None:
    # Act & Assert: the reference computes each point on its own.
    assert_vectorized(
        method,
        lambda n: (np.arange(n) % 7.0,),
        reference=lambda points: np.array([method([point])[0] for point in points]),
    )


def test_series_is_vectorized_over_the_values() -> None:
    # Act & Assert
    assert_vectorized(
        lambda values: gauss_hermite_series(values, [0.0, 3.0], 5),
        lambda n: (np.arange(n) % 7.0,),
        reference=lambda values: np.array(
            [reference_series(values.tolist(), point, 5) for point in (0.0, 3.0)]
        ),
        edge_sizes=(2,),
        reference_sizes=(2, 3, 17),
    )


def test_pandas_series_are_accepted(method: Callable[..., Any]) -> None:
    # Arrange
    pd = pytest.importorskip("pandas")

    # Act
    result = method(pd.Series([0, 1, 5], index=["x", "y", "z"]))

    # Assert
    np.testing.assert_array_equal(result, method([0, 1, 5]))
