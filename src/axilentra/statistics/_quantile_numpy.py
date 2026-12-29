"""Empirical quantiles based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import to_real_array


def quantile(
    values: ArrayLike, probabilities: ArrayLike, axis: int | None = None
) -> float | NDArray[np.float64]:
    """Interpolate linearly between order statistics found with `numpy.partition`.

    `numpy.quantile` uses the same definition, but it returns ``NaN`` or an
    infinity for some data with infinities or very large finite values, although
    the quantile is defined.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    probabilities : array_like
        One number or a one-dimensional sequence of numbers from 0 to 1.
    axis : int or None, default None
        Valid axis along which quantiles are computed; ``None`` uses all values.

    Returns
    -------
    float or numpy.ndarray
        One quantile, or a ``float64`` array. Its first axis follows
        ``probabilities`` if that is a sequence.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no values or nested sequences are ragged.
    """
    array = np.asarray(to_real_array(values), dtype=np.float64)
    if axis is None:
        array, axis = array.ravel(), 0
    count = array.shape[axis]
    if count == 0:
        raise ValueError("at least one value is required")

    positions = np.asarray(probabilities, dtype=np.float64) * (count - 1)
    lower = np.floor(positions).astype(np.intp)
    upper = np.minimum(lower + 1, count - 1)
    # NaN is ordered last, so the last value shows whether there is one.
    needed = np.unique(np.concatenate([lower.ravel(), upper.ravel(), [count - 1]]))
    ordered = np.moveaxis(np.partition(array, needed, axis=axis), axis, 0)
    low, high = ordered[lower], ordered[upper]
    weight = (positions - lower).reshape(positions.shape + (1,) * (array.ndim - 1))

    with np.errstate(all="ignore"):
        difference = high - low
        result = np.where(weight < 0.5, low + difference * weight, high - difference * (1 - weight))
        # The difference of finite values can overflow, but this sum cannot.
        weighted = (1 - weight) * low + weight * high
        result = np.where(np.isfinite(difference), result, weighted)
    # At an exact position, the next value does not count, even if it is infinite.
    result = np.where(weight == 0, low, result)
    result = np.where(np.isnan(ordered[-1]), np.nan, result)
    return result if result.ndim else float(result)
