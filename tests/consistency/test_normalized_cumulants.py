"""Reference tests of normalized cumulants and of the moment conversion.

The references use rational numbers and the definitions, independently of NumPy
and the code under test. The general contract of the normalized cumulants is
tested in ``test_distribution_methods.py``.
"""

import math
import random
from collections.abc import Callable, Iterator
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from axilentra.errors import UnknownBackendError, UnsupportedCapabilityError
from axilentra.registry import get_method
from axilentra.statistics import (
    cumulant,
    heptosis,
    hexosis,
    kurtosis,
    moment_cumulant_conversion,
    octosis,
    pentosis,
    skewness,
)
from axilentra.vectorization_checks import assert_vectorized

pytestmark = pytest.mark.consistency

UNIT_ROUNDOFF = 2.0**-53
METHODS: dict[int, Callable[..., Any]] = {
    3: skewness,
    4: kurtosis,
    5: pentosis,
    6: hexosis,
    7: heptosis,
    8: octosis,
}


def set_partitions(items: list[int]) -> Iterator[list[list[int]]]:
    """Generate all ways to divide the items into groups."""
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for partition in set_partitions(rest):
        yield [[first], *partition]
        for i, group in enumerate(partition):
            yield [*partition[:i], [first, *group], *partition[i + 1 :]]


def cumulant_by_partitions(moments: list[Fraction], order: int) -> Fraction:
    """Sum over all set partitions, instead of the recursion of the package."""
    total = Fraction(0)
    for partition in set_partitions(list(range(order))):
        blocks = len(partition)
        product = Fraction((-1) ** (blocks - 1) * math.factorial(blocks - 1))
        for group in partition:
            product *= moments[len(group) - 1]
        total += product
    return total


def moment_by_partitions(cumulants: list[Fraction], order: int) -> Fraction:
    total = Fraction(0)
    for partition in set_partitions(list(range(order))):
        product = Fraction(1)
        for group in partition:
            product *= cumulants[len(group) - 1]
        total += product
    return total


def exact_normalized(values: list[float], order: int) -> float:
    numbers = [Fraction(x) for x in values]
    center = sum(numbers) / len(numbers)
    moments = [sum((x - center) ** n for x in numbers) / len(numbers) for n in range(1, order + 1)]
    # Scale the variance to the range of floats without rounding the ratio.
    square = cumulant_by_partitions(moments, order) ** 2 / moments[1] ** order
    sign = 1 if cumulant_by_partitions(moments, order) >= 0 else -1
    return sign * math.sqrt(square)


def build_samples() -> dict[str, list[float]]:
    generator = random.Random(20261230)
    return {
        "pair": [-1.0, 2.0],
        "ties": [1.0, 1.0, 2.0, 2.0, 2.0, 7.0],
        "normal": [generator.gauss(0, 1) for _ in range(50)],
        "skewed": [generator.expovariate(1) ** 2 for _ in range(200)],
        "small": [1e-300 * generator.gauss(0, 1) for _ in range(20)],
        "large": [1e300 * generator.gauss(0, 1) for _ in range(20)],
        # The rounding error of the mean is as large as the spread.
        "offset": [1e15 + round(8 * generator.expovariate(1)) / 8 for _ in range(200)],
        # The variance is tiny compared with the largest deviation.
        "rare": [1.0] + [0.0] * 5000,
    }


SAMPLES = build_samples()


@pytest.mark.parametrize("name", SAMPLES)
@pytest.mark.parametrize("order", METHODS)
def test_normalized_cumulant_matches_exact_reference(name: str, order: int) -> None:
    # Arrange
    values = SAMPLES[name]

    # Act
    result = METHODS[order](values)

    # Assert: the terms of a cumulant are at most a power of the largest
    # deviation, and their coefficients add up to less than the factorial of the
    # order. The error is relative to these terms, not to their difference.
    numbers = [Fraction(x) for x in values]
    center = sum(numbers) / len(numbers)
    variance = sum((x - center) ** 2 for x in numbers) / len(numbers)
    peak = math.sqrt(max((x - center) ** 2 for x in numbers) / variance)
    roundings = len(values) + 20 + 4 * order
    tolerance = roundings * UNIT_ROUNDOFF * math.factorial(order) * peak**order
    assert isinstance(result, float)
    assert abs(result - exact_normalized(values, order)) <= tolerance


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        # Two equally frequent values: the cumulants of log(cosh(t)).
        ([-1, 1], {3: 0, 4: -2, 5: 0, 6: 16, 7: 0, 8: -272}),
        ([0, 0, 0, 4], {3: 6 / 3**1.5, 4: -6 / 9}),
    ],
)
def test_known_distributions(values: list[float], expected: dict[int, float]) -> None:
    for order, value in expected.items():
        assert METHODS[order](values) == pytest.approx(value, rel=1e-13, abs=1e-13)


