"""Arithmetic mean based on the Python standard library."""

from __future__ import annotations

import math
import sys
from collections.abc import Sequence
from typing import Any, cast


def mean(values: Sequence[float]) -> float:
    """Compute the mean of one-dimensional input with `math.fsum`.

    `math.fsum` adds values without accumulating rounding errors, but it works
    on separate Python objects, so this implementation is not vectorized.

    Parameters
    ----------
    values : sequence of real numbers
        One-dimensional sequence or array.

    Returns
    -------
    float
        Arithmetic mean.

    Raises
    ------
    TypeError
        If an element is not a supported real number.
    ValueError
        If the input is empty.
    OverflowError
        If a finite value or an intermediate sum exceeds the range of double
        precision.
    """
    count = len(values)
    if count == 0:
        raise ValueError("mean requires at least one value")
    for element_type in set(map(type, values)):
        if not is_real_type(element_type) and not _are_real_scalar_arrays(values, element_type):
            raise TypeError(f"values must be real numbers, not {element_type.__name__}")
    try:
        return math.fsum(values) / count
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


def _are_real_scalar_arrays(values: Sequence[object], element_type: type) -> bool:
    """Check whether the elements of a type are zero-dimensional real arrays.

    Parameters
    ----------
    values : sequence of object
        Values to average.
    element_type : type
        Type of the elements to check.

    Returns
    -------
    bool
        True if the type is `numpy.ndarray` and each of its elements holds one
        supported real number. Subclasses, such as masked arrays, give False.
    """
    numpy = sys.modules.get("numpy")
    if element_type is not getattr(numpy, "ndarray", None):
        return False
    arrays = cast(Any, [value for value in values if type(value) is element_type])
    return all(array.ndim == 0 and is_real_type(array.dtype.type) for array in arrays)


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
    # Check the kind, because timedelta64 is a subclass of numpy.integer.
    dtype = numpy.dtype(element_type)
    return dtype.kind in "biuf" and dtype.itemsize <= 8
