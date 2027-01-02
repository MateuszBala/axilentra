"""Tests of the shared tools that check and convert numerical input."""

import ast
import inspect
import math
from array import array
from collections import UserList, UserString, deque
from decimal import Decimal
from types import SimpleNamespace
from typing import Any

import numpy as np
import numpy.ma
import pandas as pd
import pytest

from axilentra import array_tools
from axilentra.errors import UnsupportedCapabilityError

MASKED = np.ma.array([1.0, 999.0], mask=[False, True])
TIMES = np.array([10, 20], dtype="m8[ns]")


class Wrapper:
    """Array-like object that is neither an array nor a sequence."""

    def __init__(self, content: Any) -> None:
        self.content = content

    def __array__(self, dtype: Any = None, copy: Any = None) -> Any:
        return self.content


def test_every_function_is_public_and_listed() -> None:
    # Arrange
    tree = ast.parse(inspect.getsource(array_tools))

    # Act
    functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]

    # Assert
    constants = ["MAX_DIMENSIONS", "PROBABILITY_TOLERANCE", "REAL_TYPES"]
    assert not [name for name in functions if name.startswith("_")]
    assert sorted([*functions, *constants]) == array_tools.__all__


@pytest.mark.parametrize(
    ("dtype", "expected"),
    [
        *((np.dtype(name), True) for name in ("?", "i1", "u8", "f2", "f8", ">f8")),
        *((np.dtype(name), False) for name in ("c8", "O", "U1", "S1", "m8[ns]", "M8[s]")),
        (SimpleNamespace(kind="f", itemsize=16), False),
        (SimpleNamespace(kind="", itemsize=8), False),
        (SimpleNamespace(kind=1.0, itemsize=8), False),
        (None, False),
    ],
    ids=str,
)
def test_is_real_dtype(dtype: Any, expected: bool) -> None:
    # Act & Assert
    assert array_tools.is_real_dtype(dtype) is expected


@pytest.mark.parametrize(
    ("element_type", "expected"),
    [
        *((item, True) for item in (bool, int, float, np.bool_, np.int8, np.uint64, np.float16)),
        *((item, False) for item in (complex, str, Decimal, np.complex64, np.timedelta64)),
        *((item, False) for item in (np.generic, np.number, np.floating, np.integer)),
        (np.longdouble, np.dtype(np.longdouble).itemsize <= 8),
        (np.ndarray, False),
        (type(None), False),
    ],
)
def test_is_real_type(element_type: type, expected: bool) -> None:
    # Act & Assert
    assert array_tools.is_real_type(element_type) is expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (np.array(1.0), True),
        (np.array(True), True),
        (np.array([1.0]), False),
        (np.array("1"), False),
        (np.array(1, dtype="m8[ns]"), False),
        (np.ma.array(1.0), False),
        (np.float64(1.0), False),
        (1.0, False),
    ],
    ids=repr,
)
def test_is_real_scalar_array(value: Any, expected: bool) -> None:
    # Act & Assert
    assert array_tools.is_real_scalar_array(value) is expected


def test_is_masked_array() -> None:
    # Act & Assert
    assert array_tools.is_masked_array(MASKED)
    assert array_tools.is_masked_array(np.ma.masked)
    assert not array_tools.is_masked_array(np.array([1.0]))
    assert not array_tools.is_masked_array([MASKED])


@pytest.mark.parametrize(
    ("container", "expected"),
    [
        *((item, True) for item in (list, tuple, range, deque, UserList, array)),
        *((item, False) for item in (np.ndarray, memoryview, set, dict, int)),
    ],
)
def test_is_plain_sequence(container: type, expected: bool) -> None:
    # Act & Assert
    assert array_tools.is_plain_sequence(container) is expected


def test_declares_objects() -> None:
    # Arrange
    objects = np.array([1, 2], dtype=object)

    # Act & Assert
    assert array_tools.declares_objects(objects)
    assert not array_tools.declares_objects(Wrapper(objects))
    assert not array_tools.declares_objects([objects])
    assert not array_tools.declares_objects(np.array([1.0]))
    assert not array_tools.declares_objects(SimpleNamespace(dtype=SimpleNamespace(kind=1)))


@pytest.mark.parametrize("values", [[1], ["text"], np.array([1.0]), array("d", [1.0]), 5])
def test_check_declared_type_accepts_real_and_undeclared_data(values: Any) -> None:
    # Act & Assert
    array_tools.check_declared_type(values)


