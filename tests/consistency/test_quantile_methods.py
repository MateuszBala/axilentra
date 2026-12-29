"""Contract and exact reference tests of the quantile, spread and z-score methods.

The references follow the definitions with rational numbers, independently of
NumPy and of the code under test.
"""

import math
import random
from collections import deque
from collections.abc import Callable
from decimal import Decimal
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from axilentra.errors import UnknownBackendError
from axilentra.registry import get_method
from axilentra.statistics import interquartile_range, median_absolute_deviation, quantile, zscore
from axilentra.vectorization_checks import assert_vectorized

pytestmark = pytest.mark.consistency

UNIT_ROUNDOFF = 2.0**-53


def median(values: Any, **options: Any) -> Any:
    """Call `quantile` with one probability, so that all methods share a signature."""
    return quantile(values, 0.5, **options)


METHODS: dict[str, Callable[..., Any]] = {
    "statistics.quantile": median,
    "statistics.interquartile_range": interquartile_range,
    "statistics.median_absolute_deviation": median_absolute_deviation,
    "statistics.zscore": zscore,
}
REDUCTIONS = [median, interquartile_range, median_absolute_deviation]


@pytest.fixture(params=METHODS.values(), ids=METHODS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def exact_quantile(values: list[Fraction], probability: Fraction) -> Fraction:
    """Interpolate between the points ((k - 1) / (n - 1), x_(k)) of definition 7."""
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    for k in range(1, len(ordered)):
        left, right = Fraction(k - 1, len(ordered) - 1), Fraction(k, len(ordered) - 1)
        if left <= probability <= right:
            share = (probability - left) / (right - left)
            return ordered[k - 1] * (1 - share) + ordered[k] * share
    raise AssertionError("probability is outside 0 to 1")


def exact_range(values: list[Fraction]) -> Fraction:
    return exact_quantile(values, Fraction(3, 4)) - exact_quantile(values, Fraction(1, 4))


def exact_deviation(values: list[Fraction]) -> Fraction:
    center = exact_quantile(values, Fraction(1, 2))
    return exact_quantile([abs(value - center) for value in values], Fraction(1, 2))


def build_samples() -> dict[str, list[float]]:
    generator = random.Random(20261229)
    samples = {
        f"uniform {count}": [generator.random() - 0.3 for _ in range(count)]
        for count in (1, 2, 3, 4, 5, 8, 101, 1000)
    }
    samples["ties"] = [float(int(generator.random() * 5)) for _ in range(50)]
    samples["mixed magnitudes"] = [
        (generator.random() - 0.5) * 10.0 ** (index % 31 - 15) for index in range(200)
    ]
    samples["large"] = [1e307 * (generator.random() - 0.5) for _ in range(20)]
    samples["subnormal"] = [1e-310 * generator.random() for _ in range(20)]
    return samples


SAMPLES = build_samples()


@pytest.mark.parametrize("sample", SAMPLES.values(), ids=SAMPLES.keys())
@pytest.mark.parametrize("probability", [0.0, 0.125, 0.3, 0.5, 0.9, 1.0])
def test_quantile_matches_exact_interpolation(sample: list[float], probability: float) -> None:
    """Allow 3 roundings of the position and 4 of the interpolation.

    The position has an error of at most ``3 u n`` steps, and one step changes
    the result by at most the difference of the neighbors, here bounded by the
    range. Each rounding of the interpolation is relative to the largest value.
    """
    # Arrange
    expected = exact_quantile([Fraction(x) for x in sample], Fraction(probability))

    # Act
    result = quantile(sample, probability)

    # Assert
    spread = Fraction(max(sample)) - Fraction(min(sample))
    largest = max(abs(Fraction(x)) for x in sample)
    tolerance = Fraction(UNIT_ROUNDOFF) * (3 * len(sample) * spread + 8 * largest)
    assert abs(Fraction(result) - expected) <= tolerance + 2 * Fraction(math.ulp(0.0))


@pytest.mark.parametrize("sample", SAMPLES.values(), ids=SAMPLES.keys())
@pytest.mark.parametrize(
    ("function", "reference"),
    [(interquartile_range, exact_range), (median_absolute_deviation, exact_deviation)],
)
def test_spread_matches_exact_reference(
    function: Callable[..., float], reference: Callable[..., Fraction], sample: list[float]
) -> None:
    """Positions are exact here, and at most 16 roundings follow."""
    # Arrange
    expected = reference([Fraction(x) for x in sample])

    # Act
    result = function(sample)

    # Assert
    tolerance = 16 * Fraction(UNIT_ROUNDOFF) * max(abs(Fraction(x)) for x in sample)
    assert abs(Fraction(result) - expected) <= tolerance + 4 * Fraction(math.ulp(0.0))


@pytest.mark.parametrize("name", [name for name in SAMPLES if name != "uniform 1"])
@pytest.mark.parametrize("ddof", [0, 1])
def test_zscore_matches_exact_reference(name: str, ddof: int) -> None:
    """Compare with the exact mean and a variance rounded only in its last steps.

    Deviations have an error of a few units relative to the largest value, so
    the tolerance grows with the largest value divided by the deviation scale.
    """
    # Arrange
    exact = [Fraction(x) for x in SAMPLES[name]]
    center = sum(exact) / len(exact)
    largest = max(abs(x - center) for x in exact)
    variance = sum(((x - center) / largest) ** 2 for x in exact) / (len(exact) - ddof)
    expected = [float((x - center) / largest) / math.sqrt(variance) for x in exact]

    # Act
    result = zscore(SAMPLES[name], ddof=ddof)

    # Assert
    condition = float(max(map(abs, exact)) / largest)
    tolerance = (40 + 8 * condition) * UNIT_ROUNDOFF * max(map(abs, expected))
    np.testing.assert_allclose(result, expected, rtol=0, atol=tolerance, strict=False)


@pytest.mark.parametrize("axis", [None, 0, 1])
def test_quantile_equals_numpy_for_finite_data(axis: int | None) -> None:
    """The documentation promises equal results, not only close ones."""
    # Arrange
    generator = np.random.default_rng(7)
    values = generator.normal(size=(23, 40)) * 10.0 ** generator.integers(-5, 5, size=(23, 40))
    probabilities = np.linspace(0, 1, 31)

    # Act
    result = quantile(values, probabilities, axis=axis)

    # Assert
    np.testing.assert_array_equal(result, np.quantile(values, probabilities, axis=axis))


def test_quantile_matches_published_order_statistics() -> None:
    """Use the wafer resistivities of the NIST handbook, section 7.2.6.2.

    The handbook interpolates at ``p (N + 1)``; definition 7 at ``1 + p (N - 1)``.
    Both agree for the probability at which the position is the same.
    """
    # Arrange: 0.9 * 13 = 11.7 = 1 + p * 11 for p = 10.7 / 11.
    values = [
        *(95.1772, 95.1567, 95.1937, 95.1959, 95.1442, 95.0610),
        *(95.1591, 95.1195, 95.1065, 95.0925, 95.1990, 95.1682),
    ]

    # Act
    result = quantile(values, 10.7 / 11)

    # Assert
    assert round(result, 4) == 95.1981


@pytest.mark.parametrize(
    ("function", "values", "expected"),
    [
        (median, [3, 1, 2], 2.0),
        (median, [4, 1, 3, 2], 2.5),
        (interquartile_range, [1, 2, 3, 4], 1.5),
        (interquartile_range, [7], 0.0),
        (median_absolute_deviation, [1, 1, 2, 2, 4, 6, 9], 1.0),
        (median_absolute_deviation, [1, 2, 3, 4], 1.0),
        (median, (True, False, True), 1.0),
        (median, range(1, 6), 3.0),
        (median, deque([1.0, 3.0]), 2.0),
        (median, [2**70, 2**70], 2.0**70),
        (median, np.array([5, 1, 3], dtype=np.uint8), 3.0),
        (median_absolute_deviation, np.array([0, 250], dtype=np.uint8), 125.0),
        (interquartile_range, np.array([-128, 127, 127, -128], dtype=np.int8), 255.0),
    ],
)
def test_exact_results(function: Callable[..., Any], values: Any, expected: float) -> None:
    # Act
    result = function(values)

    # Assert
    assert type(result) is float
    assert result == expected


@pytest.mark.parametrize("ddof", [0, 1])
def test_zscore_of_symmetric_values(ddof: int) -> None:
    # Act
    result = zscore([1, 1, 3, 3], ddof=ddof)

    # Assert: deviations of 1 and the variance 4 / (4 - ddof).
    expected = math.sqrt((4 - ddof) / 4)
    np.testing.assert_allclose(result, [-expected, -expected, expected, expected], rtol=1e-15)


def test_quantile_of_several_probabilities_adds_a_leading_axis() -> None:
    # Arrange: columns 0, 2, 4 and 1, 3, 5.
    values = np.arange(6).reshape(3, 2)

    # Act
    results = [
        quantile(values, [0, 0.5, 0.75, 1], axis=0),
        quantile(values, [0.5]),
        quantile([1, 2], []),
    ]

    # Assert
    np.testing.assert_array_equal(results[0], [[0, 1], [2, 3], [3, 4], [4, 5]])
    np.testing.assert_array_equal(results[1], np.array([2.5]), strict=True)
    assert np.shape(results[2]) == (0,)


@pytest.mark.parametrize("probabilities", [-0.1, 1.1, math.nan, [0.5, 2], [[0.5]]])
def test_invalid_probabilities_raise_value_error(probabilities: Any) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="probabilities"):
        quantile([1, 2], probabilities)


