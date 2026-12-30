"""Contract and reference tests of conditional distributions and quantiles.

The references select the observations of each point with a loop and use rational
numbers.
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
from axilentra.statistics import conditional_distribution, conditional_quantile, quantile

pytestmark = pytest.mark.consistency

METHODS: dict[str, Callable[..., Any]] = {
    "statistics.conditional_distribution": conditional_distribution,
    "statistics.conditional_quantile": conditional_quantile,
}
FLOORS = [1, 2, 2, 3, 3, 4, 6]
MINUTES = [5, 1, 4, 2, 8, 6, 9]


@pytest.fixture(params=METHODS.values(), ids=METHODS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def select(x: Any, y: Any, point: float, radius: float) -> list[Any]:
    """Select the values of y by the documented condition with rounded limits."""
    low, high = point - radius, point + radius
    return [b for a, b in zip(x, y, strict=True) if low <= a <= high]


def share(x: Any, y: Any, point: float, threshold: float, radius: float) -> float:
    near = select(x, y, point, radius)
    return float(Fraction(sum(value <= threshold for value in near), len(near)))


def interpolate(x: Any, y: Any, point: float, probability: float, radius: float) -> float:
    near = sorted(map(Fraction, select(x, y, point, radius)))
    position = Fraction(probability) * (len(near) - 1)
    lower = math.floor(position)
    upper = min(lower + 1, len(near) - 1)
    return float(near[lower] + (near[upper] - near[lower]) * (position - lower))


REFERENCES = {conditional_distribution: share, conditional_quantile: interpolate}


def test_examples_by_hand() -> None:
    # Act & Assert
    assert conditional_distribution(FLOORS, MINUTES, 2.5, 4, radius=1) == 3 / 4
    assert conditional_distribution(FLOORS, MINUTES, 2, 1, radius=0) == 1 / 2
    assert conditional_quantile(FLOORS, MINUTES, 2.5, 0.5, radius=1) == 3
    assert conditional_quantile(FLOORS, MINUTES, 2.5, 0.3, radius=1) == pytest.approx(1.9)
    assert conditional_quantile(FLOORS, MINUTES, 2, 0.5, radius=0) == 5 / 2


@pytest.mark.parametrize("radius", [0, 0.3, 0.35, 1.0, 100.0])
@pytest.mark.parametrize("scale", [1e-300, 1.0, 1e300])
def test_results_match_a_loop(method: Callable[..., Any], radius: float, scale: float) -> None:
    # Arrange: on a grid of decimal fractions, rounding decides about some neighbors.
    generator = random.Random(4)
    x = [generator.randint(0, 30) / 10 for _ in range(400)]
    y = [scale * generator.randint(-8, 8) / 4 for _ in range(400)]
    points = sorted(set(x), key=lambda value: -value)
    levels = [0, 0.25, 0.5, 1]
    if method is conditional_distribution:
        levels = [scale * level for level in (-3, -0.25, 0, 1.5, 2)]
    reference = REFERENCES[method]

    # Act
    result = method(x, y, points, levels, radius=radius)

    # Assert
    expected = [[reference(x, y, point, level, radius) for point in points] for level in levels]
    assert result.dtype == np.float64
    np.testing.assert_allclose(result, expected, rtol=1e-15, atol=scale * 4e-16)
    if method is conditional_distribution:
        np.testing.assert_array_equal(result, expected)


def test_quantile_of_each_neighborhood_is_identical_to_quantile() -> None:
    # Arrange
    generator = np.random.default_rng(6)
    x, y = generator.random(size=300), generator.normal(size=300)
    points, levels = np.linspace(0.1, 0.9, 40), [0.05, 0.5, 0.9]

    # Act
    result = conditional_quantile(x, y, points, levels, radius=0.1)

    # Assert
    for column, point in zip(result.T, points, strict=True):
        near = y[(x >= point - 0.1) & (x <= point + 0.1)]
        np.testing.assert_array_equal(column, quantile(near, levels))


def test_a_large_radius_uses_all_observations() -> None:
    # Arrange: the limits overflow to infinities.
    generator = np.random.default_rng(7)
    x, y = generator.normal(size=30), generator.normal(size=30)

    # Act & Assert
    with np.errstate(all="raise"):
        assert conditional_quantile(x, y, 1e308, 0.3, radius=1.7e308) == quantile(y, 0.3)
        assert conditional_distribution(x, y, -1e308, 0.1, radius=1.7e308) == np.mean(y <= 0.1)


def test_properties_of_the_distribution() -> None:
    # Arrange
    generator = np.random.default_rng(8)
    x, y = generator.random(size=200), generator.normal(size=200)
    order = generator.permutation(200)
    thresholds = [-math.inf, -1, 0, 1, math.inf]

    # Act
    result = conditional_distribution(x, y, [0.2, 0.5], thresholds, radius=0.1)

    # Assert
    assert np.all(np.diff(result, axis=0) >= 0)
    np.testing.assert_array_equal(result[[0, -1]], [[0, 0], [1, 1]])
    np.testing.assert_array_equal(
        conditional_distribution(x[order], y[order], [0.2, 0.5], thresholds, radius=0.1), result
    )


def test_quantile_is_almost_the_inverse_of_the_distribution() -> None:
    # Arrange
    generator = np.random.default_rng(9)

    for count in (1, 2, 5, 30):
        x, y = np.zeros(count), generator.normal(size=count)
        for level in np.linspace(0.01, 0.99, 40):
            # Act
            value = conditional_quantile(x, y, 0.0, float(level), radius=0)
            reached = conditional_distribution(x, y, 0.0, value, radius=0)

            # Assert: rounding can move the result just below an observation.
            above = conditional_distribution(x, y, 0.0, value + 1e-12, radius=0)
            assert level - 1 / count < above
            assert reached < level + 1 / count
    # Equal values are an exception.
    same = conditional_quantile([0] * 10, [3] * 10, 0, 0.1, radius=0)
    assert conditional_distribution([0] * 10, [3] * 10, 0, same, radius=0) == 1


@pytest.mark.parametrize(
    ("points", "levels", "shape"),
    [
        (2, [0.5, 1], (2,)),
        ([2, 3, 2], 0.5, (3,)),
        ([2, 3, 2], [0.5, 1], (2, 3)),
        ([2], [0.5], (1, 1)),
        ([], 0.5, (0,)),
        ([], [0.5, 1], (2, 0)),
        ([2, 3], [], (0, 2)),
    ],
)
def test_shapes(method: Callable[..., Any], points: Any, levels: Any, shape: Any) -> None:
    # Act
    result = method(FLOORS, MINUTES, points, levels, radius=1)

    # Assert
    assert isinstance(result, np.ndarray)
    assert result.shape == shape
    assert type(method(FLOORS, MINUTES, 2, 0.5, radius=1)) is float


def test_missing_y_affects_only_its_neighborhood(
    method: Callable[..., Any], recwarn: pytest.WarningsRecorder
) -> None:
    # Arrange
    x, y = [1, 1, 2, 2, 3], [1.0, math.nan, 3.0, 4.0, math.inf]

    # Act
    result = method(x, y, [1, 2, 3], [0, 0.5], radius=0)

    # Assert
    np.testing.assert_array_equal(np.isnan(result), [[True, False, False]] * 2)
    np.testing.assert_array_equal(result[:, 1:], method(x[2:], y[2:], [2, 3], [0, 0.5], radius=0))
    assert not recwarn


def test_message_shows_all_digits_of_the_point() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=r"the point 1700000001\.0"):
        conditional_distribution([1700000000.0], [1], 1700000001, 1, radius=0)


def test_large_counts_and_limits_do_not_overflow() -> None:
    # Act & Assert
    count = 40_000
    assert conditional_distribution(np.zeros(count), np.arange(count), 0, 1e9, radius=0) == 1
    assert conditional_distribution([1, 1.5e308], [1, 2], 1e308, 1, radius=1e308) == 0.5


def test_infinite_y_are_ordered() -> None:
    # Arrange
    x, y = [0, 0, 0], [-math.inf, 1.0, math.inf]

    # Act & Assert
    assert conditional_quantile(x, y, 0, [0, 0.5, 1], radius=0).tolist() == [-math.inf, 1, math.inf]
    assert conditional_distribution(x, y, 0, -math.inf, radius=0) == pytest.approx(1 / 3)


@pytest.mark.parametrize(
    ("change", "error", "message"),
    [
        ({"x": []}, ValueError, "at least one"),
        ({"x": [], "y": [], "points": []}, ValueError, "at least one"),
        ({"x": [1, 2]}, ValueError, "same length, not 2 and 7"),
        ({"x": [1, 2], "points": []}, ValueError, "same length"),
        ({"x": [math.nan, *FLOORS[1:]]}, ValueError, "x"),
        ({"x": [math.inf, *FLOORS[1:]]}, ValueError, "x"),
        ({"points": math.nan}, ValueError, "points"),
        ({"points": [1, math.inf]}, ValueError, "points"),
        ({"points": [[1]]}, ValueError, "points must be one number"),
        ({"points": True}, TypeError, "points"),
        ({"points": "1"}, TypeError, "real number"),
        ({"points": [2, 5, 7]}, ValueError, r"within the radius 0\.0 of the point 5\.0"),
        ({"levels": math.nan}, ValueError, "NaN|between 0 and 1"),
        ({"levels": [[0.5]]}, ValueError, "one-dimensional"),
        ({"levels": [True]}, TypeError, "booleans"),
        ({"radius": -1}, ValueError, "radius"),
        ({"radius": math.nan}, ValueError, "radius"),
        ({"radius": math.inf}, ValueError, "radius"),
        ({"radius": True}, TypeError, "radius"),
        ({"radius": "1"}, TypeError, "radius"),
        ({"backend": "scipy"}, UnknownBackendError, "scipy"),
        ({"x": [[1], [2]]}, UnsupportedCapabilityError, "x must have one dimension, not 2"),
        ({"y": 3.0}, (TypeError, UnsupportedCapabilityError), "sequence|dimension|array"),
    ],
)
def test_unsuitable_arguments_raise(
    method: Callable[..., Any], change: dict[str, Any], error: Any, message: str
) -> None:
    # Arrange
    arguments: dict[str, Any] = {"x": FLOORS, "y": MINUTES, "points": 2, "levels": 0.5}
    options = {"radius": 0} | {key: change[key] for key in change if key in ("radius", "backend")}
    arguments |= {key: change[key] for key in change if key in arguments}

    # Act & Assert
    with pytest.raises(error, match=message):
        method(*arguments.values(), **options)


def test_probabilities_outside_the_range_raise() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="between 0 and 1"):
        conditional_quantile(FLOORS, MINUTES, 2, 1.1, radius=0)


@pytest.mark.parametrize(
    "values",
    [
        "12",
        ["1", "2"],
        [1j, 2.0],
        [None, 2.0],
        np.array([1, 2], dtype=object),
        np.array([1, 2], dtype="m8[s]"),
        np.ma.masked_array([1.0, 2.0], mask=[0, 1]),
    ],
)
def test_unsupported_samples_raise(method: Callable[..., Any], values: Any) -> None:
    # Act & Assert: check both samples.
    with pytest.raises(TypeError):
        method(values, [1.0, 2.0], 1, 0.5, radius=9)
    with pytest.raises(TypeError):
        method([1.0, 2.0], values, 1, 0.5, radius=9)


def test_large_integers(method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(OverflowError):
        method([10**400, 1], [1, 2], 1, 0.5, radius=0)
    # Both integers round to the same number.
    assert method([2**53, 2**53 + 1], [0, 1], 2**53, 0.5, radius=0) == 0.5


@pytest.mark.parametrize("identifier", METHODS)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    run = METHODS[identifier]
    expected = run([0, 1, 1], [1, 0, 1], [0, 1], [0.5], radius=0)

    # Act & Assert
    for dtype in get_method(identifier).backends[0].capabilities.dtypes:
        x, y = np.array([0, 1, 1], dtype=dtype), np.array([1, 0, 1], dtype=dtype)
        np.testing.assert_array_equal(run(x, y, [0, 1], [0.5], radius=0), expected, strict=True)


def test_blocks_do_not_change_the_results(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    generator = np.random.default_rng(1)
    x, y = generator.integers(0, 9, size=(2, 80))
    points = np.tile(np.unique(x), 5)
    before = conditional_quantile(x, y, points, [0.2, 0.7], radius=1)

    # Act & Assert: one point per block, and a last block with fewer points.
    for size in (1, 60):
        monkeypatch.setattr("axilentra.statistics._conditional_numpy._BLOCK_SIZE", size)
        result = conditional_quantile(x, y, points, [0.2, 0.7], radius=1)
        np.testing.assert_array_equal(result, before)


def test_memory_does_not_grow_with_the_neighborhoods(method: Callable[..., Any]) -> None:
    # Arrange: all neighborhoods together need 76 MiB.
    x, y = np.zeros(10_000), np.random.default_rng(1).normal(size=10_000)
    method(x[:5], y[:5], 0, 0.5, radius=1)

    # Act
    tracemalloc.start()
    try:
        method(x, y, np.zeros(1000), 0.5, radius=1)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    # Assert
    assert peak < 16 * 2**20


@pytest.mark.parametrize("dtype", ["float64", "float32", "int64"])
@pytest.mark.parametrize("strided", [False, True])
def test_methods_are_vectorized(
    method: Callable[..., Any], dtype: str, strided: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: groups of 4 observations; blocks are not a loop over elements.
    def make_args(n: int) -> tuple[np.ndarray, ...]:
        step = 2 if strided else 1
        x = np.repeat(np.arange(n), step) // 4
        y = np.random.default_rng(5).integers(-500, 500, size=n * step)
        return x.astype(dtype)[::step], y.astype(dtype)[::step], np.unique(x).astype(dtype)

    def run(x: Any, y: Any, points: Any) -> Any:
        return method(x, y, points, 0.5, radius=0)

    monkeypatch.setattr("axilentra.statistics._conditional_numpy._BLOCK_SIZE", 2**24)

    # Act
    results = [
        checks.check_source(method),
        checks.check_interpreter_scaling(run, make_args, sizes=(64, 4096)),
        checks.check_output_type(run, make_args),
        checks.check_no_input_mutation(run, make_args),
        checks.check_edge_sizes(run, make_args, sizes=(1,)),
    ]

    # Assert
    assert all(result.passed and not result.skipped for result in results), checks.format_report(
        results
    )


def test_pandas_columns_are_accepted(method: Callable[..., Any]) -> None:
    # Arrange
    pandas = pytest.importorskip("pandas")
    frame = pandas.DataFrame({"x": FLOORS, "y": MINUTES}).astype({"y": "Int64"})
    gaps = frame["y"].mask(frame["x"] == 1)

    # Act & Assert
    result = method(frame["x"], frame["y"], frame["x"], 0.5, radius=0)
    np.testing.assert_array_equal(result, method(FLOORS, MINUTES, FLOORS, 0.5, radius=0))
    np.testing.assert_array_equal(
        np.isnan(method(frame["x"], gaps, [1, 2], 0.5, radius=0)), [True, False]
    )