@pytest.mark.parametrize(
    ("values", "message"),
    [
        (MASKED, "masked arrays"),
        (TIMES, "timedelta64"),
        (np.array([1j]), "complex128"),
        (np.array([1], dtype=object), "object"),
        (np.array(["0.5"]), "not text$"),
        (np.array([b"0.5"]), "not text$"),
    ],
    ids=["masked", "times", "complex", "object", "text", "bytes"],
)
def test_check_declared_type_rejects_other_data(values: Any, message: str) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match=message):
        array_tools.check_declared_type(values)


def test_check_real_elements_accepts_real_numbers() -> None:
    # Act & Assert
    array_tools.check_real_elements([])
    array_tools.check_real_elements([True, 2**70, 1.5, np.float32(1), np.array(3), math.nan])


@pytest.mark.parametrize("value", ["1", None, 1j, Decimal(1), TIMES[0], np.array([1.0]), MASKED])
def test_check_real_elements_names_the_unsupported_type(value: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match=f"not {type(value).__name__}"):
        array_tools.check_real_elements([1.0, np.array(1.0), value])


@pytest.mark.parametrize("values", [iter([1, "a", None]), (value for value in [1, 1j])])
def test_check_real_elements_rejects_iterators(values: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="iterator"):
        array_tools.check_real_elements(values)


@pytest.mark.parametrize("axis", [0, 1, -1, -2, np.int64(1)])
def test_check_axis_returns_a_python_integer(axis: Any) -> None:
    # Act
    result = array_tools.check_axis(axis, 2)

    # Assert
    assert type(result) is int
    assert result == axis


@pytest.mark.parametrize("axis", [True, np.True_, 1.0, "0", None, (0,)])
def test_check_axis_rejects_other_types(axis: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="axis must be an integer"):
        array_tools.check_axis(axis, 2)


@pytest.mark.parametrize("axis", [2, -3])
def test_check_axis_rejects_values_out_of_range(axis: int) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=f"axis {axis} is out of range"):
        array_tools.check_axis(axis, 2)


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([], 1),
        ([1, 2], 1),
        (((1,), (2,)), 2),
        (range(3), 1),
        (np.ones((2, 3, 4)), 3),
        ([np.ones((2, 3))], 3),
        ([[]], 2),
    ],
    ids=str,
)
def test_count_dimensions(values: Any, expected: int) -> None:
    # Act & Assert
    assert array_tools.count_dimensions(values) == expected


def test_count_dimensions_limits_the_depth() -> None:
    # Arrange
    values: Any = 1.0
    for _ in range(array_tools.MAX_DIMENSIONS):
        values = [values]
    endless: list[Any] = []
    endless.append(endless)
    array_inside: Any = np.ones(2)
    for _ in range(array_tools.MAX_DIMENSIONS):
        array_inside = [array_inside]

    # Act & Assert
    assert array_tools.count_dimensions(values) == array_tools.MAX_DIMENSIONS
    for nested in ([values], endless, array_inside):
        with pytest.raises(TypeError, match="too deeply"):
            array_tools.count_dimensions(nested)


@pytest.mark.parametrize(
    "values", ["12", b"12", bytearray(b"12"), [UserString("1")], 5, iter([1]), np.array(1.0)]
)
def test_count_dimensions_rejects_text_and_values_without_dimensions(values: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="values must be"):
        array_tools.count_dimensions(values)


def test_count_dimensions_describes_an_array_without_dimensions() -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="such as a list, not an array without dimensions"):
        array_tools.count_dimensions(np.array(1.0))
    with pytest.raises(TypeError, match="such as a list, not float64"):
        array_tools.count_dimensions(np.float64(1.0))


def test_to_double_array_rejects_booleans() -> None:
    # Act & Assert
    assert array_tools.to_double_array([[1, 2]], "p").tolist() == [[1.0, 2.0]]
    assert array_tools.to_double_array(np.float32(0.5), "p").dtype == np.float64
    with pytest.raises(TypeError, match="p must be real numbers, not booleans"):
        array_tools.to_double_array([[True, False]], "p")


def test_check_choice() -> None:
    # Act & Assert
    array_tools.check_choice("b", "kind", ("a", "b"))
    with pytest.raises(ValueError, match="kind must be 'a' or 'b', not 'c'"):
        array_tools.check_choice("c", "kind", ("a", "b"))
    for wrong in (None, 1, ["a"]):
        with pytest.raises(TypeError, match="kind must be a string"):
            array_tools.check_choice(wrong, "kind", ("a", "b"))


