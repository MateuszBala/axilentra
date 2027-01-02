"""Contract and reference tests of the distances between discrete distributions.

The references follow the published definitions with rational numbers or high precision,
without the rearranged formulas of the code under test.
"""

import math
from collections.abc import Callable
from decimal import MAX_EMAX, MIN_EMIN, Decimal, localcontext
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from axilentra.errors import UnknownBackendError, UnsupportedCapabilityError
from axilentra.probability import (
    bhattacharyya_distance,
    hellinger_distance,
    minkowski_distance,
    total_variation_distance,
)
from axilentra.registry import get_method
from axilentra.vectorization_checks import assert_vectorized

pytestmark = pytest.mark.consistency


def exact_total_variation(p: Any, q: Any) -> float:
    """Add half of the exact differences."""
    terms = (abs(Fraction(float(a)) - Fraction(float(b))) for a, b in zip(p, q, strict=True))
    return float(sum(terms, Fraction(0)) / 2)


def exact_bhattacharyya(p: Any, q: Any) -> float:
    """Follow the definition with 400 digits, after a division by the mean of both sums."""
    with localcontext() as context:
        context.prec = 400
        first, second = ([Decimal(float(x)) for x in values] for values in (p, q))
        overlap = sum(a.sqrt() * b.sqrt() for a, b in zip(first, second, strict=True))
        if overlap == 0:
            return math.inf
        return float(((sum(first) + sum(second)) / 2 / overlap).ln())


def exact_minkowski(p: Any, q: Any, power: float, widths: Any = None) -> float:
    """Follow the definition for densities with 60 digits and a wide range of exponents."""
    with localcontext() as context:
        context.prec, context.Emax, context.Emin = 60, MAX_EMAX, MIN_EMIN
        sizes = [Decimal(float(w)) for w in (np.ones(len(p)) if widths is None else widths)]
        gaps = [abs(Fraction(float(a)) - Fraction(float(b))) for a, b in zip(p, q, strict=True)]
        heights = [
            Decimal(gap.numerator) / Decimal(gap.denominator) / size
            for gap, size in zip(gaps, sizes, strict=True)
        ]
        if power == math.inf:
            return float(max(heights))
        r = Decimal(power)
        terms = (size * height**r for height, size in zip(heights, sizes, strict=True) if height)
        return float(sum(terms, Decimal(0)) ** (1 / r))


# The catalog entry and the reference of each distance.
DISTANCES: dict[str, tuple[Callable[..., float], str, Callable[..., float]]] = {
    "total_variation_distance": (total_variation_distance, "E0374", exact_total_variation),
    "bhattacharyya_distance": (bhattacharyya_distance, "E0375", exact_bhattacharyya),
    "minkowski_distance": (
        lambda p, q, **options: minkowski_distance(p, q, 2, **options),
        "E0376",
        lambda p, q: exact_minkowski(p, q, 2),
    ),
}


@pytest.fixture(params=DISTANCES)
def name(request: pytest.FixtureRequest) -> str:
    return str(request.param)


def normal_cells(mean: float, deviation: float, edges: np.ndarray) -> np.ndarray:
    """Return the probabilities of the cells of a normal distribution."""
    return np.diff([0.5 * math.erfc((mean - x) / deviation / math.sqrt(2)) for x in edges])


# Common contract.


def test_registered_metadata(name: str) -> None:
    # Arrange
    method = get_method(f"probability.{name}")

    # Assert
    assert method.catalog_ids == (DISTANCES[name][1],)
    assert "bool" not in method.backends[0].capabilities.dtypes


