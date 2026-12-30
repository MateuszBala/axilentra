"""Expectiles based on SciPy."""

from __future__ import annotations

import numpy as np
import scipy.stats
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import sum_real_array, to_real_array


def expectile(
    values: ArrayLike, level: float, axis: int | None = None
) -> float | NDArray[np.float64]:
    """Call `scipy.stats.expectile` with values of moderate size.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    level : float
        Number between 0 and 1, without the limits.
    axis : int or None, default None
        Valid axis along which the values form one sample; ``None`` uses all
        values.

    Returns
    -------
    float or numpy.ndarray
        One expectile, or a ``float64`` array without the reduced axis.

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
    if array.shape[axis] == 0:
        raise ValueError("at least one value is required")
    finite = np.isfinite(array).all(axis=axis, keepdims=True)
    # Leave samples that are not finite out of the solver.
    safe = np.where(finite, array, 0.0)
    # A power of two avoids overflow of sums and does not round.
    _, exponent = np.frexp(np.abs(safe).max(axis=axis, keepdims=True))
    with np.errstate(all="ignore"):
        scaled = scipy.stats.expectile(np.ldexp(safe, -exponent), level, axis=axis)
        result = np.ldexp(scaled, exponent.squeeze(axis))
    # As for the mean, infinities of one sign determine the result.
    special = sum_real_array(np.where(finite, 0.0, array), axis)
    result = np.where(finite.squeeze(axis), result, special)
    return float(result) if result.ndim == 0 else result
