"""Cumulants based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    check_overflow,
    moments_of_deviations,
    moments_to_cumulants,
    scale_deviations,
    sum_real_array,
    to_real_array,
)


def cumulant(values: ArrayLike, order: int, axis: int | None = None) -> float | NDArray[np.float64]:
    """Compute a cumulant from the central moments of the values.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    order : int
        Positive order of the cumulant.
    axis : int or None, default None
        Valid axis along which the values form one sample; ``None`` uses all
        values.

    Returns
    -------
    float or numpy.ndarray
        One cumulant, or a ``float64`` array without the reduced axis.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no values or nested sequences are ragged.
    OverflowError
        If a result or an intermediate result of finite values exceeds double
        precision.
    """
    array = np.asarray(to_real_array(values), dtype=np.float64)
    if axis is None:
        array, axis = array.ravel(), 0
    count = array.shape[axis]
    if count == 0:
        raise ValueError("at least one value is required")
    if order == 1:
        with np.errstate(under="ignore"):
            result = np.asarray(sum_real_array(array, axis) / count)
    else:
        deviations, scale = scale_deviations(array, axis)
        scale = scale.squeeze(axis)
        with np.errstate(all="ignore"):
            result = moments_to_cumulants(moments_of_deviations(deviations, order, axis))[-1]
            # Step by step, because the power alone can overflow or vanish.
            for _ in range(order):
                result = result * scale
        check_overflow(result, array, axis)
    return float(result) if result.ndim == 0 else result
