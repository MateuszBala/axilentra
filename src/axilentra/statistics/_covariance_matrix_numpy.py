"""Covariance matrix based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_overflow, scale_deviations, to_observations


def covariance_matrix(values: ArrayLike, ddof: int = 1) -> NDArray[np.float64]:
    """Multiply the deviations of all pairs of columns with a matrix product.

    Unlike `numpy.cov`, this handles a table with one row or column like any
    other, and gives exactly 0 for a constant column.

    Parameters
    ----------
    values : array_like
        Table of real numbers with one observation per row.
    ddof : int, default 1
        Non-negative number subtracted from the number of observations in the
        divisor.

    Returns
    -------
    numpy.ndarray
        Symmetric ``float64`` matrix with one row and column per variable.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the input is not a table with values, or ``ddof`` is not smaller than
        the number of observations.
    OverflowError
        If a result or an intermediate result of finite values exceeds double
        precision.
    """
    table = to_observations(values)
    count = len(table)
    if ddof >= count:
        raise ValueError(f"ddof must be smaller than the number of observations, {count}")
    deviations, scale = scale_deviations(table, axis=0)
    scale = scale.ravel()
    with np.errstate(all="ignore"):
        result: NDArray[np.float64] = deviations.T @ deviations / (count - ddof)
        # The order of the factors keeps the matrix symmetric.
        result *= np.minimum.outer(scale, scale)
        result *= np.maximum.outer(scale, scale)
    finite = np.isfinite(table).all(axis=0)
    check_overflow(result[np.ix_(finite, finite)], table[:, finite])
    return result
