"""Contract and reference tests of functions of a sample that are computed at points.

The references are plain loops over the observations.
"""

import cmath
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
    empirical_characteristic_function,
    kernel_density,
    kernel_mean_embedding,
)

pytestmark = pytest.mark.consistency


def embed(values: Any, points: Any, **options: Any) -> Any:
    """Fix the bandwidth, so that all methods have the same arguments."""
    return kernel_mean_embedding(values, points, 1.5, **options)


METHODS: dict[str, Callable[..., Any]] = {
    "statistics.empirical_characteristic_function": empirical_characteristic_function,
    "statistics.kernel_mean_embedding": embed,
}


@pytest.fixture(params=METHODS.values(), ids=METHODS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def build_table(count: int, variables: int, scale: float = 1.0) -> list[list[float]]:
    generator = random.Random(count + variables)
    return [[scale * generator.gauss(0, 1) for _ in range(variables)] for _ in range(count)]


@pytest.mark.parametrize("variables", [1, 2, 5])
def test_characteristic_function_matches_a_loop(variables: int) -> None:
    # Arrange
    sample, points = build_table(30, variables), build_table(8, variables, 3.0)
    expected = [
        sum(cmath.exp(1j * math.sumprod(t, x)) for x in sample) / len(sample) for t in points
    ]

    # Act
    if variables == 1:
        result = empirical_characteristic_function([x for (x,) in sample], [t for (t,) in points])
    else:
        result = empirical_characteristic_function(sample, points)

    # Assert: the phases are below 100, which limits their rounding error.
    assert result.dtype == np.complex128
    np.testing.assert_allclose(result, expected, rtol=0, atol=1e-14)


def test_characteristic_function_by_hand() -> None:
    # Act: the arrows 1, i and -1 have the average i/3.
    result = empirical_characteristic_function([0, 1, 2], [math.pi / 2, 0.0])

    # Assert
    assert result[0] == pytest.approx(1j / 3, abs=1e-15)
    assert result[1] == 1


@pytest.mark.parametrize("size", [1e3, 1e9, 1e12])
def test_error_for_large_phases_is_as_documented(size: float) -> None:
    # Arrange: reduce the exact products with 60 digits of pi.
    turn = 2 * Fraction("3.14159265358979323846264338327950288419716939937510582097494")
    generator = random.Random(3)
    values = [size * (1 + generator.random()) for _ in range(20)]
    points = [0.7, -0.3]
    expected = [
        sum(cmath.exp(1j * float(Fraction(t) * Fraction(x) % turn)) for x in values) / 20
        for t in points
    ]

    # Act
    result = empirical_characteristic_function(values, points)

    # Assert
    assert np.abs(result - expected).max() <= 1e-15 + 2 * size * 2.0**-53


def test_error_for_products_that_cancel_is_as_documented() -> None:
    # Arrange: the phase is about -0.1, but its two products are about 1e14.
    x, t = [1e15, 1e15 + 1], [0.1, -0.1]
    products = [Fraction(a) * Fraction(b) for a, b in zip(x, t, strict=True)]
    expected = cmath.exp(1j * float(sum(products)))

    # Act
    result = empirical_characteristic_function([x], [t])

    # Assert: the sum of the magnitudes limits the error, not the phase itself.
    assert abs(result[0] - expected) <= 2 * float(sum(map(abs, products))) * 2.0**-53


def test_properties_of_the_characteristic_function() -> None:
    # Arrange
    generator = np.random.default_rng(2)
    values, points = generator.exponential(size=200), generator.normal(size=9) * 5

    # Act
    result = empirical_characteristic_function(values, points)

    # Assert
    np.testing.assert_allclose(
        empirical_characteristic_function(values, -points), result.conj(), atol=1e-15
    )
    np.testing.assert_allclose(
        abs(empirical_characteristic_function(values - 3, points)), abs(result), atol=1e-14
    )
    assert abs(result).max() <= 1 + 1e-15


@pytest.mark.parametrize(
    ("values", "points"),
    [([1e200], [1e200]), ([1.0, -1e200], [1e200]), ([[1e200, 1e200]], [[1e200, -1e200]])],
)
def test_overflow_of_a_phase_raises(values: Any, points: Any) -> None:
    # Act & Assert
    with pytest.raises(OverflowError, match="product"):
        empirical_characteristic_function(values, points)


@pytest.mark.parametrize("kernel", ["gaussian", "laplacian"])
@pytest.mark.parametrize("variables", [1, 3])
@pytest.mark.parametrize("scale", [1e-200, 1.0, 1e200])
def test_embedding_matches_a_loop(kernel: Any, variables: int, scale: float) -> None:
    # Arrange
    sample, points = build_table(25, variables), build_table(6, variables)

    def compare(x: list[float], t: list[float]) -> float:
        if kernel == "gaussian":
            return math.exp(-(math.dist(x, t) ** 2) / (2 * 0.8**2))
        return math.exp(-sum(abs(a - b) for a, b in zip(x, t, strict=True)) / 0.8)

    expected = [math.fsum(compare(x, t) for x in sample) / len(sample) for t in points]

    # Act
    result = kernel_mean_embedding(
        scale * np.array(sample), scale * np.array(points), scale * 0.8, kernel=kernel
    )

    # Assert
    assert result.dtype == np.float64
    np.testing.assert_allclose(result, expected, rtol=1e-13)


def test_embedding_by_hand() -> None:
    # Arrange: these widths turn the kernels into powers of 1/2.
    gaussian, laplacian = 1 / math.sqrt(2 * math.log(2)), 1 / math.log(2)

    # Act & Assert
    assert kernel_mean_embedding([0, 1, 3], [1], gaussian) == pytest.approx(25 / 48, rel=1e-15)
    assert kernel_mean_embedding([0, 1, 3], [1], laplacian, kernel="laplacian") == pytest.approx(
        7 / 12, rel=1e-15
    )


def test_embedding_is_a_scaled_kernel_density() -> None:
    # Arrange
    values, points = np.array([1.0, 2.0, 4.0, 4.5]), np.linspace(-1, 6, 9)
    width = 0.6

    # Act
    density = kernel_density(values, points, bandwidth_factor=width / values.std(ddof=1))

    # Assert
    np.testing.assert_allclose(
        kernel_mean_embedding(values, points, width),
        density * math.sqrt(2 * math.pi) * width,
        rtol=1e-13,
    )


def test_embedding_of_many_variables() -> None:
    # Arrange: equal differences make the roundings of a plain sum add up.
    variables = 10_000
    values, points = np.full((1, variables), math.sqrt(2 / variables)), np.zeros((1, variables))

    # Act & Assert
    result = kernel_mean_embedding(values, points, 1.0)
    assert result == pytest.approx(math.exp(-1), rel=1e-15, abs=0)


def test_embedding_of_extreme_numbers(recwarn: pytest.WarningsRecorder) -> None:
    # Arrange
    smallest, largest = 5e-324, 1.7e308

    # Act & Assert
    assert kernel_mean_embedding([smallest], [0.0], smallest) == pytest.approx(math.exp(-0.5))
    assert kernel_mean_embedding([largest], [-largest], largest) == pytest.approx(math.exp(-2))
    assert kernel_mean_embedding(
        [largest], [-largest], largest, kernel="laplacian"
    ) == pytest.approx(math.exp(-2))
    # The first point needs all bits of the smallest number, the second one overflows.
    np.testing.assert_allclose(
        kernel_mean_embedding([smallest, -largest], [0.0, largest], smallest),
        [math.exp(-0.5) / 2, 0],
    )
    assert kernel_mean_embedding([0.0], [10.0], 1.0) == pytest.approx(
        math.exp(-50), rel=1e-13, abs=0
    )
    np.testing.assert_array_equal(kernel_mean_embedding([1.0], [1.0, 2.0], smallest), [1, 0])
    np.testing.assert_array_equal(kernel_mean_embedding([1.0], [1.0, 2.0], largest), [1, 1])
    assert not recwarn


@pytest.mark.parametrize("bandwidth", [0, -1.0, math.nan, math.inf])
def test_unsuitable_bandwidth_raises(bandwidth: float) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="bandwidth"):
        kernel_mean_embedding([1.0], [1.0], bandwidth)


