"""Intersection of intervals based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike

from axilentra.array_tools import check_axis, to_real_array
from axilentra.results import Interval


def interval_intersection(lower: ArrayLike, upper: ArrayLike, axis: int) -> Interval:
    """Find the numbers that belong to all intervals.

    Parameters
    ----------
    lower, upper : array_like
        Ends of the intervals.
    axis : int
        Axis with the intervals of one quantity.

    Returns
    -------
    axilentra.results.Interval
        Ends of the intersection.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers, or ``axis`` is not an integer.
    ValueError
        If the shapes differ, ``axis`` is out of range or has no intervals, or an interval
        contains no number.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    low = np.asarray(to_real_array(lower, "lower"), dtype=np.float64)
    high = np.asarray(to_real_array(upper, "upper"), dtype=np.float64)
    if low.shape != high.shape:
        raise ValueError(
            f"lower and upper must have the same shape, not {low.shape} and {high.shape}"
        )
    axis = check_axis(axis, low.ndim)
    if low.shape[axis] == 0:
        raise ValueError("lower and upper must contain at least one interval along the axis")
    if (low > high).any():
        raise ValueError("lower must not exceed upper: check whether the ends are swapped")
    if (low == np.inf).any() or (high == -np.inf).any():
        raise ValueError("lower must not be plus infinity, and upper must not be minus infinity")
    start, stop = low.max(axis=axis), high.min(axis=axis)
    # The comparison is also false for NaN.
    common = start <= stop
    start, stop = np.where(common, start, np.nan), np.where(common, stop, np.nan)
    if low.ndim == 1:
        return Interval(float(start), float(stop))
    return Interval(start, stop)
