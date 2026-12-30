"""Median absolute deviation based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import to_real_array
from axilentra.statistics._quantile_numpy import quantile


def median_absolute_deviation(
    values: ArrayLike, axis: int | None = None
) -> float | NDArray[np.float64]:
    """Compute the median distance from the median.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    axis : int or None, default None
        Valid axis along which deviations are computed; ``None`` uses all
        values.

    Returns
    -------
    float or numpy.ndarray
        One deviation, or a ``float64`` array without the reduced axis.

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
    median = np.expand_dims(quantile(array, 0.5, axis), axis)
    # A distance can overflow, but the median distance of finite values cannot: it is
    # at most half of their range.
    with np.errstate(all="ignore"):
        distances = np.abs(array - median)
    return quantile(distances, 0.5, axis)
