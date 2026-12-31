"""Contract and reference tests of the comparisons of two distributions.

The references follow the definitions with rational numbers and loops over the
observations, independently of NumPy and of the code under test.
"""

import itertools
import math
import random
from collections.abc import Callable
from fractions import Fraction
from typing import Any

import numpy as np
import pytest
import scipy.stats

from axilentra import vectorization_checks as checks
from axilentra.errors import UnknownBackendError, UnsupportedCapabilityError
from axilentra.registry import get_method
from axilentra.statistics import (
    anderson_darling_criterion,
    cramer_distance,
    cramer_von_mises_criterion,
    energy_distance,
    kolmogorov_smirnov_distance,
    levy_distance,
)

pytestmark = pytest.mark.consistency

METHODS: dict[str, Callable[..., Any]] = {
    "statistics.kolmogorov_smirnov_distance": kolmogorov_smirnov_distance,
    "statistics.cramer_distance": cramer_distance,
    "statistics.levy_distance": levy_distance,
    "statistics.cramer_von_mises_criterion": cramer_von_mises_criterion,
    "statistics.anderson_darling_criterion": anderson_darling_criterion,
}
ORDER_ONLY = [kolmogorov_smirnov_distance, cramer_von_mises_criterion, anderson_darling_criterion]


@pytest.fixture(params=METHODS.values(), ids=METHODS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def share(values: list[Fraction], place: Fraction) -> Fraction:
    """Evaluate the empirical distribution function by its definition."""
    return Fraction(sum(value <= place for value in values), len(values))


def square_root(value: Fraction) -> float:
    """Round the root of a number that may be outside the range of `float`."""
    if value == 0:
        return 0.0
    exponent = (value.numerator.bit_length() - value.denominator.bit_length()) // 2
    return math.ldexp(math.sqrt(value / Fraction(4) ** exponent), exponent)


def meets_levy_condition(x: list[Fraction], y: list[Fraction], h: Fraction) -> bool:
    """Check the definition where one of its functions jumps, and between these places."""
    jumps = sorted({*x, *(b - h for b in y), *(b + h for b in y)})
    middles = [(a + b) / 2 for a, b in itertools.pairwise(jumps)]
    places = [jumps[0] - 1, *jumps, *middles]
    return all(share(y, t - h) - h <= share(x, t) <= share(y, t + h) + h for t in places)


def reference(name: str, x: list[float], y: list[float]) -> float:
    a, b = [Fraction(value) for value in x], [Fraction(value) for value in y]
    pooled = sorted(a + b)
    places = sorted(set(pooled))
    differences = {z: share(a, z) - share(b, z) for z in places}
    factor = Fraction(len(a) * len(b), len(pooled) ** 2)
    if name == "statistics.kolmogorov_smirnov_distance":
        return float(max(map(abs, differences.values())))
    if name == "statistics.cramer_distance":
        pairs = itertools.pairwise(places)
        return square_root(sum((differences[u] ** 2 * (v - u) for u, v in pairs), Fraction(0)))
    if name == "statistics.cramer_von_mises_criterion":
        return float(factor * sum(differences[z] ** 2 for z in pooled))
    if name == "statistics.anderson_darling_criterion":
        total = Fraction(0)
        for z in pooled:
            below = share(pooled, z)
            if below < 1:
                total += differences[z] ** 2 / (below * (1 - below))
        return float(factor * total)
    # The smallest h makes one of the inequalities an equation.
    candidates = {Fraction(0)}
    candidates |= {abs(u - v) for u in a for v in b}
    candidates |= {abs(share(a, u) - share(b, v)) for u in a for v in b}
    candidates |= {share(a, u) for u in a} | {share(b, v) for v in b}
    return float(next(h for h in sorted(candidates) if meets_levy_condition(a, b, h)))


def build_samples() -> dict[str, tuple[list[float], list[float]]]:
    generator = random.Random(20261230)

    def values(count: int, scale: float = 1.0, shift: float = 0.0) -> list[float]:
        return [scale * generator.gauss(0, 1) + shift for _ in range(count)]

    def grades(count: int) -> list[float]:
        return [float(generator.randint(1, 5)) for _ in range(count)]

    return {
        "one value each": ([1.5], [1.75]),
        "example": ([4.0, 1.0, 2.0], [3.0, 2.0]),
        "fine unit": ([0.1, 0.2, 0.4], [0.2, 0.3]),
        "grades": (grades(12), grades(7)),
        "normal": (values(12), values(9, shift=0.5)),
        "close": (values(10, 0.05), values(10, 0.05)),
        "apart": (values(4), values(6, shift=20)),
        "shifted": (values(8, shift=1e15), values(8, shift=1e15)),
        "small": (values(8, 1e-200), values(8, 1e-200)),
        "large": (values(8, 1e300), values(8, 1e300)),
        "mixed magnitudes": ([1e-20, 1e308, 1e308], [2e-20, 1e308]),
        "smallest numbers": ([5e-324, 0.0], [1e-323, 0.0]),
        "opposite ends": ([1.7e308, 1.0], [-1.7e308, 1.0]),
    }


SAMPLES = build_samples()


@pytest.mark.parametrize("name", SAMPLES)
@pytest.mark.parametrize("identifier", METHODS)
def test_results_match_the_definition(
    name: str, identifier: str, recwarn: pytest.WarningsRecorder
) -> None:
    # Arrange
    x, y = SAMPLES[name]
    expected = reference(identifier, x, y)

    # Act
    results = [METHODS[identifier](x, y), METHODS[identifier](y, x)]

    # Assert: all terms are positive, so only a few roundings remain. The other two
    # methods round a single difference or quotient.
    exact = identifier in ("statistics.levy_distance", "statistics.kolmogorov_smirnov_distance")
    for result in results:
        assert type(result) is float
        assert result == pytest.approx(expected, rel=0 if exact else 1e-14, abs=0)
    assert not recwarn


def test_example_from_the_theory_pages() -> None:
    # Arrange: calculated by hand; the value 2 occurs in both samples.
    x, y = [1, 2, 4], [2, 3]

    # Act & Assert
    assert kolmogorov_smirnov_distance(x, y) == 1 / 3
    assert cramer_distance(x, y) == pytest.approx(1 / 2, rel=1e-15)
    assert levy_distance(x, y) == 1 / 3
    assert cramer_von_mises_criterion(x, y) == pytest.approx(1 / 15, rel=1e-15)
    assert anderson_darling_criterion(x, y) == pytest.approx(7 / 18, rel=1e-15)


def test_small_random_samples_match_the_definition(method: Callable[..., Any]) -> None:
    # Arrange: small integers and tenths give many equal values and crossings.
    generator = random.Random(8)
    identifier = next(key for key, value in METHODS.items() if value is method)

    for _ in range(150):
        unit = generator.choice([1.0, 0.1, 0.25])
        x = [unit * generator.randint(-4, 4) for _ in range(generator.randint(1, 6))]
        y = [unit * generator.randint(-4, 4) for _ in range(generator.randint(1, 6))]

        # Act & Assert
        rel = 0 if method in (kolmogorov_smirnov_distance, levy_distance) else 1e-14
        assert method(x, y) == pytest.approx(reference(identifier, x, y), rel=rel, abs=0)


@pytest.mark.parametrize(
    ("function", "x", "y"),
    [
        (kolmogorov_smirnov_distance, [-2, 0, 2 / 3, 4 / 3, -5 / 3], [4 / 3, 5 / 3, -2 / 3]),
        (levy_distance, [0.1 * 3, 0.1 * 6, 0.2, 0.1 * 3, 0.5], [0.1 * 3]),
        (levy_distance, [-1.2e308, 0.0], [1.5e308, -1.2e308, -1.2e308]),
    ],
)
def test_distances_are_correctly_rounded(
    function: Callable[..., Any], x: list[float], y: list[float]
) -> None:
    # Arrange: a second rounding or a finite limit of the search changes these results.
    identifier = next(key for key, value in METHODS.items() if value is function)

    # Act & Assert
    assert function(x, y) == reference(identifier, x, y)


def test_counts_of_large_samples_do_not_overflow() -> None:
    # Arrange: products of the sizes exceed 32 bits, and their squares exceed 64 bits.
    n = 60_000
    x, y = np.arange(n), np.arange(n, 2 * n)
    # The k-th smallest value gives the difference k/n, up to n and then back to 0.
    shares = [min(k, 2 * n - k) / n for k in range(1, 2 * n)]
    mises = math.fsum(share**2 for share in shares) / 4
    weights = [k / (2 * n) * (1 - k / (2 * n)) for k in range(1, 2 * n)]
    darling = math.fsum(s**2 / w for s, w in zip(shares, weights, strict=True)) / 4

    # Act & Assert
    assert kolmogorov_smirnov_distance(x, y) == 1
    assert levy_distance(x, y) == 1
    assert cramer_von_mises_criterion(x, y) == pytest.approx(mises, rel=1e-13)
    assert anderson_darling_criterion(x, y) == pytest.approx(darling, rel=1e-13)


@pytest.mark.parametrize("samples", [SAMPLES["mixed magnitudes"], ([0, 1e-310], [1])])
def test_settings_for_floating_point_errors_do_not_matter(
    method: Callable[..., Any], samples: Any
) -> None:
    # Arrange: the smallest values underflow when they are scaled or multiplied.
    x, y = samples
    expected, energy = method(x, y), energy_distance(x, y)

    # Act & Assert
    with np.errstate(all="raise"):
        assert method(x, y) == expected
        assert energy_distance(x, y) == energy > 0


def test_equal_shares_give_exactly_zero(method: Callable[..., Any]) -> None:
    # Act & Assert: the sizes differ, but the shares of the values are equal.
    assert method([0, 0], [0, 0, 0]) == 0
    assert method([0.1, 0.7], [0.7, 0.1, 0.1, 0.7, 0.7, 0.1]) == 0


def test_relation_to_the_energy_distance() -> None:
    # Arrange
    generator = np.random.default_rng(4)
    x, y = generator.normal(size=300), generator.exponential(size=200)

    # Act & Assert
    assert math.sqrt(2) * cramer_distance(x, y) == pytest.approx(energy_distance(x, y), rel=1e-14)


def test_comparison_with_scipy() -> None:
    # Arrange: SciPy treats equal values in another way, so there are none.
    generator = np.random.default_rng(6)
    x, y = generator.normal(size=40), generator.normal(0.3, 1, size=25)

    # Act
    kolmogorov = scipy.stats.ks_2samp(x, y).statistic
    mises = scipy.stats.cramervonmises_2samp(x, y).statistic

    # Assert
    assert kolmogorov_smirnov_distance(x, y) == pytest.approx(kolmogorov, rel=1e-14)
    assert cramer_von_mises_criterion(x, y) == pytest.approx(mises, rel=1e-12)


def test_means_for_equal_distributions() -> None:
    """Average over all ways to divide different values into two samples."""
    # Arrange
    values, n = range(7), 3
    results = []

    # Act
    for chosen in itertools.combinations(values, n):
        rest = [value for value in values if value not in chosen]
        results.append(
            (cramer_von_mises_criterion(chosen, rest), anderson_darling_criterion(chosen, rest))
        )

    # Assert
    mises, darling = np.mean(results, axis=0)
    assert mises == pytest.approx((7 + 1) / (6 * 7), rel=1e-14)
    assert darling == pytest.approx(1, rel=1e-14)


def test_order_of_the_values_is_enough() -> None:
    # Arrange: small integers stay exact and different.
    x, y = np.array([1, 5, 2, 2, 9]), np.array([3, 2, 8, 8])

    # Act & Assert
    for function in ORDER_ONLY:
        assert function(x**3, y**3) == function(x, y)
        assert function([1.0, -math.inf, math.inf], [2.0, math.inf]) == function([1, 0, 3], [2, 3])


def test_changing_all_signs_matters_only_for_equal_values() -> None:
    # Arrange
    x, y = SAMPLES["normal"]

    # Act & Assert
    for function in ORDER_ONLY:
        assert function(np.negative(x), np.negative(y)) == pytest.approx(function(x, y), rel=1e-14)
    assert cramer_von_mises_criterion([0, 0], [0, 1]) == pytest.approx(3 / 16)
    assert cramer_von_mises_criterion([0, 0], [0, -1]) == pytest.approx(1 / 16)
    assert anderson_darling_criterion([0, 0], [0, 1]) == pytest.approx(1)
    assert anderson_darling_criterion([0, 0], [0, -1]) == pytest.approx(1 / 3)


def test_ranges_and_units() -> None:
    # Arrange
    generator = np.random.default_rng(12)

    for _ in range(50):
        x, y = generator.normal(size=8), generator.normal(1, 2, size=11)
        kolmogorov = kolmogorov_smirnov_distance(x, y)
        smallest = np.diff(np.sort(np.concatenate((x, y)))).min()

        # Act & Assert
        assert 0 < levy_distance(x, y) <= kolmogorov <= 1
        # Gaps of at least 1 leave no room for a shift.
        assert levy_distance(x / smallest * 1.01, y / smallest * 1.01) == kolmogorov
        assert levy_distance(1e-9 * x, 1e-9 * y) < 1e-8
        assert cramer_distance(9 * x, 9 * y) == pytest.approx(3 * cramer_distance(x, y), rel=1e-13)
        assert 0 < cramer_von_mises_criterion(x, y) < 8 * 11 / 19


def test_distances_meet_the_triangle_inequality() -> None:
    # Arrange
    generator = np.random.default_rng(7)

    for _ in range(50):
        a, b, c = (generator.normal(shift, size=9) for shift in (0, 0.5, 1))

        # Act & Assert
        for function in (kolmogorov_smirnov_distance, cramer_distance, levy_distance):
            assert function(a, c) <= (function(a, b) + function(b, c)) * (1 + 1e-14)


def test_special_values(method: Callable[..., Any], recwarn: pytest.WarningsRecorder) -> None:
    # Act & Assert
    assert math.isnan(method([1.0, math.nan], [1.0, 2.0]))
    assert math.isnan(method([1.0, 2.0], [math.nan]))
    result = method([1.0, math.inf], [1.0, -math.inf])
    assert math.isnan(result) == (method not in ORDER_ONLY)
    assert not recwarn


def test_large_integers_are_rounded_first(method: Callable[..., Any]) -> None:
    # Act & Assert
    assert method([2**53], [2**53 + 1]) == 0
    assert method([2**53], [2**53 + 2]) > 0


@pytest.mark.parametrize(("x", "y"), [([], [1.0]), ([1.0], [])])
def test_empty_samples_raise(method: Callable[..., Any], x: Any, y: Any) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="at least one"):
        method(x, y)