@pytest.mark.parametrize("probabilities", [None, "0.5", 1j, Decimal("0.5"), np.ma.array([0.5])])
def test_probabilities_of_wrong_type_raise_type_error(probabilities: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError):
        quantile([1, 2], probabilities)


@pytest.mark.parametrize("function", REDUCTIONS)
@pytest.mark.parametrize("axis", [0, 1, 2, -1])
def test_axis_reduces_each_sample_separately(function: Callable[..., Any], axis: int) -> None:
    # Arrange
    values = np.random.default_rng(3).normal(size=(3, 4, 5)).astype(np.float32)
    expected = np.apply_along_axis(lambda sample: function(sample.tolist()), axis, values)

    # Act
    result = function(values, axis=axis)

    # Assert
    np.testing.assert_array_equal(result, expected, strict=True)


@pytest.mark.parametrize("axis", [0, 1, -1])
def test_zscore_standardizes_each_sample_separately(axis: int) -> None:
    # Arrange
    values = np.random.default_rng(3).normal(5, 2, size=(40, 30))

    # Act
    result = zscore(values, axis=axis, ddof=1)

    # Assert: the rounding of one sample depends on the memory layout.
    expected = np.apply_along_axis(lambda sample: zscore(sample, ddof=1), axis, values)
    np.testing.assert_allclose(result, expected, rtol=0, atol=1e-13, strict=True)


