"""Trimmed mean based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import to_real_array


def count_trimmed(count: int, proportion: float) -> int:
    """Count the values to remove from each side.

    This is the largest integer that is not above ``count * proportion``. A product
    that is an integer except for rounding counts as this integer: ``100 * 0.29``
    is 28.999999999999996 in double precision, but 29 values are meant.

    Parameters
    ----------
    count : int
        Number of values, at least 1.
    proportion : float
        Share to remove from each side, at least 0 and below 0.5.

    Returns
    -------
    int
        Number of values, so small that at least one value remains.
    """
    product = count * proportion
    nearest = round(product)
    trimmed = nearest if abs(product - nearest) <= 2.0**-48 * product else int(product)
    # A proportion just below 0.5 can round to one half of the values.
    return min(trimmed, (count - 1) // 2)


def trimmed_mean(
    values: ArrayLike, proportion: float, axis: int | None = None
) -> float | NDArray[np.float64]:
    """Average the middle values found with `numpy.partition`.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    proportion : float
        Share to remove from each side, at least 0 and below 0.5.
    axis : int or None, default None
        Valid axis along which means are computed; ``None`` uses all values.

    Returns
    -------
    float or numpy.ndarray
        One mean, or a ``float64`` array without the reduced axis.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no values or nested sequences are ragged.
    """
    array = np.asarray(to_real_array(values), dtype=np.float64)
    array = array.ravel() if axis is None else np.moveaxis(array, axis, -1)
    count = array.shape[-1]
    if count == 0:
        raise ValueError("at least one value is required")
    first = count_trimmed(count, proportion)
    last = count - first - 1
    # NaN is ordered last, so the last value shows whether there is one. NumPy adds in
    # pairs, which limits the rounding error, only along a contiguous axis.
    ordered = np.partition(np.ascontiguousarray(array), sorted({first, last, count - 1}), axis=-1)
    kept, low, high = ordered[..., first : last + 1], ordered[..., first], ordered[..., last]
    with np.errstate(all="ignore"):
        largest = np.maximum(np.abs(low), np.abs(high))
        # Magnitudes below 1 exclude an overflow of the sum.
        finite = np.isfinite(largest)
        exponent = np.where(finite, np.frexp(largest)[1], 0)
        scaled = np.ldexp(kept, -exponent[..., np.newaxis])
        result = np.ldexp(scaled.sum(axis=-1) / kept.shape[-1], exponent)
        # An infinity decides alone, also next to finite values whose sum overflows.
        result = np.where(finite, result, low + high)
    # The exact mean lies between these values, but rounding can leave the range.
    result = np.where(np.isnan(ordered[..., -1]), np.nan, np.clip(result, low, high))
    return result if result.ndim else float(result)
