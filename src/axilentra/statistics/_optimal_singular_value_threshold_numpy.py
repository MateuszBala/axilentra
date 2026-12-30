"""Optimal threshold for singular values based on NumPy."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, check_overflow, scale_to_unit, to_observations
from axilentra.errors import ConvergenceError

# Gauss-Legendre quadrature. The integrand is smooth, so 40 nodes give full precision.
_NODES, _WEIGHTS = np.polynomial.legendre.leggauss(40)
# Newton's method needs at most 5 steps for every ratio.
_STEPS = 20


def optimal_singular_value_threshold(values: ArrayLike, noise_level: float | None) -> float:
    """Compute the threshold of Gavish and Donoho.

    Parameters
    ----------
    values : array_like
        Matrix of finite real numbers.
    noise_level : float or None
        Positive standard deviation of the noise, or ``None`` to estimate it.

    Returns
    -------
    float
        Threshold in the units of the data.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the input is not a matrix with values, a value is not finite, or the noise
        cannot be estimated.
    OverflowError
        If the threshold exceeds the range of double precision.
    ConvergenceError
        If the singular value decomposition does not converge.
    """
    matrix = to_observations(values)
    check_finite(matrix)
    smaller, larger = sorted(matrix.shape)
    ratio = smaller / larger
    root = math.sqrt(ratio * ratio + 14 * ratio + 1)
    coefficient = math.sqrt((4 * (ratio + 1) + 2 * root) / 3)
    if noise_level is not None:
        threshold = coefficient * math.sqrt(larger) * noise_level
    else:
        scaled, exponent = scale_to_unit(matrix)
        try:
            sizes = np.linalg.svd(scaled, compute_uv=False)
        except np.linalg.LinAlgError as error:
            raise ConvergenceError("the singular value decomposition did not converge") from error
        with np.errstate(all="ignore"):
            threshold = np.ldexp(coefficient * estimate_noise_unit(sizes, larger), exponent).item()
    check_overflow(threshold, matrix)
    return threshold


def estimate_noise_unit(singular_values: NDArray[np.float64], larger: int) -> float:
    """Estimate the noise from the median of the singular values.

    Parameters
    ----------
    singular_values : numpy.ndarray
        All singular values of a matrix.
    larger : int
        Larger one of the numbers of rows and columns.

    Returns
    -------
    float
        Standard deviation of the noise times the square root of ``larger``.

    Raises
    ------
    ValueError
        If there is only one singular value.
    """
    if len(singular_values) == 1:
        raise ValueError(
            "the noise cannot be estimated from one row or one column; give noise_level"
        )
    median = _find_median_of_noise(len(singular_values) / larger)
    return float(np.median(singular_values)) / math.sqrt(median)


def _find_median_of_noise(ratio: float) -> float:
    """Compute the median of the Marchenko-Pastur distribution.

    It is the limit of the median of the squared singular values of pure noise, divided
    by the larger number of rows or columns. The substitution
    ``t = 1 + ratio + 2 * sqrt(ratio) * cos(angle)`` removes the infinite slopes of the
    density at both ends.

    Parameters
    ----------
    ratio : float
        Smaller one of the numbers of rows and columns divided by the larger one.

    Returns
    -------
    float
        Median for noise with the standard deviation 1.
    """
    root = math.sqrt(ratio)

    def compute_density(angle: NDArray[np.float64]) -> NDArray[np.float64]:
        """Return the density after the substitution, without constant factors.

        Parameters
        ----------
        angle : numpy.ndarray
            Angles from 0 to pi.

        Returns
        -------
        numpy.ndarray
            Values of the density, in the shape of ``angle``.
        """
        density: NDArray[np.float64] = np.sin(angle) ** 2 / (1 + ratio + 2 * root * np.cos(angle))
        return density

    angle = math.pi / 2 + 2 * root / 3
    for _ in range(_STEPS):
        # The integral from 0 to pi is pi / 2, so its half is pi / 4.
        half = angle / 2
        integral = half * float(_WEIGHTS @ compute_density(half * (_NODES + 1)))
        step = (integral - math.pi / 4) / compute_density(np.array(angle)).item()
        angle -= step
        if abs(step) < 1e-15 * angle:
            break
    return 1 + ratio + 2 * root * math.cos(angle)