def test_zscore_without_axis_uses_all_values_and_keeps_the_shape() -> None:
    # Act
    result = zscore([[1, 1], [3, 3]])

    # Assert
    np.testing.assert_array_equal(result, [[-1.0, -1.0], [1.0, 1.0]], strict=True)


@pytest.mark.parametrize("identifier", METHODS)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    (backend,) = get_method(identifier).backends
    values = [0, 1, 1, 0, 1]

    # Act & Assert
    for dtype in backend.capabilities.dtypes:
        result = METHODS[identifier](np.array(values, dtype=dtype), backend=backend.name)
        np.testing.assert_array_equal(result, METHODS[identifier](values), strict=True)


@pytest.mark.parametrize("function", REDUCTIONS)
def test_nan_affects_only_its_own_sample(
    function: Callable[..., Any], recwarn: pytest.WarningsRecorder
) -> None:
    # Act
    result = function([[1, 2, 4], [1, math.nan, 4]], axis=1)

    # Assert
    np.testing.assert_array_equal(result, [function([1, 2, 4]), math.nan])
    assert len(recwarn) == 0


@pytest.mark.parametrize(
    "values", [[7, 7, 7], [0.1] * 3, [1e300 / 7] * 1000, [5], [1, math.nan], [1, 2, math.inf]]
)
def test_zscore_is_nan_for_undefined_samples_only(
    values: list[float], recwarn: pytest.WarningsRecorder
) -> None:
    # Arrange: the sum of three times 0.1 is rounded, so its mean is not 0.1.
    table = [values, [float(number) for number in range(len(values))]]

    # Act
    result = zscore(table, axis=1)

    # Assert
    assert np.isnan(result[0]).all()
    np.testing.assert_array_equal(result[1], zscore(table[1]))
    assert len(recwarn) == 0


