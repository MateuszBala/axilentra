"""Adapter of `numpy.mean` for the arithmetic mean."""

from __future__ import annotations

import sys
from collections.abc import Sequence
from itertools import chain
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.statistics._mean_native import find_unsupported_type


def mean(values: ArrayLike, axis: int | None = None) -> float | NDArray[np.float64]:
    """Compute means with `numpy.mean` in double precision.

    Unlike `numpy.mean`, it accumulates every dtype in ``float64``, rejects
    empty reductions, and reports overflow of finite data as an error.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    axis : int or None, default None
        Valid axis along which means are computed; ``None`` uses all values.

    Returns
    -------
    float or numpy.ndarray
        One mean, or a ``float64`` array without the reduced axis.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no values to average or nested sequences are ragged.
    OverflowError
        If a finite value or an intermediate sum exceeds the range of double
        precision.
    """
    array = _to_real_array(values)
    if (array.size if axis is None else array.shape[axis]) == 0:
        raise ValueError("mean requires at least one value")
    with np.errstate(all="ignore"):
        result: Any = np.mean(array, axis=axis, dtype=np.float64)
        if not np.isfinite(result).all():
            result = _resolve_non_finite(array, axis, result)
    return result if isinstance(result, np.ndarray) and result.ndim else float(result)


def _to_real_array(values: ArrayLike) -> NDArray[Any]:
    """Convert input to an array of supported real numbers.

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
        If the elements are not supported real numbers, or a sequence contains
        a masked array.
    ValueError
        If nested sequences have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    # Subclasses are kept here to recognize masked arrays.
    array = np.asanyarray(values)
    # Masked arrays exist only if this module has been imported.
    masked_array = getattr(sys.modules.get("numpy.ma"), "MaskedArray", None)
    items: list[Any] = []
    if masked_array is not None or array.dtype == object:
        items = [values, *_nested_arrays(values, array.ndim)]
    dtypes = []
    # The converted parts are not kept, because they can be large.
    for part in chain([array], map(np.asanyarray, items[1:])):
        if masked_array is not None and isinstance(part, masked_array):
            raise TypeError("masked arrays are not supported")
        dtypes.append(part.dtype)
    array = np.asarray(array)
    if array.dtype == object and not any(map(_declares_objects, items)):
        # The input does not declare object data. NumPy also uses objects for
        # Python integers beyond 64 bits, and pandas for some tables of numbers.
        for dtype in dtypes:
            # NumPy turns times in nanoseconds into integers without a unit
            # when it combines them with objects, so check them before that.
            if dtype.kind not in "biufO":
                raise TypeError(f"values must be real numbers, not {dtype}")
        unsupported = find_unsupported_type(array.ravel())
        if unsupported is not None:
            raise TypeError(f"values must be real numbers, not {unsupported.__name__}")
        return array.astype(np.float64)
    if array.dtype.kind not in "biuf" or array.dtype.itemsize > 8:
        raise TypeError(f"values must be real numbers of at most 64 bits, not {array.dtype}")
    return array


def _declares_objects(item: object) -> bool:
    """Check whether an input declares that it holds arbitrary objects.

    Parameters
    ----------
    item : object
        Input or a part of it.

    Returns
    -------
    bool
        True for an array or a column with an object dtype. A table that only
        converts to such an array gives False.
    """
    # The labels of a pandas table can look like these attributes.
    kind = getattr(getattr(item, "dtype", None), "kind", None)
    return isinstance(kind, str) and kind == "O"


def _nested_arrays(values: object, depth: int) -> list[Any]:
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
        Arrays and array-like objects inside ``values``, not converted; empty
        if ``values`` is not a sequence.
    """
    arrays: list[Any] = []
    if not _is_plain_sequence(type(values)):
        return arrays
    parents: list[Any] = [values]
    for _ in range(depth):
        types = set(map(type, chain.from_iterable(parents)))
        # NumPy scalars also have this method, but cannot hide a mask.
        array_types = tuple(
            item
            for item in types
            if hasattr(item, "__array__") and not issubclass(item, np.generic)
        )
        sequence_types = tuple(filter(_is_plain_sequence, types))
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


def _is_plain_sequence(container: type) -> bool:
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


def _resolve_non_finite(array: NDArray[Any], axis: int | None, result: Any) -> Any:
    """Separate overflow of finite data from infinities and NaN in the input.

    Parameters
    ----------
    array : numpy.ndarray
        Averaged values.
    axis : int or None
        Reduced axis.
    result : numpy.ndarray or numpy.float64
        Computed means, at least one of them not finite.

    Returns
    -------
    numpy.ndarray or numpy.float64
        Means in which non-finite input values decide the non-finite results.

    Raises
    ------
    OverflowError
        If a mean of finite values is not finite.
    """
    finite = np.isfinite(array)
    undefined = ~np.isfinite(result)
    if np.any(undefined & finite.all(axis=axis)):
        raise OverflowError("sum of values exceeds the range of double precision")
    special = np.where(finite, 0.0, array).sum(axis=axis, dtype=np.float64)
    return np.where(undefined, special, result) if np.ndim(result) else special
