"""Light tails of the stable distribution, with a small relative error.

One tail of a stable distribution can be much lighter than the other one. The usual inversion
of the characteristic function subtracts nearly equal numbers there. This module integrates
along the imaginary axis up to the point at which the integrand is smallest on this axis, the
saddle point, and then to the side. All functions use the form S0 with the location 0 and the
scale 1, and the upper tail.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from axilentra.probability._stable_distribution_tools import find_tangent

_NODES, _WEIGHTS = np.polynomial.legendre.leggauss(16)
# Numbers of parts with 16 nodes each, on the axis and to the side.
_AXIS_PARTS, _SIDE_PARTS = 48, 40
# The integrand is negligible after it fell by these factors, as logarithms.
_AXIS_FALL, _SIDE_FALL = 38.0, 45.0
# Angle of the path to the side for a stability below 1. The integrand falls faster there.
_TILT = 0.4
# A tail is light if the exponent at the saddle point is below this number.
_LARGEST_EXPONENT = -3.0
# Exponents below this number give 0 in double precision.
_SMALLEST_EXPONENT = -745.0
# Largest change of the phase on the axis.
_LARGEST_PHASE = 15.0
# Beyond this probability, the calculated number is not a tail.
_LARGEST_TAIL = 0.1


def find_sine(stability: float) -> float:
    """Compute the sine of pi / 2 times the stability.

    Parameters
    ----------
    stability : float
        Number from 0 to 2.

    Returns
    -------
    float
        Sine, with all digits also for a stability close to 2.
    """
    return float(np.sin(np.pi / 2 * min(stability, 2 - stability)))


def log_characteristic(
    z: NDArray[np.complex128], log_z: NDArray[np.complex128], stability: float, skew: float
) -> NDArray[np.complex128]:
    """Compute the logarithm of the characteristic function at complex points.

    Parameters
    ----------
    z : numpy.ndarray
        Points.
    log_z : numpy.ndarray
        Logarithms of the points.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.

    Returns
    -------
    numpy.ndarray
        Logarithm at each point. It changes smoothly at the stability 1.
    """
    if stability == 1:
        return np.asarray(-z - 2j * skew / np.pi * z * log_z)
    power = np.exp(stability * log_z)
    # The difference of the power and z, without subtracting nearly equal numbers.
    change = (stability - 1) * log_z
    close = np.abs(change) < 1
    difference = np.where(close, z * np.expm1(np.where(close, change, 0)), power - z)
    return np.asarray(-power + 1j * skew * find_tangent(stability) * difference)


def split_exponent(
    z: NDArray[np.complex128],
    log_z: NDArray[np.complex128],
    points: NDArray[np.float64],
    stability: float,
    skew: float,
) -> tuple[NDArray[np.complex128], NDArray[np.float64]]:
    """Split the exponent of the integrand into two parts that do not cancel.

    The exponent is ``first - 1j * moved * z``, with the results of this function.

    Parameters
    ----------
    z : numpy.ndarray
        Points on the path of the integral.
    log_z : numpy.ndarray
        Logarithms of these points.
    points : numpy.ndarray
        Standardized points of the distribution.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.

    Returns
    -------
    first : numpy.ndarray
        Part that does not depend on the points of the distribution.
    moved : numpy.ndarray
        Points of the distribution, moved for a small stability.
    """
    if stability < 0.5:
        # Close to the location of the form S1, the point and the tangent nearly cancel, and z
        # can be huge. So they are added before the multiplication.
        tangent = find_tangent(stability)
        return (1j * skew * tangent - 1) * np.exp(stability * log_z), points + skew * tangent
    return log_characteristic(z, log_z, stability, skew), points


def _find_exponent(
    z: NDArray[np.complex128], points: NDArray[np.float64], stability: float, skew: float
) -> NDArray[np.complex128]:
    """Compute the exponent of the integrand.

    Parameters
    ----------
    z : numpy.ndarray
        Points on the path of the integral.
    points : numpy.ndarray
        Standardized points of the distribution.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.

    Returns
    -------
    numpy.ndarray
        Exponent for each pair of points.
    """
    first, moved = split_exponent(z, np.log(z), points, stability, skew)
    return first - 1j * moved * z


def _find_saddle(points: NDArray[np.float64], stability: float, skew: float) -> NDArray[np.float64]:
    """Find the logarithm of the saddle point.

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
        Logarithm of the distance from 0, or ``NaN`` if there is no saddle point.
    """
    if stability == 1:
        if skew >= 0:
            return np.full(points.shape, np.nan)
        return np.asarray(-np.pi * points / (2 * skew) - 1)
    excess = stability - 1
    tangent = find_tangent(stability)
    cosine = -np.sin(np.pi / 2 * excess)
    drop = 2 * np.sin(np.pi / 2 * excess / 2) ** 2  # one minus the sine
    slope = stability * (skew * tangent * (1 - drop) - cosine)
    if slope == 0 or (slope > 0) != (stability > 1):
        return np.full(points.shape, np.nan)
    # The point plus the shift is the slope times the saddle point to the power of the
    # excess. This is the difference from the slope, without subtracting nearly equal numbers.
    rest = points + skew * tangent * (stability * drop - excess) + stability * cosine
    ratio = rest / slope
    return np.where(ratio > -1, np.log1p(ratio) / excess, np.nan)


def _find_saddle_exponent(
    points: NDArray[np.float64],
    log_saddle: NDArray[np.float64],
    stability: float,
    skew: float,
) -> NDArray[np.float64]:
    """Compute the real part of the exponent at the saddle point.

    Parameters
    ----------
    points : numpy.ndarray
        Standardized points.
    log_saddle : numpy.ndarray
        Logarithms of the saddle points.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.

    Returns
    -------
    numpy.ndarray
        Exponents: ``NaN`` without a saddle point, and minus infinity beyond double precision.
    """
    saddle = np.exp(log_saddle)
    usable = np.isfinite(saddle) & (saddle > 0)
    exponent = _find_exponent(-1j * np.where(usable, saddle, 1), points, stability, skew).real
    exponent = np.where(usable & ~np.isnan(exponent), exponent, -np.inf)
    exponent = np.where(saddle == 0, 0, exponent)
    return np.where(np.isnan(log_saddle), np.nan, exponent)


def _divide_range(
    low: NDArray[np.float64], high: NDArray[np.float64], parts: int
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Find the nodes and weights of an integral over equal parts of each range.

    Parameters
    ----------
    low : numpy.ndarray
        Lower ends.
    high : numpy.ndarray
        Upper ends.
    parts : int
        Number of parts.

    Returns
    -------
    nodes : numpy.ndarray
        Nodes with one row per range.
    weights : numpy.ndarray
        Weights with one row per range.
    """
    positions = ((np.arange(parts)[:, None] + (_NODES + 1) / 2) / parts).ravel()
    lengths = (high - low)[:, None]
    return low[:, None] + lengths * positions, lengths * np.tile(_WEIGHTS / 2 / parts, parts)


