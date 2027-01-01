"""Empirical copula based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import to_sample_and_points
from axilentra.probability._copula_tools import check_positions, find_ranks

_BLOCK_SIZE = 2**20


def empirical_copula(values: ArrayLike, points: ArrayLike) -> NDArray[np.float64]:
    """Compute the share of observations whose positions do not exceed each point.

    Parameters
    ----------
    values : array_like
        Table with one observation per row and one variable per column.
    points : array_like
        Table with one point per row, from 0 to 1.

    Returns
    -------
    numpy.ndarray
        One share per point. All are ``NaN`` if a value is ``NaN``.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no observations or fewer than two variables, the shapes do not match, or
        a point is not from 0 to 1.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    sample, targets = to_sample_and_points(values, points)
    if sample.shape[1] < 2:
        raise ValueError(
            "values must have at least two columns: a copula describes the relation of variables"
        )
    check_positions(targets)
    positions = find_ranks(sample) / (len(sample) + 1)
    if np.isnan(positions).any():
        return np.full(len(targets), np.nan)
    counts = np.empty(len(targets), dtype=np.int64)
    rows = max(_BLOCK_SIZE // len(sample), 1)
    for start in range(0, len(targets), rows):  # vectorization: ok - blocks limit the memory
        block = targets[start : start + rows]
        inside = np.full((len(block), len(sample)), True)
        for column in range(sample.shape[1]):  # vectorization: ok - one step per variable
            inside &= positions[:, column] <= block[:, column, np.newaxis]
        counts[start : start + rows] = np.count_nonzero(inside, axis=1)
    return np.asarray(counts / len(sample), dtype=np.float64)
