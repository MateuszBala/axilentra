"""Tests of behavior specific to one backend of the arithmetic mean."""

import math
import subprocess
import sys
import warnings
from collections import UserList
from typing import Any

import numpy as np
import pytest

from axilentra.errors import (
    UnknownBackendError,
    UnsupportedCapabilityError,
)
from axilentra.statistics import mean
from axilentra.statistics._mean_numpy import mean as numpy_adapter
from axilentra.vectorization_checks import assert_vectorized

CANCELLING = [1e16, 1.0, -1e16]


def run_python(script: str) -> str:
    result = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def test_default_backend_is_native_also_for_arrays() -> None:
    # Act
    default = mean(np.array(CANCELLING))

    # Assert: only the native backend keeps the small value.
    assert default == mean(CANCELLING, backend="native") == 1.0 / 3


def test_numpy_backend_can_lose_small_values_when_large_ones_cancel() -> None:
    # Act
    result = mean(CANCELLING, backend="numpy")

    # Assert: a documented difference in accuracy, within the error bound.
    assert result != 1.0 / 3
    assert abs(result - 1.0 / 3) <= 3 * 2.0**-53 * 2e16 / 3 + 1e-15


def test_unknown_backend_raises() -> None:
    # Act & Assert
    with pytest.raises(UnknownBackendError, match="available backends: 'native', 'numpy'"):
        mean([1.0], backend="scipy")


@pytest.mark.parametrize("values", [[[1.0, 2.0], [3.0, 4.0]], np.ones((2, 2))])
def test_native_rejects_multiple_dimensions(values: object) -> None:
    # Act & Assert
    with pytest.raises(UnsupportedCapabilityError, match="2 dimension.*support this call: 'numpy'"):
        mean(values)  # type: ignore[arg-type]


def test_native_rejects_axis() -> None:
    # Act & Assert
    with pytest.raises(UnsupportedCapabilityError, match="parameter 'axis'.*'numpy'"):
        mean([1.0, 2.0], axis=0)


@pytest.mark.parametrize(
    ("axis", "expected"),
    [
        (0, [[3.0, 4.0], [5.0, 6.0], [7.0, 8.0]]),
        (1, [[2.0, 3.0], [8.0, 9.0]]),
        (-1, [[0.5, 2.5, 4.5], [6.5, 8.5, 10.5]]),
        (np.int64(-3), [[3.0, 4.0], [5.0, 6.0], [7.0, 8.0]]),
    ],
)
@pytest.mark.parametrize("dtype", ["int8", "float32", "float64"])
def test_numpy_reduces_one_axis(axis: int, expected: list[list[float]], dtype: str) -> None:
    # Arrange: the values 0..11 with expected means calculated by hand.
    values = np.arange(12, dtype=dtype).reshape(2, 3, 2)

    # Act
    result = mean(values, axis=axis, backend="numpy")

    # Assert
    assert isinstance(result, np.ndarray)
    assert result.dtype == np.float64
    assert result.tolist() == expected


def test_numpy_averages_all_values_of_nested_sequences() -> None:
    # Act
    result = mean([[1, 2], [3, 6]], backend="numpy")

    # Assert
    assert type(result) is float
    assert result == 3.0


def test_numpy_returns_float_for_axis_of_one_dimensional_input() -> None:
    # Act
    result = mean([1, 2, 6], axis=0, backend="numpy")

    # Assert
    assert type(result) is float
    assert result == 3.0


def test_numpy_resolves_non_finite_means_separately() -> None:
    # Arrange
    values = [[1.0, 3.0], [1.0, math.inf], [math.nan, 1.0], [math.inf, -math.inf]]

    # Act
    result = mean(values, axis=1, backend="numpy")

    # Assert
    np.testing.assert_array_equal(result, [2.0, math.inf, math.nan, math.nan])


def test_numpy_reports_overflow_of_one_mean_despite_other_infinities() -> None:
    # Act & Assert
    with pytest.raises(OverflowError):
        mean([[1e308, 1e308], [1.0, math.inf]], axis=1, backend="numpy")


def test_numpy_ignores_error_settings_of_the_caller() -> None:
    # Act
    with np.errstate(all="raise"):
        undefined = mean([math.inf, -math.inf], backend="numpy")
        subnormal = mean([5e-324, 0.0], backend="numpy")

    # Assert
    assert math.isnan(undefined)
    assert subnormal == 0.0


@pytest.mark.parametrize("backend", ["native", "numpy"])
def test_endless_nesting_is_rejected(backend: str) -> None:
    # Arrange
    values: list[object] = []
    values.append(values)

    # Act & Assert
    with pytest.raises(TypeError, match="nested"):
        mean(values, backend=backend)  # type: ignore[arg-type]


def test_numpy_distinguishes_empty_axis_from_empty_output() -> None:
    # Arrange
    values = np.empty((0, 3))

    # Act
    result = mean(values, axis=1, backend="numpy")

    # Assert
    assert isinstance(result, np.ndarray)
    assert result.shape == (0,)
    assert result.dtype == np.float64
    with pytest.raises(ValueError, match="at least one value"):
        mean(values, axis=0, backend="numpy")


def test_numpy_rejects_ragged_sequences() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="inhomogeneous"):
        mean([[1.0], [2.0, 3.0]], backend="numpy")