def test_other_arguments_of_the_embedding_are_checked() -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="bandwidth"):
        kernel_mean_embedding([1.0], [1.0], "1")  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="kernel"):
        kernel_mean_embedding([1.0], [1.0], 1.0, kernel=3)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="'gaussian' or 'laplacian', not 'cosine'"):
        kernel_mean_embedding([1.0], [1.0], 1.0, kernel="cosine")  # type: ignore[arg-type]


def test_special_values(method: Callable[..., Any], recwarn: pytest.WarningsRecorder) -> None:
    # Arrange
    nan, inf = math.nan, math.inf

    # Act
    points = method([1.0, 2.0], [nan, 0.5, inf, -inf])
    tables = method([[1.0, 0.0], [2.0, 1.0]], [[inf, 0.0], [0.5, 0.5], [0.0, nan]])

    # Assert: a special point affects only its own result.
    np.testing.assert_array_equal(np.isnan(points), [True, False, True, True])
    np.testing.assert_array_equal(np.isnan(tables), [True, False, True])
    assert points[1] == method([1.0, 2.0], [0.5])[0]
    for special in (nan, inf, -inf):
        assert np.isnan(method([1.0, special], [0.0, 1.0])).all()
        assert np.isnan(method([[1.0, special]], [[0.0, 1.0]])).all()
    assert not recwarn