def test_every_real_type_gives_the_same_result(name: str) -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    distance = DISTANCES[name][0]
    p, q = np.array([0.5, 0.25, 0.25]), np.array([0.125, 0.5, 0.375])
    expected = distance(p, q)

    # Act & Assert
    assert type(expected) is float
    assert distance(p, q, backend="numpy") == expected
    assert distance(p.tolist(), tuple(q)) == expected
    assert distance(pd.Series(p, index=[2, 1, 0]), pd.Series(q)) == expected
    assert distance(np.repeat(p, 2)[::2], q) == expected
    for dtype in ("float16", "float32", ">f8"):
        assert distance(p.astype(dtype), q.astype(dtype)) == expected
    binary = np.array([1.0, 0.0]), np.array([0.5, 0.5])
    for dtype in get_method(f"probability.{name}").backends[0].capabilities.dtypes:
        assert distance(binary[0].astype(dtype), binary[1]) == distance(*binary)


def test_unsupported_input_raises(name: str) -> None:
    # Arrange
    distance = DISTANCES[name][0]
    valid = np.array([0.5, 0.5])
    cases: list[tuple[Any, type[Exception], str | None]] = [
        ([], ValueError, "at least one probability"),
        ([1 + 1e-17, -1e-17], ValueError, "not be negative"),
        ([1, 1], ValueError, "sum 1, not 2: divide counts .* Multiply densities"),
        ([0.5, 0.5 + 2e-6], ValueError, "sum 1"),
        ([math.nan, 1], ValueError, "finite"),
        ([math.inf, 0], ValueError, "finite"),
        ([10**400, 0], OverflowError, None),
        ([True, False], TypeError, "not booleans"),
        ([[0.5, 0.5]], UnsupportedCapabilityError, "one dimension, not 2: .*numpy.ravel"),
        (0.5, TypeError, None),
        (None, TypeError, None),
        ("12", TypeError, None),
        (["1", "0"], TypeError, None),
        (valid.astype(complex), TypeError, None),
        (valid.astype(object), TypeError, None),
        (np.ma.masked_array(valid, [True, False]), TypeError, None),
    ]

    # Act & Assert
    for values, error, message in cases:
        with pytest.raises(error, match=message):
            distance(values, valid)
        with pytest.raises(error, match=message):
            distance(valid, values)
    with pytest.raises(ValueError, match="same cells, but have 1 and 2"):
        distance([1.0], valid)
    with pytest.raises(UnknownBackendError):
        distance(valid, valid, backend="missing")


def test_input_is_not_modified(name: str) -> None:
    # Arrange
    p, q = np.array([0.5, 0.5, 0]), np.array([0.25, 0.25, 0.5])
    copies = p.copy(), q.copy()

    # Act
    DISTANCES[name][0](p, q)

    # Assert
    np.testing.assert_array_equal((p, q), copies)


def test_strict_floating_point_settings_have_no_effect(name: str) -> None:
    # Arrange: the products and the squares of these numbers underflow.
    distance = DISTANCES[name][0]
    p, q = [1, 0, 1e-310], [0, 1, 1e-320]
    expected = distance(p, q)

    # Act & Assert
    with np.errstate(all="raise"):
        assert distance(p, q) == expected


def test_methods_are_vectorized(name: str) -> None:
    # Arrange
    def make_probabilities(n: int) -> tuple[np.ndarray, np.ndarray]:
        x = np.arange(n) % 7 + 1.0
        return x / x.sum(), x[::-1] / x.sum()

    distance, _, reference = DISTANCES[name]

    # Act & Assert
    assert_vectorized(
        distance,
        make_probabilities,
        reference=reference,
        edge_sizes=(4,),
        reference_sizes=(4, 17, 100),
    )


# Common properties.


@pytest.mark.parametrize("concentration", [0.02, 1.0, 50.0])
def test_random_distributions_match_the_definition(name: str, concentration: float) -> None:
    # Arrange: a small concentration gives many tiny probabilities.
    distance, _, reference = DISTANCES[name]
    generator = np.random.default_rng(1)

    # Act & Assert
    for cells in (1, 2, 5, 60):
        for _ in range(10):
            p, q = generator.dirichlet(np.full(cells, concentration), 2)
            result = distance(p, q)
            assert result == pytest.approx(reference(p, q), rel=3e-15, abs=0)
            assert result == distance(q, p)
            assert distance(p, p) == 0


