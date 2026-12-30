"""Comparisons of the distributions of two samples based on NumPy."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    compare_distribution_functions,
    integrate_squared_difference,
    to_sample,
)


def kolmogorov_smirnov_distance(x: ArrayLike, y: ArrayLike) -> float:
    """Divide the largest integer difference once.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of real numbers.

    Returns
    -------
    float
        Distance; ``NaN`` if a value is ``NaN``.
    """
    first, second = _to_values(x, "x"), _to_values(y, "y")
    if np.isnan(first).any() or np.isnan(second).any():
        return math.nan
    _, _, differences, _ = compare_distribution_functions(first, second)
    return int(np.abs(differences).max()) / (len(first) * len(second))


def cramer_distance(x: ArrayLike, y: ArrayLike) -> float:
    """Integrate the squared difference and take the root.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of real numbers.

    Returns
    -------
    float
        Distance; ``NaN`` if a value is not finite.
    """
    first, second = _to_values(x, "x"), _to_values(y, "y")
    if not (np.isfinite(first).all() and np.isfinite(second).all()):
        return math.nan
    integral, exponent = integrate_squared_difference(first, second)
    # Keep the exponent even, because the root halves it.
    return math.ldexp(math.sqrt(integral * 2 ** (exponent % 2)), exponent // 2)


def cramer_von_mises_criterion(x: ArrayLike, y: ArrayLike) -> float:
    """Average the squared difference over all values.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of real numbers.

    Returns
    -------
    float
        Criterion; ``NaN`` if a value is ``NaN``.
    """
    first, second = _to_values(x, "x"), _to_values(y, "y")
    if np.isnan(first).any() or np.isnan(second).any():
        return math.nan
    n, m = len(first), len(second)
    _, counts, differences, _ = compare_distribution_functions(first, second)
    total = float(np.sum(counts * np.square(differences / (n * m))))
    return total * (n / (n + m)) * (m / (n + m))


def anderson_darling_criterion(x: ArrayLike, y: ArrayLike) -> float:
    """Average the squared difference with larger weights for the tails.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of real numbers.

    Returns
    -------
    float
        Criterion; ``NaN`` if a value is ``NaN``.
    """
    first, second = _to_values(x, "x"), _to_values(y, "y")
    if np.isnan(first).any() or np.isnan(second).any():
        return math.nan
    n, m = len(first), len(second)
    # At the largest value, both functions are 1, and the term is defined as 0.
    _, counts, differences, below = (
        part[:-1] for part in compare_distribution_functions(first, second)
    )
    weights = (below / n) * ((n + m - below) / m)
    return float(np.sum(counts * np.square(differences / (n * m)) / weights))


def levy_distance(x: ArrayLike, y: ArrayLike) -> float:
    """Take the larger one of the shifts in both directions.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of real numbers.

    Returns
    -------
    float
        Distance; ``NaN`` if a value is not finite.
    """
    first, second = _to_values(x, "x"), _to_values(y, "y")
    if not (np.isfinite(first).all() and np.isfinite(second).all()):
        return math.nan
    return max(_shift_above(first, second), _shift_above(second, first))


def _shift_above(first: NDArray[np.float64], second: NDArray[np.float64]) -> float:
    """Find the smallest h with F(t) <= G(t + h) + h for every t.

    Only the values x_i of the first sample matter. For each, the smallest h is the
    minimum over j of max(0, y_j - x_i, F_i - G_j), where y_j are the values of the
    second sample and G_j the shares up to them. The first difference grows with j
    and the second one falls, so the minimum is next to the place where they cross.
    The theory page proves this.

    Parameters
    ----------
    first, second : numpy.ndarray
        Finite one-dimensional samples with the distribution functions F and G.

    Returns
    -------
    float
        Smallest shift, between 0 and 1.
    """
    x, x_counts = np.unique(first, return_counts=True)
    y, y_counts = np.unique(second, return_counts=True)
    size = len(first) * len(second)
    # Integer shares, times the product of the sizes.
    x_shares = len(second) * np.cumsum(x_counts)
    y_shares = len(first) * np.concatenate(([0], np.cumsum(y_counts)))
    y = np.concatenate(([-np.inf], y, [np.inf]))
    # Search the index for all values of the first sample at once: `low` is before
    # the crossing and `high` is not.
    low = np.zeros(len(x), dtype=np.intp)
    high = np.full(len(x), len(y) - 1)
    with np.errstate(over="ignore"):
        while np.any(high - low > 1):
            middle = (low + high) // 2
            crossed = y[middle] - x >= (x_shares - y_shares[middle]) / size
            high = np.where(crossed, middle, high)
            low = np.where(crossed, low, middle)
        shifts = y[high] - x
    shares = (x_shares - y_shares[low]) / size
    return float(np.maximum(np.minimum(shifts, shares), 0).max())


def _to_values(values: ArrayLike, name: str) -> NDArray[np.float64]:
    """Convert a sample of one variable.

    Parameters
    ----------
    values : array_like
        One-dimensional real numbers.
    name : str
        Name of the parameter for error messages.

    Returns
    -------
    numpy.ndarray
        One-dimensional ``float64`` array with at least one value.
    """
    return to_sample(values, name)[:, 0]
