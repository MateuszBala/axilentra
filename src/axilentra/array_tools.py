"""Tools that check and convert numerical input.

Methods share these functions, so that they accept and reject the same data.

A *real number* here is a boolean, an integer or a floating-point number. NumPy
numbers can have at most 64 bits; Python integers can have any size.
"""

from __future__ import annotations

import math
import operator
from collections import UserString
from collections.abc import Iterator, Sequence
from itertools import chain
from typing import Any, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.errors import UnsupportedCapabilityError

__all__ = [
    "MAX_DIMENSIONS",
    "PROBABILITY_TOLERANCE",
    "REAL_TYPES",
    "check_axis",
    "check_choice",
    "check_declared_type",
    "check_distribution",
    "check_distribution_pair",
    "check_finite",
    "check_integer",
    "check_number",
    "check_overflow",
    "check_probabilities",
    "check_real_elements",
    "check_single_variable",
    "check_table",
    "compare_distribution_functions",
    "count_dimensions",
    "cumulants_to_moments",
    "declares_objects",
    "find_nested_arrays",
    "fit_local_polynomials",
    "integrate_squared_difference",
    "is_masked_array",
    "is_plain_sequence",
    "is_real_dtype",
    "is_real_scalar_array",
    "is_real_type",
    "moments_of_deviations",
    "moments_to_cumulants",
    "normalize_deviations",
    "pairwise_distances",
    "scale_deviations",
    "scale_sample_and_points",
    "scale_to_unit",
    "sum_real_array",
    "sum_real_numbers",
    "to_double_array",
    "to_numbers",
    "to_observations",
    "to_real_array",
    "to_sample",
    "to_sample_and_points",
]

#: Largest number of dimensions of a NumPy array and of nested sequences.
MAX_DIMENSIONS = 64

#: Largest accepted difference between 1 and the sum of the probabilities of a
#: distribution. It leaves room for probabilities in single precision.
PROBABILITY_TOLERANCE = 1e-6

#: Types of supported real numbers: `int`, `float`, and the NumPy scalars of at
#: most 64 bits. `bool` is a subclass of `int`.
REAL_TYPES: tuple[type, ...] = (
    int,
    float,
    *{
        np.dtype(code).type
        for code in "?" + np.typecodes["AllInteger"] + np.typecodes["Float"]
        if np.dtype(code).itemsize <= 8
    },
)


def is_real_dtype(dtype: object) -> bool:
    """Check whether a dtype describes real numbers of at most 64 bits.

    Parameters
    ----------
    dtype : object
        Dtype of NumPy or of a library with compatible ``kind`` and
        ``itemsize`` attributes, such as pandas.

    Returns
    -------
    bool
        True for boolean, integer and floating-point dtypes of at most 64
        bits; False for any other object.
    """
    kind = getattr(dtype, "kind", None)
    # The labels of a pandas table can look like these attributes.
    return isinstance(kind, str) and kind in tuple("biuf") and getattr(dtype, "itemsize", 0) <= 8


def is_real_type(element_type: type) -> bool:
    """Check whether elements of a type are supported real numbers.

    Parameters
    ----------
    element_type : type
        Type of one or more elements.

    Returns
    -------
    bool
        True for Python booleans, integers and floats, and for the NumPy
        scalars of at most 64 bits that correspond to them.
    """
    return issubclass(element_type, REAL_TYPES)


def is_real_scalar_array(value: object) -> bool:
    """Check whether a value is a zero-dimensional array of one real number.

    Parameters
    ----------
    value : object
        Value to check.

    Returns
    -------
    bool
        True for a zero-dimensional `numpy.ndarray` with a supported dtype.
        Subclasses, such as masked arrays, give False.
    """
    return type(value) is np.ndarray and value.ndim == 0 and is_real_dtype(value.dtype)


def is_masked_array(value: object) -> bool:
    """Check whether a value is a NumPy masked array.

    Parameters
    ----------
    value : object
        Value to check.

    Returns
    -------
    bool
        True for `numpy.ma.MaskedArray` and its subclasses.
    """
    return isinstance(value, np.ma.MaskedArray)


def is_plain_sequence(container: type) -> bool:
    """Check whether a type is a sequence without array dimensions.

    Parameters
    ----------
    container : type
        Type to check.

    Returns
    -------
    bool
        True for types such as `list`; False for arrays and memory views.
    """
    return issubclass(container, Sequence) and not hasattr(container, "ndim")


def declares_objects(values: object) -> bool:
    """Check whether input declares that it holds arbitrary objects.

    Parameters
    ----------
    values : object
        Input or a part of it.

    Returns
    -------
    bool
        True for an array or a column with an object dtype. A table that only
        converts to such an array gives False.
    """
    kind = getattr(getattr(values, "dtype", None), "kind", None)
    # The labels of a pandas table can look like these attributes.
    return isinstance(kind, str) and kind == "O"


def check_declared_type(values: object, name: str = "values") -> None:
    """Reject masked arrays and input whose dtype does not hold real numbers.

    This checks the container only, so it takes constant time. Input without a
    dtype, such as a list, passes; check its elements separately.

    Parameters
    ----------
    values : object
        Input to check.
    name : str, default "values"
        Name of the parameter for error messages.

    Raises
    ------
    TypeError
        If the input is a masked array or declares another kind of data.
    """
    if is_masked_array(values):
        raise TypeError(f"{name}: masked arrays are not supported")
    dtype: Any = getattr(values, "dtype", None)
    if isinstance(getattr(dtype, "kind", None), str) and not is_real_dtype(dtype):
        kind = "text" if dtype.kind in ("U", "S", "T") else dtype
        raise TypeError(f"{name} must be real numbers of at most 64 bits, not {kind}")


