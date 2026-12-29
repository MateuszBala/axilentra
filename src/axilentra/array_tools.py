"""Tools that check and convert numerical input.

Methods share these functions, so that they accept and reject the same data.
The module imports without NumPy. Functions that receive NumPy objects
recognize them only if NumPy has already been imported; `to_real_array` imports
it.

A *real number* here is a boolean, an integer or a floating-point number. NumPy
numbers can have at most 64 bits; Python integers can have any size.
"""

from __future__ import annotations

import math
import operator
import sys
from collections import UserString
from collections.abc import Iterable, Sequence
from itertools import chain
from typing import TYPE_CHECKING, Any, cast

if TYPE_CHECKING:
    from numpy.typing import ArrayLike, NDArray

__all__ = [
    "MAX_DIMENSIONS",
    "check_axis",
    "check_declared_type",
    "check_real_elements",
    "count_dimensions",
    "declares_objects",
    "find_nested_arrays",
    "is_masked_array",
    "is_plain_sequence",
    "is_real_dtype",
    "is_real_scalar_array",
    "is_real_type",
    "resolve_non_finite_sums",
    "sum_real_numbers",
    "to_real_array",
]

#: Largest number of dimensions of a NumPy array and of nested sequences.
MAX_DIMENSIONS = 64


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
    if issubclass(element_type, (int, float)):
        return True
    # A NumPy scalar exists only if NumPy has been imported. The attribute is
    # missing while another thread is still importing it.
    numpy = sys.modules.get("numpy")
    scalar = getattr(numpy, "generic", None)
    if numpy is None or scalar is None or not issubclass(element_type, scalar):
        return False
    # Check the dtype, because timedelta64 is a subclass of numpy.integer.
    return is_real_dtype(numpy.dtype(element_type))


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
    array_type = getattr(sys.modules.get("numpy"), "ndarray", None)
    if array_type is None or type(value) is not array_type:
        return False
    array = cast(Any, value)
    return array.ndim == 0 and is_real_dtype(array.dtype)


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
    # A masked array exists only if this module has been imported. The class is
    # missing while another thread is still importing it.
    masked_array = getattr(sys.modules.get("numpy.ma"), "MaskedArray", None)
    return masked_array is not None and isinstance(value, masked_array)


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


def check_declared_type(values: object) -> None:
    """Reject masked arrays and input whose dtype does not hold real numbers.

    This checks the container only, so it takes constant time. Input without a
    dtype, such as a list, passes; check its elements separately.

    Parameters
    ----------
    values : object
        Input to check.

    Raises
    ------
    TypeError
        If the input is a masked array or declares another kind of data.
    """
    if is_masked_array(values):
        raise TypeError("masked arrays are not supported")
    dtype = getattr(values, "dtype", None)
    if isinstance(getattr(dtype, "kind", None), str) and not is_real_dtype(dtype):
        raise TypeError(f"values must be real numbers of at most 64 bits, not {dtype}")


def check_real_elements(values: Iterable[object]) -> None:
    """Reject elements that are not supported real numbers.

    Zero-dimensional arrays of one real number are accepted. The function works
    on separate Python objects, so it is not vectorized.

    Parameters
    ----------
    values : iterable of object
        Values to check. It must support repeated iteration.

    Raises
    ------
    TypeError
        If an element has an unsupported type.
    """
    for element_type in set(map(type, values)):
        if is_real_type(element_type):
            continue
        if not all(is_real_scalar_array(value) for value in values if type(value) is element_type):
            raise TypeError(f"values must be real numbers, not {element_type.__name__}")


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
    if isinstance(axis, bool) or not hasattr(axis, "__index__"):
        raise TypeError("axis must be an integer or None")
    index = operator.index(cast(Any, axis))
    if not -dimensions <= index < dimensions:
        raise ValueError(f"axis {index} is out of range for input with {dimensions} dimension(s)")
    return index