@pytest.mark.parametrize("order", METHODS)
def test_published_formulas_with_central_moments(order: int) -> None:
    """Compare with equations 49, 50, 54, 56, 60 and 61 of Ladrem et al. (2015).

    Equations 60 and 61 use other divisors, which are converted here.
    """
    # Arrange
    x = np.array(SAMPLES["skewed"])
    m = [float(np.mean((x - x.mean()) ** n)) for n in range(9)]
    formulas = {
        3: m[3] / m[2] ** 1.5,
        4: m[4] / m[2] ** 2 - 3,
        5: m[5] / m[2] ** 2.5 - 10 * m[3] / m[2] ** 1.5,
        6: (m[6] - 15 * m[4] * m[2] - 10 * m[3] ** 2) / m[2] ** 3 + 30,
        7: (m[7] / (m[2] ** 2 * m[3]) - 21 * m[5] / (m[2] * m[3]) - 35 * m[4] / m[2] ** 2 + 210)
        * (m[3] / m[2] ** 1.5),
        8: (
            m[8] / (m[2] * m[3] ** 2)
            - 28 * m[6] / m[3] ** 2
            - 56 * m[5] / (m[3] * m[2])
            - 35 * m[4] ** 2 / (m[3] ** 2 * m[2])
            + 420 * m[4] * m[2] / m[3] ** 2
            - 630 * m[2] ** 3 / m[3] ** 2
            + 560
        )
        * (m[3] ** 2 / m[2] ** 3),
    }

    # Act & Assert
    assert METHODS[order](x) == pytest.approx(formulas[order], rel=1e-9)


@pytest.mark.parametrize("order", METHODS)
def test_units_do_not_matter(order: int) -> None:
    # Arrange
    values = np.array(SAMPLES["ties"])
    expected = METHODS[order](values)

    # Act & Assert
    assert METHODS[order](8 * values - 16) == pytest.approx(expected, rel=1e-12)
    assert METHODS[order](-values) == pytest.approx((-1) ** order * expected, rel=1e-12)


@pytest.mark.parametrize("order", METHODS)
def test_undefined_samples_give_nan(order: int, recwarn: pytest.WarningsRecorder) -> None:
    # Arrange
    nan, inf = math.nan, math.inf
    table = [[0.1, 0.1, 0.1], [1.0, nan, 2.0], [1.0, inf, 2.0], [1.0, 2.0, 4.0]]

    # Act
    with np.errstate(all="raise"):
        result = METHODS[order](table, axis=1)
        single = METHODS[order]([5.0])

    # Assert
    np.testing.assert_array_equal(np.isnan(result), [True, True, True, False])
    assert math.isnan(single)
    assert len(recwarn) == 0


@pytest.mark.parametrize("order", METHODS)
@pytest.mark.parametrize("dtype", ["float64", "float32", "int64"])
def test_normalized_cumulants_are_vectorized(order: int, dtype: str) -> None:
    # Arrange
    columns = np.array([[1, 5, 2], [7, 7, 3], [4, 9, 8], [0, 1, 8], [6, 2, 3]]).T

    # Act & Assert
    assert_vectorized(
        lambda values: METHODS[order](values, axis=0),
        lambda n: (columns[:, np.arange(n) % 5].astype(dtype),),
        reference=lambda values: np.array(
            [exact_normalized(row, order) for row in values.T.tolist()]
        ),
    )


def test_poisson_distribution_has_equal_cumulants() -> None:
    # Arrange: with the mean 1, the moments are the Bell numbers.
    bell = [1, 2, 5, 15, 52, 203, 877, 4140]

    # Act & Assert
    assert moment_cumulant_conversion(bell, "cumulants").tolist() == [1.0] * 8
    assert moment_cumulant_conversion([1] * 8, "moments").tolist() == bell


