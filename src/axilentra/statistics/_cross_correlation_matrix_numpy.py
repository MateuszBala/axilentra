"""Correlations between the columns of two tables, based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import normalize_deviations, to_observations


def cross_correlation_matrix(x: ArrayLike, y: ArrayLike) -> NDArray[np.float64]:
    """Multiply the normalized deviations of both tables.

    Parameters
    ----------
    x, y : array_like
        Tables of real numbers with one observation per row.

    Returns
    -------
    numpy.ndarray
        ``float64`` matrix with one row per column of ``x`` and one column per column
        of ``y``.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If an input is not a table with values, or the numbers of rows differ.
    OverflowError
        If a sum or a deviation of finite values exceeds double precision.
    """
    first, second = to_observations(x, "x"), to_observations(y, "y")
    if len(first) != len(second):
        raise ValueError(
            f"x and y must have the same number of rows, not {len(first)} and {len(second)}"
        )
    with np.errstate(all="ignore"):
        product = normalize_deviations(first).T @ normalize_deviations(second)
        # Rounding can move a result slightly outside the interval.
        result: NDArray[np.float64] = np.clip(product, -1.0, 1.0)
    return result
