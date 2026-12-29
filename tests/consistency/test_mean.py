"""Shared contract and numerical reference tests for the arithmetic mean.

Every test with a ``backend`` parameter runs for each registered backend, so a
new backend must pass all of them.
"""

import math
import random
import re
from array import array
from collections import UserString, deque
from decimal import Decimal
from fractions import Fraction

import numpy as np
import pytest
from fixtures.mean_reference import DATASETS, build_reference, load_references

from axilentra.registry import get_method
from axilentra.statistics import mean

pytestmark = pytest.mark.consistency

BACKENDS = [backend.name for backend in get_method("statistics.mean").backends]
REFERENCES = load_references()

# Largest relative error of one rounding in double precision.
UNIT_ROUNDOFF = 2.0**-53

# On some platforms longdouble is the same as float64, which is supported.
EXTENDED_LONGDOUBLE = pytest.mark.skipif(
    np.dtype(np.longdouble).itemsize <= 8, reason="longdouble has 64 bits on this platform"
)


def absolute_tolerance(backend: str, count: int, expected: float, magnitude: float) -> float:
    """Bound the error against the correctly rounded exact mean.

    ``native`` rounds the exact sum once and the division once, and the
    reference is rounded once: 3 roundings relative to the result.

    ``numpy`` may round at every addition. For one-dimensional input it adds
    blocks of at most 128 values with 8 running sums (at most 16 + 3 rounded
    additions per value, plus 7 for a remainder) and then adds blocks pairwise,
    so a value takes part in at most ``26 + log2(count)`` additions. Each can
    contribute an error relative to the mean magnitude of the values, not to
    the mean, which may be much smaller. One more rounding allows for
    second-order terms.

    The last term covers rounding of subnormal results.
    """
    tolerance = 3 * UNIT_ROUNDOFF * abs(expected) + 2 * math.ulp(0.0)
    if backend == "numpy":
        additions = min(count - 1, 26 + math.ceil(math.log2(count)))
        tolerance += (additions + 1) * UNIT_ROUNDOFF * magnitude
    return tolerance


@pytest.fixture(params=BACKENDS)
def backend(request: pytest.FixtureRequest) -> str:
    return request.param


def test_product_has_a_native_backend_and_an_adapter() -> None:
    # Act
    method = get_method("statistics.mean")

    # Assert
    assert BACKENDS == ["native", "numpy"]
    assert method.default_backend == "native"
    assert method.catalog_ids == ("E0273",)
    assert [backend.supports_vectorization for backend in method.backends] == [False, True]


@pytest.mark.parametrize("name", DATASETS)
def test_reference_data_is_reproducible(name: str) -> None:
    # Act
    reference = build_reference(DATASETS[name]())

    # Assert
    assert reference == REFERENCES[name]


@pytest.mark.parametrize("name", DATASETS)
def test_matches_exact_rational_mean(backend: str, name: str) -> None:
    # Arrange
    reference = REFERENCES[name]
    expected = float.fromhex(reference.mean)
    magnitude = float.fromhex(reference.mean_magnitude)

    # Act
    result = mean(DATASETS[name](), backend=backend)

    # Assert
    tolerance = absolute_tolerance(backend, reference.count, expected, magnitude)
    assert abs(result - expected) <= tolerance


@pytest.mark.parametrize(
    ("values", "certified"),
    [
        ([10000001, 10000003, 10000002], 10000002),
        ([1.2] + [1.1, 1.3] * 500, 1.2),
        ([1000000.2] + [1000000.1, 1000000.3] * 500, 1000000.2),
        ([10000000.2] + [10000000.1, 10000000.3] * 500, 10000000.2),
    ],
    ids=["NumAcc1", "NumAcc2", "NumAcc3", "NumAcc4"],
)
def test_matches_nist_certified_mean(backend: str, values: list[float], certified: float) -> None:
    """Compare with NIST Statistical Reference Datasets (doi:10.18434/T43G6C).

    The values follow the rule given in the header of each dataset. NIST
    certifies means of decimal numbers; converting each value to binary adds at
    most one rounding relative to its magnitude.
    """
    # Act
    result = mean(values, backend=backend)

    # Assert
    tolerance = absolute_tolerance(backend, len(values), certified, certified)
    assert abs(result - certified) <= tolerance + UNIT_ROUNDOFF * certified


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([5], 5.0),
        ([1, 2, 6], 3.0),
        ([-1.5, 1.5], 0.0),
        ([True, False, True, True], 0.75),
        ([0.5, 1, True], 2.5 / 3),
        ([2**70, 2**70], 2.0**70),
        ([2**63, -1], 2.0**62),
        ((1.0, 2.0), 1.5),
        (range(1, 101), 50.5),
        (deque([1.0, 3.0]), 2.0),
        (array("d", [1.0, 3.0]), 2.0),
        (memoryview(b"\x01\x03"), 2.0),
        (np.array([1.0, 3.0]), 2.0),
        (np.array([3, 1, 2], dtype=np.uint8)[::2], 2.5),
        ([np.float32(1.0), np.int8(2), np.True_], 4.0 / 3),
    ],
)
def test_exact_results_for_supported_containers(
    backend: str, values: object, expected: float
) -> None:
    # Act
    result = mean(values, backend=backend)  # type: ignore[arg-type]

    # Assert
    assert type(result) is float
    assert result == expected