@pytest.mark.parametrize("dtype", ["float64", "float32", "int64"])
@pytest.mark.parametrize("strided", [False, True])
def test_numpy_adapter_is_vectorized(dtype: str, strided: bool) -> None:
    # Arrange
    def make_args(n: int) -> tuple[np.ndarray]:
        step = 2 if strided else 1
        return (np.arange(4 * n * step, dtype=dtype).reshape(n * step, 4)[::step],)

    def row_means(values: np.ndarray) -> object:
        return mean(values, axis=1, backend="numpy")

    def adapter_row_means(values: np.ndarray) -> object:
        return numpy_adapter(values, axis=1)

    def reference(values: np.ndarray) -> list[float]:
        return [sum(row) / len(row) for row in values.tolist()]

    # Act & Assert
    assert_vectorized(row_means, make_args, reference=reference)
    assert_vectorized(adapter_row_means, make_args, reference=reference)


@pytest.mark.parametrize("special", [None, math.nan, math.inf])
def test_numpy_adapter_is_vectorized_over_all_values(special: float | None) -> None:
    # Arrange
    def make_args(n: int) -> tuple[np.ndarray]:
        values = np.arange(n, dtype=np.float64)
        if special is not None:
            values[-1] = special
        return (values,)

    def total_mean(values: np.ndarray) -> object:
        return mean(values, backend="numpy")

    def reference(values: np.ndarray) -> float:
        return sum(values.tolist()) / len(values)

    # Act & Assert
    assert_vectorized(
        total_mean,
        make_args,
        reference=reference,
        edge_sizes=(1,),
        reference_sizes=(1, 2, 17, 100),
    )


def test_native_backend_reads_elements_separately_as_declared() -> None:
    # Arrange
    class CountingList(UserList[float]):
        reads = 0

        def __getitem__(self, index: Any) -> Any:
            self.reads += 1
            return super().__getitem__(index)

    small, large = CountingList([1.0] * 100), CountingList([1.0] * 1000)

    # Act
    mean(small)
    mean(large)

    # Assert
    assert small.reads >= 100
    assert large.reads >= 1000


@pytest.mark.parametrize(
    "values",
    [
        [np.ma.array([1.0, 999.0], mask=[False, True])],
        [[1.0, 2.0], np.ma.array([1.0, 999.0], mask=[False, True])],
        [[[1.0, 2.0]], [np.ma.array([1.0, 999.0], mask=[False, True])]],
    ],
    ids=["only", "after_list", "deep"],
)
def test_numpy_rejects_nested_masked_arrays(values: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="masked arrays"):
        mean(values, backend="numpy")


@pytest.mark.parametrize("nested", [False, True])
@pytest.mark.parametrize(
    ("content", "message"),
    [
        (np.ma.array([1.0, 999.0], mask=[False, True]), "masked arrays"),
        (np.array([1, None], dtype=object), "NoneType"),
    ],
    ids=["masked", "object"],
)
def test_numpy_checks_arrays_from_the_array_protocol(
    content: Any, message: str, nested: bool
) -> None:
    # Arrange
    class Wrapper:
        ndim = 1

        def __array__(self, dtype: Any = None, copy: Any = None) -> Any:
            return content

    values: Any = [Wrapper(), Wrapper()] if nested else Wrapper()

    # Act & Assert
    with pytest.raises(TypeError, match=message):
        mean(values, backend="numpy")


@pytest.mark.parametrize("masked", [np.ma.masked, np.ma.array(5.0, mask=True)])
def test_masked_elements_are_rejected(masked: Any) -> None:
    # Act & Assert
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with pytest.raises(TypeError, match="masked arrays"):
            mean([1.0, masked], backend="numpy")
        with pytest.raises(TypeError, match="real numbers"):
            mean([1.0, masked], backend="native")


@pytest.mark.parametrize("dtype", ["m8[ns]", "M8[ns]"])
def test_numpy_rejects_times_next_to_numbers(dtype: str) -> None:
    # Arrange
    times = np.array([10, 20], dtype=dtype)

    # Act & Assert
    for values in (
        [[1.0, 2.0], times],
        [np.array([1.0, 2.0]), times],
        [[1, 2], times],
        [[2**64, 1], times],
        [2**64, times[0]],
        [2**64, np.array(10, dtype=dtype)],
    ):
        with pytest.raises(TypeError, match="real numbers"):
            mean(values, backend="numpy")


def test_numpy_rejects_nested_object_arrays() -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="object"):
        mean([np.array([1, 2], dtype=object)], backend="numpy")


def test_native_ignores_partially_imported_numpy() -> None:
    # Arrange
    # Another thread that imports NumPy exposes an incomplete module.
    script = """
import sys, types
sys.modules["numpy"] = types.ModuleType("numpy")
from axilentra.statistics import mean
print(mean([1.0, 2.0]))
try:
    mean([1.0, None])
except TypeError as error:
    print(error)
"""

    # Act
    output = run_python(script)

    # Assert
    assert output.splitlines() == ["1.5", "values must be real numbers, not NoneType"]


def test_missing_numpy_gives_installation_command_and_keeps_native_working() -> None:
    # Arrange
    script = """
import sys
sys.modules["numpy"] = None
from axilentra.errors import BackendUnavailableError
from axilentra.statistics import mean
assert mean([1, 2, 6]) == 3.0
try:
    mean([1, 2, 6], backend="numpy")
except BackendUnavailableError as error:
    assert isinstance(error.__cause__, ModuleNotFoundError)
    print(error)
"""

    # Act
    output = run_python(script)

    # Assert
    assert 'python -m pip install "axilentra[numpy]"' in output


def test_numpy_is_imported_only_when_its_backend_runs() -> None:
    # Arrange
    script = """
import sys
import axilentra
import axilentra.statistics
from axilentra.registry import get_method, list_methods
list_methods()
get_method("statistics.mean")
axilentra.statistics.mean([1, 2, 6])
before = "numpy" in sys.modules
axilentra.statistics.mean([1, 2, 6], backend="numpy")
print(before, "numpy" in sys.modules)
"""

    # Act
    output = run_python(script)

    # Assert
    assert output == "False True"
