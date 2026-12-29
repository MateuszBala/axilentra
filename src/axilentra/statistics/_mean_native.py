"""Arithmetic mean based on the Python standard library."""

from __future__ import annotations

import math
import sys
from collections.abc import Sequence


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
        if not _is_real_type(element_type):
            raise TypeError(f"values must be real numbers, not {element_type.__name__}")
    try:
        return math.fsum(values) / count
    except ValueError:
        # The only domain error of fsum: both infinities occur.
        return math.nan
    except OverflowError:
        # Finite values overflowed, but an infinity or NaN decides the result.
        special = [value for value in map(float, values) if not math.isfinite(value)]
        if not special:
            raise OverflowError("sum of values exceeds the range of double precision") from None
        return sum(special)


def _is_real_type(element_type: type) -> bool:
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
    # A NumPy scalar exists only if NumPy has already been imported.
    numpy = sys.modules.get("numpy")
    return (
        numpy is not None
        and issubclass(element_type, (numpy.bool_, numpy.integer, numpy.floating))
        and numpy.dtype(element_type).itemsize <= 8
    )
