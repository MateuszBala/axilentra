"""Conversion between moments and cumulants based on NumPy."""

from __future__ import annotations

from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    check_finite,
    check_overflow,
    cumulants_to_moments,
    moments_to_cumulants,
    to_real_array,
)


def moment_cumulant_conversion(
    values: ArrayLike, target: Literal["cumulants", "moments"]
) -> NDArray[np.float64]:
    """Convert the first moments into cumulants, or the reverse.

    Parameters
    ----------
    values : array_like
        One-dimensional real numbers of the orders 1, 2, and so on.
    target : {"cumulants", "moments"}
        Quantity to compute.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with the length of ``values``.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no values, or one is ``NaN`` or infinite.
    OverflowError
        If a result or an intermediate result exceeds double precision.
    """
    array = np.asarray(to_real_array(values), dtype=np.float64)
    if array.size == 0:
        raise ValueError("at least one value is required")
    check_finite(array)
    items = [np.asarray(value) for value in array]
    with np.errstate(all="ignore"):
        if target == "cumulants":
            result = moments_to_cumulants([np.asarray(1.0), *items])
        else:
            result = cumulants_to_moments([np.asarray(0.0), *items])
    converted = np.array(result[1:], dtype=np.float64)
    check_overflow(converted, array)
    return converted
