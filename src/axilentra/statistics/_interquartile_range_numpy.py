"""Interquartile range based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_overflow, to_real_array
from axilentra.statistics._quantile_numpy import quantile


def interquartile_range(values: ArrayLike, axis: int | None = None) -> float | NDArray[np.float64]:
    """Subtract the first quartile from the third.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    axis : int or None, default None
        Valid axis along which ranges are computed; ``None`` uses all values.

    Returns
    -------
    float or numpy.ndarray
        One range, or a ``float64`` array without the reduced axis.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no values or nested sequences are ragged.
    OverflowError
        If the range of finite values exceeds double precision.
    """
    array = to_real_array(values)
    first, third = np.asarray(quantile(array, [0.25, 0.75], axis))
    with np.errstate(all="ignore"):
        result = np.asarray(third - first)
    check_overflow(result, array, axis)
    return result if result.ndim else float(result)
