"""Energy distance based on NumPy."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import pairwise_distances, scale_to_unit, to_sample

# Number of differences computed at once. It limits the memory to a few MiB.
_BLOCK_SIZE = 2**17


def energy_distance(x: ArrayLike, y: ArrayLike) -> float:
    """Integrate for one variable, and average distances for several.

    Parameters
    ----------
    x, y : array_like
        Samples with one dimension, or tables with one observation per row and
        the same number of columns.

    Returns
    -------
    float
        Square root of the energy statistic; ``NaN`` if a value is not finite.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If a sample is empty or the samples do not have the same variables.
    """
    first, second = to_sample(x, "x"), to_sample(y, "y")
    if np.ndim(x) != np.ndim(y) or first.shape[1] != second.shape[1]:
        raise ValueError("both samples must have the same number of dimensions and columns")
    pooled = np.concatenate((first, second))
    if not np.isfinite(pooled).all():
        return math.nan
    pooled, exponents = scale_to_unit(pooled)
    exponent = int(exponents.item())
    first, second = pooled[: len(first)], pooled[len(first) :]
    if pooled.shape[1] == 1:
        squared = 2 * _integrate_squared_difference(first[:, 0], second[:, 0])
    else:
        within = _average_distance(first, first) + _average_distance(second, second)
        # Rounding can make a very small result negative.
        squared = max(2 * _average_distance(first, second) - within, 0.0)
    # The result scales with the root of the values. Keep the exponent even.
    return math.ldexp(math.sqrt(squared * 2 ** (exponent % 2)), exponent // 2)


def _integrate_squared_difference(first: NDArray[np.float64], second: NDArray[np.float64]) -> float:
    """Integrate the squared difference of both distribution functions.

    All terms are positive, so nothing cancels.

    Parameters
    ----------
    first, second : numpy.ndarray
        Finite one-dimensional samples.

    Returns
    -------
    float
        Half of the squared energy distance.
    """
    pooled = np.concatenate((first, second))
    steps = np.concatenate((np.full(len(first), len(second)), np.full(len(second), -len(first))))
    order = np.argsort(pooled, kind="stable")
    # Integers keep the difference exact; it is 0 where the functions agree.
    differences = np.cumsum(steps[order])[:-1] / (len(first) * len(second))
    return float(np.sum(np.square(differences) * np.diff(pooled[order])))


def _average_distance(first: NDArray[np.float64], second: NDArray[np.float64]) -> float:
    """Average the distances of all pairs in blocks of rows.

    Parameters
    ----------
    first, second : numpy.ndarray
        Finite tables with one observation per row and the same columns.

    Returns
    -------
    float
        Mean Euclidean distance between a row of each table.
    """
    rows = max(_BLOCK_SIZE // second.size, 1)
    total = sum(
        float(pairwise_distances(first[start : start + rows], second).sum())
        for start in range(0, len(first), rows)
    )
    return total / (len(first) * len(second))
