"""Adapter of `numpy.mean` for the arithmetic mean."""

from __future__ import annotations

from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray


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
    with np.errstate(over="ignore", invalid="ignore"):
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
        If the elements are not supported real numbers.
    ValueError
        If nested sequences have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    array = np.asarray(values)
    if array.dtype == object and all(
        issubclass(element_type, (int, float)) for element_type in set(map(type, array.flat))
    ):
        # NumPy stores Python integers beyond 64 bits as objects.
        return array.astype(np.float64)
    if array.dtype.kind not in "biuf" or array.dtype.itemsize > 8:
        raise TypeError(f"values must be real numbers of at most 64 bits, not {array.dtype}")
    return array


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
