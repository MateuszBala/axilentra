"""Z-scores based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_overflow, sum_real_array, to_real_array


def zscore(values: ArrayLike, axis: int | None = None, ddof: int = 0) -> NDArray[np.float64]:
    """Divide the deviations from the mean by the standard deviation.

    The deviations are first divided by the largest of them. Their squares then
    neither overflow nor underflow for very large or small data, unlike in
    `numpy.std`.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    axis : int or None, default None
        Valid axis along which values are standardized; ``None`` uses all
        values as one sample.
    ddof : int, default 0
        Non-negative number subtracted from the count in the divisor of the
        variance.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with the shape of the input.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no values, ``ddof`` is not smaller than their count, or
        nested sequences are ragged.
    OverflowError
        If a sum or a deviation of finite values exceeds double precision.
    """
    array = np.asarray(to_real_array(values), dtype=np.float64)
    shape = array.shape
    if axis is None:
        array, axis = array.ravel(), 0
    count = array.shape[axis]
    if count == 0:
        raise ValueError("at least one value is required")
    if ddof >= count:
        raise ValueError(f"ddof must be smaller than the number of values, {count}")

    mean = np.expand_dims(sum_real_array(array, axis) / count, axis)
    with np.errstate(all="ignore"):
        deviations = array - mean
        largest = np.abs(deviations).max(axis=axis, keepdims=True)
        check_overflow(largest.squeeze(axis), array, axis)
        deviations /= largest
        # Remove the rounding error of the mean, which matters if the values are
        # large compared with their spread. For equal values, the deviations are
        # now equal to 0, 1 or -1, so they become exactly 0 and the result NaN.
        deviations -= deviations.mean(axis=axis, keepdims=True)
        variance = np.square(deviations).sum(axis=axis, keepdims=True) / (count - ddof)
        result: NDArray[np.float64] = deviations / np.sqrt(variance)
    return result.reshape(shape)
