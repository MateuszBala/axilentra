"""Arithmetic mean based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import sum_real_array, to_real_array


def mean(values: ArrayLike, axis: int | None = None) -> float | NDArray[np.float64]:
    """Compute means with `numpy.sum` in double precision.

    `numpy.mean` does the same calculation. Unlike it, this function adds every
    dtype in ``float64``, rejects empty reductions, and reports overflow of
    finite data as an error.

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
    count = array.size if axis is None else array.shape[axis]
    if count == 0:
        raise ValueError("mean requires at least one value")
    total = sum_real_array(array, axis)
    # The error settings of the caller must not turn underflow into an error.
    with np.errstate(all="ignore"):
        result: NDArray[np.float64] = total / count
    return result if result.ndim else float(result)
