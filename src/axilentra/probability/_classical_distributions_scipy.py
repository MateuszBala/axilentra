"""Distributions with simple formulas, based on the functions of SciPy."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy import special, stats

from axilentra.errors import ConvergenceError, UnsupportedCapabilityError
from axilentra.probability._distribution_backends import WHOLE_LINE, run_standard

# For fewer degrees of freedom, many quantiles exceed the range of double precision.
_FEWEST_DEGREES_OF_FREEDOM = 0.1
# SciPy squares the points, so it gives 0 beyond 1e154, also where the result is not negligible.
_FAR = 1e150
# For larger shapes, SciPy loses digits close to the center, because x**shape becomes 0.
_LARGEST_SHAPE = 20.0


def _evaluate_scipy(
    family: Any, quantity: str, values: NDArray[np.float64], shape: tuple[float, ...]
) -> NDArray[np.float64]:
    """Call the function of a SciPy distribution for a quantity.

    Parameters
    ----------
    family : scipy.stats.rv_continuous
        Distribution of SciPy.
    quantity : {"density", "cumulative", "quantile"}
        What to compute.
    values : numpy.ndarray
        Standardized points, or probabilities.
    shape : tuple of float
        Shape parameters in the order of SciPy.

    Returns
    -------
    numpy.ndarray
        One result per value.
    """
    function = {"density": family.pdf, "cumulative": family.cdf, "quantile": family.ppf}[quantity]
    with np.errstate(all="ignore"):
        return np.asarray(function(values, *shape), dtype=np.float64)


def _evaluate_t(
    quantity: str, points: NDArray[np.float64], degrees_of_freedom: float
) -> NDArray[np.float64]:
    """Compute the density or the cumulative probability of Student's t-distribution.

    Far from the center, both tails are powers of the distance, so the result follows from the
    one at a closer point.

    Parameters
    ----------
    quantity : {"density", "cumulative"}
        What to compute.
    points : numpy.ndarray
        Standardized points.
    degrees_of_freedom : float
        Degrees of freedom.

    Returns
    -------
    numpy.ndarray
        One result per point.
    """
    near = np.clip(points, -_FAR, _FAR)
    result = _evaluate_scipy(stats.t, quantity, near, (degrees_of_freedom,))
    far = np.abs(points) > _FAR
    if quantity == "cumulative":
        far &= points < 0  # on the other side, the result is 1
    power = degrees_of_freedom + (quantity == "density")
    with np.errstate(under="ignore"):
        result[far] *= (_FAR / np.abs(points[far])) ** power
    return result


def _find_t_quantile(
    levels: NDArray[np.float64], degrees_of_freedom: float, probabilities: NDArray[np.float64]
) -> NDArray[np.float64]:
    """Compute a quantile of Student's t-distribution and check it.

    SciPy returns wrong numbers without a warning for some very small probabilities, so the
    cumulative probability of each quantile is compared with the given level.

    Parameters
    ----------
    levels : numpy.ndarray
        Probabilities of the t-distribution.
    degrees_of_freedom : float
        Degrees of freedom.
    probabilities : numpy.ndarray
        Probabilities given by the caller, for the error message.

    Returns
    -------
    numpy.ndarray
        Quantiles.

    Raises
    ------
    axilentra.errors.ConvergenceError
        If a quantile does not belong to its probability.
    """
    quantiles = _evaluate_scipy(stats.t, "quantile", levels, (degrees_of_freedom,))
    smaller = np.minimum(levels, 1 - levels)
    tails = _evaluate_t("cumulative", -np.abs(quantiles), degrees_of_freedom)
    # Close to the median, SciPy has errors of about 1e-8 for 4 and 6 degrees of freedom.
    limits = np.where(smaller < 0.4, 1e-9, 1e-6)
    wrong = ~(np.abs(tails - smaller) <= limits * smaller)
    if wrong.any():
        raise ConvergenceError(
            f"SciPy cannot compute the quantile for the probability {probabilities[wrong][0]}"
        )
    return quantiles


def _standard_student_t(
    quantity: str, values: NDArray[np.float64], degrees_of_freedom: float
) -> Any:
    """Evaluate Student's t-distribution with the location 0 and the scale 1.

    Parameters
    ----------
    quantity : {"density", "cumulative", "quantile", "support"}
        What to compute.
    values : numpy.ndarray
        Points or probabilities.
    degrees_of_freedom : float
        Degrees of freedom.

    Returns
    -------
    numpy.ndarray or tuple of float
        One result per value, or both ends.

    Raises
    ------
    axilentra.errors.UnsupportedCapabilityError
        If SciPy is not accurate for these degrees of freedom.
    """
    if degrees_of_freedom < _FEWEST_DEGREES_OF_FREEDOM:
        raise UnsupportedCapabilityError(
            f"the backend 'scipy' needs degrees_of_freedom of at least "
            f"{_FEWEST_DEGREES_OF_FREEDOM}, not {degrees_of_freedom}"
        )
    if quantity == "support":
        return WHOLE_LINE
    if quantity == "quantile":
        return _find_t_quantile(values, degrees_of_freedom, values)
    return _evaluate_t(quantity, values, degrees_of_freedom)


def _standard_skewed_student_t(
    quantity: str, values: NDArray[np.float64], degrees_of_freedom: float, skew: float
) -> Any:
    """Evaluate the skewed t-distribution of Hansen with the mean 0 and the variance 1.

    Each side of the peak is one half of Student's t-distribution, stretched by ``1 - skew``
    on the left and by ``1 + skew`` on the right.

    Parameters
    ----------
    quantity : {"density", "cumulative", "quantile", "support"}
        What to compute.
    values : numpy.ndarray
        Points or probabilities.
    degrees_of_freedom : float
        Degrees of freedom.
    skew : float
        Skewness parameter.

    Returns
    -------
    numpy.ndarray or tuple of float
        One result per value, or both ends.
    """
    if quantity == "support":
        return WHOLE_LINE
    variance = degrees_of_freedom - 2
    peak = special.poch(0.5 * degrees_of_freedom, 0.5) / (np.sqrt(np.pi) * np.sqrt(variance))
    shift = 4 * skew * peak * (variance / (degrees_of_freedom - 1))
    stretch = np.sqrt(1 + 3 * skew**2 - shift**2)
    unit = np.sqrt(variance / degrees_of_freedom)
    if quantity == "quantile":
        left = values < (1 - skew) / 2
        side = np.where(left, 1 - skew, 1 + skew)
        levels = np.minimum(np.where(left, values, 1 - values) / side, 0.5)
        distances = side * _find_t_quantile(levels, degrees_of_freedom, values)
        return (np.where(left, 1, -1) * unit * distances - shift) / stretch
    with np.errstate(over="ignore", under="ignore"):
        points = stretch * values + shift
        if quantity == "density":
            side = np.where(points < 0, 1 - skew, 1 + skew)
            density = _evaluate_t("density", points / (unit * side), degrees_of_freedom)
            return stretch / unit * density
        # Each side uses the smaller tail, which keeps its digits.
        left_tail = _evaluate_t(
            "cumulative", np.minimum(points, 0) / (unit * (1 - skew)), degrees_of_freedom
        )
        right_tail = _evaluate_t(
            "cumulative", -np.maximum(points, 0) / (unit * (1 + skew)), degrees_of_freedom
        )
        return np.where(points < 0, (1 - skew) * left_tail, 1 - (1 + skew) * right_tail)


def _standard_generalized_error(quantity: str, values: NDArray[np.float64], shape: float) -> Any:
    """Evaluate the generalized error distribution with the location 0 and the scale 1.

    Parameters
    ----------
    quantity : {"density", "cumulative", "quantile", "support"}
        What to compute.
    values : numpy.ndarray
        Points or probabilities.
    shape : float
        Shape parameter.

    Returns
    -------
    numpy.ndarray or tuple of float
        One result per value, or both ends.

    Raises
    ------
    axilentra.errors.UnsupportedCapabilityError
        If SciPy is not accurate for this shape.
    """
    if shape > _LARGEST_SHAPE:
        raise UnsupportedCapabilityError(
            f"the backend 'scipy' supports shape up to {_LARGEST_SHAPE:g}, not {shape}. For "
            "such a shape, the distribution is nearly uniform from -1 to 1"
        )
    if quantity == "support":
        return WHOLE_LINE
    return _evaluate_scipy(stats.gennorm, quantity, values, (shape,))


def _standard_johnson_su(
    quantity: str, values: NDArray[np.float64], skew: float, tail: float
) -> Any:
    """Evaluate the Johnson SU distribution with the location 0 and the scale 1.

    Parameters
    ----------
    quantity : {"density", "cumulative", "quantile", "support"}
        What to compute.
    values : numpy.ndarray
        Points or probabilities.
    skew : float
        Skewness parameter.
    tail : float
        Tail parameter.

    Returns
    -------
    numpy.ndarray or tuple of float
        One result per value, or both ends.
    """
    if quantity == "support":
        return WHOLE_LINE
    result = _evaluate_scipy(stats.johnsonsu, quantity, values, (skew, tail))
    if quantity == "density":
        # The square of such a point exceeds double precision. Here, sqrt(1 + x**2) is |x|.
        far = np.abs(values) > _FAR
        with np.errstate(under="ignore", over="ignore"):
            normal = skew + tail * np.arcsinh(values[far])
            factor = np.exp(-(normal**2) / 2) / np.sqrt(2 * np.pi)
            result[far] = factor * (tail / np.abs(values[far]))
    return result


def student_t_distribution(
    quantity: str, values: NDArray[np.float64] | None, parameters: Mapping[str, float]
) -> Any:
    """Evaluate Student's t-distribution.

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
    """
    return run_standard(_standard_student_t, quantity, values, parameters)


def skewed_student_t_distribution(
    quantity: str, values: NDArray[np.float64] | None, parameters: Mapping[str, float]
) -> Any:
    """Evaluate the skewed t-distribution of Hansen.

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
    """
    return run_standard(_standard_skewed_student_t, quantity, values, parameters)


def generalized_error_distribution(
    quantity: str, values: NDArray[np.float64] | None, parameters: Mapping[str, float]
) -> Any:
    """Evaluate the generalized error distribution.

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
    """
    return run_standard(_standard_generalized_error, quantity, values, parameters)


def johnson_su_distribution(
    quantity: str, values: NDArray[np.float64] | None, parameters: Mapping[str, float]
) -> Any:
    """Evaluate the Johnson SU distribution.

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
    """
    return run_standard(_standard_johnson_su, quantity, values, parameters)