@pytest.mark.parametrize("name", ["total_variation_distance", "bhattacharyya_distance"])
def test_merged_cells_never_increase_and_split_cells_keep_the_distance(name: str) -> None:
    # Arrange: a division by 2 is exact, so the split distributions are not rounded.
    distance = DISTANCES[name][0]
    generator = np.random.default_rng(2)

    # Act & Assert
    for _ in range(100):
        p, q = generator.dirichlet(np.ones(8), 2)
        expected = distance(p, q)
        merged = distance(p.reshape(4, 2).sum(axis=1), q.reshape(4, 2).sum(axis=1))
        assert merged <= expected * (1 + 1e-14)
        split = distance(np.repeat(p / 2, 2), np.repeat(q / 2, 2))
        assert split == pytest.approx(expected, rel=3e-15, abs=0)


# Total variation distance.


def test_total_variation_of_small_examples() -> None:
    # Act & Assert
    result = total_variation_distance([0.5, 0.3, 0.2], [0.4, 0.25, 0.35])
    assert result == pytest.approx(3 / 20, rel=1e-15)
    result = total_variation_distance([9 / 25, 16 / 25], [16 / 25, 9 / 25])
    assert result == pytest.approx(7 / 25, rel=1e-15)
    assert total_variation_distance([1, 0], [0, 1]) == 1


def test_total_variation_is_the_largest_difference_of_a_set_of_cells() -> None:
    # Arrange: all 64 sets of six cells.
    p, q = np.random.default_rng(3).dirichlet(np.ones(6), 2)
    sets = np.arange(64)[:, None] >> np.arange(6) & 1

    # Act & Assert
    largest = np.abs(sets @ (p - q)).max()
    assert total_variation_distance(p, q) == pytest.approx(largest, rel=1e-14)


def test_total_variation_of_known_distributions() -> None:
    # Arrange: the exponential densities with the means 1 and 2 cross at 2 ln 2.
    edge = 2 * math.log(2)
    p, q = ([1 - math.exp(-edge / mean), math.exp(-edge / mean)] for mean in (1, 2))
    edges = np.linspace(-10, 11, 211)  # 0.5, where the normal densities cross, is an edge

    # Act & Assert
    assert total_variation_distance(p, q) == pytest.approx(1 / 4, rel=1e-14)
    result = total_variation_distance(normal_cells(0, 1, edges), normal_cells(1, 1, edges))
    assert result == pytest.approx(math.erf(0.5 / math.sqrt(2)), rel=1e-13)


def test_total_variation_of_rounded_sums() -> None:
    # Act & Assert: the result is never above 1, but the function does not correct it from below.
    assert total_variation_distance([1 + 9e-7, 0], [0, 1 + 9e-7]) == 1
    result = total_variation_distance([1 - 9e-7, 0], [0, 1 - 9e-7])
    assert result == pytest.approx(1 - 9e-7, rel=1e-15)


# Bhattacharyya distance.


def test_bhattacharyya_of_small_examples() -> None:
    # Arrange
    p, middle, q = [9 / 25, 16 / 25], [1 / 2, 1 / 2], [16 / 25, 9 / 25]

    # Act
    direct = bhattacharyya_distance(p, q)
    detour = bhattacharyya_distance(p, middle) + bhattacharyya_distance(middle, q)

    # Assert: the detour is shorter, so this distance is not a metric.
    assert direct == pytest.approx(math.log(25 / 24), rel=1e-14)
    assert detour == pytest.approx(math.log(50 / 49), rel=1e-14)
    assert detour < direct


def test_bhattacharyya_is_infinite_only_without_a_common_cell() -> None:
    # Arrange
    smallest = 5e-324

    # Act & Assert
    assert bhattacharyya_distance([1, 0], [0, 1]) == math.inf
    assert bhattacharyya_distance([1 - 9e-7, 0], [0, 1 - 9e-7]) == math.inf
    for x, y in ((1e-200, 1e-200), (smallest, 3 * smallest), (1e-320, 7e-320), (smallest, 1e-9)):
        p, q = [1, 0, x], [0, 1, y]
        result = bhattacharyya_distance(p, q)
        assert result == pytest.approx(exact_bhattacharyya(p, q), rel=1e-15)