@pytest.mark.parametrize(
    ("values", "error"),
    [
        (3.0, TypeError),
        ("12", TypeError),
        ([[1.0], [2.0]], UnsupportedCapabilityError),
        ([[1.0], [2.0, 3.0]], (UnsupportedCapabilityError, ValueError)),
        (["1", "2"], TypeError),
        ([1j, 2.0], TypeError),
        ([None, 2.0], TypeError),
        (np.array([1, 2], dtype=object), TypeError),
        (np.array([1, 2], dtype="m8[s]"), TypeError),
        (np.ma.masked_array([1.0, 2.0], mask=[0, 1]), TypeError),
        ([10**400, 1], OverflowError),
    ],
)
def test_unsupported_samples_raise(method: Callable[..., Any], values: Any, error: Any) -> None:
    # Act & Assert: check both arguments.
    with pytest.raises(error):
        method(values, [1.0, 2.0])
    with pytest.raises(error):
        method([1.0, 2.0], values)


def test_a_table_gives_a_helpful_message(method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(UnsupportedCapabilityError, match="y must have one dimension, not 2"):
        method([1.0, 2.0], [[1.0], [2.0]])


def test_unknown_backend_raises(method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(UnknownBackendError):
        method([1.0], [2.0], backend="scipy")


@pytest.mark.parametrize("identifier", METHODS)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    x, y = [0, 1, 1], [1, 0]
    expected = METHODS[identifier](x, y)

    # Act & Assert
    for dtype in get_method(identifier).backends[0].capabilities.dtypes:
        assert METHODS[identifier](np.array(x, dtype=dtype), np.array(y, dtype=dtype)) == expected


def test_input_is_not_modified(method: Callable[..., Any]) -> None:
    # Arrange
    x, y = np.array([3.0, 1.0, 2.0]), np.array([5.0, 0.0])
    copies = x.copy(), y.copy()
    x.flags.writeable = y.flags.writeable = False

    # Act
    method(x, y)

    # Assert
    np.testing.assert_array_equal(x, copies[0])
    np.testing.assert_array_equal(y, copies[1])


@pytest.mark.parametrize("dtype", ["float64", "float32", "int64"])
@pytest.mark.parametrize("strided", [False, True])
def test_methods_are_vectorized(method: Callable[..., Any], dtype: str, strided: bool) -> None:
    # Arrange
    def make_args(n: int) -> tuple[np.ndarray, np.ndarray]:
        step = 2 if strided else 1
        values = np.random.default_rng(5).integers(-500, 500, size=(2, n * step))
        first, second = values.astype(dtype)[:, ::step]
        return first, second

    # Act: the Lévy distance has a loop with about log2(n) turns, so the larger size must
    # be large enough to tell it from a loop over the values.
    results = [
        checks.check_source(method),
        checks.check_interpreter_scaling(method, make_args, sizes=(64, 2**16)),
        checks.check_output_type(method, make_args),
        checks.check_no_input_mutation(method, make_args),
        checks.check_edge_sizes(method, make_args, sizes=(1,)),
    ]

    # Assert
    assert all(result.passed and not result.skipped for result in results), checks.format_report(
        results
    )


def test_pandas_columns_are_accepted(method: Callable[..., Any]) -> None:
    # Arrange
    pandas = pytest.importorskip("pandas")
    x, y = pandas.Series([1, 4, 2], dtype="Int64"), pandas.Series([2.0, 3.0])

    # Act & Assert
    assert method(x, y) == method([1, 4, 2], [2, 3])
    assert math.isnan(method(pandas.Series([1, None], dtype="Int64"), y))
