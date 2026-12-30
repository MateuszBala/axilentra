"""Empirical characteristic function based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import to_sample_and_points

# Number of products computed at once. It limits the memory to a few MiB.
_BLOCK_SIZE = 2**17


def empirical_characteristic_function(
    values: ArrayLike, points: ArrayLike
) -> NDArray[np.complex128]:
    """Average the cosines and sines of the phases in blocks of points.

    Parameters
    ----------
    values : array_like
        One-dimensional sample, or table with one observation per row.
    points : array_like
        Points of the same kind.

    Returns
    -------
    numpy.ndarray
        ``complex128`` array with one result per point.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no observations or the shapes do not match.
    OverflowError
        If the phase of finite numbers exceeds double precision.
    """
    sample, targets = to_sample_and_points(values, points)
    result = np.full(len(targets), complex(np.nan, np.nan))
    if not np.isfinite(sample).all():
        return result
    valid = np.isfinite(targets).all(axis=1)
    rows = max(_BLOCK_SIZE // len(sample), 1)
    for start in range(0, len(targets), rows):
        block = slice(start, start + rows)
        with np.errstate(all="ignore"):
            phases = targets[block] @ sample.T
            if not np.isfinite(phases[valid[block]]).all():
                raise OverflowError(
                    "the product of a point and a value exceeds the range of double precision"
                )
            result.real[block] = np.cos(phases).mean(axis=1)
            result.imag[block] = np.sin(phases).mean(axis=1)
    # The phases are NaN or infinite here. This does not rely on how BLAS treats them.
    result[~valid] = complex(np.nan, np.nan)
    return result