@pytest.mark.parametrize("change", [1e-1, 1e-4, 1e-8, 1e-12])
def test_bhattacharyya_of_close_distributions_is_accurate(change: float) -> None:
    # Arrange: the logarithm of the rounded sum has few or no correct digits here.
    generator = np.random.default_rng(5)
    p = generator.dirichlet(np.ones(50))
    q = p * (1 + change * generator.uniform(-1, 1, 50))
    q /= q.sum()

    # Act & Assert
    result = bhattacharyya_distance(p, q)
    assert result == pytest.approx(exact_bhattacharyya(p, q), rel=1e-14, abs=0)
    assert result > 0


def test_bhattacharyya_of_equal_rounded_distributions_is_zero() -> None:
    # Arrange: the sums of these numbers differ from 1 by about 1e-7.
    generator = np.random.default_rng(6)

    # Act & Assert
    for _ in range(100):
        shares = generator.random(1000, dtype=np.float32)
        shares /= shares.sum()
        result = bhattacharyya_distance(shares, shares)
        assert result == 0
        assert math.copysign(1, result) == 1


def test_bhattacharyya_corrects_the_error_of_the_sums() -> None:
    # Arrange
    p, q = np.array([0.36, 0.64]), np.array([0.64, 0.36])

    # Act & Assert: also for different lists, and for two errors with the same sign.
    for first in (1 - 9e-7, 1 + 9e-7):
        for second in (1 - 9e-7, 1 + 9e-7):
            assert bhattacharyya_distance(p * first, p * second) < 1e-12
            result = bhattacharyya_distance(p * first, q * second)
            assert result == pytest.approx(math.log(25 / 24), rel=0, abs=1e-12)


def test_bhattacharyya_of_known_distributions() -> None:
    # Arrange: the exact distances of two exponential and of two normal distributions.
    times = np.append(np.arange(0, 60, 0.01), math.inf)
    first, second = (-np.diff(np.exp(-times / mean)) for mean in (1, 2))
    edges = np.linspace(-20, 20, 4001)
    normal = normal_cells(0, 1, edges), normal_cells(1, 2, edges)

    # Act & Assert: cells only hide differences.
    for cells, exact in (
        ((first, second), math.log(9 / 8) / 2),
        (normal, 1 / 20 + math.log(5 / 4) / 2),
    ):
        result = bhattacharyya_distance(*cells)
        assert exact * (1 - 1e-4) < result < exact


def test_bhattacharyya_of_independent_features_adds_up() -> None:
    # Arrange
    generator = np.random.default_rng(7)
    p, q = generator.dirichlet(np.ones(4), 2)
    r, s = generator.dirichlet(np.ones(5), 2)

    # Act & Assert
    together = bhattacharyya_distance(np.outer(p, r).ravel(), np.outer(q, s).ravel())
    separate = bhattacharyya_distance(p, q) + bhattacharyya_distance(r, s)
    assert together == pytest.approx(separate, rel=1e-13)


# Minkowski distance.


@pytest.mark.parametrize(
    ("widths", "expected"),
    [
        (None, [1 / 2, math.sqrt(1 / 8), 1 / 4]),
        ([1, 1], [1 / 2, math.sqrt(1 / 8), 1 / 4]),
        ([1 / 2, 1 / 2], [1 / 2, 1 / 2, 1 / 2]),
        ([1, 4], [1 / 2, math.sqrt(5 / 64), 1 / 4]),
    ],
)
def test_minkowski_of_small_examples(widths: Any, expected: list[float]) -> None:
    # Act
    results = [
        minkowski_distance([0.5, 0.5], [0.25, 0.75], power, widths=widths)
        for power in (1, 2, math.inf)
    ]

    # Assert
    assert results == pytest.approx(expected, rel=1e-15)


