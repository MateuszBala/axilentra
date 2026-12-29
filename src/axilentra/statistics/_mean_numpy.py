"""Adapter of `numpy.mean` for the arithmetic mean."""

from __future__ import annotations

from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import resolve_non_finite_sums, to_real_array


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
    array = to_real_array(values)
    if (array.size if axis is None else array.shape[axis]) == 0:
        raise ValueError("mean requires at least one value")
    with np.errstate(all="ignore"):
        result: Any = np.mean(array, axis=axis, dtype=np.float64)
        if not np.isfinite(result).all():
            result = resolve_non_finite_sums(array, axis, result)
    return result if isinstance(result, np.ndarray) and result.ndim else float(result)