def test_normal_distribution_has_two_cumulants() -> None:
    # Arrange: the moments of a normal distribution with mean 2 and variance 9.
    moments = [2, 13, 62, 475, 3182, 27739]

    # Act & Assert
    assert moment_cumulant_conversion(moments, "cumulants").tolist() == [2, 9, 0, 0, 0, 0]
    assert moment_cumulant_conversion([2, 9, 0, 0, 0, 0], "moments").tolist() == moments


@pytest.mark.parametrize("seed", range(5))
def test_conversion_matches_the_sum_over_partitions(seed: int) -> None:
    # Arrange: small integers keep every step exact in double precision.
    generator = random.Random(seed)
    values = [generator.randint(-5, 5) for _ in range(8)]
    exact = [Fraction(x) for x in values]

    # Act
    cumulants = moment_cumulant_conversion(values, "cumulants")
    moments = moment_cumulant_conversion(values, "moments")

    # Assert
    assert cumulants.tolist() == [cumulant_by_partitions(exact, n) for n in range(1, 9)]
    assert moments.tolist() == [moment_by_partitions(exact, n) for n in range(1, 9)]
    assert moment_cumulant_conversion(moments, "cumulants").tolist() == values


def test_central_moments_give_the_cumulants_of_data() -> None:
    # Arrange
    values = np.array(SAMPLES["skewed"])
    central = [0.0] + [float(np.mean((values - values.mean()) ** n)) for n in range(2, 7)]

    # Act
    result = moment_cumulant_conversion(central, "cumulants")

    # Assert
    assert result[0] == 0
    assert result[1:].tolist() == pytest.approx(
        [cumulant(values, n) for n in range(2, 7)], rel=1e-11
    )


def test_conversion_accepts_the_declared_types() -> None:
    # Arrange
    (backend,) = get_method("statistics.moment_cumulant_conversion").backends

    # Act & Assert
    for dtype in backend.capabilities.dtypes:
        values = np.array([1, 1, 0, 1], dtype=dtype)
        original = values.copy()
        values.flags.writeable = False
        result = moment_cumulant_conversion(values, "cumulants", backend="numpy")
        np.testing.assert_array_equal(result, np.array([1.0, 0.0, -1.0, 4.0]), strict=True)
        np.testing.assert_array_equal(values, original)


@pytest.mark.parametrize("dtype", ["int64", "Int64"])
def test_conversion_accepts_a_pandas_series(dtype: str) -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    series = pd.Series([1, 2, 5], dtype=dtype, index=["x", "y", "z"])

    # Act & Assert
    assert moment_cumulant_conversion(series, "cumulants").tolist() == [1, 1, 1]
    with pytest.raises((TypeError, ValueError)):
        moment_cumulant_conversion(pd.Series([1, None], dtype="Int64"), "cumulants")


@pytest.mark.parametrize("target", ["cumulants", "moments"])
@pytest.mark.parametrize(
    ("values", "error"),
    [
        ([], ValueError),
        ([1.0, math.nan], ValueError),
        ([1.0, math.inf], ValueError),
        ([[1.0], [2.0, 3.0]], ValueError),
        ([[1.0, 2.0]], UnsupportedCapabilityError),
        (3.0, TypeError),
        (None, TypeError),
        (["1", "2"], TypeError),
        ([1j, 2.0], TypeError),
        (np.array([1, 2], dtype=object), TypeError),
        (np.array([1, 2], dtype="timedelta64[ns]"), TypeError),
        (np.ma.array([1.0, 2.0], mask=[False, True]), TypeError),
        ([10**400], OverflowError),
        ([1e200, 0.0], None),
    ],
    ids=repr,
)
def test_unsuitable_conversion_input_raises(target: Any, values: Any, error: Any) -> None:
    # Act & Assert
    with pytest.raises(error or OverflowError):
        moment_cumulant_conversion(values, target)


def test_large_finite_results_do_not_overflow() -> None:
    # The sum of these results exceeds double precision, but no result does.
    assert moment_cumulant_conversion([0, 0.8e308, 1.2e308], "moments").tolist() == [
        0,
        0.8e308,
        1.2e308,
    ]


def test_unsuitable_conversion_options_raise() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="target"):
        moment_cumulant_conversion([1], "cumulant")  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="target"):
        moment_cumulant_conversion([1], None)  # type: ignore[arg-type]
    with pytest.raises(UnknownBackendError):
        moment_cumulant_conversion([1], "moments", backend="scipy")
