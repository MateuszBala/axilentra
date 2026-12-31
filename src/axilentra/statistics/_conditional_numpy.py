"""Distributions and quantiles of observations with a similar x, based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, to_sample
from axilentra.statistics._quantile_numpy import quantile

# Number of values processed at once. It limits the memory to a few MiB.
_BLOCK_SIZE = 2**17


def conditional_distribution(
    x: ArrayLike,
    y: ArrayLike,
    points: NDArray[np.float64],
    thresholds: NDArray[np.float64],
    radius: float,
) -> float | NDArray[np.float64]:
    """Count the small values of each neighborhood with cumulative sums.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of the same length.
    points, thresholds : numpy.ndarray
        ``float64`` arrays with zero or one dimension.
    radius : float
        Finite number that is not negative.

    Returns
    -------
    float or numpy.ndarray
        Shares, with the shape of ``thresholds`` followed by that of ``points``.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the arguments are not suitable or a point has no observations.
    """
    if np.isnan(thresholds).any():
        raise ValueError("thresholds must not contain NaN")
    ordered, first, stop = _find_neighborhoods(x, y, points, radius)
    missing = _count(np.isnan(ordered), first, stop) > 0
    result: NDArray[np.float64] = np.empty((thresholds.size, points.size))
    for row, threshold in zip(result, thresholds.ravel(), strict=True):
        row[:] = _count(ordered <= threshold, first, stop) / (stop - first)
    result[:, missing] = np.nan
    result = result.reshape(thresholds.shape + points.shape)
    return result if result.ndim else float(result)


def conditional_quantile(
    x: ArrayLike,
    y: ArrayLike,
    points: NDArray[np.float64],
    probabilities: NDArray[np.float64],
    radius: float,
) -> float | NDArray[np.float64]:
    """Compute the quantiles of all neighborhoods of the same size at once.

    Neighborhoods of D different sizes contain at least D(D + 1)/2 values, so the number of
    turns of the loop is at most of the order of the square root of the work.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of the same length.
    points, probabilities : numpy.ndarray
        ``float64`` arrays with zero or one dimension.
    radius : float
        Finite number that is not negative.

    Returns
    -------
    float or numpy.ndarray
        Quantiles, with the shape of ``probabilities`` followed by that of ``points``.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the arguments are not suitable or a point has no observations.
    """
    ordered, first, stop = _find_neighborhoods(x, y, points, radius)
    sizes = stop - first
    result: NDArray[np.float64] = np.empty((probabilities.size, points.size))
    # Points with the same number of observations are next to each other.
    order = np.argsort(sizes, kind="stable")
    starts = np.flatnonzero(np.diff(sizes[order], prepend=0))
    for group in np.split(order, starts[1:]) if len(order) else []:
        size = int(sizes[group[0]])
        rows = max(_BLOCK_SIZE // size, 1)
        for start in range(0, len(group), rows):
            chosen = group[start : start + rows]
            table = ordered[first[chosen, np.newaxis] + np.arange(size)]
            result[:, chosen] = quantile(table, probabilities.ravel(), axis=1)
    result = result.reshape(probabilities.shape + points.shape)
    return result if result.ndim else float(result)


def _count(
    condition: NDArray[np.bool_], first: NDArray[np.intp], stop: NDArray[np.intp]
) -> NDArray[np.intp]:
    """Count the true values in each range of positions.

    Parameters
    ----------
    condition : numpy.ndarray
        One-dimensional array of booleans.
    first, stop : numpy.ndarray
        Start of each range and the position after its end.

    Returns
    -------
    numpy.ndarray
        One count per range.
    """
    totals: NDArray[np.intp] = np.concatenate(([0], np.cumsum(condition, dtype=np.intp)))
    return totals[stop] - totals[first]


def _find_neighborhoods(
    x: ArrayLike, y: ArrayLike, points: NDArray[np.float64], radius: float
) -> tuple[NDArray[np.float64], NDArray[np.intp], NDArray[np.intp]]:
    """Order the observations by x, so that each neighborhood is one range.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of the same length.
    points : numpy.ndarray
        Centers of the neighborhoods.
    radius : float
        Finite number that is not negative.

    Returns
    -------
    ordered : numpy.ndarray
        Values of ``y`` in the order of ``x``.
    first, stop : numpy.ndarray
        Start of the range of each point and the position after its end.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the arguments are not suitable or a point has no observations.
    """
    places, values = to_sample(x, "x")[:, 0], to_sample(y, "y")[:, 0]
    if len(places) != len(values):
        raise ValueError(f"x and y must have the same length, not {len(places)} and {len(values)}")
    check_finite(places, "x")
    check_finite(points, "points")
    order = np.argsort(places, kind="stable")
    centers, places = points.ravel(), places[order]
    # A limit that overflows to an infinity correctly excludes nothing.
    with np.errstate(all="ignore"):
        first = np.searchsorted(places, centers - radius, side="left")
        stop = np.searchsorted(places, centers + radius, side="right")
    empty = stop <= first
    if empty.any():
        raise ValueError(
            f"no observation has an x within the radius {float(radius)!r} of the point "
            f"{float(centers[empty.argmax()])!r}"
        )
    return values[order], first, stop
