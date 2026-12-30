"""Kernel mean embedding based on NumPy."""

from __future__ import annotations

from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import to_sample_and_points

# Number of differences computed at once. It limits the memory to a few MiB.
_BLOCK_SIZE = 2**17


def kernel_mean_embedding(
    values: ArrayLike,
    points: ArrayLike,
    bandwidth: float,
    kernel: Literal["gaussian", "laplacian"] = "gaussian",
) -> NDArray[np.float64]:
    """Average the kernel in blocks of points.

    Parameters
    ----------
    values : array_like
        One-dimensional sample, or table with one observation per row.
    points : array_like
        Points of the same kind.
    bandwidth : float
        Positive finite width of the kernel.
    kernel : {"gaussian", "laplacian"}, default "gaussian"
        Kernel to average.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with one result per point.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no observations or the shapes do not match.
    """
    sample, targets = to_sample_and_points(values, points)
    result = np.full(len(targets), np.nan)
    if not np.isfinite(sample).all():
        return result
    rows = max(_BLOCK_SIZE // sample.size, 1)
    for start in range(0, len(targets), rows):
        block = targets[start : start + rows, np.newaxis, :]
        # An overflow of the exponent correctly gives 0.
        with np.errstate(all="ignore"):
            differences = block - sample
            ratios = differences / bandwidth
            large = np.isinf(differences)
            if large.any():
                # Halves of all numbers would lose the last bit of the smallest ones.
                ratios = np.where(large, (block / 2 - sample / 2) / bandwidth * 2, ratios)
            if kernel == "gaussian":
                # Unlike `einsum`, `sum` adds in pairs, which limits the rounding error.
                exponents = np.square(ratios).sum(axis=2) / 2
            else:
                exponents = np.abs(ratios).sum(axis=2)
            result[start : start + rows] = np.exp(-exponents).mean(axis=1)
    # An infinite coordinate would give 0.
    result[~np.isfinite(targets).all(axis=1)] = np.nan
    return result
