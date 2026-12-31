"""Contract and reference tests of shape-constrained regression and window selection.

The references use rational numbers: all sets of knots for convex regression, the formula
with maxima and minima for isotonic regression, all pairs of intervals for Lepski's
selection, and separate fits without one observation for the bandwidth.
"""

import itertools
import math
import subprocess
import sys
from collections.abc import Callable, Sequence
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from axilentra import vectorization_checks as checks
from axilentra.errors import (
    BackendUnavailableError,
    ConvergenceError,
    UnknownBackendError,
    UnsupportedCapabilityError,
)
from axilentra.registry import get_method
from axilentra.statistics import (
    _shape_regression_scipy,
    convex_regression,
    isotonic_regression,
    lepski_selection,
    local_polynomial_bandwidth,
)

pytestmark = pytest.mark.consistency


def prediction_errors(x: Any, y: Any, **options: Any) -> Any:
    return local_polynomial_bandwidth(x, y, [2.5, 4, 8], **options).prediction_errors


SHAPES: dict[str, Callable[..., Any]] = {
    "statistics.isotonic_regression": isotonic_regression,
    "statistics.convex_regression": convex_regression,
}
METHODS = SHAPES | {"statistics.local_polynomial_bandwidth": prediction_errors}
X = [3.0, 0.0, 1.0, 5.0, 2.0, 4.0]
Y = [2.0, 1.0, 4.0, 3.0, 0.0, 7.0]