@pytest.mark.parametrize("dtype", ["bool", "boolean"])
def test_to_real_array_keeps_booleans_of_a_pandas_table(dtype: str) -> None:
    # Arrange
    table = pd.DataFrame({"a": [True, False], "b": [False, True]}, dtype=dtype)

    # Act
    result = array_tools.to_real_array(table)

    # Assert
    assert result.dtype == np.bool_
    np.testing.assert_array_equal(result, [[True, False], [False, True]])


def test_find_nested_arrays_searches_each_level() -> None:
    # Arrange
    first, second, wrapper = np.array([1.0]), np.array(2.0), Wrapper(MASKED)
    values = [first, (second, np.float64(1.0), 3), deque([[wrapper]])]

    # Act
    found = [array_tools.find_nested_arrays(values, depth) for depth in range(1, 4)]

    # Assert
    expected = ([first], [first, second], [first, second, wrapper])
    for result, objects in zip(found, expected, strict=True):
        assert len(result) == len(objects)
        assert all(left is right for left, right in zip(result, objects, strict=True))
    assert array_tools.find_nested_arrays(first, 1) == []


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([1, 2.5], [1.0, 2.5]),
        ([[True], [2]], [[1], [2]]),
        ([2**64, np.array(1)], [2.0**64, 1.0]),
        (Wrapper(np.array([1, 2.5], dtype=object)), [1.0, 2.5]),
        ([], []),
    ],
    ids=["numbers", "nested", "big integer", "object table", "empty"],
)
def test_to_real_array_converts_real_numbers(values: Any, expected: list[Any]) -> None:
    # Act
    result = array_tools.to_real_array(values)

    # Assert
    assert type(result) is np.ndarray
    assert array_tools.is_real_dtype(result.dtype)
    np.testing.assert_array_equal(result, expected)


@pytest.mark.filterwarnings("ignore:the matrix subclass:PendingDeprecationWarning")
def test_to_real_array_returns_a_base_array_for_a_subclass() -> None:
    # Act
    result = array_tools.to_real_array(np.matrix([[1.0, 2.0]]))

    # Assert
    assert type(result) is np.ndarray


def test_to_real_array_does_not_copy_a_supported_array() -> None:
    # Arrange
    values = np.array([1, 2], dtype=np.int16)

    # Act & Assert
    assert array_tools.to_real_array(values) is values


@pytest.mark.parametrize(
    "values",
    [
        MASKED,
        [MASKED],
        Wrapper(MASKED),
        [[1.0, 2.0], TIMES],
        [[2**64, 1], TIMES],
        TIMES,
        [1, None],
        ["1"],
        [1j],
        np.array([1], dtype=object),
        [np.array([1], dtype=object)],
    ],
)
def test_to_real_array_rejects_other_data(values: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="values must be real numbers|masked arrays"):
        array_tools.to_real_array(values)


def test_to_real_array_reports_ragged_and_too_large_input() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="table must have rows of equal length, .* inhomogeneous"):
        array_tools.to_real_array([[1, 2], [3]], "table")
    with pytest.raises(OverflowError):
        array_tools.to_real_array([10**400])


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([], 0.0),
        ([0.1] * 10, 1.0),
        ([1e16, 1.0, -1e16], 1.0),
        ([math.inf, 1e308, 1e308], math.inf),
        ([-math.inf, 1.0], -math.inf),
        ([math.inf, -math.inf], math.nan),
        ([math.nan, 1e308, 1e308], math.nan),
    ],
    ids=str,
)
def test_sum_real_numbers(values: list[float], expected: float) -> None:
    # Act
    result = array_tools.sum_real_numbers(values)

    # Assert
    assert result == expected or (math.isnan(result) and math.isnan(expected))


def test_sum_real_numbers_reports_overflow_and_input_errors() -> None:
    # Arrange
    class Corrupt(int):
        def __float__(self) -> float:
            raise ValueError("corrupt value")

    # Act & Assert
    with pytest.raises(OverflowError, match="double precision"):
        array_tools.sum_real_numbers([1e308, 1e308])
    with pytest.raises(ValueError, match="corrupt value"):
        array_tools.sum_real_numbers([Corrupt(1)])


