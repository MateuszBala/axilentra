"""Cumulants based on NumPy."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    check_overflow,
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
        result = np.asarray(sum_real_array(array, axis) / count)
    else:
        deviations, scale = scale_deviations(array, axis)
        scale = scale.squeeze(axis)
        with np.errstate(all="ignore"):
            result = _combine_moments(_central_moments(deviations, order, axis))
            # Step by step, because the power alone can overflow or vanish.
            for _ in range(order):
                result = result * scale
        check_overflow(result, array, axis)
    return float(result) if result.ndim == 0 else result


def _central_moments(
    deviations: NDArray[np.float64], order: int, axis: int
) -> list[NDArray[np.float64]]:
    """Average the powers of the deviations.

    Parameters
    ----------
    deviations : numpy.ndarray
        Deviations from the mean.
    order : int
        Largest exponent, at least 2.
    axis : int
        Axis to average.

    Returns
    -------
    list of numpy.ndarray
        Central moments; the index is the exponent, from 0 to ``order``.
    """
    ones = np.ones_like(deviations.sum(axis=axis))
    moments = [ones, 0 * ones]
    power = deviations
    for _ in range(2, order + 1):
        power = power * deviations
        moments.append(np.asarray(power.mean(axis=axis)))
    return moments


def _combine_moments(moments: list[NDArray[np.float64]]) -> NDArray[np.float64]:
    """Compute the last cumulant from all central moments up to its order.

    Parameters
    ----------
    moments : list of numpy.ndarray
        Central moments from order 0 to at least order 2.

    Returns
    -------
    numpy.ndarray
        Cumulant with the order of the last moment.
    """
    cumulants = [moments[1], moments[1]]
    for n in range(2, len(moments)):
        # The first cumulant of centered values is 0, so the sum starts at 2.
        cumulants.append(
            moments[n]
            - sum(
                float(math.comb(n - 1, k - 1)) * cumulants[k] * moments[n - k]
                for k in range(2, n - 1)
            )
        )
    return np.asarray(cumulants[-1])
