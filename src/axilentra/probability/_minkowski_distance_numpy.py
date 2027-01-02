"""Minkowski distance based on NumPy."""

from __future__ import annotations

import math
from typing import Any, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    check_distribution_pair,
    check_finite,
    is_real_type,
    to_double_array,
)


def _check_power(power: object) -> float:
    """Convert the power to a number from 1 to infinity, which `check_number` rejects.

    Parameters
    ----------
    power : object
        Value given by the user.

    Returns
    -------
    float
        Number of at least 1, or infinity.

    Raises
    ------
    TypeError
        If the value is not a supported real number.
    ValueError
        If it is below 1 or NaN.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    if isinstance(power, bool | np.bool_) or not is_real_type(type(power)):
        raise TypeError("power must be a real number")
    number = float(cast(Any, power))
    if not number >= 1:
        raise ValueError(f"power must be at least 1, not {number}; infinity is allowed")
    return number


def _check_widths(widths: ArrayLike, count: int) -> NDArray[np.float64]:
    """Convert the widths to positive numbers, one for each cell.

    Parameters
    ----------
    widths : array_like
        Widths given by the user.
    count : int
        Number of cells.

    Returns
    -------
    numpy.ndarray
        Widths as float64.

    Raises
    ------
    TypeError
        If the elements are booleans or not supported real numbers.
    ValueError
        If the number of widths is wrong, or a width is not positive and finite.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    sizes = to_double_array(widths, "widths")
    check_finite(sizes, "widths")
    if len(sizes) != count:
        raise ValueError(
            f"widths must have one number for each of the {count} cells, not {len(sizes)}: use "
            "numpy.diff for the limits of the cells"
        )
    if not (sizes > 0).all():
        raise ValueError(
            "widths must be positive. If numpy.diff calculates them, list the limits of the "
            "cells in increasing order"
        )
    return sizes


def minkowski_distance(
    p: ArrayLike, q: ArrayLike, power: float, *, widths: ArrayLike | None = None
) -> float:
    """Compute the Minkowski distance between two discrete distributions.

    Parameters
    ----------
    p, q : array_like
        Probabilities of the same cells.
    power : float
        Number from 1 to infinity.
    widths : array_like or None, default None
        Width of each cell. With ``None``, the probabilities are compared directly.

    Returns
    -------
    float
        Distance, at least 0.

    Raises
    ------
    TypeError
        If the elements or ``power`` are not supported real numbers.
    ValueError
        If ``p`` or ``q`` is not a distribution, the lengths differ, ``power`` is below 1,
        or a width is not positive and finite.
    OverflowError
        If a Python integer or the result exceeds the range of double precision.
    """
    first, second = check_distribution_pair(p, q)
    exponent = _check_power(power)
    sizes = None if widths is None else _check_widths(widths, len(first))
    with np.errstate(all="ignore"):
        terms = np.abs(first - second)
        if sizes is not None:
            # The root of the definition contains |p - q| w^(1/r - 1). Two equal factors
            # avoid an overflow for the smallest widths.
            factors = sizes ** ((1 / exponent - 1) / 2)
            terms = terms * factors * factors
        largest = float(terms.max())
        if largest == 0:
            return 0.0
        # The largest term becomes 1, so that high powers neither vanish nor overflow.
        # An infinite power works, too: it counts the terms that equal the largest one.
        total = float(((terms / largest) ** exponent).sum())
    distance = float(largest * total ** (1 / exponent))
    if not math.isfinite(distance):
        raise OverflowError("the distance exceeds the range of double precision")
    return distance