@pytest.mark.parametrize(
    ("function", "values", "expected"),
    [
        (median, [1, 2, math.inf], 2.0),
        (median, [1, math.inf], math.inf),
        (median, [math.inf, math.inf], math.inf),
        (median, [-math.inf, math.inf], math.nan),
        (interquartile_range, [-math.inf, 1, 2, 3, math.inf], 2.0),
        (interquartile_range, [1, 2, 3, math.inf, math.inf], math.inf),
        (interquartile_range, [math.inf] * 3, math.nan),
        (median_absolute_deviation, [1, 2, math.inf], 1.0),
        (median_absolute_deviation, [-math.inf, 0, math.inf], math.inf),
        (median_absolute_deviation, [1, math.inf, math.inf], math.nan),
    ],
)
def test_infinities_are_ordered_like_other_values(
    function: Callable[..., Any],
    values: list[float],
    expected: float,
    recwarn: pytest.WarningsRecorder,
) -> None:
    # Act
    with np.errstate(all="raise"):
        result = function(values)

    # Assert
    np.testing.assert_equal(result, expected)
    assert len(recwarn) == 0


def test_extreme_probabilities_ignore_infinities_on_the_other_side() -> None:
    # Act
    result = quantile([-math.inf, 5, math.inf], [0, 0.5, 1])

    # Assert
    np.testing.assert_array_equal(result, [-math.inf, 5, math.inf])


def test_large_finite_values_do_not_overflow() -> None:
    # Arrange
    values = [-1.6e308, 1.6e308]

    # Act & Assert
    np.testing.assert_allclose(quantile(values, [0.25, 0.5]), [-8e307, 0], atol=1e293)
    assert median_absolute_deviation([*values, 1.6e308]) == 0.0
    assert median_absolute_deviation(values) == 1.6e308
    np.testing.assert_allclose(zscore([1e200, -1e200]), [1, -1], rtol=1e-15)
    np.testing.assert_allclose(zscore([1e-200, -1e-200]), [1, -1], rtol=1e-15)


@pytest.mark.parametrize(
    ("function", "values"),
    [
        (interquartile_range, [-1.6e308] * 4 + [1.6e308] * 4),
        (zscore, [1.6e308, 1.6e308, 1]),
        (zscore, [1.6e308, -1.6e308, -1.6e308]),
        (median, [10**400]),
    ],
)
def test_overflow_of_finite_values_raises(function: Callable[..., Any], values: Any) -> None:
    # Arrange: another sample with an infinity must not hide the overflow.
    table = [values, [math.inf] * len(values)]

    # Act & Assert
    with pytest.raises(OverflowError):
        function(values)
    with pytest.raises(OverflowError):
        function(table, axis=1)


@pytest.mark.parametrize("values", [[], (), np.empty((3, 0))])
def test_empty_input_raises(method: Callable[..., Any], values: Any) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="at least one value"):
        method(values)


def test_empty_output_is_not_an_error(method: Callable[..., Any]) -> None:
    # Act
    result = method(np.empty((0, 3)), axis=1)

    # Assert
    assert result.shape == ((0, 3) if method is zscore else (0,))


@pytest.mark.parametrize(
    "values",
    [
        3.0,
        None,
        "12",
        {1.0, 2.0},
        iter([1.0, 2.0]),
        [1.0, None],
        ["1.0"],
        [1j],
        [Fraction(1, 2)],
        np.array([1, 2], dtype=object),
        np.array(["2020-01-01"], dtype="datetime64[D]"),
        np.ma.array([1.0, 2.0], mask=[False, True]),
        [np.ma.array([1.0, 999.0], mask=[False, True])],
        list(np.array([1, 3], dtype="timedelta64[ns]")),
        [[1.0, 2.0], np.array([1, 3], dtype="timedelta64[ns]")],
    ],
    ids=repr,
)
def test_unsupported_values_raise_type_error(method: Callable[..., Any], values: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError):
        method(values)