@pytest.mark.parametrize("power", [1, 1.5, 2, 3, 20, 600, 1e5, 1e12, math.inf])
def test_minkowski_matches_the_definition(power: float) -> None:
    # Arrange: the direct formula underflows or overflows for the higher powers.
    generator = np.random.default_rng(9)

    # Act & Assert: the rounded exponent of the width limits the accuracy for extreme widths.
    for digits, tolerance in ((0, 3e-15), (3, 3e-15), (100, 1e-13), (300, 1e-13)):
        for cells in (1, 2, 9, 40):
            p, q = generator.dirichlet(np.ones(cells), 2)
            widths = 10 ** generator.uniform(-digits, digits, cells)
            result = minkowski_distance(p, q, power, widths=widths if digits else None)
            expected = exact_minkowski(p, q, power, widths if digits else None)
            assert result == pytest.approx(expected, rel=tolerance, abs=0)


def test_minkowski_agrees_with_scipy() -> None:
    # Arrange
    distance = pytest.importorskip("scipy.spatial.distance")
    generator = np.random.default_rng(10)
    p, q = generator.dirichlet(np.ones(12), 2)
    widths = generator.uniform(0.1, 3, 12)

    # Act & Assert: its weights are the widths, and its points are the heights.
    for power in (1, 1.7, 2, 4):
        expected = distance.minkowski(p / widths, q / widths, power, w=widths)
        assert minkowski_distance(p, q, power, widths=widths) == pytest.approx(expected, rel=1e-13)


def test_minkowski_of_known_densities() -> None:
    # Arrange: exponential distributions with the means 1 and 2, in cells of growing width.
    edges = np.append(0, np.geomspace(1e-3, 80, 4001))
    p, q = (-np.diff(np.exp(-edges / mean)) for mean in (1, 2))
    widths = np.diff(edges)

    # Act & Assert
    result = minkowski_distance(p, q, 2, widths=widths)
    assert result == pytest.approx(1 / math.sqrt(12), rel=1e-5)
    assert minkowski_distance(p, q, math.inf, widths=widths) == pytest.approx(1 / 2, rel=1e-3)


@pytest.mark.parametrize("power", [1, 2, 7.5, math.inf])
def test_minkowski_of_split_and_merged_cells(power: float) -> None:
    # Arrange: divisions by 4 are exact, so the split distributions are not rounded.
    generator = np.random.default_rng(11)

    # Act & Assert
    for _ in range(50):
        p, q = generator.dirichlet(np.ones(8), 2)
        widths = generator.uniform(0.1, 5, 8)
        with_widths = minkowski_distance(p, q, power, widths=widths)
        merged = [x.reshape(4, 2).sum(axis=1) for x in (p, q, widths)]
        assert minkowski_distance(*merged[:2], power, widths=merged[2]) <= with_widths * (1 + 1e-14)
        split = [np.repeat(x / 4, 4) for x in (p, q, widths)]
        result = minkowski_distance(*split[:2], power, widths=split[2])
        assert result == pytest.approx(with_widths, rel=5e-15)
        # Without widths, the number of cells changes the result.
        factor = 4 ** (1 / power - 1)
        expected = minkowski_distance(p, q, power) * factor
        assert minkowski_distance(*split[:2], power) == pytest.approx(expected, rel=5e-15)


def test_minkowski_is_a_metric_and_limited() -> None:
    # Arrange
    generator = np.random.default_rng(12)

    # Act & Assert
    for power in (1, 1.3, 2, 10, math.inf):
        for _ in range(50):
            p, q, r = generator.dirichlet(np.full(5, 0.4), 3)
            direct = minkowski_distance(p, r, power)
            detour = minkowski_distance(p, q, power) + minkowski_distance(q, r, power)
            assert direct <= detour * (1 + 1e-14)
            assert direct <= 2 ** (1 / power) * (1 + 1e-14)
    v = total_variation_distance(p, r)
    assert minkowski_distance(p, r, 1, widths=[1, 2, 3, 4, 5]) == pytest.approx(2 * v, rel=1e-15)