def check_real_elements(values: Sequence[object] | NDArray[Any], name: str = "values") -> None:
    """Reject elements that are not supported real numbers.

    Zero-dimensional arrays of one real number are accepted. The function works
    on separate Python objects, so it is not vectorized.

    Parameters
    ----------
    values : sequence of object
        One-dimensional sequence or array to check.
    name : str, default "values"
        Name of the parameter for error messages.

    Raises
    ------
    TypeError
        If an element has an unsupported type, or the input is an iterator,
        which this check would use up.
    """
    if isinstance(values, Iterator):
        raise TypeError(f"{name} must be a sequence or an array, not an iterator")
    for element_type in set(map(type, values)):
        if is_real_type(element_type):
            continue
        if not all(is_real_scalar_array(value) for value in values if type(value) is element_type):
            raise TypeError(f"{name} must be real numbers, not {element_type.__name__}")


def check_axis(axis: object, dimensions: int) -> int:
    """Check an axis and convert it to a Python integer.

    Parameters
    ----------
    axis : object
        Axis given by the caller; negative values count from the last axis.
    dimensions : int
        Number of dimensions of the input.

    Returns
    -------
    int
        The same axis. Negative values stay negative.

    Raises
    ------
    TypeError
        If ``axis`` is not an integer. Booleans are not accepted.
    ValueError
        If ``axis`` is out of range.
    """
    if isinstance(axis, bool | np.bool_) or not hasattr(axis, "__index__"):
        raise TypeError("axis must be an integer")
    index = operator.index(cast(Any, axis))
    if not -dimensions <= index < dimensions:
        raise ValueError(f"axis {index} is out of range for input with {dimensions} dimension(s)")
    return index


def check_integer(value: object, name: str, *, minimum: int) -> int:
    """Check an integer parameter and convert it to a Python integer.

    Parameters
    ----------
    value : object
        Parameter given by the caller.
    name : str
        Name of the parameter for error messages.
    minimum : int
        Smallest allowed value.

    Returns
    -------
    int
        The same number.

    Raises
    ------
    TypeError
        If ``value`` is not an integer. Booleans are not accepted.
    ValueError
        If ``value`` is smaller than ``minimum``.
    """
    if isinstance(value, bool | np.bool_) or not hasattr(value, "__index__"):
        raise TypeError(f"{name} must be an integer")
    number = operator.index(cast(Any, value))
    if number < minimum:
        raise ValueError(f"{name} must be at least {minimum}, not {number}")
    return number


def check_number(
    value: object,
    name: str,
    *,
    above: float = -math.inf,
    minimum: float | None = None,
    below: float = math.inf,
) -> float:
    """Check a real parameter and convert it to a Python float.

    Parameters
    ----------
    value : object
        Parameter given by the caller.
    name : str
        Name of the parameter for error messages.
    above : float, default minus infinity
        The number must be larger than this limit.
    minimum : float or None, default None
        Smallest allowed value; it replaces ``above``.
    below : float, default infinity
        The number must be smaller than this limit.

    Returns
    -------
    float
        The same number in double precision.

    Raises
    ------
    TypeError
        If ``value`` is not a real number. Booleans are not accepted.
    ValueError
        If ``value`` is ``NaN``, infinite or outside the limits.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    if isinstance(value, bool | np.bool_) or not is_real_type(type(value)):
        raise TypeError(f"{name} must be a real number")
    number = float(cast(Any, value))
    inside = (above < number if minimum is None else minimum <= number) and number < below
    if not (inside and math.isfinite(number)):
        limits = ["finite"]
        if minimum is not None:
            limits.append(f"at least {minimum:g}")
        elif above != -math.inf:
            limits.append(f"above {above:g}")
        if below != math.inf:
            limits.append(f"below {below:g}")
        raise ValueError(f"{name} must be {' and '.join(limits)}, not {number}")
    return number


def check_choice(value: object, name: str, choices: Sequence[str]) -> None:
    """Require one of several texts.

    Parameters
    ----------
    value : object
        Text given by the caller.
    name : str
        Name of the parameter for error messages.
    choices : sequence of str
        Allowed texts.

    Raises
    ------
    TypeError
        If ``value`` is not a string.
    ValueError
        If ``value`` is not allowed.
    """
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    if value not in choices:
        raise ValueError(f"{name} must be {' or '.join(map(repr, choices))}, not {value!r}")


def to_numbers(values: ArrayLike, name: str) -> NDArray[np.float64]:
    """Convert one number or a sequence of numbers to a NumPy array.

    Parameters
    ----------
    values : array_like
        One real number or a one-dimensional sequence of them. It can be empty.
    name : str
        Name of the parameter for error messages.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with zero or one dimension. It can share memory with
        the input.

    Raises
    ------
    TypeError
        If the elements are booleans or not supported real numbers.
    ValueError
        If there is more than one dimension.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    numbers = to_double_array(values, name)
    if numbers.ndim > 1:
        raise ValueError(f"{name} must be one number or a one-dimensional sequence")
    return numbers