def test_ragged_sequences_raise(method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="inhomogeneous"):
        method([[1.0], [2.0, 3.0]])


def test_invalid_axis_and_backend_raise(method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="axis must be an integer"):
        method([1.0], axis=0.0)
    with pytest.raises(ValueError, match="axis 1 is out of range"):
        method([1.0], axis=1)
    with pytest.raises(UnknownBackendError, match="'numpy'"):
        method([1.0], backend="native")


@pytest.mark.parametrize(("ddof", "error"), [(-1, ValueError), (2, ValueError), (0.5, TypeError)])
def test_invalid_ddof_raises(ddof: Any, error: type[Exception]) -> None:
    # Act & Assert
    with pytest.raises(error, match="ddof"):
        zscore([1.0, 2.0], ddof=ddof)


def test_input_is_not_modified(method: Callable[..., Any]) -> None:
    # Arrange
    values = np.array([[3.0, 1.0, 2.0], [9.0, 7.0, 8.0]])
    original = values.copy()
    values.flags.writeable = False

    # Act
    for axis in (None, 0, 1):
        result = method(values, axis=axis)

        # Assert
        np.testing.assert_array_equal(values, original)
        assert not np.shares_memory(result, values)


def test_methods_follow_shifts_and_scales() -> None:
    """Integers and powers of two keep these calculations exact."""
    # Arrange
    generator = random.Random(1)
    values = [int(generator.random() * 1000) for _ in range(129)]
    transformed = [-4 * value + 7 for value in values]

    # Act & Assert
    assert median(transformed) == -4 * median(values) + 7
    assert interquartile_range(transformed) == 4 * interquartile_range(values)
    assert median_absolute_deviation(transformed) == 4 * median_absolute_deviation(values)
    np.testing.assert_allclose(zscore(transformed), -zscore(values), rtol=0, atol=1e-14)


@pytest.mark.parametrize("dtype", ["float64", "float32", "int64"])
@pytest.mark.parametrize("strided", [False, True])
def test_methods_are_vectorized(method: Callable[..., Any], dtype: str, strided: bool) -> None:
    # Arrange
    def make_args(n: int) -> tuple[np.ndarray]:
        step = 2 if strided else 1
        values = np.arange(4 * n * step) ** 2 % 101
        return (values.astype(dtype).reshape(n * step, 4)[::step],)

    def by_rows(values: np.ndarray) -> Any:
        return method(values, axis=1)

    def reference(values: np.ndarray) -> Any:
        rows = [method(row) for row in values.tolist()]
        return np.array(rows).reshape(-1, 4) if method is zscore else np.array(rows, dtype=float)

    # Act & Assert
    assert_vectorized(by_rows, make_args, reference=reference)


@pytest.mark.parametrize("dtypes", [("int64", "float64"), ("Int64", "float64"), ("Int64", "Int64")])
def test_pandas_tables_are_accepted(method: Callable[..., Any], dtypes: tuple[str, str]) -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    columns = [[0, 1, 5], [3, 8, 4]]
    frame = pd.DataFrame(
        {
            name: pd.Series(column, dtype=dtype)
            for name, column, dtype in zip("ab", columns, dtypes, strict=True)
        }
    )

    # Act
    result = method(frame, axis=0)

    # Assert
    np.testing.assert_array_equal(result, method(np.array(columns).T, axis=0), strict=True)
    np.testing.assert_array_equal(method(frame["a"]), method(columns[0]))


def test_pandas_missing_values_are_not_skipped(method: Callable[..., Any]) -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    column = pd.Series([1, None, 3], dtype="Int64")
    table = pd.DataFrame({"a": column, "b": [1.0, 2.0, 3.0]})

    # Act & Assert
    assert np.isnan(method(column)).all()
    with pytest.raises(TypeError, match="NAType"):
        method(table)