def test_minkowski_keeps_the_error_of_the_sums() -> None:
    # Act & Assert: the documentation promises that the sums are not corrected.
    for total in (1 - 9e-7, 1 + 9e-7):
        result = minkowski_distance([total, 0], [0, total], 1)
        assert result == pytest.approx(2 * total, rel=1e-15)


def test_minkowski_of_extreme_widths() -> None:
    # Act & Assert: the result can leave the range, also if the calculation gives NaN inside.
    for power in (600, math.inf):
        with pytest.raises(OverflowError, match="exceeds the range"):
            minkowski_distance([1, 0], [0, 1], power, widths=[1e-309, 1e-309])
    with pytest.raises(OverflowError, match="exceeds the range"):
        minkowski_distance([1, 0], [0, 1], 600, widths=[1e-309, 1])
    result = minkowski_distance([1, 0], [0, 1], 1, widths=[1e-309, 1])
    assert result == 2
    # The inverse of the width is not a float, but the height of the density is.
    result = minkowski_distance([1e-10, 1 - 1e-10], [0, 1], math.inf, widths=[1e-309, 1])
    assert result == pytest.approx(1e299, rel=1e-13)
    with np.errstate(all="raise"):
        assert minkowski_distance([1, 0, 1e-310], [0, 1, 0], 600, widths=[1, 2, 3]) > 0.99


@pytest.mark.parametrize(
    ("power", "error", "message"),
    [
        (0.5, ValueError, "at least 1, not 0.5; infinity is allowed"),
        (math.nan, ValueError, "at least 1"),
        (-math.inf, ValueError, "at least 1"),
        (True, TypeError, "real number"),
        ("2", TypeError, "real number"),
        (None, TypeError, "real number"),
        (Decimal("Infinity"), TypeError, "real number"),
        (np.array([math.inf]), TypeError, "real number"),
        (10**400, OverflowError, None),
    ],
)
def test_unsuitable_powers_raise(power: Any, error: type[Exception], message: str | None) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        minkowski_distance([0.5, 0.5], [0.25, 0.75], power)


@pytest.mark.parametrize(
    ("widths", "error", "message"),
    [
        ([1], ValueError, "one number for each of the 2 cells, not 1: .*numpy.diff"),
        ([0, 1, 2], ValueError, "one number for each of the 2 cells, not 3"),
        ([1, 0], ValueError, "positive. If .*increasing order"),
        ([1, -1], ValueError, "positive"),
        ([1, math.nan], ValueError, "finite"),
        ([1, math.inf], ValueError, "finite"),
        ([1, 10**400], OverflowError, None),
        (0.5, TypeError, None),
        ([True, True], TypeError, None),
        ([[1, 1]], UnsupportedCapabilityError, "one dimension"),
        (np.array([1, 2], dtype="timedelta64[h]"), TypeError, None),
        (np.ma.masked_array([1, 2], [True, False]), TypeError, None),
    ],
)
@pytest.mark.parametrize("power", [1, 2])
def test_unsuitable_widths_raise(
    power: float, widths: Any, error: type[Exception], message: str | None
) -> None:
    # Act & Assert: the widths are checked for the power 1, too, although they change nothing.
    with pytest.raises(error, match=message):
        minkowski_distance([0.5, 0.5], [0.25, 0.75], power, widths=widths)


# Relations between the distances.


def test_distances_satisfy_the_known_inequalities() -> None:
    # Arrange
    generator = np.random.default_rng(8)

    # Act & Assert
    for _ in range(200):
        p, q = generator.dirichlet(np.full(6, 0.5), 2)
        h, v = hellinger_distance(p, q), total_variation_distance(p, q)
        assert h**2 <= v * (1 + 1e-14)
        assert v <= h * math.sqrt(2 - h**2) * (1 + 1e-14)
        b = bhattacharyya_distance(p, q)
        assert -math.expm1(-b) == pytest.approx(h**2, rel=1e-13)