def check_probabilities(probabilities: ArrayLike) -> NDArray[np.float64]:
    """Check probabilities and convert them to a NumPy array.

    Parameters
    ----------
    probabilities : array_like
        One real number or a one-dimensional sequence of them.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with zero or one dimension. It can share memory with
        the input.

    Raises
    ------
    TypeError
        If the elements are booleans or not supported real numbers.
    ValueError
        If there is more than one dimension, or a number is ``NaN`` or outside
        0 to 1.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    array = to_numbers(probabilities, "probabilities")
    if not np.all((array >= 0) & (array <= 1)):
        raise ValueError("probabilities must be between 0 and 1")
    return array


def check_distribution(
    probabilities: ArrayLike,
    name: str,
    advice: str = "divide counts or rounded numbers by their sum in float64",
) -> NDArray[np.float64]:
    """Check the probabilities of a discrete distribution and convert them.

    The function does not divide by the sum, because a wrong sum is usually a sign of
    wrong data.

    Parameters
    ----------
    probabilities : array_like
        One-dimensional sequence with the probability of each cell.
    name : str
        Name of the parameter for error messages.
    advice : str, default "divide counts or rounded numbers by their sum in float64"
        What to do if the sum is not 1, for the error message.

    Returns
    -------
    numpy.ndarray
        One-dimensional ``float64`` array. It can share memory with the input.

    Raises
    ------
    TypeError
        If the elements are booleans or not supported real numbers.
    ValueError
        If there is not exactly one dimension, there are no numbers, a number is
        negative, ``NaN`` or infinite, or the sum differs from 1 by more than
        `PROBABILITY_TOLERANCE`.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    array = to_numbers(probabilities, name)
    if array.ndim != 1 or len(array) == 0:
        raise ValueError(f"{name} must be a sequence with at least one probability")
    check_finite(array, name)
    if (array < 0).any():
        raise ValueError(
            f"{name} must not be negative: replace tiny negative numbers from rounding with 0"
        )
    with np.errstate(over="ignore"):
        total = array.sum()
    if not abs(total - 1) <= PROBABILITY_TOLERANCE:
        raise ValueError(
            f"{name} must contain probabilities with the sum 1, not {total:.9g}: {advice}"
        )
    return array


