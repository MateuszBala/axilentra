"""Optimal shrinkage of singular values based on NumPy."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, check_overflow, scale_to_unit, to_observations
from axilentra.statistics._optimal_singular_value_threshold_numpy import estimate_noise_unit
from axilentra.statistics._singular_value_decomposition_numpy import singular_value_decomposition


def singular_value_shrinkage(values: ArrayLike, noise_level: float | None) -> NDArray[np.float64]:
    """Shrink singular values with the formula for the smallest squared error.

    Parameters
    ----------
    values : array_like
        Matrix of finite real numbers.
    noise_level : float or None
        Positive standard deviation of the noise, or ``None`` to estimate it.

    Returns
    -------
    numpy.ndarray
        ``float64`` matrix with the shape of ``values``.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the input is not a matrix with values, a value is not finite, or the noise
        cannot be estimated.
    OverflowError
        If a result exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the singular value decomposition does not converge.
    """
    matrix = to_observations(values)
    check_finite(matrix)
    smaller, larger = sorted(matrix.shape)
    scaled, exponent = scale_to_unit(matrix)
    parts = singular_value_decomposition(scaled)
    sizes = parts.singular_values
    with np.errstate(all="ignore"):
        if noise_level is None:
            unit = estimate_noise_unit(sizes, larger)
        else:
            # This can be infinite. Then the noise explains all data.
            unit = math.sqrt(larger) * np.ldexp(noise_level, -exponent).item()
        root = math.sqrt(smaller / larger)
        kept = int(np.count_nonzero(sizes > (1 + root) * unit))
        # Factors of (y^2 - ratio - 1)^2 - 4 ratio, which keep the digits near the limit.
        upper = (1 + root) * unit / sizes[:kept]
        lower = (1 - root) * unit / sizes[:kept]
        shrunk = sizes[:kept] * np.sqrt((1 - upper) * (1 + upper) * (1 - lower) * (1 + lower))
        left = parts.left_vectors[:, :kept] * shrunk
        result: NDArray[np.float64] = np.ldexp(left @ parts.right_vectors[:, :kept].T, exponent)
    check_overflow(result, matrix)
    return result