@pytest.mark.parametrize("axis", [None, 0, 1])
def test_sum_real_array_keeps_the_effect_of_special_values(axis: int | None) -> None:
    # Arrange
    values = np.array([[1.0, math.inf, 2.0], [3.0, 1.0, math.nan], [1.0, -math.inf, 4.0]])
    expected = {None: math.nan, 0: [5.0, math.nan, math.nan], 1: [math.inf, math.nan, -math.inf]}

    # Act
    with np.errstate(all="raise"):
        result = array_tools.sum_real_array(values, axis)

    # Assert
    np.testing.assert_array_equal(result, expected[axis])


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        (np.array([3e38, 3e38], dtype=np.float32), 2 * float(np.float32(3e38))),
        (np.array([200, 200], dtype=np.uint8), 400.0),
        (np.array([True, True]), 2.0),
        (np.array([]), 0.0),
        (np.array([math.inf, 1.0]), math.inf),
    ],
    ids=["float32", "uint8", "bool", "empty", "infinity"],
)
def test_sum_real_array_returns_a_double_precision_scalar(values: Any, expected: float) -> None:
    # Act
    result = array_tools.sum_real_array(values)

    # Assert
    assert type(result) is np.float64
    assert result == expected


def test_sum_real_array_separates_overflow_from_infinity() -> None:
    # Arrange
    values = np.array([[1e308, 1e308, 1e308], [1e308, 1e308, math.inf]])

    # Act & Assert
    assert array_tools.sum_real_array(values[1]) == math.inf
    with pytest.raises(OverflowError, match="double precision"):
        array_tools.sum_real_array(values, 1)


@pytest.mark.parametrize(
    "values",
    [TIMES, MASKED, np.array([1j]), [TIMES], [MASKED], [1j], ["1"], pd.DataFrame({"a": ["1"]})],
    ids=["times", "masked", "1j", "[times]", "[masked]", "[1j]", "[text]", "table of text"],
)
def test_sum_real_array_rejects_other_data(values: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError):
        array_tools.sum_real_array(values)


@pytest.mark.parametrize("value", [2, np.int64(2), np.array(2)])
def test_check_integer_returns_a_python_integer(value: Any) -> None:
    # Act
    result = array_tools.check_integer(value, "size", minimum=2)

    # Assert
    assert type(result) is int
    assert result == 2


@pytest.mark.parametrize(
    ("value", "error"),
    [
        (1.0, TypeError),
        ("1", TypeError),
        (True, TypeError),
        (np.True_, TypeError),
        (1, ValueError),
    ],
)
def test_check_integer_rejects_other_values(value: Any, error: type[Exception]) -> None:
    # Act & Assert
    with pytest.raises(error, match="size must be"):
        array_tools.check_integer(value, "size", minimum=2)


def test_check_probabilities_keeps_the_shape() -> None:
    # Act
    results = [array_tools.check_probabilities(value) for value in (1, [0, 0.5], [])]

    # Assert
    assert [result.shape for result in results] == [(), (2,), (0,)]
    assert {result.dtype for result in results} == {np.dtype(np.float64)}


@pytest.mark.parametrize("value", [-1e-9, 1.5, math.nan, [0.1, math.inf], [[0.5]]])
def test_check_probabilities_rejects_other_numbers(value: Any) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="probabilities"):
        array_tools.check_probabilities(value)


def test_check_overflow_ignores_samples_with_special_values() -> None:
    # Arrange
    values = np.array([[1.0, 2.0], [1.0, math.inf], [math.nan, 1.0]])

    # Act & Assert
    array_tools.check_overflow(np.array([1.0, math.inf, math.nan]), values, 1)
    array_tools.check_overflow(math.nan, values)
    for result in (math.inf, -math.inf, math.nan):
        with pytest.raises(OverflowError):
            array_tools.check_overflow(np.array([result, 0.0, 0.0]), values, 1)


def test_to_observations_converts_a_table() -> None:
    # Act
    result = array_tools.to_observations([[1, 2, 3], [4, 5, 2**70]])

    # Assert
    np.testing.assert_array_equal(result, np.array([[1.0, 2, 3], [4, 5, 2.0**70]]), strict=True)


@pytest.mark.parametrize("values", [1.0, [1.0], [[[1.0]]], [[]], np.empty((0, 2))])
def test_to_observations_rejects_other_shapes(values: Any) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="two dimensions|at least one observation"):
        array_tools.to_observations(values)


@pytest.mark.parametrize("axis", [0, 1, -1])
def test_scale_deviations_can_be_undone(axis: int) -> None:
    # Arrange
    values = np.array([[1.0, 2.0, 6.0], [3.0, 3.0, 3.0], [-1e200, 0.0, 1e200]])
    if axis == 0:
        values = values.T

    # Act
    deviations, scale = array_tools.scale_deviations(values, axis)

    # Assert
    expected = np.array([[-2.0, -1.0, 3.0], [0.0, 0.0, 0.0], [-1e200, 0.0, 1e200]])
    np.testing.assert_allclose(deviations * scale, expected.T if axis == 0 else expected)
    assert np.abs(deviations).max() <= 1.0