@pytest.mark.parametrize("dtype", get_method("statistics.mean").backends[0].capabilities.dtypes)
def test_declared_dtypes_are_averaged_in_double_precision(backend: str, dtype: str) -> None:
    # Arrange: the sum of these values overflows the smaller dtypes.
    largest = 1 if dtype == "bool" else np.array(100, dtype=dtype).item()
    values = np.array([largest, largest, largest, 0], dtype=dtype)

    # Act
    result = mean(values, backend=backend)

    # Assert
    assert type(result) is float
    assert result == 0.75 * largest


def test_float32_input_is_not_accumulated_in_single_precision(backend: str) -> None:
    # Arrange
    values = np.full(100_001, 0.1, dtype=np.float32)
    expected = float(values[0])

    # Act
    result = mean(values, backend=backend)

    # Assert
    assert abs(result - expected) <= absolute_tolerance(backend, len(values), expected, expected)


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([1.0, math.nan], math.nan),
        ([math.inf, math.nan], math.nan),
        ([1.0, math.inf], math.inf),
        ([-math.inf, 1.0, -math.inf], -math.inf),
        ([math.inf, -math.inf], math.nan),
        # Finite values overflow, but the special value decides the result.
        ([1e308, 1e308, -math.inf], -math.inf),
        ([1e308, 1e308, math.nan], math.nan),
        ([1e308, 1e308, math.inf, -math.inf], math.nan),
    ],
)
def test_non_finite_values_propagate_without_warnings(
    backend: str, values: list[float], expected: float, recwarn: pytest.WarningsRecorder
) -> None:
    # Act
    result = mean(values, backend=backend)

    # Assert
    assert type(result) is float
    assert result == expected or (math.isnan(result) and math.isnan(expected))
    assert len(recwarn) == 0


@pytest.mark.parametrize("values", [[1e308, 1e308], [-1e308] * 40, [10**400]])
def test_overflow_of_finite_values_raises(backend: str, values: list[float]) -> None:
    # Act & Assert
    with pytest.raises(OverflowError):
        mean(values, backend=backend)


@pytest.mark.parametrize("values", [[], (), np.array([])])
def test_empty_input_raises(backend: str, values: object) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="mean requires at least one value"):
        mean(values, backend=backend)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "values",
    [
        3.0,
        np.float64(3.0),
        None,
        "12",
        b"12",
        {1.0, 2.0},
        {1.0: 2.0},
        iter([1.0, 2.0]),
        [1.0, None],
        ["1.0"],
        [1j],
        [Fraction(1, 2)],
        [Decimal(1)],
        pytest.param([np.longdouble(1)], marks=EXTENDED_LONGDOUBLE),
        np.array([1j]),
        np.array([1, 2], dtype=object),
        pytest.param(np.array([1, 2], dtype=np.longdouble), marks=EXTENDED_LONGDOUBLE),
        np.array(["2020-01-01"], dtype="datetime64[D]"),
        np.ma.array([1.0, 2.0], mask=[False, True]),
        list(np.array([1, 3], dtype="timedelta64[ns]")),
        UserString("12"),
        [UserString("12")],
    ],
    ids=lambda values: re.sub(r" at 0x[0-9a-fA-F]+", "", repr(values)),
)
def test_unsupported_values_raise_type_error(backend: str, values: object) -> None:
    # Act & Assert
    with pytest.raises(TypeError):
        mean(values, backend=backend)  # type: ignore[arg-type]


@pytest.mark.parametrize("axis", [1.0, "0", True, (0,)])
def test_non_integer_axis_raises_type_error(backend: str, axis: object) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="axis must be an integer or None"):
        mean([1.0], axis=axis, backend=backend)  # type: ignore[call-overload]


@pytest.mark.parametrize("axis", [1, -2])
def test_axis_out_of_range_raises(backend: str, axis: int) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=f"axis {axis} is out of range"):
        mean([1.0, 2.0], axis=axis, backend=backend)


def test_big_integers_can_be_mixed_with_numpy_scalars(backend: str) -> None:
    # Act
    results = [
        mean([2**64, scalar], backend=backend)
        for scalar in (np.int64(0), np.float32(0), np.bool_(False), np.array(0))
    ]

    # Assert
    assert results == [2.0**63] * 4


def test_zero_dimensional_arrays_are_accepted_as_elements(backend: str) -> None:
    # Act
    result = mean([np.array(1.0), 2, np.array(6)], backend=backend)

    # Assert
    assert result == 3.0


def test_input_errors_are_not_replaced(backend: str) -> None:
    # Arrange
    class Corrupt(int):
        def __float__(self) -> float:
            raise ValueError("corrupt value")

    # Act & Assert
    with pytest.raises(ValueError, match="corrupt value"):
        mean([Corrupt(1), 2**64], backend=backend)


def test_input_is_not_modified(backend: str) -> None:
    # Arrange
    values = np.array([3.0, 1.0, 2.0])
    values.flags.writeable = False
    items = [3, 1, 2]

    # Act
    mean(values, backend=backend)
    mean(items, backend=backend)

    # Assert
    assert values.tolist() == [3.0, 1.0, 2.0]
    assert items == [3, 1, 2]


def test_mean_shifts_and_scales_with_the_data(backend: str) -> None:
    """Integers below 2**53 are added exactly, so the property holds exactly."""
    # Arrange
    generator = random.Random(1)
    values = [int(generator.random() * 1000) for _ in range(256)]

    # Act
    original = mean(values, backend=backend)
    transformed = mean([4 * value + 7 for value in values], backend=backend)

    # Assert
    assert transformed == 4 * original + 7
