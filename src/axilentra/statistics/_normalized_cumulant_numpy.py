"""Normalized cumulants based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    moments_of_deviations,
    moments_to_cumulants,
    scale_deviations,
    to_real_array,
)


def normalized_cumulant(
    values: ArrayLike, order: int, axis: int | None = None
) -> float | NDArray[np.float64]:
    """Divide a cumulant by a power of the variance, so that the unit cancels.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    order : int
        Order of the cumulant, at least 3.
    axis : int or None, default None
        Valid axis along which the values form one sample; ``None`` uses all
        values.

    Returns
    -------
    float or numpy.ndarray
        One normalized cumulant, or a ``float64`` array without the reduced axis.
        ``NaN`` for samples whose values are all equal.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no values or nested sequences are ragged.
    OverflowError
        If a sum or a deviation of finite values exceeds double precision.
    """
    array = np.asarray(to_real_array(values), dtype=np.float64)
    if axis is None:
        array, axis = array.ravel(), 0
    if array.shape[axis] == 0:
        raise ValueError("at least one value is required")
    # The result does not depend on the scale, so it is not multiplied back.
    deviations, _ = scale_deviations(array, axis)
    with np.errstate(all="ignore"):
        cumulants = moments_to_cumulants(moments_of_deviations(deviations, order, axis))
        result = np.asarray(cumulants[order] / cumulants[2] ** (order / 2))
    return float(result) if result.ndim == 0 else result


def skewness(values: ArrayLike, axis: int | None = None) -> float | NDArray[np.float64]:
    """Compute the normalized cumulant of order 3; see `normalized_cumulant`.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    axis : int or None, default None
        Valid axis along which the values form one sample; ``None`` uses all
        values.

    Returns
    -------
    float or numpy.ndarray
        One number, or a ``float64`` array without the reduced axis.
    """
    return normalized_cumulant(values, 3, axis)


def kurtosis(values: ArrayLike, axis: int | None = None) -> float | NDArray[np.float64]:
    """Compute the normalized cumulant of order 4; see `normalized_cumulant`.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    axis : int or None, default None
        Valid axis along which the values form one sample; ``None`` uses all
        values.

    Returns
    -------
    float or numpy.ndarray
        One number, or a ``float64`` array without the reduced axis.
    """
    return normalized_cumulant(values, 4, axis)


def pentosis(values: ArrayLike, axis: int | None = None) -> float | NDArray[np.float64]:
    """Compute the normalized cumulant of order 5; see `normalized_cumulant`.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    axis : int or None, default None
        Valid axis along which the values form one sample; ``None`` uses all
        values.

    Returns
    -------
    float or numpy.ndarray
        One number, or a ``float64`` array without the reduced axis.
    """
    return normalized_cumulant(values, 5, axis)


def hexosis(values: ArrayLike, axis: int | None = None) -> float | NDArray[np.float64]:
    """Compute the normalized cumulant of order 6; see `normalized_cumulant`.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    axis : int or None, default None
        Valid axis along which the values form one sample; ``None`` uses all
        values.

    Returns
    -------
    float or numpy.ndarray
        One number, or a ``float64`` array without the reduced axis.
    """
    return normalized_cumulant(values, 6, axis)


def heptosis(values: ArrayLike, axis: int | None = None) -> float | NDArray[np.float64]:
    """Compute the normalized cumulant of order 7; see `normalized_cumulant`.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    axis : int or None, default None
        Valid axis along which the values form one sample; ``None`` uses all
        values.

    Returns
    -------
    float or numpy.ndarray
        One number, or a ``float64`` array without the reduced axis.
    """
    return normalized_cumulant(values, 7, axis)


def octosis(values: ArrayLike, axis: int | None = None) -> float | NDArray[np.float64]:
    """Compute the normalized cumulant of order 8; see `normalized_cumulant`.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    axis : int or None, default None
        Valid axis along which the values form one sample; ``None`` uses all
        values.

    Returns
    -------
    float or numpy.ndarray
        One number, or a ``float64`` array without the reduced axis.
    """
    return normalized_cumulant(values, 8, axis)