def test_scale_deviations_of_undefined_samples() -> None:
    # Arrange
    values = np.array([[1.0, math.nan], [math.inf, 1.0], [0.1, 0.1], [1.0, 2.0]])

    # Act
    deviations, _ = array_tools.scale_deviations(values, 1)

    # Assert
    np.testing.assert_array_equal(
        deviations, [[math.nan] * 2, [math.nan] * 2, [0.0, 0.0], [-1.0, 1.0]]
    )
    with pytest.raises(OverflowError):
        array_tools.scale_deviations(np.array([[-1.6e308, -1.6e308, 1.6e308], [1, 2, math.inf]]), 1)


def test_normalize_deviations_have_unit_length() -> None:
    # Arrange
    table = np.array([[1e200, 0.1, 1.0, math.nan], [3e200, 0.1, 5.0, 1.0], [2e200, 0.1, 0.0, 2.0]])

    # Act
    deviations = array_tools.normalize_deviations(table)

    # Assert
    root = math.sqrt(0.5)
    np.testing.assert_allclose(deviations[:, 0], [-root, root, 0], rtol=1e-15, atol=1e-16)
    np.testing.assert_allclose(deviations[:, 2], np.array([-1, 3, -2]) / math.sqrt(14), rtol=1e-15)
    assert np.isnan(deviations[:, [1, 3]]).all()


@pytest.mark.parametrize("value", [1.0, [1.0, 2.0], np.zeros((1, 1, 1))])
def test_check_table_names_the_argument(value: Any) -> None:
    # Act & Assert
    array_tools.check_table([[1.0]])
    with pytest.raises((TypeError, UnsupportedCapabilityError), match="x must have two|sequence"):
        array_tools.check_table(value, "x")


def test_check_finite() -> None:
    # Act & Assert
    array_tools.check_finite(np.array([[1.0, -1.7e308]]))
    array_tools.check_finite(np.array([1, 2]))
    for special in (math.nan, math.inf, -math.inf):
        with pytest.raises(ValueError, match="must be finite"):
            array_tools.check_finite(np.array([1.0, special]))


@pytest.mark.parametrize("value", [1, 1.5, np.float32(1.5), np.int8(1)])
def test_check_number_converts_to_float(value: Any) -> None:
    # Act
    result = array_tools.check_number(value, "size", above=0, below=2)

    # Assert
    assert type(result) is float
    assert result == value


@pytest.mark.parametrize("value", [0, 2, -1.0, math.nan, math.inf])
def test_check_number_rejects_numbers_outside(value: Any) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="size must be finite and above 0 and below 2"):
        array_tools.check_number(value, "size", above=0, below=2)


@pytest.mark.parametrize(
    ("limits", "message"),
    [
        ({}, "be finite, not"),
        ({"minimum": 2}, "finite and at least 2, not"),
        ({"below": 2}, "finite and below 2, not"),
    ],
)
def test_check_number_names_only_real_limits(limits: dict[str, float], message: str) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=message):
        array_tools.check_number(math.nan, "size", **limits)


@pytest.mark.parametrize("value", [True, np.True_, "1", None, 1j, [1.0], np.array(1.0)])
def test_check_number_rejects_other_types(value: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="size must be a real number"):
        array_tools.check_number(value, "size", above=0)


def test_check_number_can_include_the_lower_limit() -> None:
    # Act & Assert
    assert array_tools.check_number(0, "radius", minimum=0) == 0
    for value in (-5e-324, math.nan, math.inf):
        with pytest.raises(ValueError, match="radius must be finite and at least 0, not"):
            array_tools.check_number(value, "radius", minimum=0)
    with pytest.raises(ValueError, match="finite"):
        array_tools.check_number(-math.inf, "radius", minimum=-math.inf)
    with pytest.raises(ValueError, match=r"at least 0 and below 0\.5"):
        array_tools.check_number(0.5, "proportion", minimum=0, below=0.5)


@pytest.mark.parametrize(("values", "shape"), [(3, ()), ([1, 2.5], (2,)), ([], (0,))])
def test_to_numbers_keeps_the_shape(values: Any, shape: tuple[int, ...]) -> None:
    # Act
    result = array_tools.to_numbers(values, "points")

    # Assert
    assert result.dtype == np.float64
    assert result.shape == shape
    np.testing.assert_array_equal(result, values)


@pytest.mark.parametrize(
    ("values", "error"),
    [([[1.0]], ValueError), (True, TypeError), ([False], TypeError), ("1", TypeError)],
)
def test_to_numbers_rejects_other_input(values: Any, error: type[Exception]) -> None:
    # Act & Assert
    with pytest.raises(error, match=r"points must|real number"):
        array_tools.to_numbers(values, "points")


