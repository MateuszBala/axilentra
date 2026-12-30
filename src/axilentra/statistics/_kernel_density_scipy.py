"""Kernel density estimation based on SciPy."""

from __future__ import annotations

import numpy as np
import scipy.stats
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    check_finite,
    scale_deviations,
    sum_real_array,
    to_observations,
    to_real_array,
)

# The density is 0 in double precision long before a point is this far away.
_FARTHEST = 1e100
# Smallest singular value of the standardized data, relative to the largest one.
# Rounding errors of the density are about 1e-16 divided by this ratio.
_SMALLEST_SINGULAR_VALUE = 1e-10


def kernel_density(
    values: ArrayLike, points: ArrayLike, bandwidth_factor: float | None = None
) -> NDArray[np.float64]:
    """Evaluate `scipy.stats.gaussian_kde` for whitened data.

    A linear map of the variables only divides the estimate by a factor, but the
    calculation in SciPy is inaccurate for strongly related variables and fails
    for very large or small values.

    Parameters
    ----------
    values : array_like
        One-dimensional sample, or table with one observation per row.
    points : array_like
        Points of the same kind.
    bandwidth_factor : float or None, default None
        Positive ratio of the standard deviations of the kernel and the data;
        ``None`` uses Scott's rule.

    Returns
    -------
    numpy.ndarray
        Density at each point.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the shapes do not match, a value is not finite, or the values do not
        vary in every direction.
    OverflowError
        If a density or an intermediate result exceeds double precision.
    """
    sample = np.asarray(to_real_array(values), dtype=np.float64)
    targets = np.asarray(to_real_array(points), dtype=np.float64)
    if targets.ndim != sample.ndim:
        raise ValueError(f"points must have {sample.ndim} dimensions, like the values")
    if sample.ndim == 1:
        sample, targets = sample[:, np.newaxis], targets[:, np.newaxis]
    sample = to_observations(sample)
    if targets.shape[1] != sample.shape[1]:
        raise ValueError(f"points must have {sample.shape[1]} columns, like the values")
    check_finite(sample)
    check_finite(targets, "points")

    _, scale = scale_deviations(sample, axis=0)
    mean = sum_real_array(sample, axis=0) / len(sample)
    deviations = (sample - mean) / np.where(scale == 0, 1.0, scale)
    # Remove the rounding error of the mean, here and from the points below. For
    # equal values, the deviations become exactly 0.
    shift = deviations.mean(axis=0)
    deviations -= shift
    if len(sample) <= sample.shape[1] or not deviations.any(axis=0).all():
        raise _without_spread()
    # Combinations of the variables that are uncorrelated and have the variance 1.
    # SciPy factorizes the covariance matrix, which loses twice as many digits as
    # this decomposition of the data if the variables are strongly related.
    _, lengths, directions = np.linalg.svd(deviations, full_matrices=False)
    if lengths[-1] <= _SMALLEST_SINGULAR_VALUE * lengths[0]:
        raise _without_spread()
    lengths = lengths / np.sqrt(len(sample) - 1)
    transform = directions.T / lengths
    with np.errstate(all="ignore"):
        distances = np.clip((targets - mean) / scale - shift, -_FARTHEST, _FARTHEST)
        try:
            estimate = scipy.stats.gaussian_kde(
                (deviations @ transform).T, bw_method=bandwidth_factor
            )
        except OverflowError:
            raise OverflowError(
                "bandwidth_factor is too large: its square exceeds double precision"
            ) from None
        # Divide by the volume of the transformation. Separate exponents avoid an
        # overflow of the product.
        mantissas, exponents = np.frexp(np.concatenate((scale.ravel(), lengths)))
        result: NDArray[np.float64] = np.ldexp(
            estimate((distances @ transform).T) / mantissas.prod(), -int(exponents.sum())
        )
    if not np.isfinite(result).all():
        raise OverflowError("a density exceeds the range of double precision")
    return result


def _without_spread() -> ValueError:
    """Create the error for data whose covariance matrix has no inverse.

    Returns
    -------
    ValueError
        The error to raise.
    """
    return ValueError(
        "values must vary in every direction: a variable is constant or depends "
        "linearly on others, or there are too few observations"
    )