def _integrate_tail(
    points: NDArray[np.float64],
    log_saddle: NDArray[np.float64],
    stability: float,
    skew: float,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Integrate along the axis up to the saddle point, and then to the side.

    Parameters
    ----------
    points : numpy.ndarray
        Standardized points.
    log_saddle : numpy.ndarray
        Logarithms of the saddle points.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.

    Returns
    -------
    tail : numpy.ndarray
        Probability of a value above each point.
    density : numpy.ndarray
        Density at each point.
    """
    saddle, column = np.exp(log_saddle), points[:, None]
    bottom = _find_exponent(-1j * saddle, points, stability, skew).real
    tail, density = np.zeros(points.shape), np.zeros(points.shape)
    if skew > -1:  # otherwise, the integrand on the axis has no imaginary part
        start = log_saddle - _AXIS_FALL / stability - np.log1p(saddle * np.abs(points))
        log_s, weights = _divide_range(start, log_saddle, _AXIS_PARTS)
        s = np.exp(log_s)
        phase = (1 + skew) * find_sine(stability) * np.exp(stability * log_s)
        size = np.exp(_find_exponent(-1j * s, column, stability, skew).real)
        values = size * np.sin(phase) * weights
        tail, density = values.sum(axis=1), (values * s).sum(axis=1)
    # The width of the integrand beside the saddle point follows from its curvature.
    step = 1e-3 * saddle
    fall = bottom - _find_exponent(step - 1j * saddle, points, stability, skew).real
    width = (step / np.sqrt(2 * np.maximum(fall, 1e-300)))[:, None]
    tilt = np.exp(1j * _TILT) if stability < 1 else 1.0
    grid = np.arange(0.25, 40, 0.25)
    path = tilt * width * np.sinh(grid) - 1j * saddle[:, None]
    falls = bottom[:, None] - _find_exponent(path, column, stability, skew).real
    end = grid[np.argmax(falls > _SIDE_FALL, axis=1)]
    r, weights = _divide_range(np.zeros(points.shape), end, _SIDE_PARTS)
    z = tilt * width * np.sinh(r) - 1j * saddle[:, None]
    exponent = _find_exponent(z, column, stability, skew) - bottom[:, None]
    integrand = np.exp(exponent) * tilt * width * np.cosh(r) * weights
    peak = np.exp(bottom)
    tail = (tail + peak * (integrand / z).imag.sum(axis=1)) / np.pi
    density = (density + peak * integrand.real.sum(axis=1)) / np.pi
    return tail, density


def find_light_tail(
    points: NDArray[np.float64],
    stability: float,
    skew: float,
    accurate: NDArray[np.bool_],
) -> tuple[NDArray[np.bool_], NDArray[np.float64], NDArray[np.float64]]:
    """Compute the probability and the density in a light upper tail.

    Parameters
    ----------
    points : numpy.ndarray
        Standardized points.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.
    accurate : numpy.ndarray
        Whether the usual inversion has a small relative error for a heavy upper tail.

    Returns
    -------
    light : numpy.ndarray
        Whether each point is in a light upper tail. Only these results are valid.
    tail : numpy.ndarray
        Probability of a value above each point.
    density : numpy.ndarray
        Density at each point.
    """
    log_saddle = _find_saddle(points, stability, skew)
    exponent = _find_saddle_exponent(points, log_saddle, stability, skew)
    light = exponent < _LARGEST_EXPONENT
    if skew > -1:
        phase = (1 + skew) * find_sine(stability) * np.exp(stability * log_saddle)
        light &= ~accurate & (exponent > _SMALLEST_EXPONENT) & (phase < _LARGEST_PHASE)
    tail, density = np.zeros(points.shape), np.zeros(points.shape)
    chosen = light & (exponent > _SMALLEST_EXPONENT)
    if chosen.any():
        tail[chosen], density[chosen] = _integrate_tail(
            points[chosen], log_saddle[chosen], stability, skew
        )
    # The other side of the distribution can also have a saddle point.
    return light & (tail < _LARGEST_TAIL), tail, density