def check_distribution_pair(
    p: ArrayLike, q: ArrayLike
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Check two discrete distributions of the same cells and convert them.

    Parameters
    ----------
    p, q : array_like
        One-dimensional sequences with the probabilities of the same cells.

    Returns
    -------
    p, q : numpy.ndarray
        One-dimensional ``float64`` arrays of equal length. They can share memory with
        the input.

    Raises
    ------
    TypeError
        If the elements are booleans or not supported real numbers.
    ValueError
        If an argument is not a distribution, as in `check_distribution`, or the lengths
        differ.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    advice = (
        "divide counts or rounded numbers by their sum in float64. Count measurements in cells "
        "first, for example with numpy.histogram, and add cells for values outside the limits. "
        "Multiply densities by the widths of the cells"
    )
    first, second = check_distribution(p, "p", advice), check_distribution(q, "q", advice)
    if len(first) != len(second):
        raise ValueError(
            f"p and q must describe the same cells, but have {len(first)} and {len(second)} numbers"
        )
    return first, second


def check_finite(values: NDArray[Any], name: str = "values") -> None:
    """Require that an array contains neither ``NaN`` nor infinities.

    Parameters
    ----------
    values : numpy.ndarray
        Real numbers.
    name : str, default "values"
        Name of the parameter for error messages.

    Raises
    ------
    ValueError
        If a value is ``NaN`` or infinite.
    """
    if not np.isfinite(values).all():
        raise ValueError(f"{name} must be finite, without NaN and infinities")


def check_overflow(results: ArrayLike, values: NDArray[Any], axis: int | None = None) -> None:
    """Reject results that are not finite although all their values are.

    Use it for calculations that give a finite result for finite values unless
    they overflow.

    Parameters
    ----------
    results : array_like
        One result, or an array of results without the reduced axis.
    values : numpy.ndarray
        Real numbers from which the results were computed.
    axis : int or None, default None
        Axis that was reduced; ``None`` if each result uses all values.

    Raises
    ------
    OverflowError
        If a result is infinite or ``NaN`` and its values are finite.
    """
    undefined = ~np.isfinite(np.asarray(results))
    if undefined.any() and np.any(undefined & np.isfinite(values).all(axis=axis)):
        raise OverflowError("result of finite values exceeds the range of double precision")


def count_dimensions(values: object, name: str = "values") -> int:
    """Count the dimensions of a sequence or an array.

    This does not convert the input. For nested sequences the depth follows the
    first elements, so unequal lengths are not detected.

    Parameters
    ----------
    values : object
        Input to check.
    name : str, default "values"
        Name of the parameter for error messages.

    Returns
    -------
    int
        Number of dimensions, at least 1.

    Raises
    ------
    TypeError
        If the input is text, is not a sequence or an array, has no dimension,
        or has more than `MAX_DIMENSIONS` dimensions.
    """
    dimensions = 0
    current = values
    while True:
        array_dimensions = getattr(current, "ndim", None)
        if isinstance(array_dimensions, int):
            dimensions += array_dimensions
            if dimensions > MAX_DIMENSIONS:
                raise TypeError(f"{name}: nested too deeply")
            break
        if isinstance(current, (str, bytes, bytearray, UserString)):
            raise TypeError(f"{name} must be real numbers, not {type(current).__name__}")
        if not isinstance(current, Sequence):
            break
        dimensions += 1
        if dimensions > MAX_DIMENSIONS:
            raise TypeError(f"{name}: nested too deeply")
        if len(current) == 0:
            break
        current = current[0]
    if dimensions == 0:
        kind = type(values).__name__
        if isinstance(values, np.ndarray):
            kind = "an array without dimensions"
        raise TypeError(
            f"{name} must be a sequence or an array with at least one dimension, "
            f"such as a list, not {kind}"
        )
    return dimensions


def check_single_variable(
    values: object, name: str, advice: str = "select one column of a table"
) -> None:
    """Require a sample of one variable without converting it.

    Parameters
    ----------
    values : object
        Sample given by the caller.
    name : str
        Name of the parameter for error messages.
    advice : str, default "select one column of a table"
        What to do with a table, for the error message.

    Raises
    ------
    TypeError
        If the type of the sample is not supported.
    axilentra.errors.UnsupportedCapabilityError
        If the sample does not have exactly one dimension.
    """
    check_declared_type(values, name)
    dimensions = count_dimensions(values, name)
    if dimensions != 1:
        raise UnsupportedCapabilityError(
            f"{name} must have one dimension, not {dimensions}: {advice}"
        )


def check_table(
    values: object,
    name: str = "values",
    advice: str = "give a table with one observation per row, also for one variable",
) -> None:
    """Require a table without converting it.

    Parameters
    ----------
    values : object
        Table given by the caller.
    name : str, default "values"
        Name of the parameter for error messages.
    advice : str, default "give a table with one observation per row, also for one variable"
        What to do with another number of dimensions, for the error message.

    Raises
    ------
    TypeError
        If the type of the table is not supported.
    axilentra.errors.UnsupportedCapabilityError
        If the table does not have exactly two dimensions.
    """
    check_declared_type(values, name)
    dimensions = count_dimensions(values, name)
    if dimensions != 2:
        raise UnsupportedCapabilityError(
            f"{name} must have two dimensions, not {dimensions}: {advice}"
        )


def find_nested_arrays(values: object, depth: int) -> list[Any]:
    """Find the arrays and array-like objects inside nested sequences.

    Each level is searched as a whole, because a separate search of many short
    rows would be slow.

    Parameters
    ----------
    values : object
        Input to search.
    depth : int
        Number of levels to search: the dimensions of the converted input.

    Returns
    -------
    list
        Objects with an ``__array__`` method inside ``values``, not converted
        and without NumPy scalars; empty if ``values`` is not a sequence.

    Notes
    -----
    Only registered sequences, such as `list` and `collections.deque`, are
    searched. Classes that only define ``__len__`` and ``__getitem__``, and
    objects that only have an ``__array_interface__``, are not recognized.
    """
    arrays: list[Any] = []
    if not is_plain_sequence(type(values)):
        return arrays
    parents: list[Any] = [values]
    for _ in range(depth):
        types = set(map(type, chain.from_iterable(parents)))
        array_types = tuple(
            item
            for item in types
            if hasattr(item, "__array__") and not issubclass(item, np.generic)
        )
        sequence_types = tuple(filter(is_plain_sequence, types))
        if array_types:
            arrays += [
                value for value in chain.from_iterable(parents) if isinstance(value, array_types)
            ]
        if not sequence_types:
            break
        parents = [
            value for value in chain.from_iterable(parents) if isinstance(value, sequence_types)
        ]
    return arrays


def to_real_array(values: ArrayLike, name: str = "values") -> NDArray[Any]:
    """Convert input to a NumPy array of real numbers.

    Unlike `numpy.asarray`, this rejects masked arrays and times inside
    sequences instead of dropping their masks or units. It accepts Python
    integers beyond 64 bits and pandas tables of numbers with nullable columns.

    Parameters
    ----------
    values : array_like
        Input to convert.
    name : str, default "values"
        Name of the parameter for error messages.

    Returns
    -------
    numpy.ndarray
        Array with a boolean, integer or floating-point dtype of at most 64
        bits. It can share memory with the input.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers, or the input contains
        a masked array.
    ValueError
        If nested sequences have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.

    Notes
    -----
    Masks and units can still be lost in unusual containers that
    `find_nested_arrays` does not search.
    """
    # Subclasses are kept here to recognize masked arrays.
    try:
        array = np.asanyarray(values)
    except ValueError as error:
        if "inhomogeneous" not in str(error):
            raise
        raise ValueError(
            f"{name} must have rows of equal length, but the shape is inhomogeneous"
        ) from error
    nested = find_nested_arrays(values, array.ndim)
    dtypes = []
    # The converted parts are not kept, because they can be large.
    for part in chain([array], map(np.asanyarray, nested)):
        if is_masked_array(part):
            raise TypeError(f"{name}: masked arrays are not supported")
        dtypes.append(part.dtype)
    array = np.asarray(array)
    if array.dtype == object and not any(map(declares_objects, [values, *nested])):
        # The input does not declare object data. NumPy also uses objects for
        # Python integers beyond 64 bits, and pandas for some tables of numbers.
        for dtype in dtypes:
            # NumPy turns times in nanoseconds into integers without a unit
            # when it combines them with objects, so check them before that.
            if dtype.kind != "O" and not is_real_dtype(dtype):
                kind = "text" if dtype.kind in ("U", "S", "T") else dtype
                raise TypeError(f"{name} must be real numbers of at most 64 bits, not {kind}")
        check_real_elements(array.ravel(), name)
        # pandas also uses objects for a table of nullable booleans. For numbers, this search ends
        # at the first element.
        only_booleans = array.size > 0 and all(type(element) is bool for element in array.flat)
        return array.astype(np.bool_ if only_booleans else np.float64)
    check_declared_type(array, name)
    return array


def to_double_array(values: ArrayLike, name: str = "values") -> NDArray[np.float64]:
    """Convert input to double precision and reject booleans.

    Use this for numbers such as probabilities, for which a boolean is probably a mistake. If only a
    part of the values are booleans, they become 0 and 1, as in NumPy.

    Parameters
    ----------
    values : array_like
        Real numbers of any shape.
    name : str, default "values"
        Name of the parameter for error messages.

    Returns
    -------
    numpy.ndarray
        ``float64`` array of the same shape. It can share memory with the input.

    Raises
    ------
    TypeError
        If the elements are booleans or not supported real numbers.
    ValueError
        If nested sequences have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    numbers = to_real_array(values, name)
    if numbers.dtype == np.bool_:
        raise TypeError(f"{name} must be real numbers, not booleans")
    return np.asarray(numbers, dtype=np.float64)


def sum_real_numbers(values: Sequence[float] | NDArray[Any]) -> float:
    """Add real numbers with `math.fsum`.

    `math.fsum` adds values without accumulating rounding errors, but it works
    on separate Python objects, so this function is not vectorized. Check the
    values first, for example with `check_real_elements`.

    Parameters
    ----------
    values : sequence of real numbers
        One-dimensional sequence or array.

    Returns
    -------
    float
        Sum of the values; 0.0 for empty input. ``NaN`` if a value is ``NaN``
        or both infinities occur. One kind of infinity gives that infinity.

    Raises
    ------
    OverflowError
        If a finite value or an intermediate sum exceeds the range of double
        precision.
    TypeError or ValueError
        If a value cannot be converted to ``float``.
    """
    try:
        return math.fsum(values)
    except ValueError:
        # fsum raises this error if both infinities occur. Keep other errors,
        # which come from the input itself.
        if len({value for value in map(float, values) if math.isinf(value)}) < 2:
            raise
        return math.nan
    except OverflowError:
        # Finite values overflowed, but an infinity or NaN decides the result.
        special = [value for value in map(float, values) if not math.isfinite(value)]
        if not special:
            raise OverflowError("sum of values exceeds the range of double precision") from None
        return sum(special)


def sum_real_array(values: ArrayLike, axis: int | None = None) -> Any:
    """Add the values of an array with `numpy.sum` in double precision.

    Unlike `numpy.sum`, it adds every dtype in ``float64`` and reports overflow
    of finite data as an error.

    Parameters
    ----------
    values : array-like
        Real numbers. `to_real_array` converts and checks them.
    axis : int or None, default None
        Axis along which values are added; ``None`` adds all values.

    Returns
    -------
    numpy.float64 or numpy.ndarray
        One sum, or an array of sums without the reduced axis. A sum of no
        values is 0. A sum is ``NaN`` if one of its values is ``NaN`` or both
        infinities occur. One kind of infinity gives that infinity.

    Raises
    ------
    TypeError
        If a value is not a supported real number.
    ValueError
        If nested sequences have unequal lengths.
    OverflowError
        If a finite value or an intermediate sum exceeds the range of double
        precision.
    """
    array = to_real_array(values)
    with np.errstate(all="ignore"):
        result = array.sum(axis=axis, dtype=np.float64)
        undefined = ~np.isfinite(result)
        if not undefined.any():
            return result
        # Overflow and infinite input give the same result, so check the input.
        finite = np.isfinite(array)
        if np.any(undefined & finite.all(axis=axis)):
            raise OverflowError("sum of values exceeds the range of double precision")
        special = np.where(finite, 0.0, array).sum(axis=axis, dtype=np.float64)
    # The empty index converts a zero-dimensional array to a scalar.
    return np.where(undefined, special, result)[()]


def to_observations(values: ArrayLike, name: str = "values") -> NDArray[np.float64]:
    """Convert a table to a NumPy array with one observation per row.

    Parameters
    ----------
    values : array_like
        Real numbers with two dimensions: rows are observations and columns are
        variables.
    name : str, default "values"
        Name of the parameter for error messages.

    Returns
    -------
    numpy.ndarray
        Two-dimensional ``float64`` array. It can share memory with the input.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the input does not have two dimensions, has no rows or no columns, or
        nested sequences have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    array = np.asarray(to_real_array(values, name), dtype=np.float64)
    if array.ndim != 2:
        raise ValueError(f"{name} must have two dimensions, not {array.ndim}")
    if 0 in array.shape:
        raise ValueError(
            f"{name} must not be empty: give at least one observation and one variable"
        )
    return array


def to_sample(values: ArrayLike, name: str = "values") -> NDArray[np.float64]:
    """Convert a sample of one or several variables to a table.

    Parameters
    ----------
    values : array_like
        Real numbers. One dimension holds the values of one variable. Two
        dimensions hold a table: rows are observations and columns are
        variables.
    name : str, default "values"
        Name of the parameter for error messages.

    Returns
    -------
    numpy.ndarray
        Two-dimensional ``float64`` array with one observation per row. It can
        share memory with the input.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the input does not have one or two dimensions, has no observations or
        no variables, or nested sequences have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    array = np.asarray(to_real_array(values, name), dtype=np.float64)
    return to_observations(array[:, np.newaxis] if array.ndim == 1 else array, name)


def to_sample_and_points(
    values: ArrayLike, points: ArrayLike
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Convert a sample, and points at which a function of it is computed.

    Parameters
    ----------
    values : array_like
        Sample of one or several variables; see `to_sample`.
    points : array_like
        Points with the same number of dimensions as ``values`` and, for a table,
        the same columns. There can be no points.

    Returns
    -------
    sample, targets : numpy.ndarray
        Two-dimensional ``float64`` arrays with one observation or point per row.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If ``values`` does not have one or two dimensions, there are no observations or
        no variables, the shapes do not match, or nested sequences have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    array = np.asarray(to_real_array(values), dtype=np.float64)
    targets = np.asarray(to_real_array(points, "points"), dtype=np.float64)
    if targets.ndim != array.ndim:
        plural = "" if array.ndim == 1 else "s"
        advice = ": put a single point into a list" if targets.ndim == 0 else ""
        raise ValueError(
            f"points must have {array.ndim} dimension{plural}, like the values, "
            f"not {targets.ndim}{advice}"
        )
    if array.ndim == 1:
        array, targets = array[:, np.newaxis], targets[:, np.newaxis]
    sample = to_observations(array)
    if targets.shape[1] != sample.shape[1]:
        raise ValueError(f"points must have {sample.shape[1]} columns, like the values")
    return sample, targets


def scale_to_unit(
    values: NDArray[np.float64], axis: int | None = None
) -> tuple[NDArray[np.float64], NDArray[np.integer[Any]]]:
    """Divide values by a power of two so that all magnitudes are below 1.

    Sums, squares and differences of the result do not overflow. Unlike a
    division by the largest magnitude, this does not round, unless values differ
    so much that the smallest ones underflow.

    Parameters
    ----------
    values : numpy.ndarray
        Finite real numbers in double precision, with at least one value along
        ``axis``.
    axis : int or None, default None
        Axis along which the values share one power; ``None`` uses the same
        power for all values.

    Returns
    -------
    scaled : numpy.ndarray
        Scaled values with the shape of ``values``. The largest magnitude is at
        least 0.5, or 0 if all values are 0.
    exponent : numpy.ndarray
        Exponents of the powers, with length 1 along ``axis``.
        ``numpy.ldexp(scaled, exponent)`` undoes the scaling.
    """
    _, exponent = np.frexp(np.abs(values).max(axis=axis, keepdims=True))
    # Values far below the largest one may underflow, whatever `numpy.seterr` says.
    with np.errstate(under="ignore"):
        return np.ldexp(values, -exponent), exponent


def pairwise_distances(
    first: NDArray[np.float64], second: NDArray[np.float64]
) -> NDArray[np.float64]:
    """Compute the Euclidean distance between each pair of rows of two tables.

    The differences are computed directly. Faster formulas with matrix products
    lose accuracy for points that are close together.

    Parameters
    ----------
    first, second : numpy.ndarray
        Tables in double precision with the same number of columns. Magnitudes of
        at most 1 exclude overflow; see `scale_to_unit`.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with one row per row of ``first`` and one column per row
        of ``second``. The calculation needs memory for this array times the
        number of columns of the tables.
    """
    differences = first[:, np.newaxis, :] - second[np.newaxis, :, :]
    if differences.shape[2] == 1:
        return np.abs(differences[:, :, 0])
    squares: NDArray[np.float64] = np.einsum("ijk,ijk->ij", differences, differences)
    return np.sqrt(squares)


def scale_deviations(
    values: NDArray[np.float64], axis: int
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Compute deviations from the mean, divided by the largest of them.

    The squares of scaled deviations neither overflow nor underflow for very
    large or small data. Multiply the deviations by the scale to undo the
    scaling.

    Parameters
    ----------
    values : numpy.ndarray
        Real numbers in double precision, with at least one value along
        ``axis``.
    axis : int
        Axis along which the values form one sample.

    Returns
    -------
    deviations : numpy.ndarray
        Scaled deviations with the shape of ``values``. They are exactly 0 if
        all values of a sample are equal, and ``NaN`` if one of them is ``NaN``
        or infinite.
    scale : numpy.ndarray
        Largest magnitude of the deviations, with length 1 along ``axis``.

    Raises
    ------
    OverflowError
        If a sum or a deviation of finite values exceeds the range of double
        precision.
    """
    total = sum_real_array(values, axis)
    with np.errstate(all="ignore"):
        deviations = values - np.expand_dims(total / values.shape[axis], axis)
        scale = np.abs(deviations).max(axis=axis, keepdims=True)
        check_overflow(scale.squeeze(axis), values, axis)
        deviations /= np.where(scale == 0, 1.0, scale)
        # Remove the rounding error of the mean, which matters if the values are
        # large compared with their spread. For equal values, the deviations are
        # now equal to 0, 1 or -1, so they become exactly 0.
        deviations -= deviations.mean(axis=axis, keepdims=True)
    return deviations, scale


def scale_sample_and_points(
    sample: NDArray[np.float64], points: NDArray[np.float64]
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """Express a sample and points relative to the mean and spread of the sample.

    Parameters
    ----------
    sample : numpy.ndarray
        Finite real numbers in double precision, with at least one observation per
        row and one variable per column.
    points : numpy.ndarray
        Finite points with the same columns.

    Returns
    -------
    deviations : numpy.ndarray
        Deviations of the sample from its mean, divided by the scale. They are exactly 0
        for a variable whose values are equal. Its positions and scale have no meaning
        then, because the scale can be a rounding error.
    positions : numpy.ndarray
        The same for the points. They are infinite if a point is too far away for double
        precision.
    scale : numpy.ndarray
        Largest magnitude of the deviations of each variable, as one row.

    Raises
    ------
    OverflowError
        If a sum or a deviation of the sample exceeds the range of double precision.
    """
    # This also checks the overflow. The mean, which the points need too, is not returned.
    _, scale = scale_deviations(sample, axis=0)
    scale = np.where(scale == 0, 1.0, scale)
    mean = sum_real_array(sample, axis=0) / len(sample)
    with np.errstate(all="ignore"):
        deviations = (sample - mean) / scale
        differences = points - mean
        # A difference of very large numbers can overflow although its ratio does not.
        positions = np.where(
            np.isfinite(differences), differences / scale, points / scale - mean / scale
        )
        # Remove the rounding error of the mean from both. For equal values, the
        # deviations become exactly 0.
        shift = deviations.mean(axis=0)
        return deviations - shift, positions - shift, scale


def normalize_deviations(table: NDArray[np.float64]) -> NDArray[np.float64]:
    """Compute deviations from the mean of each column, with unit length.

    The product of two columns of the results is their Pearson correlation.

    Parameters
    ----------
    table : numpy.ndarray
        Table in double precision with one observation per row, and at least one row.

    Returns
    -------
    numpy.ndarray
        Deviations with the shape of ``table``. The squares of each column add up to
        1. A column is ``NaN`` if its values are equal, or one of them is ``NaN`` or
        infinite.

    Raises
    ------
    OverflowError
        If a sum or a deviation of finite values exceeds the range of double
        precision.
    """
    deviations, _ = scale_deviations(table, axis=0)
    with np.errstate(all="ignore"):
        deviations /= np.sqrt(np.square(deviations).sum(axis=0))
    return deviations


def moments_of_deviations(
    deviations: NDArray[np.float64], order: int, axis: int
) -> list[NDArray[np.float64]]:
    """Average the powers of deviations from the mean.

    The function does not subtract the mean. For deviations, the results are the
    central moments.

    Parameters
    ----------
    deviations : numpy.ndarray
        Deviations from the mean in double precision, with at least one value
        along ``axis``. Magnitudes of at most 1 exclude overflow; see
        `scale_deviations`.
    order : int
        Largest exponent, at least 2.
    axis : int
        Axis along which the values form one sample.

    Returns
    -------
    list of numpy.ndarray
        Central moments without ``axis``; the index is the exponent, from 0 to
        ``order``. Moment 0 is 1 and moment 1 is 0. The others are ``NaN`` for a
        sample with ``NaN``.
    """
    ones = np.asarray(np.ones_like(deviations.sum(axis=axis)))
    moments = [ones, np.zeros_like(ones)]
    power = deviations
    for _ in range(2, order + 1):
        power = power * deviations
        moments.append(np.asarray(power.mean(axis=axis)))
    return moments


def moments_to_cumulants(moments: Sequence[NDArray[np.float64]]) -> list[NDArray[np.float64]]:
    """Compute cumulants from moments with a recursion.

    The lists include order 0, unlike in
    `axilentra.statistics.moment_cumulant_conversion`, which starts with order 1
    and checks its input.

    Parameters
    ----------
    moments : sequence of numpy.ndarray
        Moments of one distribution, or arrays with those of several. The index
        is the order, starting with moment 0, which is 1. For central moments,
        moment 1 is 0.

    Returns
    -------
    list of numpy.ndarray
        Cumulants; the index is the order. Item 0 is 0.
    """
    cumulants = [np.asarray(0 * moments[0])]
    for n in range(1, len(moments)):
        lower = sum(
            float(math.comb(n - 1, k - 1)) * cumulants[k] * moments[n - k] for k in range(1, n)
        )
        cumulants.append(np.asarray(moments[n] - lower))
    return cumulants


def cumulants_to_moments(cumulants: Sequence[NDArray[np.float64]]) -> list[NDArray[np.float64]]:
    """Compute moments from cumulants with a recursion.

    The lists include order 0, unlike in
    `axilentra.statistics.moment_cumulant_conversion`, which starts with order 1
    and checks its input.

    Parameters
    ----------
    cumulants : sequence of numpy.ndarray
        Cumulants of one distribution, or arrays with those of several. The index
        is the order, starting with item 0, which is 0.

    Returns
    -------
    list of numpy.ndarray
        Moments; the index is the order. Moment 0 is 1.
    """
    moments = [np.asarray(1 + 0 * cumulants[0])]
    for n in range(1, len(cumulants)):
        moments.append(
            np.asarray(
                sum(
                    float(math.comb(n - 1, k - 1)) * cumulants[k] * moments[n - k]
                    for k in range(1, n + 1)
                )
            )
        )
    return moments


def compare_distribution_functions(
    first: NDArray[np.float64], second: NDArray[np.float64]
) -> tuple[
    NDArray[np.float64],
    NDArray[np.integer[Any]],
    NDArray[np.integer[Any]],
    NDArray[np.integer[Any]],
]:
    """Compare the empirical distribution functions of two samples.

    The empirical distribution function is the share of the values that are at
    most as large as its argument. All results are exact integers, and equal
    values are treated as one place.

    Parameters
    ----------
    first, second : numpy.ndarray
        One-dimensional samples in double precision with at least one value and
        without ``NaN``. Infinite values count as the smallest or largest ones.

    Returns
    -------
    places : numpy.ndarray
        Different values of both samples in ascending order.
    counts : numpy.ndarray
        Number of values of both samples at each place.
    differences : numpy.ndarray
        Difference between the functions of ``first`` and ``second`` at each
        place, times the product of the sample sizes. The last one is 0. From one
        place to the next, the difference does not change.
    below : numpy.ndarray
        Number of values of both samples that are at most as large as each place.
    """
    pooled = np.concatenate((first, second))
    order = np.argsort(pooled, kind="stable")
    ordered = pooled[order]
    steps = np.concatenate((np.full(len(first), len(second)), np.full(len(second), -len(first))))
    # Not the difference of neighbors, which is NaN for two infinite values.
    last = np.flatnonzero(np.append(ordered[1:] != ordered[:-1], True))
    below = last + 1
    return ordered[last], np.diff(below, prepend=0), np.cumsum(steps[order])[last], below


def integrate_squared_difference(
    first: NDArray[np.float64], second: NDArray[np.float64]
) -> tuple[float, int]:
    """Integrate the squared difference of two empirical distribution functions.

    All terms are positive, so nothing cancels.

    Parameters
    ----------
    first, second : numpy.ndarray
        One-dimensional samples of finite numbers in double precision with at
        least one value.

    Returns
    -------
    fraction : float
        Integral divided by a power of two, which excludes overflow and underflow.
    exponent : int
        Exponent of this power. The integral is ``fraction * 2**exponent``, which can be
        outside the range of ``float``.
    """
    places, _, differences, _ = compare_distribution_functions(first, second)
    shares = differences[:-1] / (len(first) * len(second))
    halved = 0
    with np.errstate(over="ignore"):
        gaps = np.diff(places)
    if not np.isfinite(gaps).all():
        # The bits that small values lose here do not matter next to such a gap.
        gaps, halved = np.diff(places / 2), 1
    # A gap in which the functions agree must not determine the scale.
    gaps = np.where(shares == 0, 0.0, gaps)
    if not gaps.any():
        return 0.0, 0
    gaps, exponent = scale_to_unit(gaps)
    # Terms that underflow do not matter, whatever `numpy.seterr` says.
    with np.errstate(under="ignore"):
        integral = float(np.sum(np.square(shares) * gaps))
    return integral, int(exponent.item()) + halved


def fit_local_polynomials(
    offsets: NDArray[np.float64],
    weights: NDArray[np.float64],
    responses: NDArray[np.float64],
    degree: int,
) -> tuple[NDArray[np.float64], NDArray[np.bool_]]:
    """Fit a weighted polynomial to the neighbors of each point.

    Parameters
    ----------
    offsets : numpy.ndarray
        Differences between the neighbors and their point. Rows are points and columns are
        neighbors.
    weights : numpy.ndarray
        Weights with the shape of ``offsets``, not negative. Use 0 for unused elements;
        their offsets and responses must still be finite.
    responses : numpy.ndarray
        Values at the neighbors, with the shape of ``offsets``.
    degree : int
        Degree of the polynomials, at least 0.

    Returns
    -------
    values : numpy.ndarray
        Value of each polynomial at its point, or ``NaN`` if it is not determined.
    determined : numpy.ndarray
        Whether the neighbors with a positive weight determine the polynomial. This needs
        more than ``degree`` different offsets that are not almost equal.
    """
    points, neighbors = offsets.shape
    values = np.full(points, np.nan)
    if neighbors <= degree:
        return values, np.zeros(points, dtype=np.bool_)
    largest = weights.max(axis=1, keepdims=True)
    roots = np.sqrt(weights / np.where(largest == 0, 1.0, largest))
    # Powers of offsets relative to the farthest neighbor have magnitudes of at most 1.
    used = np.where(roots > 0, offsets, 0.0)
    radius = np.abs(used).max(axis=1, keepdims=True)
    used = used / np.where(radius == 0, 1.0, radius)
    design = np.empty((points, neighbors, degree + 2))
    design[..., 0] = roots
    for power in range(1, degree + 1):
        design[..., power] = design[..., power - 1] * used
    design[..., -1] = roots * responses
    # Unlike the normal equations, this does not square the condition number.
    triangle = np.linalg.qr(design, mode="r")[:, : degree + 1]
    diagonal = np.abs(np.diagonal(triangle, axis1=1, axis2=2))
    determined = (diagonal > 2.0**-26 * diagonal[:, :1]).all(axis=1)
    chosen = triangle[determined]
    values[determined] = np.linalg.solve(chosen[..., :-1], chosen[..., -1:])[:, 0, 0]
    return values, determined