def test_no_points_give_no_results(method: Callable[..., Any]) -> None:
    # Act & Assert
    assert method([1.0, 2.0], []).shape == (0,)
    assert method([[1.0, 2.0]], np.empty((0, 2))).shape == (0,)


def test_one_column_equals_one_dimension(method: Callable[..., Any]) -> None:
    # Act & Assert
    np.testing.assert_array_equal(method([[1], [4]], [[2], [3]]), method([1, 4], [2, 3]))


@pytest.mark.parametrize(
    ("values", "points", "message"),
    [
        ([], [1.0], "at least one observation"),
        (np.empty((3, 0)), np.empty((1, 0)), "at least one observation"),
        ([1.0, 2.0], [[1.0]], "1 dimension,"),
        ([1.0, 2.0], 1.5, "1 dimension,"),
        ([[1, 3]], [[1, 2, 3]], "2 columns"),
        ([[1.0], [2.0, 3.0]], [[1.0]], "inhomogeneous"),
    ],
)
def test_unsuitable_shapes_raise(
    method: Callable[..., Any], values: Any, points: Any, message: str
) -> None:
    # Act & Assert
    with pytest.raises((ValueError, TypeError), match=message):
        method(values, points)


@pytest.mark.parametrize(
    "values",
    [
        ["1", "2"],
        [1j, 2.0],
        [None, 2.0],
        np.array([1, 2], dtype=object),
        np.array([1, 2], dtype="m8[s]"),
        np.ma.masked_array([1.0, 2.0], mask=[0, 1]),
    ],
)
def test_unsupported_values_raise_type_error(method: Callable[..., Any], values: Any) -> None:
    # Act & Assert: check both arguments.
    with pytest.raises(TypeError):
        method(values, [1.0])
    with pytest.raises(TypeError):
        method([1.0], values)


def test_other_invalid_arguments_raise(method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(UnknownBackendError):
        method([1.0], [2.0], backend="scipy")
    with pytest.raises(UnsupportedCapabilityError):
        method(np.ones((2, 2, 2)), np.ones((2, 2, 2)))
    with pytest.raises(OverflowError):
        method([10**400], [1.0])


@pytest.mark.parametrize("identifier", METHODS)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    expected = METHODS[identifier]([0, 1, 1], [1, 0])

    # Act & Assert
    for dtype in get_method(identifier).backends[0].capabilities.dtypes:
        result = METHODS[identifier](np.array([0, 1, 1], dtype=dtype), np.array([1, 0], dtype))
        np.testing.assert_array_equal(result, expected, strict=True)


def test_blocks_do_not_change_the_results(
    method: Callable[..., Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    generator = np.random.default_rng(1)
    values, points = generator.normal(size=(11, 2)), generator.normal(size=(10, 2))
    before = method(values, points)

    # Act & Assert: one point per block, and a last block with fewer points.
    for size in (1, 70):
        for name in ("_empirical_characteristic_function_numpy", "_kernel_mean_embedding_numpy"):
            monkeypatch.setattr(f"axilentra.statistics.{name}._BLOCK_SIZE", size)
        np.testing.assert_allclose(method(values, points), before, rtol=1e-13)


@pytest.mark.parametrize("shape", [(10_000,), (500, 300)])
def test_memory_does_not_grow_with_the_number_of_pairs(
    method: Callable[..., Any], shape: tuple[int, ...]
) -> None:
    # Arrange: the differences of all pairs need at least 76 MiB.
    values, points = np.random.default_rng(1).normal(size=(2, *shape))
    method(values[:5], points[:5])

    # Act
    tracemalloc.start()
    try:
        method(values, points[:1000])
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    # Assert
    assert peak < 16 * 2**20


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
    # Arrange: all pairs fit into one block, because blocks are not a loop over elements.
    def make_args(n: int) -> tuple[np.ndarray, np.ndarray]:
        step = 2 if strided else 1
        tables = np.random.default_rng(5).integers(-5, 5, size=(2, n * step, variables))
        first, second = tables.astype(dtype)[:, ::step]
        return first, second

    for name in ("_empirical_characteristic_function_numpy", "_kernel_mean_embedding_numpy"):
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


def test_pandas_tables_are_accepted(method: Callable[..., Any]) -> None:
    # Arrange
    pandas = pytest.importorskip("pandas")
    table = [[1, 2], [3, 5]]
    frame = pandas.DataFrame(table, columns=["a", "b"]).astype({"a": "Int64"})

    # Act & Assert
    np.testing.assert_array_equal(method(frame, frame), method(table, table))
    assert np.isnan(method(pandas.Series([1, None], dtype="Int64"), [1.0])).all()