def test_check_single_variable_names_the_argument() -> None:
    # Act & Assert
    array_tools.check_single_variable([], "y")
    with pytest.raises(UnsupportedCapabilityError, match="y must have one dimension, not 2"):
        array_tools.check_single_variable([[1.0]], "y")
    with pytest.raises(TypeError):
        array_tools.check_single_variable("12", "y")


def test_to_sample_makes_a_column_of_one_dimension() -> None:
    # Act & Assert
    np.testing.assert_array_equal(array_tools.to_sample([1, 2]), [[1.0], [2.0]], strict=True)
    np.testing.assert_array_equal(array_tools.to_sample([[1, 2]]), [[1.0, 2.0]], strict=True)


@pytest.mark.parametrize("values", [[], 1.0, np.empty((2, 0)), np.ones((1, 1, 1))])
def test_to_sample_rejects_other_shapes(values: Any) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=r"two dimensions|at least one"):
        array_tools.to_sample(values)


@pytest.mark.parametrize("axis", [None, 0])
def test_scale_to_unit_can_be_undone(axis: int | None) -> None:
    # Arrange
    values = np.array([[1.7e308, 0.1, 0.0, 5e-324], [-3.0, 0.3, 0.0, 0.0]])

    # Act
    scaled, exponent = array_tools.scale_to_unit(values, axis)

    # Assert
    largest = np.abs(scaled).max(axis=axis)
    assert np.all((largest == 0) | ((largest >= 0.5) & (largest < 1)))
    if axis == 0:
        np.testing.assert_array_equal(np.ldexp(scaled, exponent), values)


@pytest.mark.parametrize("unit", [1e-300, 1.0, 1e308])
def test_scale_sample_and_points_does_not_depend_on_the_unit(unit: float) -> None:
    # Arrange: the mean is -0.4, and the largest deviation is 1.7.
    sample = np.array([[-1.7], [1.3], [-0.8]]) * unit
    points = np.array([[1.7], [-0.4], [-1.7]]) * unit

    # Act: the difference of the first point and the mean overflows for the largest unit.
    deviations, positions, scale = array_tools.scale_sample_and_points(sample, points)

    # Assert
    np.testing.assert_allclose(deviations.ravel() * 1.7, [-1.3, 1.7, -0.4], rtol=1e-14)
    np.testing.assert_allclose(positions.ravel() * 1.7, [2.1, 0, -1.3], rtol=1e-14, atol=1e-15)
    np.testing.assert_allclose(scale, [[1.7 * unit]], rtol=1e-15)


@pytest.mark.parametrize("value", [0.0, 0.1, 1e308])
def test_scale_sample_and_points_gives_zeros_for_equal_values(value: float) -> None:
    # Act: the mean of three times 0.1 has a rounding error.
    deviations, _, _ = array_tools.scale_sample_and_points(
        np.array([[value]] * 3) / 3, np.array([[2.1]])
    )

    # Assert
    assert deviations.tolist() == [[0], [0], [0]]


def test_pairwise_distances_of_one_variable_do_not_underflow() -> None:
    # Act & Assert: the square of the distance is below the smallest number.
    result = array_tools.pairwise_distances(np.array([[1e-200]]), np.array([[0.0]]))
    np.testing.assert_array_equal(result, [[1e-200]])


def test_pairwise_distances_of_close_points_are_accurate() -> None:
    # Arrange: matrix products would lose the small distance completely.
    first = np.array([[1.0, 1.0], [0.0, 0.0]])
    second = np.array([[1.0 + 2.0**-40, 1.0], [0.6, 0.8], [0.0, 0.0]])

    # Act
    result = array_tools.pairwise_distances(first, second)

    # Assert
    assert result.shape == (2, 3)
    assert result[0, 0] == 2.0**-40
    assert result[1, 2] == 0
    np.testing.assert_allclose(result[1, 1], 1, rtol=1e-15)
    np.testing.assert_array_equal(
        array_tools.pairwise_distances(first[:, :1], second[:, :1]),
        [[2.0**-40, 0.4, 1.0], [1.0 + 2.0**-40, 0.6, 0.0]],
    )


@pytest.mark.parametrize("probabilities", [True, [False, True]])
def test_check_probabilities_rejects_booleans(probabilities: Any) -> None:
    """A boolean is probably a mistake and not a probability."""
    # Arrange: a boolean and a list of booleans.
    # Act and Assert: the error names the reason.
    with pytest.raises(TypeError, match="not booleans"):
        array_tools.check_probabilities(probabilities)