@pytest.fixture(params=METHODS.values(), ids=METHODS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


@pytest.fixture(params=SHAPES.values(), ids=SHAPES.keys())
def shape(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def solve(rows: list[list[Fraction]], values: list[Fraction]) -> list[Fraction] | None:
    """Solve linear equations by elimination; return None if they are dependent."""
    size = len(rows)
    table = [[*row, value] for row, value in zip(rows, values, strict=True)]
    for k in range(size):
        pivot = next((i for i in range(k, size) if table[i][k]), None)
        if pivot is None:
            return None
        table[k], table[pivot] = table[pivot], table[k]
        table[k] = [cell / table[k][k] for cell in table[k]]
        for i in range(size):
            if i != k:
                factor = table[i][k]
                table[i] = [a - factor * b for a, b in zip(table[i], table[k], strict=True)]
    return [row[-1] for row in table]


def fit_weighted(
    columns: list[list[Fraction]], y: list[Fraction], weights: list[Fraction]
) -> list[Fraction] | None:
    """Solve a least-squares problem with the normal equations."""

    def product(first: list[Fraction], second: list[Fraction]) -> Fraction:
        return sum((w * a * b for w, a, b in zip(weights, first, second, strict=True)), Fraction())

    return solve(
        [[product(a, b) for b in columns] for a in columns], [product(a, y) for a in columns]
    )


# Isotonic regression


def test_isotonic_regression_by_hand() -> None:
    # Arrange: the means at x = 1, 2, 3, 4 are 7/2, 2, 5, 3 with the weights 2, 1, 1, 1.
    x, y = [3, 1, 2, 1, 4], [5, 1, 2, 6, 3]

    # Act
    up = isotonic_regression(x, y)
    down = isotonic_regression(x, y, increasing=False)

    # Assert: without the weights, the first block would have the mean 11/4.
    np.testing.assert_allclose(up, np.array([4.0, 3, 3, 3, 4]), rtol=1e-15, strict=True)
    np.testing.assert_allclose(down, [3.5, 3.5, 3.5, 3.5, 3], rtol=1e-15)


def exact_isotonic(x: Sequence[float], y: Sequence[float]) -> list[Fraction]:
    """Take the largest over the starts of the smallest mean over the ends."""
    places = sorted(set(x))
    groups = [[Fraction(b) for a, b in zip(x, y, strict=True) if a == place] for place in places]
    values = {}
    for i, place in enumerate(places):
        values[place] = max(
            min(
                Fraction(sum(map(sum, groups[s : t + 1])), sum(map(len, groups[s : t + 1])))
                for t in range(i, len(places))
            )
            for s in range(i + 1)
        )
    return [values[place] for place in x]


def test_isotonic_regression_agrees_with_the_exact_formula() -> None:
    generator = np.random.default_rng(1)
    for count in [1, 2, 3, 5, 8, 12] * 6:
        # Arrange: some values of x are equal.
        x = generator.integers(0, 8, count).tolist()
        y = generator.integers(-9, 10, count).tolist()

        # Act & Assert
        expected = [float(value) for value in exact_isotonic(x, y)]
        np.testing.assert_allclose(isotonic_regression(x, y), expected, atol=1e-14)
        falling = isotonic_regression(x, y, increasing=False)
        mirrored = exact_isotonic(x, [-value for value in y])
        np.testing.assert_allclose(falling, [-float(value) for value in mirrored], atol=1e-14)


def test_isotonic_regression_uses_only_the_order_of_x() -> None:
    # Act & Assert
    expected = isotonic_regression(X, Y)
    np.testing.assert_array_equal(isotonic_regression(np.exp(X), Y), expected)


def test_ordered_data_of_different_magnitudes_are_not_changed() -> None:
    # Arrange: next to the median, the small values would disappear.
    y = [1e-20, 2e-19, 3e-18, 4e-17, 1, 2, 3, 4, 5]

    # Act & Assert
    np.testing.assert_array_equal(isotonic_regression(range(9), y), y)


def test_isotonic_regression_stays_in_the_range_of_the_response() -> None:
    # Arrange
    largest = sys.float_info.max

    # Act
    result = isotonic_regression([0, 1, 2], [-largest, largest, largest])

    # Assert: the second sample needs rounding.
    assert result.tolist() == [-largest, largest, largest]
    assert isotonic_regression([0, 1], [-0.9, 0.1 * 3]).tolist() == [-0.9, 0.1 * 3]


# Convex regression


def exact_convex(x: Sequence[float], y: Sequence[float]) -> list[Fraction]:
    """Try all sets of knots and keep the convex line with the smallest error."""
    places = [Fraction(place) for place in sorted(set(x))]
    groups = [
        [Fraction(b) for a, b in zip(x, y, strict=True) if Fraction(a) == place] for place in places
    ]
    means = [Fraction(sum(group), len(group)) for group in groups]
    weights = [Fraction(len(group)) for group in groups]
    if len(places) <= 2:
        best = means
    else:
        smallest = None
        for count in range(len(places) - 1):
            for knots in itertools.combinations(places[1:-1], count):
                columns = [[Fraction(1)] * len(places), places]
                columns += [[max(a - knot, Fraction()) for a in places] for knot in knots]
                changes = fit_weighted(columns, means, weights)
                assert changes is not None
                if min(changes[2:], default=0) < 0:
                    continue
                line = [
                    sum((c * a for c, a in zip(changes, row, strict=True)), Fraction())
                    for row in zip(*columns, strict=True)
                ]
                error = sum(w * (a - b) ** 2 for w, a, b in zip(weights, means, line, strict=True))
                if smallest is None or error < smallest:
                    smallest, best = error, line
    values = dict(zip(places, best, strict=True))
    return [values[Fraction(place)] for place in x]


def test_convex_regression_by_hand() -> None:
    # Act
    result = convex_regression([0, 1, 3, 4], [0, 3, 0, 2])

    # Assert: the slopes are -3/14, -3/14 and 19/14.
    expected = np.array([9 / 7, 15 / 14, 9 / 14, 2])
    np.testing.assert_allclose(result, expected, rtol=1e-14, strict=True)
    # Without the weights of equal x, all values would be 1.
    np.testing.assert_allclose(convex_regression([1, 0, 1, 2], [2, 0, 4, 0]), 1.5, rtol=1e-14)


@pytest.mark.parametrize("kind", ["grid", "neighbors", "irregular"])
def test_convex_regression_agrees_with_all_sets_of_knots(kind: str) -> None:
    generator = np.random.default_rng(2)
    for count in [1, 2, 3, 4, 5, 6, 7, 8] * 4:
        # Arrange
        x = generator.integers(0, 9, count) * 0.1
        if kind == "neighbors":
            x = np.where(generator.random(count) < 0.4, np.nextafter(x, 9), x)
        elif kind == "irregular":
            x = np.exp(20 * generator.random(count))
        y = generator.integers(-4, 5, count).astype(float)

        # Act
        result = convex_regression(x, y)
        concave = convex_regression(x, y, convex=False)

        # Assert
        expected = [float(value) for value in exact_convex(x.tolist(), y.tolist())]
        np.testing.assert_allclose(result, expected, atol=1e-12)
        mirrored = exact_convex(x.tolist(), (-y).tolist())
        np.testing.assert_allclose(concave, [-float(value) for value in mirrored], atol=1e-12)


def close_values(kind: str, count: int, generator: np.random.Generator) -> np.ndarray:
    """Create values of x of which many are almost equal."""
    if kind == "decimal grid":
        return np.append(np.arange(1, count + 1) * 0.1, np.cumsum(np.full(count, 0.1)))
    if kind == "pairs":
        values = generator.random(count)
        return np.append(values, values + 1e-15)
    values = np.exp(30 * generator.random(count))
    return np.append(values, values * (1 + 2e-16))


@pytest.mark.parametrize("offset", [0, 1e9])
@pytest.mark.parametrize("kind", ["decimal grid", "pairs", "wide range"])
def test_convex_regression_of_almost_equal_values(kind: str, offset: float) -> None:
    generator = np.random.default_rng(3)
    for count in [10, 40, 150] * 5:
        # Arrange
        x = close_values(kind, count, generator)
        y = offset + 3 * (x / x.max() - 0.4) ** 2 + 0.3 * generator.normal(size=len(x))

        # Act: an inaccurate result would raise an error.
        result = convex_regression(x, y)

        # Assert: the residuals are perpendicular to constants, to x and to the result.
        rest = y - result
        limit = 1e-9 if offset == 0 else 1e-4
        for direction in (np.ones(len(x)), x / x.max(), result - offset):
            assert abs(rest @ direction) <= limit * len(x)
        # The sums of the residuals times the distances to a point must not be positive.
        order = np.argsort(x)
        places, rest = x[order] / x.max(), rest[order]
        sums = places * np.cumsum(rest) - np.cumsum(rest * places)
        assert sums.max() <= limit * len(x)


def test_large_sample_of_a_convex_curve() -> None:
    # Arrange
    generator = np.random.default_rng(4)
    x = generator.random(20_000)
    truth = (x - 0.3) ** 2

    # Act
    result = convex_regression(x, truth + 0.1 * generator.normal(size=len(x)))

    # Assert: the convex shape removes most of the noise.
    assert np.sqrt(np.mean((result - truth) ** 2)) < 0.005


def test_convex_data_are_not_changed() -> None:
    # Arrange
    x = np.linspace(-1, 2, 50)

    # Act & Assert
    np.testing.assert_allclose(convex_regression(x, x**2), x**2, atol=1e-14)
    np.testing.assert_allclose(convex_regression(x, -np.abs(x), convex=False), -np.abs(x))


@pytest.mark.filterwarnings("error")
def test_distances_of_very_different_magnitudes_give_no_warning() -> None:
    # Arrange: the share of a neighbor can be 0.
    x = [-1e-41, -1e172, -1e158, -1e-185, -1e-235]

    # Act
    result = convex_regression(x, [1, 0, -2, 3, 1])

    # Assert
    assert np.isfinite(result).all()
    with pytest.raises(ConvergenceError):
        convex_regression([1e-66, 1e-60, -1e289], [0, 2, 1])


def test_convex_result_beyond_double_precision_raises() -> None:
    # Act & Assert: for (-1, 1, 1), the last fitted value is 4/3.
    np.testing.assert_allclose(convex_regression([0, 1, 2], [-1, 1, 1]), [-2 / 3, 1 / 3, 4 / 3])
    with pytest.raises(OverflowError, match="range of double precision"):
        convex_regression([0, 1, 2], [-1.7e308, 1.7e308, 1.7e308])


def test_inaccurate_convex_result_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: without new knots, the first straight line remains.
    monkeypatch.setattr(_shape_regression_scipy, "_choose_knots", lambda *_: np.array([]))

    # Act & Assert: also if a large constant is added.
    for offset in (0, 1e6):
        with pytest.raises(ConvergenceError, match="round x first"):
            convex_regression([0, 1, 2, 3], [offset + 1, offset, offset, offset + 1])


@pytest.mark.parametrize("shift", [3e-11, 1e-6, 1e-3])
def test_wrong_line_is_rejected(monkeypatch: pytest.MonkeyPatch, shift: float) -> None:
    # Arrange: too small values at the knots, so that no point asks for a new knot.
    fit = _shape_regression_scipy._fit_line
    monkeypatch.setattr(_shape_regression_scipy, "_fit_line", lambda *a: fit(*a) - shift)

    # Act & Assert
    with pytest.raises(ConvergenceError):
        convex_regression(X, np.square(X))


def test_bound_of_the_loss_covers_the_distance_to_the_minimum() -> None:
    # Arrange
    generator = np.random.default_rng(12)
    ratios = []
    while len(ratios) < 300:
        count = int(generator.integers(4, 12))
        points = np.sort(generator.random(count))
        weights = generator.integers(1, 4, count).astype(float)
        target = generator.uniform(-1, 1, count)
        knots = np.flatnonzero(np.r_[True, generator.random(count - 2) < 0.3, True])
        problem = (points, target, weights)
        line = _shape_regression_scipy._fit_line(*problem, knots)
        if (_shape_regression_scipy._find_bends(points[knots], line) < 0).any():
            continue
        smallest = _shape_regression_scipy._fit_convex(*problem)
        distance = _shape_regression_scipy._loss(*problem, knots, line) - 0.5 * np.sum(
            weights * (target - smallest) ** 2
        )

        # Act
        bound = _shape_regression_scipy._find_pulls(*problem, knots, line)[1]
        if distance > 1e-9:
            ratios.append(bound / distance)

    # Assert: the bound is valid, and a much smaller one would not be.
    assert 1 <= min(ratios) < 20


def test_knots_are_removed_one_after_another_if_the_quick_way_fails() -> None:
    # Arrange: a rare sample for which removing all concave knots at once is not enough.
    x = np.arange(300) / 300
    y = 5 * (x - 0.5) ** 2 + 0.1 * np.random.default_rng(715).normal(size=300)

    # Act
    result = convex_regression(x, y)

    # Assert: the conditions of the minimum. The residuals are perpendicular to the result
    # and to straight lines, and no hinge function improves the fit.
    residuals = y - result
    hinges = np.maximum(np.subtract.outer(x, x), 0)
    assert np.diff(result, 2).min() > -1e-12
    assert abs(residuals @ result) < 1e-10
    assert abs(residuals.sum()) < 1e-10
    assert abs(residuals @ x) < 1e-10
    assert (residuals @ hinges).max() < 1e-10


@pytest.mark.parametrize("unit", [1, 5e-324])
def test_removing_knots_one_after_another_gives_the_same_result(
    monkeypatch: pytest.MonkeyPatch, unit: float
) -> None:
    # Arrange: the noise leads to many knots that must be removed again.
    x = np.arange(400)
    y = (x / 200 - 1) ** 2 + np.random.default_rng(13).normal(scale=0.1, size=400)
    add_knots = _shape_regression_scipy._add_knots
    tried: list[bool] = []
    error = 0

    def spy(*problem: Any, quick: bool) -> Any:
        """Record the way; with an error, the quick one is useless and the other must follow."""
        tried.append(quick)
        knots, line = add_knots(*problem, quick=quick)
        return knots, line + error * quick

    monkeypatch.setattr(_shape_regression_scipy, "_add_knots", spy)

    # Act
    expected = convex_regression(x * unit, y)
    usual = tried.copy()
    tried.clear()
    error = 1
    result = convex_regression(x * unit, y)

    # Assert
    assert len(usual) > 1
    assert all(usual)
    assert tried.count(True) == tried.count(False) > 1
    np.testing.assert_allclose(result, expected, atol=1e-12)


def test_long_straight_line_is_accepted() -> None:
    # Arrange: rounding errors of the equations grow with the number of points.
    x = np.arange(1e6)

    # Act & Assert
    np.testing.assert_allclose(convex_regression(x, 1 - 7 * x), 1 - 7 * x, rtol=1e-12, atol=1e-6)


@pytest.mark.parametrize("unit", [5e-324, 1e-310])
def test_smallest_distances_do_not_matter(unit: float) -> None:
    # Arrange: a slope would exceed the range of double precision.
    generator = np.random.default_rng(14)
    x = generator.integers(0, 30, 30)
    y = (x / 30 - 0.4) ** 2 + 0.05 * generator.normal(size=30)

    # Act
    with np.errstate(all="raise"):
        result = convex_regression(x * unit, y)

    # Assert
    np.testing.assert_allclose(result, convex_regression(x, y), rtol=1e-13)


def test_sums_of_segments_agree_with_a_loop() -> None:
    # Arrange
    generator = np.random.default_rng(5)
    values = generator.normal(size=200)
    knots = np.sort(generator.choice(199, 20, replace=False)) + 1
    start, length = knots[:-1], np.diff(knots) - 1
    assert (length == 0).any()
    expected = np.zeros(200)
    for first, count in zip(start, length, strict=True):
        for k in range(count):
            expected[first + k] = math.fsum(values[first : first + k + 1])

    # Act
    result = _shape_regression_scipy._sum_segments(values, start, length)

    # Assert
    np.testing.assert_allclose(result, expected, atol=1e-14)


# Both shapes


def test_simple_shapes(shape: Callable[..., Any]) -> None:
    # Act & Assert
    np.testing.assert_array_equal(shape([3], [7]), np.array([7.0]), strict=True)
    np.testing.assert_array_equal(shape([1, 0], [5, 2]), [5, 2])
    np.testing.assert_array_equal(shape([1, 1, 1], [1, 2, 6]), [3, 3, 3])
    np.testing.assert_array_equal(shape(X, [0.1] * 6), [0.1] * 6)
    np.testing.assert_allclose(shape([0, 5e-324, 1e-323], [2, 2, 5]), [2, 2, 5], rtol=1e-15)


@pytest.mark.parametrize(
    ("function", "name"), [(isotonic_regression, "increasing"), (convex_regression, "convex")]
)
def test_direction_must_be_a_boolean(function: Callable[..., Any], name: str) -> None:
    # Act & Assert
    np.testing.assert_array_equal(
        function(X, Y, **{name: np.False_}), function(X, Y, **{name: False})
    )
    for value in (1, "yes", None):
        with pytest.raises(TypeError, match=f"{name} must be True or False"):
            function(X, Y, **{name: value})


def test_missing_scipy_gives_an_actionable_error(shape: Callable[..., Any]) -> None:
    # Arrange
    code = (
        "import sys; sys.modules['scipy'] = None\n"
        f"from axilentra.statistics import {shape.__name__} as run\n"
        "from axilentra.errors import BackendUnavailableError\n"
        "try: run([0, 1], [0, 1])\n"
        "except BackendUnavailableError as error: print(error)\n"
    )

    # Act
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)

    # Assert
    assert 'pip install "axilentra[scipy]"' in done.stdout
    assert issubclass(BackendUnavailableError, Exception)


# Lepski's selection


def test_selection_by_hand() -> None:
    # Act: the common parts end with [3, 4] and an empty one; then with [3, 4].
    first = lepski_selection([0, 5, 9], [4, 2, 1], 1)
    second = lepski_selection([0, 5, 3], [4, 2, 1], 1)

    # Assert
    assert type(first) is int
    assert (first, second) == (1, 2)
    # The third candidate agrees with both others, but the second one ends the search.
    assert lepski_selection([0, 7, 4], [4, 2, 1], 1) == 0


def test_selection_agrees_with_all_pairs() -> None:
    generator = np.random.default_rng(6)
    for count in [1, 2, 3, 5, 8] * 60:
        # Arrange
        estimates = generator.integers(-9, 10, count).tolist()
        errors = generator.integers(0, 9, count).tolist()
        threshold = float(generator.choice([0.5, 1, 2]))
        expected = 0
        while expected + 1 < count and all(
            abs(estimates[expected + 1] - estimates[j])
            <= Fraction(threshold) * (errors[expected + 1] + errors[j])
            for j in range(expected + 1)
        ):
            expected += 1

        # Act & Assert
        assert lepski_selection(estimates, errors, threshold) == expected


def test_selection_for_several_problems() -> None:
    # Arrange
    generator = np.random.default_rng(7)
    estimates, errors = generator.normal(size=(6, 4, 3)), generator.random((6, 4, 3))

    # Act
    result = lepski_selection(estimates, errors, 1.5)

    # Assert
    assert isinstance(result, np.ndarray)
    assert result.dtype == np.int64 and result.shape == (4, 3)
    for i, j in np.ndindex(4, 3):
        assert result[i, j] == lepski_selection(estimates[:, i, j], errors[:, i, j], 1.5)
    turned = lepski_selection(
        np.moveaxis(estimates, 0, -1), np.moveaxis(errors, 0, -1), 1.5, axis=-1
    )
    np.testing.assert_array_equal(turned, result)
    assert np.shape(lepski_selection(np.zeros((3, 0)), np.zeros((3, 0)), 1)) == (0,)


def test_selection_at_the_limits_of_double_precision() -> None:
    # Act & Assert
    with np.errstate(all="raise"):
        assert lepski_selection([1e308, -1e308, 0], [1e308, 1e308, 1e308], 10) == 2
        assert lepski_selection([1e308, -1e308], [1e300, 1e300], 1) == 0
        assert lepski_selection([0, 5e-324], [1e-320, 0], 1) == 1
    assert lepski_selection([1, 1, 2], [0, 0, 0], 3) == 1


@pytest.mark.parametrize(
    ("arguments", "options", "error", "message"),
    [
        (([1, 2], [1], 1), {}, ValueError, "same shape"),
        (([[1, 2]], [1, 2], 1), {}, ValueError, "same shape"),
        (([], [], 1), {}, ValueError, "at least one candidate"),
        ((np.zeros((3, 0)), np.zeros((3, 0)), 1), {"axis": 1}, ValueError, "at least one"),
        (([1, math.nan], [1, 1], 1), {}, ValueError, "estimates must be finite"),
        (([1, 2], [1, math.inf], 1), {}, ValueError, "standard_errors must be finite"),
        (([1, 2], [1, -1], 1), {}, ValueError, "must not be negative"),
        (([1, 2], [1, 1], 0), {}, ValueError, "threshold must be finite and above 0"),
        (([1, 2], [1, 1], math.inf), {}, ValueError, "threshold"),
        (([1, 2], [1, 1], True), {}, TypeError, "threshold"),
        (([1, 2], [1, 1], 1), {"axis": 1}, ValueError, "axis 1 is out of range"),
        (([1, 2], [1, 1], 1), {"axis": None}, TypeError, "axis must be an integer"),
        ((["a"], [1], 1), {}, TypeError, "estimates"),
        (([1], np.array([1j]), 1), {}, TypeError, "standard_errors"),
        ((1, 1, 1), {}, TypeError, "sequence or an array"),
        (([1], [1], 1), {"backend": "other"}, UnknownBackendError, "other"),
    ],
)
def test_invalid_selections_raise(
    arguments: Any, options: Any, error: type[Exception], message: str
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        lepski_selection(*arguments, **options)


# Bandwidth of local polynomials


def test_bandwidth_by_hand() -> None:
    # Act
    means = local_polynomial_bandwidth([0, 1, 2], [0, 1, 0], [1.5, 3], degree=0)
    lines = local_polynomial_bandwidth([0, 1, 2, 3], [0, 1, 0, 3], [4, 1.5, 2, 3])

    # Assert
    assert type(means.bandwidth) is float
    assert (means.bandwidth, lines.bandwidth) == (3, 4)
    expected = np.sqrt([1, 99 / 169])
    np.testing.assert_allclose(means.prediction_errors, expected, rtol=1e-14, strict=True)
    expected = np.array([math.sqrt(57687 / 18050), math.inf, math.inf, math.sqrt(10255 / 1681)])
    np.testing.assert_allclose(lines.prediction_errors, expected, rtol=1e-14)


def exact_prediction_error(
    x: Sequence[float], y: Sequence[float], width: float, degree: int
) -> float:
    """Remove each observation, and fit a polynomial to the others."""
    total = Fraction()
    for i, (place, value) in enumerate(zip(x, y, strict=True)):
        near = [j for j in range(len(x)) if j != i and abs(x[j] - place) < width]
        offsets = [Fraction(x[j]) - Fraction(place) for j in near]
        weights = [1 - (offset / Fraction(width)) ** 2 for offset in offsets]
        columns = [[offset**power for offset in offsets] for power in range(degree + 1)]
        parameters = fit_weighted(columns, [Fraction(y[j]) for j in near], weights)
        if parameters is None:
            return math.inf
        total += (Fraction(value) - parameters[0]) ** 2
    return math.sqrt(total / len(x))


@pytest.mark.parametrize("degree", [0, 1, 2, 3])
def test_prediction_errors_agree_with_separate_fits(degree: int) -> None:
    generator = np.random.default_rng(8)
    widths = [30, 1.5, 2, 3, 5.5, 9]
    for count in [6, 8, 11] * 4:
        # Arrange: some values of x are equal.
        x = generator.integers(0, 12, count).tolist()
        y = generator.integers(-5, 6, count).tolist()
        expected = [exact_prediction_error(x, y, width, degree) for width in widths]
        if min(expected) == math.inf:
            continue

        # Act
        result = local_polynomial_bandwidth(x, y, widths, degree=degree)

        # Assert
        np.testing.assert_allclose(result.prediction_errors, expected, rtol=1e-11, atol=1e-11)
        smallest = min(expected)
        assert expected[widths.index(result.bandwidth)] == pytest.approx(smallest, abs=1e-9)


@pytest.mark.parametrize("step", [0.1, 0.3, 0.7])
@pytest.mark.parametrize("offset", [0, 1e3, 1e8])
def test_neighbors_at_the_distance_of_the_bandwidth_do_not_count(
    step: float, offset: float
) -> None:
    # Arrange: rounding makes some distances slightly smaller than the bandwidth.
    x = offset + step * np.arange(20)

    # Act
    result = local_polynomial_bandwidth(x, np.arange(20) % 3, [step, 2 * step, 9 * step])

    # Assert: with the double step, the first observation has one neighbor.
    assert np.isinf(result.prediction_errors).tolist() == [True, True, False]


def test_rounded_distances_do_not_add_neighbors() -> None:
    # Arrange: rounding makes the third observation closer than two steps, at both ends.
    grids = 1e8 + 0.1 * (np.arange(200)[:, np.newaxis] + np.arange(13))
    inward = (grids[:, 2] - grids[:, 0] < 0.2) & (grids[:, -1] - grids[:, -3] < 0.2)
    assert inward.any()

    # Act & Assert: the first and the last observation have one neighbor, too few for a line.
    for x in grids[inward]:
        errors = local_polynomial_bandwidth(x, np.arange(13) % 3, [0.2, 0.9]).prediction_errors
        assert np.isinf(errors).tolist() == [True, False]


def test_small_differences_of_the_errors_decide() -> None:
    # Arrange: a line with a very small bend.
    x = np.arange(20)

    # Act & Assert
    assert local_polynomial_bandwidth(x, x + 1e-7 * x**2, [10, 2.5, 40]).bandwidth == 2.5


def test_large_constant_in_the_response_does_not_matter() -> None:
    # Arrange
    generator = np.random.default_rng(15)
    x = np.arange(40)
    y = np.round(9 * np.sin(x / 4)) + generator.integers(-1, 2, 40)

    # Act
    expected = local_polynomial_bandwidth(x, y, [2.5, 4, 40])
    result = local_polynomial_bandwidth(x, y + 2.0**40, [2.5, 4, 40])

    # Assert
    assert result.bandwidth == expected.bandwidth < 40
    np.testing.assert_allclose(result.prediction_errors, expected.prediction_errors, rtol=1e-13)


def test_equal_errors_select_the_largest_bandwidth() -> None:
    # Arrange
    x = np.arange(20)

    # Act & Assert: all bandwidths but the first predict a line exactly.
    widths = [1.5, 10, 40, 2.5]
    assert local_polynomial_bandwidth(x, 3 * x + 1, widths).bandwidth == 40
    assert local_polynomial_bandwidth(x, [7] * 20, widths).bandwidth == 40
    assert local_polynomial_bandwidth(x, x**3, [5, 9, 30], degree=3).bandwidth == 30


def test_isolated_observation_excludes_small_bandwidths() -> None:
    # Arrange
    x = [*range(10), 100]

    # Act
    result = local_polynomial_bandwidth(x, range(11), [5, 95, 200])

    # Assert
    assert np.isinf(result.prediction_errors).tolist() == [True, False, False]
    with pytest.raises(ValueError, match=r"with 20\.0, .* near x = 100\.0 .* lower the degree"):
        local_polynomial_bandwidth(x, range(11), [20, 5])


@pytest.mark.parametrize(
    ("x", "degree"), [([5], 0), ([5, 5, 5], 1), ([1, 2], 1), ([1, 1, 2, 2], 2), ([1, 2, 3], 10**9)]
)
def test_too_few_different_values_raise(x: list[float], degree: int) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="no bandwidth has enough neighbors"):
        local_polynomial_bandwidth(x, x, [1, 1e300], degree=degree)


def test_tiny_bandwidths_use_equal_values_only() -> None:
    # Act
    x = np.array([1, 1, 9, 9]) * 1e300
    result = local_polynomial_bandwidth(x, [0, 2, 5, 5], [1e-320, 1e308], degree=0)

    # Assert: each observation is predicted by the other one with the same x.
    assert result.prediction_errors[0] == pytest.approx(math.sqrt(2), rel=1e-14)


def test_blocks_do_not_change_the_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    from axilentra.statistics import _local_polynomial_bandwidth_numpy as module

    x, y = np.random.default_rng(9).random((2, 200))
    expected = local_polynomial_bandwidth(x, y, [0.2, 0.9]).prediction_errors

    # Act
    monkeypatch.setattr(module, "_BLOCK_SIZE", 1000)
    result = local_polynomial_bandwidth(x, y, [0.2, 0.9]).prediction_errors

    # Assert
    np.testing.assert_allclose(result, expected, rtol=1e-13)


def test_prediction_error_beyond_double_precision_raises() -> None:
    # Act & Assert
    with pytest.raises(OverflowError, match="prediction error"):
        local_polynomial_bandwidth([0, 1, 2, 3], [-1.7e308, 1.7e308, -1.7e308, 1.7e308], [2.5, 4])


@pytest.mark.parametrize(
    ("widths", "options", "error", "message"),
    [
        ([], {}, ValueError, "at least one number"),
        (3, {}, TypeError, "bandwidths must be a sequence"),
        ([[3]], {}, ValueError, "bandwidths must have one dimension, not 2"),
        ([3, 0], {}, ValueError, "bandwidths must be positive"),
        ([3, -1], {}, ValueError, "bandwidths must be positive"),
        ([3, math.nan], {}, ValueError, "bandwidths must be finite"),
        ([math.inf], {}, ValueError, "bandwidths must be finite"),
        ([True], {}, TypeError, "bandwidths"),
        (["3"], {}, TypeError, "bandwidths"),
        ([3], {"degree": -1}, ValueError, "degree must be at least 0"),
        ([3], {"degree": 1.0}, TypeError, "degree must be an integer"),
        ([3], {"degree": True}, TypeError, "degree must be an integer"),
    ],
)
def test_invalid_candidates_raise(
    widths: Any, options: Any, error: type[Exception], message: str
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        local_polynomial_bandwidth(X, Y, widths, **options)


# All methods with pairs of observations


def test_order_of_the_observations_does_not_matter(method: Callable[..., Any]) -> None:
    # Arrange
    generator = np.random.default_rng(10)
    x, y = generator.integers(0, 8, 30), generator.normal(size=30)
    order = generator.permutation(30)

    # Act
    result, mixed = method(x, y), method(x[order], y[order])

    # Assert
    expected = result[order] if len(result) == 30 else result
    np.testing.assert_allclose(mixed, expected, rtol=1e-12, atol=1e-13)


@pytest.mark.parametrize(
    ("x", "y", "error", "message"),
    [
        ([], [], ValueError, "at least one observation"),
        ([1, 2], [1], ValueError, "same number of observations"),
        ([1, math.nan], [1, 2], ValueError, "x must be finite"),
        ([1, 2], [1, math.inf], ValueError, "y must be finite"),
        ([[1], [2]], [1, 2], UnsupportedCapabilityError, "x must have one dimension"),
        ([1, 2], [[1], [2]], UnsupportedCapabilityError, "y must have one dimension"),
        (1, 1, TypeError, "sequence or an array"),
        (["a", "b"], [1, 2], TypeError, "x"),
        ([1, 2], np.array([1j, 2]), TypeError, "y"),
        (np.ma.array([1, 2], mask=[0, 1]), [1, 2], TypeError, "masked"),
        ([1, 10**400], [1, 2], OverflowError, "double precision|too large"),
    ],
)
def test_invalid_observations_raise(
    method: Callable[..., Any], x: Any, y: Any, error: type[Exception], message: str
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        method(x, y)


def test_unknown_backend_raises(method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(UnknownBackendError, match="other"):
        method(X, Y, backend="other")


@pytest.mark.parametrize("identifier", METHODS)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    run = METHODS[identifier]
    expected = run(X, Y)

    # Act & Assert
    for dtype in get_method(identifier).backends[0].capabilities.dtypes:
        if dtype == "bool":
            result = run(X, np.array(Y) > 2)
            np.testing.assert_allclose(result, run(X, (np.array(Y) > 2) * 1.0))
        else:
            result = run(np.array(X, dtype=dtype), np.array(Y, dtype=dtype))
            np.testing.assert_allclose(result, expected, rtol=1e-6)
        assert result.dtype == np.float64


@pytest.mark.parametrize("exponent", [-1000, -900, 900, 1018])
def test_units_do_not_matter(method: Callable[..., Any], exponent: int) -> None:
    # Arrange
    scale = math.ldexp(1, exponent)
    expected = method(X, Y)

    # Act & Assert: the bandwidths have the unit of x, so scale only y for them.
    with np.errstate(all="raise"):
        result = method(X, np.array(Y) * scale)
        np.testing.assert_allclose(result / scale, expected, rtol=1e-12)
        if method is not prediction_errors:
            np.testing.assert_allclose(method(np.array(X) * scale, Y), expected, rtol=1e-12)
        else:
            errors = local_polynomial_bandwidth(
                np.array(X) * scale, Y, np.array([2.5, 4, 8]) * scale
            ).prediction_errors
            np.testing.assert_allclose(errors, expected, rtol=1e-12)


def test_x_can_use_the_whole_range_of_double_precision(method: Callable[..., Any]) -> None:
    # Arrange
    x = (np.array(X) - 2.5) / 2.5 * sys.float_info.max

    # Act
    if method is prediction_errors:
        width = sys.float_info.max
        result = local_polynomial_bandwidth(x, Y, [width]).prediction_errors
        expected = local_polynomial_bandwidth(X, Y, [2.5]).prediction_errors
    else:
        result, expected = method(x, Y), method(X, Y)

    # Assert
    np.testing.assert_allclose(result, expected, rtol=1e-12)


def test_strict_floating_point_settings_do_not_matter(method: Callable[..., Any]) -> None:
    # Arrange: numbers of very different magnitudes.
    generator = np.random.default_rng(16)
    for _ in range(20):
        x = [0, 5e-324, 1.7e308, -1.7e308, 1, 1e300]
        y = generator.choice([-1, 1], 6) * 10.0 ** generator.integers(-320, 300, 6)
        expected = method(x, y) if method is not prediction_errors else method(X, y)

        # Act
        with np.errstate(all="raise"):
            result = method(x, y) if method is not prediction_errors else method(X, y)

        # Assert
        np.testing.assert_array_equal(result, expected)


def test_input_is_not_modified_and_layout_does_not_matter(method: Callable[..., Any]) -> None:
    # Arrange
    x, y = np.array(X), np.array(Y)
    spread = np.zeros((6, 4))
    spread[:, 1], spread[:, 3] = x, y

    # Act & Assert
    result = checks.check_no_input_mutation(method, lambda _: (x, y))
    assert result.passed, result.details
    np.testing.assert_array_equal(method(spread[:, 1], spread[:, 3]), method(x, y))


def test_results_are_new_arrays(shape: Callable[..., Any]) -> None:
    # Arrange
    y = np.arange(5.0) ** 2

    # Act
    result = shape(np.arange(5.0), y)

    # Assert
    assert not np.shares_memory(result, y)
    assert result.flags.writeable


def test_methods_are_vectorized() -> None:
    # Arrange
    def pairs(count: int) -> tuple[np.ndarray, np.ndarray]:
        x, noise = np.random.default_rng(11).random((2, count))
        return x, (x - 0.5) ** 2 + noise

    def select(x: Any, y: Any) -> Any:
        return lepski_selection(np.column_stack((x, y)), np.column_stack((y, x)), 1, axis=1)

    def predict(x: Any, y: Any) -> Any:
        # About 100 neighbors, so that all observations fit into one block.
        return local_polynomial_bandwidth(x, y, [50 / len(x)], degree=0).prediction_errors

    # Act
    results = [
        checks.check_no_input_mutation(function, pairs)
        for function in (isotonic_regression, convex_regression, select, predict)
    ]
    for public in (*SHAPES.values(), lepski_selection, local_polynomial_bandwidth):
        results.append(checks.check_source(public))
    # The number of steps of convex regression depends on the data.
    for function in (isotonic_regression, select, predict):
        results.append(checks.check_interpreter_scaling(function, pairs, sizes=(256, 4096)))

    # Assert
    assert all(result.passed for result in results), checks.format_report(results)


def test_pandas_columns_are_accepted(method: Callable[..., Any]) -> None:
    # Arrange
    pandas = pytest.importorskip("pandas")
    table = pandas.DataFrame({"x": X, "y": Y}, index=[5, 3, 1, 9, 7, 2])

    # Act & Assert
    np.testing.assert_array_equal(method(table["x"], table["y"]), method(X, Y))
    np.testing.assert_array_equal(method(table["x"].convert_dtypes(), table["y"]), method(X, Y))


def test_bandwidth_selection_tolerates_strict_settings_for_tiny_values() -> None:
    # Arrange: the median of the responses is close to the smallest double.
    data = [0, 1, 2, 3], [3, -3, 5e-309, 2e-308], [9.0]
    expected = local_polynomial_bandwidth(*data, degree=0)

    # Act
    with np.errstate(all="raise"):
        result = local_polynomial_bandwidth(*data, degree=0)

    # Assert
    np.testing.assert_array_equal(result.prediction_errors, expected.prediction_errors)
