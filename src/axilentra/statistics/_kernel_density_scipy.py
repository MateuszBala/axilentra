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


def kernel_density(
    values: ArrayLike, points: ArrayLike, bandwidth_factor: float | None = None
) -> NDArray[np.float64]:
    """Evaluate `scipy.stats.gaussian_kde` for standardized data.

    The estimate does not depend on the units of the variables, except for a
    factor, but the calculation in SciPy fails for very large or small values.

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

    deviations, scale = scale_deviations(sample, axis=0)
    if np.linalg.matrix_rank(deviations) < sample.shape[1]:
        raise ValueError(
            "values must vary in every direction: a variable is constant or depends "
            "linearly on others, or there are too few observations"
        )
    mean = sum_real_array(sample, axis=0) / len(sample)
    with np.errstate(all="ignore"):
        distances = np.clip((targets - mean) / scale, -_FARTHEST, _FARTHEST)
        estimate = scipy.stats.gaussian_kde(((sample - mean) / scale).T, bw_method=bandwidth_factor)
        result: NDArray[np.float64] = estimate(distances.T) / scale.prod()
    if not np.isfinite(result).all():
        raise OverflowError("a density exceeds the range of double precision")
    return result