def test_check_probabilities_reports_huge_integers() -> None:
    """An integer beyond double precision raises the documented error."""
    # Arrange: no floating-point number is this large.
    huge = 10**400

    # Act and Assert: the conversion fails with OverflowError.
    with pytest.raises(OverflowError):
        array_tools.check_probabilities(huge)


def test_check_distribution() -> None:
    # Act & Assert
    assert array_tools.check_distribution([1, 0], "p").tolist() == [1.0, 0.0]
    for values in ([], 1.0, [0.5, 0.4], [1.5, -0.5], [math.nan, 1], [[1.0]]):
        with pytest.raises(ValueError, match="^p must"):
            array_tools.check_distribution(values, "p")
    with pytest.raises(TypeError, match="^p must be real numbers, not booleans"):
        array_tools.check_distribution([True, False], "p")


def test_check_distribution_pair() -> None:
    # Act
    first, second = array_tools.check_distribution_pair([1, 0], [0.5, 0.5])

    # Assert
    assert (first.tolist(), second.tolist()) == ([1.0, 0.0], [0.5, 0.5])
    with pytest.raises(ValueError, match="^q must .* sum 1, not 2: .* widths of the cells"):
        array_tools.check_distribution_pair([1, 0], [1, 1])
    with pytest.raises(ValueError, match="same cells, but have 1 and 2 numbers"):
        array_tools.check_distribution_pair([1], [0.5, 0.5])


def test_error_messages_name_the_given_parameter() -> None:
    """The caller's name of a parameter appears in the error."""
    # Arrange: a name other than the default.
    # Act and Assert: each function uses it.
    with pytest.raises(ValueError, match="^y must be finite"):
        array_tools.check_finite(np.array([np.nan]), "y")
    with pytest.raises(ValueError, match="^y must have two dimensions"):
        array_tools.to_observations([1.0], "y")
    with pytest.raises(ValueError, match="^y must not be empty"):
        array_tools.to_sample([], "y")
    for value, kind in ((4, "int"), (None, "NoneType"), ({1.0}, "set")):
        with pytest.raises(TypeError, match=f"^y must be .* such as a list, not {kind}$"):
            array_tools.count_dimensions(value, "y")


def test_single_point_is_explained() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="1 dimension, .* not 0: put a single point into a list"):
        array_tools.to_sample_and_points([1, 2], 0)
    with pytest.raises(ValueError, match="1 dimension, like the values, not 2$"):
        array_tools.to_sample_and_points([1, 2], [[0]])


def test_moments_of_deviations_of_each_sample() -> None:
    # Arrange
    deviations = np.array([[-1.0, 1.0], [-0.5, math.nan], [0.0, 0.0]])

    # Act
    moments = array_tools.moments_of_deviations(deviations, 3, axis=1)

    # Assert
    np.testing.assert_array_equal(
        moments, [[1, 1, 1], [0, 0, 0], [1, math.nan, 0], [0, math.nan, 0]]
    )


def test_moments_and_cumulants_of_several_distributions() -> None:
    # Arrange: a Poisson distribution with mean 1, and a standard normal one.
    moments = [np.array(row, dtype=float) for row in ([1, 1], [1, 0], [2, 1], [5, 0], [15, 3])]
    cumulants = [np.array(row, dtype=float) for row in ([0, 0], [1, 0], [1, 1], [1, 0], [1, 0])]

    # Act & Assert
    np.testing.assert_array_equal(array_tools.moments_to_cumulants(moments), cumulants)
    np.testing.assert_array_equal(array_tools.cumulants_to_moments(cumulants), moments)


def test_moment_tools_return_arrays_for_one_distribution() -> None:
    # Arrange
    moments = [np.asarray(value) for value in (1.0, 1.0, 2.0)]
    deviations = np.array([-1.0, 1.0])

    # Act
    results = [
        *array_tools.moments_of_deviations(deviations, 3, axis=0),
        *array_tools.moments_to_cumulants(moments),
        *array_tools.cumulants_to_moments([np.asarray(0.0), *moments[1:]]),
    ]

    # Assert
    assert all(type(result) is np.ndarray for result in results)


def test_distribution_functions_are_compared_at_different_values() -> None:
    # Arrange
    first, second = np.array([4.0, 1.0, 2.0]), np.array([3.0, 2.0])

    # Act
    places, counts, differences, below = array_tools.compare_distribution_functions(first, second)

    # Assert: the differences are 1/3, 1/6, -1/3 and 0, times 6.
    np.testing.assert_array_equal(places, [1, 2, 3, 4])
    np.testing.assert_array_equal(counts, [1, 2, 1, 1])
    np.testing.assert_array_equal(differences, [2, 1, -2, 0])
    np.testing.assert_array_equal(below, [1, 3, 4, 5])