def count_dimensions(values: object) -> int:
    """Count the dimensions of a sequence or an array.

    This does not convert the input. For nested sequences the depth follows the
    first elements, so unequal lengths are not detected.

    Parameters
    ----------
    values : object
        Input to check.

    Returns
    -------
    int
        Number of dimensions, at least 1.

    Raises
    ------
    TypeError
        If the input is text, is not a sequence or an array, has no dimension,
        or is nested more than `MAX_DIMENSIONS` times.
    """
    dimensions = 0
    current = values
    while True:
        array_dimensions = getattr(current, "ndim", None)
        if isinstance(array_dimensions, int):
            dimensions += array_dimensions
            break
        if isinstance(current, (str, bytes, bytearray, UserString)):
            raise TypeError(f"values must be real numbers, not {type(current).__name__}")
        if not isinstance(current, Sequence):
            break
        dimensions += 1
        if dimensions > MAX_DIMENSIONS:
            raise TypeError("values are nested too deeply")
        if len(current) == 0:
            break
        current = current[0]
    if dimensions == 0:
        raise TypeError("values must be a sequence or an array with at least one dimension")
    return dimensions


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
    """
    arrays: list[Any] = []
    if not is_plain_sequence(type(values)):
        return arrays
    scalar = getattr(sys.modules.get("numpy"), "generic", ())
    parents: list[Any] = [values]
    for _ in range(depth):
        types = set(map(type, chain.from_iterable(parents)))
        array_types = tuple(
            item for item in types if hasattr(item, "__array__") and not issubclass(item, scalar)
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


def to_real_array(values: ArrayLike) -> NDArray[Any]:
    """Convert input to a NumPy array of real numbers.

    Unlike `numpy.asarray`, this does not lose masks or units of time, and it
    accepts Python integers beyond 64 bits and pandas tables of numbers with
    nullable columns.

    Parameters
    ----------
    values : array_like
        Input to convert.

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
    ImportError
        If NumPy is not installed.
    """
    import numpy as np

    # Subclasses are kept here to recognize masked arrays.
    array = np.asanyarray(values)
    nested: list[Any] = []
    if array.dtype == object or "numpy.ma" in sys.modules:
        nested = find_nested_arrays(values, array.ndim)
    dtypes = []
    # The converted parts are not kept, because they can be large.
    for part in chain([array], map(np.asanyarray, nested)):
        if is_masked_array(part):
            raise TypeError("masked arrays are not supported")
        dtypes.append(part.dtype)
    array = np.asarray(array)
    if array.dtype == object and not any(map(declares_objects, [values, *nested])):
        # The input does not declare object data. NumPy also uses objects for
        # Python integers beyond 64 bits, and pandas for some tables of numbers.
        for dtype in dtypes:
            # NumPy turns times in nanoseconds into integers without a unit
            # when it combines them with objects, so check them before that.
            if dtype.kind != "O" and not is_real_dtype(dtype):
                raise TypeError(f"values must be real numbers of at most 64 bits, not {dtype}")
        check_real_elements(array.ravel())
        return array.astype(np.float64)
    check_declared_type(array)
    return array


def sum_real_numbers(values: Sequence[float]) -> float:
    """Add real numbers with `math.fsum`.

    `math.fsum` adds values without accumulating rounding errors, but it works
    on separate Python objects, so this function is not vectorized.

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


def resolve_non_finite_sums(array: NDArray[Any], axis: int | None, result: Any) -> Any:
    """Separate overflow of finite data from infinities and NaN in the input.

    Use it after a sum, or a mean, that was computed with NumPy and is not
    finite. NumPy gives the same result for overflow and for infinite input.

    Parameters
    ----------
    array : numpy.ndarray
        Added values.
    axis : int or None
        Reduced axis.
    result : numpy.ndarray or numpy.float64
        Computed sums or means.

    Returns
    -------
    numpy.ndarray or numpy.float64
        Results in which non-finite input values decide the non-finite ones.
        Finite results do not change.

    Raises
    ------
    OverflowError
        If a result is not finite although all its values are.
    """
    import numpy as np

    finite = np.isfinite(array)
    undefined = ~np.isfinite(result)
    if np.any(undefined & finite.all(axis=axis)):
        raise OverflowError("sum of values exceeds the range of double precision")
    # Opposite infinities give NaN, which is the intended result.
    with np.errstate(invalid="ignore"):
        special = np.where(finite, 0.0, array).sum(axis=axis, dtype=np.float64)
    return np.where(undefined, special, result)[()]
