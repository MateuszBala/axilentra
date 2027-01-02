"""Stable distribution based on SciPy.

SciPy returns wrong numbers without a warning for some ordinary parameters. This backend
returns the numbers of SciPy, and raises an error only if a number is certainly wrong.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy import stats

from axilentra.errors import ConvergenceError, UnsupportedCapabilityError
from axilentra.probability._distribution_backends import PointError
from axilentra.probability._stable_distribution_tools import find_end, find_tangent, run_stable

# A cumulative probability this close to 0 or 1 is wrong if the tail is certainly larger.
_SMALLEST_TAIL = 1e-9
# Largest relative difference between a probability and that of its quantile.
_LARGEST_MISMATCH = 1e-6
_ROUNDING_ERROR = 1e-14
_ADVICE = "; use the backend 'numpy' instead"
# SciPy replaces a stability that differs from 1 by less than 0.005 by 1. Up to this
# difference, it also returns many wrong numbers.
_SMALLEST_DISTANCE = 0.007


def _call_scipy(
    name: str,
    values: NDArray[np.float64],
    stability: float,
    skew: float,
    *,
    check: bool = True,
) -> NDArray[np.float64]:
    """Call a function of `scipy.stats.levy_stable` in the form S0.

    Parameters
    ----------
    name : {"pdf", "cdf", "ppf"}
        Name of the function.
    values : numpy.ndarray
        Points or probabilities.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.
    check : bool, default True
        Whether to raise an error if a result is not finite.

    Returns
    -------
    numpy.ndarray
        One result per value.

    Raises
    ------
    axilentra.errors.ConvergenceError
        If SciPy fails or returns a number that is not finite.
    """
    # This is a new object, so the setting changes nothing for other users of SciPy.
    distribution = stats.levy_stable(stability, skew)
    distribution.parameterization = "S0"
    try:
        with np.errstate(all="ignore"):
            result = np.asarray(getattr(distribution, name)(values), dtype=np.float64)
    except (ValueError, RuntimeError) as error:
        raise ConvergenceError(
            f"SciPy failed for the stability {stability} and the skew {skew}{_ADVICE}"
        ) from error
    result = result.reshape(values.shape)
    wrong = ~np.isfinite(result)
    if check and wrong.any():
        message = "SciPy returned no finite number for the "
        if name == "ppf":
            raise ConvergenceError(f"{message}probability {values[wrong][0]}{_ADVICE}")
        raise PointError(f"{message}point {{point}}{_ADVICE}", values[wrong][0])
    return result


def _find_density(
    points: NDArray[np.float64], stability: float, skew: float, *, check: bool = True
) -> NDArray[np.float64]:
    """Compute the density.

    Parameters
    ----------
    points : numpy.ndarray
        Standardized points.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.
    check : bool, default True
        Whether to raise an error if SciPy returns no finite number.

    Returns
    -------
    numpy.ndarray
        Density at each point.
    """
    result = np.zeros(points.shape)
    inside = np.full(points.shape, True)
    if stability < 1 and abs(skew) == 1:
        inside = skew * (points - find_end(stability, skew)) > 0
    if inside.any():
        density = _call_scipy("pdf", points[inside], stability, skew, check=check)
        result[inside] = np.maximum(density, 0)
    return result


def _bound_tail(
    points: NDArray[np.float64], sides: NDArray[np.float64], stability: float, skew: float
) -> NDArray[np.float64]:
    """Find a number that the probability beyond a point certainly exceeds.

    The density has only one peak. So within a range, it is never smaller than at the lower
    one of both ends of this range.

    Parameters
    ----------
    points : numpy.ndarray
        Standardized points.
    sides : numpy.ndarray
        Direction of each tail, 1 or -1.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.

    Returns
    -------
    numpy.ndarray
        Lower limit of each probability, or ``NaN`` if SciPy returned no density.
    """
    center = 0.0 if stability == 1 else -skew * find_tangent(stability)
    lengths = np.maximum(np.abs(points - center), 1)
    near = _find_density(points, stability, skew, check=False)
    far = _find_density(points + sides * lengths, stability, skew, check=False)
    return np.asarray(lengths * np.minimum(near, far), dtype=np.float64)


def _find_cumulative(
    points: NDArray[np.float64], stability: float, skew: float
) -> NDArray[np.float64]:
    """Compute the cumulative probability.

    Parameters
    ----------
    points : numpy.ndarray
        Standardized points.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.

    Returns
    -------
    numpy.ndarray
        Probability of a value up to each point.

    Raises
    ------
    axilentra.errors.ConvergenceError
        If SciPy lost the probability of a tail.
    """
    inside = np.full(points.shape, True)
    result = np.zeros(points.shape)
    if stability < 1 and abs(skew) == 1:
        inside = skew * (points - find_end(stability, skew)) > 0
        result[~inside] = 0 if skew == 1 else 1
    if inside.any():
        result[inside] = np.clip(_call_scipy("cdf", points[inside], stability, skew), 0, 1)
    suspicious = inside & (np.minimum(result, 1 - result) < _SMALLEST_TAIL)
    if suspicious.any():
        sides = np.where(result[suspicious] < 0.5, -1.0, 1.0)
        bounds = _bound_tail(points[suspicious], sides, stability, skew)
        lost = ~(bounds <= _SMALLEST_TAIL)
        if lost.any():
            raise PointError(
                f"SciPy lost the probability of the tail at the point {{point}}{_ADVICE}",
                points[suspicious][lost][0],
            )
    return result


def _find_quantile(
    probabilities: NDArray[np.float64], stability: float, skew: float
) -> NDArray[np.float64]:
    """Compute the quantiles and compare them with the cumulative probability.

    Parameters
    ----------
    probabilities : numpy.ndarray
        Probabilities between 0 and 1.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.

    Returns
    -------
    numpy.ndarray
        Quantile of each probability.

    Raises
    ------
    axilentra.errors.ConvergenceError
        If a quantile does not belong to its probability.
    """
    quantiles = _call_scipy("ppf", probabilities, stability, skew)
    smaller = np.minimum(probabilities, 1 - probabilities)
    found = _call_scipy("cdf", quantiles, stability, skew, check=False)
    differences = np.abs(found - probabilities)
    wrong = ~(differences <= _LARGEST_MISMATCH * smaller + _ROUNDING_ERROR)
    # The cumulative probability itself can be wrong, so the density must also fit.
    sides = np.where(probabilities < 0.5, -1.0, 1.0)
    wrong |= ~(_bound_tail(quantiles, sides, stability, skew) <= smaller + _ROUNDING_ERROR)
    if wrong.any():
        raise ConvergenceError(
            f"SciPy found no quantile for the probability {probabilities[wrong][0]}{_ADVICE}"
        )
    return quantiles


def _evaluate_standard(
    quantity: str, values: NDArray[np.float64], stability: float, skew: float
) -> NDArray[np.float64]:
    """Evaluate the form S0 with the location 0 and the scale 1.

    Parameters
    ----------
    quantity : {"density", "cumulative", "quantile"}
        What to compute.
    values : numpy.ndarray
        Points or probabilities.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.

    Returns
    -------
    numpy.ndarray
        One result per value.
    """
    functions = {
        "density": _find_density,
        "cumulative": _find_cumulative,
        "quantile": _find_quantile,
    }
    return functions[quantity](values, stability, skew)


def stable_distribution(
    quantity: str, values: NDArray[np.float64] | None, parameters: Mapping[str, Any]
) -> Any:
    """Evaluate a stable distribution with `scipy.stats.levy_stable`.

    Parameters
    ----------
    quantity : {"density", "cumulative", "quantile", "support"}
        What to compute.
    values : numpy.ndarray or None
        Points, probabilities, or ``None`` for the support.
    parameters : mapping
        Parameters of the distribution.

    Returns
    -------
    numpy.ndarray or tuple of float
        One result per value, or both ends.

    Raises
    ------
    axilentra.errors.UnsupportedCapabilityError
        If SciPy usually fails for this stability.
    """
    if 0 < abs(parameters["stability"] - 1) < _SMALLEST_DISTANCE:
        raise UnsupportedCapabilityError(
            "the backend 'scipy' does not support a stability that differs from 1 by less than "
            f"{_SMALLEST_DISTANCE}, such as {parameters['stability']}{_ADVICE}"
        )
    return run_stable(_evaluate_standard, quantity, values, parameters)
