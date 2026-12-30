"""Correlation matrix based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import scale_deviations, to_observations


def correlation_matrix(values: ArrayLike) -> NDArray[np.float64]:
    """Multiply the normalized deviations of all pairs of columns.

    Unlike `numpy.corrcoef`, this gives ``NaN`` for every constant column, also
    if its mean is rounded, and works for very large and small values.

    Parameters
    ----------
    values : array_like
        Table of real numbers with one observation per row.

    Returns
    -------
    numpy.ndarray
        Symmetric ``float64`` matrix with one row and column per variable.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the input is not a table with values.
    OverflowError
        If a sum or a deviation of finite values exceeds double precision.
    """
    deviations, _ = scale_deviations(to_observations(values), axis=0)
    with np.errstate(all="ignore"):
        deviations /= np.sqrt(np.square(deviations).sum(axis=0))
        # Rounding can move a result slightly outside the interval.
        result: NDArray[np.float64] = np.clip(deviations.T @ deviations, -1.0, 1.0)
    diagonal = np.diagonal(result)
    np.fill_diagonal(result, np.where(np.isnan(diagonal), np.nan, 1.0))
    return result
