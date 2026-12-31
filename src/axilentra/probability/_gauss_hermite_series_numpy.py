"""Gauss-Hermite series of a density based on NumPy."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, scale_sample_and_points, to_sample_and_points

# The Hermite functions of every feasible degree are 0 in double precision long before
# a point is this many standard deviations away.
_FARTHEST = 1e6
# Size at which the recursion moves a factor to the logarithm of the scale.
_LARGE = 1e100


def gauss_hermite_series(values: ArrayLike, points: ArrayLike, degree: int) -> NDArray[np.float64]:
    """Estimate a density by a sum of Hermite functions.

    Parameters
    ----------
    values : array_like
        One-dimensional sample.
    points : array_like
        One-dimensional points.
    degree : int
        Largest degree of the Hermite functions, at least 0.

    Returns
    -------
    numpy.ndarray
        Value of the series at each point.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If a number is not finite, the shapes do not match, or all values are equal.
    OverflowError
        If a density or an intermediate result exceeds double precision.
    """
    sample, targets = to_sample_and_points(values, points)
    check_finite(sample)
    check_finite(targets, "points")
    deviations, positions, scale = scale_sample_and_points(sample, targets)
    spread = math.sqrt(np.square(deviations).mean())
    if spread == 0:
        raise ValueError("values must contain at least two different numbers")
    count = len(sample)
    with np.errstate(all="ignore"):
        # One array for the sample and the points, so that one recursion serves both.
        standardized = np.clip(
            np.concatenate((deviations, positions)).ravel() / spread, -_FARTHEST, _FARTHEST
        )
        # The exponential factor of the functions stays separate. It would underflow
        # where functions of a high degree are still large.
        logarithms = -np.square(standardized) / 2
        factors = np.exp(logarithms)
        previous = np.zeros_like(standardized)
        current = np.full_like(standardized, math.pi**-0.25)
        total = np.zeros(len(targets))
        for number in range(degree + 1):
            if number > 0:
                previous, current = (
                    current,
                    math.sqrt(2 / number) * standardized * current
                    - math.sqrt((number - 1) / number) * previous,
                )
                large = np.abs(current) > _LARGE
                if large.any():
                    current[large] /= _LARGE
                    previous[large] /= _LARGE
                    logarithms[large] += math.log(_LARGE)
                    factors[large] = np.exp(logarithms[large])
            functions = current * factors
            total += functions[:count].mean() * functions[count:]
        result: NDArray[np.float64] = total / spread / scale[0, 0]
    if not np.isfinite(result).all():
        raise OverflowError("a density exceeds the range of double precision")
    return result
