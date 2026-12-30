"""Contract and reference tests of the trimmed mean and the rolling deviation.

The references follow the definitions with rational numbers and loops,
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
import scipy.stats

from axilentra import vectorization_checks as checks
from axilentra.errors import UnknownBackendError
from axilentra.registry import get_method
from axilentra.statistics import (
    mean,
    median_absolute_deviation,
    quantile,
    rolling_median_absolute_deviation,
    trimmed_mean,
)
from axilentra.statistics._trimmed_mean_numpy import count_trimmed

pytestmark = pytest.mark.consistency


def trim(values: Any, **options: Any) -> Any:
    """Fix the proportion, so that both methods have the same arguments."""
    return trimmed_mean(values, 0.25, **options)


def roll(values: Any, **options: Any) -> Any:
    return rolling_median_absolute_deviation(values, 1, **options)


METHODS: dict[str, Callable[..., Any]] = {
    "statistics.trimmed_mean": trim,
    "statistics.rolling_median_absolute_deviation": roll,
}


@pytest.fixture(params=METHODS.values(), ids=METHODS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def exact_median(values: list[Fraction]) -> Fraction:
    ordered = sorted(values)
    return (ordered[(len(ordered) - 1) // 2] + ordered[len(ordered) // 2]) / 2


def exact_deviation(values: list[Fraction]) -> Fraction:
    center = exact_median(values)
    return exact_median([abs(value - center) for value in values])


# Trimmed mean


@pytest.mark.parametrize("scale", [5e-324, 1e-300, 1.0, 1e15, 1.7e307])
@pytest.mark.parametrize("proportion", ["0", "0.1", "0.29", "0.25", "0.49"])
def test_trimmed_mean_matches_rational_numbers(scale: float, proportion: str) -> None:
    # Arrange
    generator = random.Random(9)

    for count in (1, 2, 3, 4, 7, 10, 25, 100):
        values = [scale * generator.uniform(-10, 10) for _ in range(count)]
        removed = math.floor(count * Fraction(proportion))
        kept = sorted(map(Fraction, values))[removed : count - removed]
        expected = sum(kept) / len(kept)

        # Act
        result = trimmed_mean(values, float(proportion))

        # Assert: the error is relative to the largest value that remains.
        assert type(result) is float
        largest = max(map(abs, kept))
        tolerance = largest * Fraction(1e-15) + Fraction(math.ulp(0.0))
        assert abs(Fraction(result) - expected) <= tolerance


def test_trimmed_mean_by_hand() -> None:
    # Arrange
    values = [2, 3, 5, 6, 8, 9, 10, 12, 14, 95]

    # Act & Assert
    assert trimmed_mean(values, 0.1) == 67 / 8
    assert trimmed_mean(values, 0.25) == pytest.approx(25 / 3, rel=1e-15, abs=0)
    assert trimmed_mean(values, 0) == mean(values)


@pytest.mark.parametrize(
    ("count", "proportion", "expected"),
    [
        (100, 0.29, 29),
        (10, 1 - 0.9, 1),
        (30, 0.1, 3),
        (9, 0.1, 0),
        (10, 0.09, 0),
        (4, 0.4, 1),
        # A proportion so close to 0.29 cannot be told from a rounded one.
        (100, math.nextafter(0.29, 0), 29),
        (100, 0.29 * (1 - 2**-50), 29),
        (100, 0.29 * (1 - 2**-46), 28),
        *((n, math.nextafter(0.5, 0), (n - 1) // 2) for n in range(1, 8)),
    ],
)
def test_number_of_trimmed_values(count: int, proportion: float, expected: int) -> None:
    # Act & Assert
    assert count_trimmed(count, proportion) == expected


def test_number_of_trimmed_values_for_decimal_fractions() -> None:
    # Act & Assert: `int(count * proportion)` is wrong for some of these pairs.
    wrong = 0
    for percent in range(50):
        for count in range(1, 500):
            expected = count * percent // 100
            assert count_trimmed(count, percent / 100) == expected
            wrong += int(count * (percent / 100)) != expected
    assert wrong > 0


def test_trimmed_mean_removes_the_intended_number_unlike_scipy() -> None:
    # Arrange
    values = np.arange(100.0) ** 2

    # Act & Assert
    assert trimmed_mean(values, 0.29) == pytest.approx(values[29:71].mean(), rel=1e-15, abs=0)
    assert scipy.stats.trim_mean(values, 0.29) == pytest.approx(
        values[28:72].mean(), rel=1e-15, abs=0
    )
    for proportion in (0.05, 0.1, 0.3):
        expected = scipy.stats.trim_mean(values, proportion)
        assert trimmed_mean(values, proportion) == pytest.approx(expected, rel=1e-14, abs=0)


def test_trimmed_mean_resists_exactly_the_removed_number_of_errors() -> None:
    # Arrange: 0.1 of 25 values are 2 from each side.
    values = np.random.default_rng(3).normal(size=25)

    for sign in (-1, 1):
        for errors in (1, 2, 3):
            wrong = values.copy()
            wrong[:errors] = sign * 1e12
            correct = values[errors:]

            # Act
            result = trimmed_mean(wrong, 0.1)

            # Assert
            assert (correct.min() <= result <= correct.max()) == (errors <= 2)


def test_trimmed_mean_of_columns_equals_that_of_each_column() -> None:
    # Arrange: values of one sign show a loss of accuracy along a strided axis.
    table = np.random.default_rng(4).random((100_000, 3)) + 1

    # Act
    result = trimmed_mean(table, 0.1, axis=0)

    # Assert
    assert isinstance(result, np.ndarray)
    assert result.tolist() == [trimmed_mean(column, 0.1) for column in table.T]
    for value, column in zip(result, table.T, strict=True):
        exact = math.fsum(np.sort(column)[10_000:90_000]) / 80_000
        assert value == pytest.approx(exact, rel=4e-16, abs=0)


def test_trimmed_mean_of_infinite_and_large_values(recwarn: pytest.WarningsRecorder) -> None:
    # Arrange
    inf, large = math.inf, 1.7e308

    # Act & Assert
    with np.errstate(all="raise"):
        assert trimmed_mean([1, 2, 3, inf], 0.25) == 2.5
        assert trimmed_mean([-inf, 1, 2, inf], 0.25) == 1.5
        assert trimmed_mean([1, 2, 3, inf], 0) == inf
        assert trimmed_mean([-inf, 2, 3, 4], 0) == -inf
        assert math.isnan(trimmed_mean([-inf, 2, 3, inf], 0))
        assert trimmed_mean([inf, -large, -large], 0) == inf
        assert trimmed_mean([-inf, large, large], 0) == -inf
        assert trimmed_mean([inf] * 3, 0) == inf
        assert trimmed_mean([large] * 5, 0.2) == large
        assert trimmed_mean([-large, large], 0) == 0
        # One end alone does not show the largest magnitude.
        assert trimmed_mean([1] + [large] * 3, 0) == pytest.approx(1.275e308, rel=1e-15, abs=0)
        assert trimmed_mean([-large] * 3 + [1], 0) == pytest.approx(-1.275e308, rel=1e-15, abs=0)
        assert math.isnan(trimmed_mean([1, 2, 3, math.nan], 0.25))
    assert not recwarn


@pytest.mark.parametrize("proportion", [0, 0.2, 0.4])
def test_one_nan_at_any_position_gives_nan(proportion: float) -> None:
    # Arrange
    generator = np.random.default_rng(6)

    # Act & Assert
    for count in range(1, 31):
        table = np.tile(generator.permutation(np.arange(float(count))), (count, 1))
        np.fill_diagonal(table, np.nan)
        assert np.isnan(trimmed_mean(table, proportion, axis=1)).all()


@pytest.mark.parametrize("value", [0.1, 1 / 3, 5e-324])
def test_trimmed_mean_of_equal_values_is_this_value(value: float) -> None:
    # Act & Assert
    for count in (1, 2, 3, 7, 1001):
        assert trimmed_mean([value] * count, 0.2) == value


@pytest.mark.parametrize("proportion", [-0.1, 0.5, 1, math.nan, math.inf])
def test_proportion_out_of_range_raises(proportion: float) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="proportion must be finite and at least 0 and below"):
        trimmed_mean([1, 2, 3], proportion)


@pytest.mark.parametrize("proportion", ["0.1", None, False])
def test_proportion_of_another_type_raises(proportion: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="proportion"):
        trimmed_mean([1, 2, 3], proportion)


# Rolling median absolute deviation


def test_rolling_deviation_by_hand() -> None:
    # Arrange
    values = [2, 4, 3, 30, 5, 6, 8]

    # Act & Assert
    assert rolling_median_absolute_deviation(values, 3).tolist() == [1, 1, 2, 1, 1]
    assert rolling_median_absolute_deviation(values, 4).tolist() == [1, 1, 1.5, 1.5]


@pytest.mark.parametrize("window", [1, 2, 3, 8, 19, 20])
def test_rolling_deviation_matches_a_loop(window: int) -> None:
    # Arrange: multiples of 1/8 stay exact.
    generator = random.Random(window)
    values = [generator.randint(-80, 80) / 8 for _ in range(20)]
    parts = [values[k : k + window] for k in range(20 - window + 1)]

    # Act
    result = rolling_median_absolute_deviation(values, window)

    # Assert
    assert result.dtype == np.float64
    assert result.tolist() == [exact_deviation(list(map(Fraction, part))) for part in parts]


@pytest.mark.parametrize("axis", [0, 1, 2, -1])
def test_rolling_deviation_equals_the_deviation_of_each_window(axis: int) -> None:
    # Arrange
    table = np.random.default_rng(5).normal(size=(9, 8, 7))

    # Act
    result = rolling_median_absolute_deviation(table, 4, axis=axis)

    # Assert
    size = table.shape[axis] - 3
    expected = [
        median_absolute_deviation(table.take(range(k, k + 4), axis=axis), axis=axis)
        for k in range(size)
    ]
    np.testing.assert_array_equal(result, np.stack(expected, axis=axis), strict=True)


@pytest.mark.parametrize("window", [2, 5, 8])
def test_rolling_deviation_is_zero_if_more_than_half_are_equal(window: int) -> None:
    # Arrange
    others = np.arange(1.0, window + 1)

    # Act & Assert
    for equal in range(window + 1):
        values = np.concatenate((np.zeros(equal), others[equal:]))
        (result,) = rolling_median_absolute_deviation(values, window)
        assert (result == 0) == (equal >= window // 2 + 1)


def test_rolling_deviation_of_special_values(recwarn: pytest.WarningsRecorder) -> None:
    # Arrange
    nan, inf = math.nan, math.inf

    # Act
    missing = rolling_median_absolute_deviation([1, 2, 4, nan, 1, 2, 5], 2)
    infinite = rolling_median_absolute_deviation([1, 2, inf, inf], 3)
    large = rolling_median_absolute_deviation([-1.7e308, 1.7e308], 2)

    # Assert
    np.testing.assert_array_equal(missing, [0.5, 1, nan, nan, 0.5, 1.5])
    np.testing.assert_array_equal(infinite, [1, nan])
    np.testing.assert_array_equal(large, [1.7e308])
    np.testing.assert_array_equal(
        rolling_median_absolute_deviation([3, nan, inf], 1), [0, nan, nan]
    )
    assert not recwarn


def test_rolling_deviation_does_not_depend_on_the_blocks(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    values = np.random.default_rng(1).normal(size=(50, 3))
    before = rolling_median_absolute_deviation(values, 7)

    # Act & Assert: one window per block, and a last block with fewer windows.
    for size in (1, 100):
        monkeypatch.setattr(
            "axilentra.statistics._rolling_median_absolute_deviation_numpy._BLOCK_SIZE", size
        )
        np.testing.assert_array_equal(rolling_median_absolute_deviation(values, 7), before)


@pytest.mark.parametrize("shape", [(100_000,), (1000, 100)])
def test_memory_does_not_grow_with_the_window(shape: tuple[int, ...]) -> None:
    # Arrange: all windows need at least 76 MiB.
    values = np.random.default_rng(1).normal(size=shape)
    rolling_median_absolute_deviation(values[:200], 101)

    # Act
    tracemalloc.start()
    try:
        rolling_median_absolute_deviation(values, 101)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    # Assert
    assert peak < 16 * 2**20


@pytest.mark.parametrize("window", [0, -1, 4])
def test_window_out_of_range_raises(window: int) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="window must be at"):
        rolling_median_absolute_deviation([1, 2, 3], window)


@pytest.mark.parametrize("window", [2.0, "2", True, None])
def test_window_of_another_type_raises(window: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="window must be an integer"):
        rolling_median_absolute_deviation([1, 2, 3], window)


def test_rolling_deviation_needs_an_axis() -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="axis must be an integer"):
        rolling_median_absolute_deviation([[1, 2]], 1, axis=None)  # type: ignore[arg-type]


# Median ensemble


def test_median_ensemble_is_a_quantile_over_the_members() -> None:
    # Arrange: one row per member; one forecast is wrong.
    predictions = [[10.0, 12, 15, 11], [11, 13, 14, 12], [9, 40, 16, 10], [12, 11, 13, 13]]

    # Act
    result = quantile(predictions, 0.5, axis=0)
    missing = quantile([[math.nan, 12, 15, 11], *predictions[1:]], 0.5, axis=0)

    # Assert: a missing forecast is not skipped, and affects only its own time.
    np.testing.assert_array_equal(result, [10.5, 12.5, 14.5, 11.5])
    np.testing.assert_array_equal(missing, [math.nan, 12.5, 14.5, 11.5])
    assert "E0279" in get_method("statistics.quantile").catalog_ids


# Shared contract


def test_axes_and_shapes(method: Callable[..., Any]) -> None:
    # Arrange
    table = np.random.default_rng(2).normal(size=(4, 5))

    # Act & Assert
    np.testing.assert_array_equal(method(table, axis=1), method(table.T, axis=0).T)
    np.testing.assert_array_equal(method(table, axis=-1), method(table, axis=1))
    np.testing.assert_array_equal(method(table.tolist(), axis=0), method(table, axis=0))
    assert method(np.ones((3, 0)), axis=0).size == 0


@pytest.mark.parametrize(
    ("values", "options", "error"),
    [
        ([], {}, ValueError),
        (np.empty((0, 2)), {"axis": 0}, ValueError),
        ([[1.0], [2.0, 3.0]], {}, ValueError),
        ([1.0, 2.0], {"axis": 1}, ValueError),
        ([1.0, 2.0], {"axis": 0.0}, TypeError),
        ([1.0, 2.0], {"backend": "scipy"}, UnknownBackendError),
        (3.0, {}, (TypeError, ValueError)),
        ("12", {}, TypeError),
        (["1", "2"], {}, TypeError),
        (iter([1, 2]), {}, TypeError),
        ([1j, 2.0], {}, TypeError),
        ([None, 2.0], {}, TypeError),
        (np.array([1, 2], dtype=object), {}, TypeError),
        (np.array([1, 2], dtype="m8[s]"), {}, TypeError),
        (np.ma.masked_array([1.0, 2.0], mask=[0, 1]), {}, TypeError),
        ([10**400, 1], {}, OverflowError),
    ],
)
def test_unsuitable_input_raises(
    method: Callable[..., Any], values: Any, options: dict[str, Any], error: Any
) -> None:
    # Act & Assert
    with pytest.raises(error):
        method(values, **options)


@pytest.mark.parametrize("identifier", METHODS)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    expected = METHODS[identifier]([0, 1, 1])

    # Act & Assert
    for dtype in get_method(identifier).backends[0].capabilities.dtypes:
        result = METHODS[identifier](np.array([0, 1, 1], dtype=dtype))
        np.testing.assert_array_equal(result, expected, strict=True)


@pytest.mark.parametrize("dtype", ["float64", "float32", "int64"])
@pytest.mark.parametrize("strided", [False, True])
@pytest.mark.parametrize("function", ["trimmed", "rolling"])
def test_methods_are_vectorized(
    function: str, dtype: str, strided: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: all windows fit into one block, because blocks are not a loop over elements.
    def make_args(n: int) -> tuple[Any, ...]:
        step = 2 if strided else 1
        values = np.random.default_rng(5).integers(-500, 500, size=n * step).astype(dtype)
        return values[::step], 0.1 if function == "trimmed" else min(n, 5)

    run = trimmed_mean if function == "trimmed" else rolling_median_absolute_deviation
    monkeypatch.setattr(
        "axilentra.statistics._rolling_median_absolute_deviation_numpy._BLOCK_SIZE", 2**24
    )

    # Act
    results = [
        checks.check_source(run),
        checks.check_interpreter_scaling(run, make_args, sizes=(64, 4096)),
        checks.check_output_type(run, make_args),
        checks.check_no_input_mutation(run, make_args),
        checks.check_edge_sizes(run, make_args, sizes=(1,)),
    ]

    # Assert
    assert all(result.passed and not result.skipped for result in results), checks.format_report(
        results
    )


def test_pandas_input_is_accepted(method: Callable[..., Any]) -> None:
    # Arrange
    pandas = pytest.importorskip("pandas")
    frame = pandas.DataFrame({"a": [1, 4, 2], "b": [2.0, 3.0, 9.0]}).astype({"a": "Int64"})

    # Act & Assert
    np.testing.assert_array_equal(method(frame, axis=0), method([[1, 2], [4, 3], [2, 9]], axis=0))
    assert np.isnan(method(pandas.Series([1, None], dtype="Int64"))).any()
