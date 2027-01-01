"""Shared parts of the methods for copulas."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import to_sample_and_points


def find_ranks(sample: NDArray[np.float64]) -> NDArray[np.float64]:
    """Replace each value by its rank within its column.

    Parameters
    ----------
    sample : numpy.ndarray
        Table with one observation per row and one variable per column.

    Returns
    -------
    numpy.ndarray
        Ranks from 1 to the number of rows. Equal values get the mean of their ranks, which is
        an exact number in double precision. A column that contains ``NaN`` has no order, so it
        becomes ``NaN``.
    """
    ordered = np.sort(sample, axis=0)
    result = np.empty(sample.shape)
    for column in range(sample.shape[1]):
        below = np.searchsorted(ordered[:, column], sample[:, column], side="left")
        up_to = np.searchsorted(ordered[:, column], sample[:, column], side="right")
        result[:, column] = (below + 1 + up_to) / 2
    result[:, np.isnan(ordered[-1])] = np.nan
    return result


def to_copula_input(
    values: ArrayLike, points: ArrayLike
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Convert the data and the points of a copula.

    Parameters
    ----------
    values : array_like
        Table with one observation per row and one variable per column.
    points : array_like
        Table with one point per row and the same columns.

    Returns
    -------
    sample : numpy.ndarray
        Data in double precision.
    targets : numpy.ndarray
        Points in double precision.

    Raises
    ------
    ValueError
        If there is only one column, or a shape is unsuitable.
    """
    sample, targets = to_sample_and_points(values, points)
    if sample.shape[1] < 2:
        raise ValueError(
            "values must have at least two columns: a copula describes the relation of variables"
        )
    return sample, targets


def check_positions(points: NDArray[np.float64]) -> None:
    """Check that all points lie in the unit cube.

    Parameters
    ----------
    points : numpy.ndarray
        Points given by the caller.

    Raises
    ------
    ValueError
        If a number is ``NaN``, below 0, or above 1.
    """
    outside = ~((points >= 0) & (points <= 1))
    if outside.any():
        raise ValueError(
            f"points must be from 0 to 1, not {points[outside][0]}: give the position within each "
            "variable, not a value in its unit"
        )