def test_equal_infinite_values_are_one_place() -> None:
    # Arrange
    infinite = np.array([np.inf, -np.inf, np.inf])

    # Act
    places, counts, differences, _ = array_tools.compare_distribution_functions(infinite, infinite)

    # Assert
    np.testing.assert_array_equal(places, [-np.inf, np.inf])
    np.testing.assert_array_equal(counts, [2, 4])
    np.testing.assert_array_equal(differences, [0, 0])


def test_integral_of_the_squared_difference() -> None:
    # Act
    integral = math.ldexp(
        *array_tools.integrate_squared_difference(np.array([1.0, 2.0, 4.0]), np.array([2.0, 3.0]))
    )
    zero = array_tools.integrate_squared_difference(np.array([1e308]), np.array([1e308, 1e308]))
    fraction, exponent = array_tools.integrate_squared_difference(
        np.array([1.7e308]), np.array([-1.7e308])
    )

    # Assert
    assert integral == pytest.approx(1 / 4, rel=1e-15)
    assert zero == (0.0, 0)
    assert math.ldexp(fraction, exponent - 1) == pytest.approx(1.7e308, rel=1e-15)


def test_sample_and_points_become_tables() -> None:
    # Act
    sample, targets = array_tools.to_sample_and_points([1, 2, 3], [])
    table, points = array_tools.to_sample_and_points([[1, 2]], [[3, 4], [5, 6]])

    # Assert
    assert (sample.shape, targets.shape) == ((3, 1), (0, 1))
    np.testing.assert_array_equal(table, [[1, 2]])
    np.testing.assert_array_equal(points, [[3, 4], [5, 6]])
    with pytest.raises(ValueError, match="1 dimension,"):
        array_tools.to_sample_and_points([1, 2], [[1]])
    with pytest.raises(ValueError, match="2 columns"):
        array_tools.to_sample_and_points([[1, 2]], [[1]])


def test_fit_local_polynomials_by_hand() -> None:
    # Arrange: the line 2 + 3t, two different values at the same place, one single neighbor,
    # and no neighbor. An unused element does not matter.
    offsets = np.array([[-1.0, 1, 2, 1e300], [1, 1, 1, 1], [4, 0, 0, 0], [1, 2, 3, 4]])
    weights = np.array([[1.0, 5, 2, 0], [1, 3, 0, 0], [2, 0, 0, 0], [0, 0, 0, 0]])
    responses = np.array([[-1.0, 5, 8, 1e6], [0, 4, 9, 9], [7, 1, 1, 1], [1, 1, 1, 1]])

    # Act
    means, some = array_tools.fit_local_polynomials(offsets, weights, responses, 0)
    lines, few = array_tools.fit_local_polynomials(offsets, weights, responses, 1)

    # Assert
    np.testing.assert_allclose(means, [5, 3, 7, np.nan], rtol=1e-14)
    np.testing.assert_allclose(lines, [2, np.nan, np.nan, np.nan], rtol=1e-14)
    assert some.tolist() == [True, True, True, False]
    assert few.tolist() == [True, False, False, False]


@pytest.mark.parametrize(("difference", "expected"), [(1e-6, True), (1e-9, False)])
def test_almost_equal_offsets_do_not_determine_a_line(difference: float, expected: bool) -> None:
    # Arrange
    offsets = np.array([[1, 1 + difference, 1]])

    # Act
    _, determined = array_tools.fit_local_polynomials(offsets, np.ones((1, 3)), offsets, 1)

    # Assert
    assert determined.tolist() == [expected]


@pytest.mark.parametrize("scale", [1e-300, 1e-9, 1, 1e300])
def test_fit_local_polynomials_does_not_depend_on_units(scale: float) -> None:
    # Arrange: the parabola 1 + t + t^2 through more neighbors than needed.
    offsets = np.array([[-2.0, -1, 1, 3]])
    responses = 1 + offsets + offsets**2

    # Act
    values, determined = array_tools.fit_local_polynomials(
        offsets * scale, np.full((1, 4), scale), responses, 2
    )

    # Assert
    assert determined.all()
    np.testing.assert_allclose(values, [1], rtol=1e-13)
    # A polynomial needs more neighbors than its degree.
    assert not array_tools.fit_local_polynomials(offsets, offsets**2, responses, 4)[1].any()
