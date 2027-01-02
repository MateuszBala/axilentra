"""Stable distribution by a numerical inversion of the characteristic function.

The integral follows a ray in the complex plane, on which the integrand oscillates little,
and not the real axis. After a substitution, the trapezoidal rule converges very fast. All
functions except the last one use the form S0 with the location 0 and the scale 1.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from axilentra.errors import ConvergenceError
from axilentra.probability._distribution_backends import PointError
from axilentra.probability._stable_distribution_tools import find_end, run_stable
from axilentra.probability._stable_light_tail_numpy import (
    find_light_tail,
    find_sine,
    split_exponent,
)

_RIGHT_ANGLE = np.pi / 2
# Angles of the rays. Right angles give a small relative error in the tails.
_ANGLES = np.append(np.linspace(-0.96, 0.96, 25) * _RIGHT_ANGLE, [-_RIGHT_ANGLE, _RIGHT_ANGLE])
# The integrand is negligible below this exponent.
_NEGLIGIBLE = -80.0
# A larger exponent on the ray would cancel digits.
_LARGEST_EXPONENT = 0.7
# A right angle is preferred if the phase changes by less than this number.
_SMALL_PHASE = 30.0
# Number of intervals, and the change of the phase for which it is sufficient. The best rays
# have changes up to about 50.
_INTERVALS, _LARGEST_PHASE = 250, 150.0
# The first exponent of the substitution, for a negligible lower end.
_START = 38.0
_BLOCK_SIZE = 1024

# Largest accepted difference between the logarithm of a probability and that of its quantile.
_LARGEST_MISMATCH = 1e-6
# Quantiles are searched on a scale on which this number is 4e307.
_LARGEST_POSITION = 709.0
_MOST_STEPS = 200


def _find_direction(angles: NDArray[np.float64] | np.float64) -> NDArray[np.complex128]:
    """Compute the direction of each ray.

    Parameters
    ----------
    angles : numpy.ndarray or numpy.float64
        Angles below the real axis.

    Returns
    -------
    numpy.ndarray
        Complex numbers of the size 1, without a rounding error for right angles.
    """
    right = np.abs(angles) == _RIGHT_ANGLE
    return np.where(right, -1j * np.sign(angles), np.exp(-1j * angles))


def _choose_rays(
    points: NDArray[np.float64], log_size: float, stability: float, skew: float
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """Choose the ray on which the integrand oscillates least.

    Parameters
    ----------
    points : numpy.ndarray
        Standardized points of a similar size.
    log_size : float
        Logarithm of this size. The grid depends only on it, and not on the points.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.

    Returns
    -------
    angles : numpy.ndarray
        Angle for each point.
    ends : numpy.ndarray
        Logarithm of the distance at which the integrand is negligible.
    phases : numpy.ndarray
        Change of the phase up to this distance. It is infinite if no ray is suitable, and
        -1 for a right angle with a small change.
    """
    log_s = np.arange(-5, np.log(100) / stability + 3 + log_size, 0.25) - log_size
    rows = np.arange(points.size)
    angles, ends = np.zeros(points.size), np.zeros(points.size)
    phases = np.full(points.size, np.inf)
    for angle in _ANGLES:
        direction = _find_direction(angle)
        exponent, moved = split_exponent(
            np.exp(log_s) * direction, log_s - 1j * angle, points, stability, skew
        )
        products = moved[:, None] * np.exp(log_s)
        real = exponent.real + products * direction.imag
        negligible = real < _NEGLIGIBLE
        last = np.argmax(negligible, axis=1)
        right = abs(angle) == _RIGHT_ANGLE
        # On other rays than the axis, the integrand must stay negligible.
        suitable = negligible[rows, last] & (right | negligible[:, -1])
        largest = np.maximum.accumulate(real, axis=1)[rows, last]
        suitable &= largest < _LARGEST_EXPONENT
        phase = np.abs(exponent.imag[last] - products[rows, last] * direction.real)
        phase = np.where(right & (phase < _SMALL_PHASE), -1, phase)
        better = suitable & (phase < phases)
        phases[better], angles[better] = phase[better], angle
        ends[better] = log_s[last[better]]
    return angles, ends, phases


def _find_last_position(levels: NDArray[np.float64]) -> NDArray[np.float64]:
    """Solve ``w - exp(-w) = level`` for each level by Newton's method.

    Parameters
    ----------
    levels : numpy.ndarray
        Right sides of the equations.

    Returns
    -------
    numpy.ndarray
        Solutions.
    """
    w = np.where(levels > 0.5, levels, -np.log(np.maximum(1 - levels, 0.5)))
    for _ in range(8):  # the error is a rounding error after eight steps
        w = w - (w - np.exp(-w) - levels) / (1 + np.exp(-w))
    return w


def _integrate_rays(
    points: NDArray[np.float64],
    angles: NDArray[np.float64],
    ends: NDArray[np.float64],
    stability: float,
    skew: float,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Integrate along the chosen rays with the trapezoidal rule.

    Parameters
    ----------
    points : numpy.ndarray
        Standardized points.
    angles : numpy.ndarray
        Angle of the ray for each point.
    ends : numpy.ndarray
        Logarithm of the distance at which the integrand is negligible.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.

    Returns
    -------
    density : numpy.ndarray
        Density at each point.
    cumulative : numpy.ndarray
        Probability of a value up to each point.
    """
    log_size = np.log(np.maximum(np.abs(points), 1.0))
    low = -np.log(_START / min(stability, 1))
    step = (_find_last_position(ends + log_size) - low) / _INTERVALS
    w = low + step[:, None] * np.arange(_INTERVALS + 1)
    log_s = w - np.exp(-w) - log_size[:, None]
    rays = angles[:, None]
    z = np.exp(log_s) * _find_direction(rays)
    first, moved = split_exponent(z, log_s - 1j * rays, points, stability, skew)
    exponent = first - 1j * moved[:, None] * z
    # On the imaginary axis, the phase has a simple formula that keeps all digits.
    side = np.sign(rays)
    phase = side * (1 + side * skew) * find_sine(stability) * np.exp(stability * log_s)
    right = np.abs(rays) == _RIGHT_ANGLE
    values = np.exp(np.where(right, exponent.real + 1j * phase, exponent)) * (1 + np.exp(-w))
    density = (values * z).real.sum(axis=1) * step / np.pi
    integral = values.imag.sum(axis=1) * step / np.pi
    constant = np.where(np.abs(angles) == _RIGHT_ANGLE, angles > 0, 0.5 + angles / np.pi)
    return density, constant - integral


def _evaluate_block(
    points: NDArray[np.float64], log_size: float, stability: float, skew: float
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Compute the density and the cumulative probability at points of a similar size.

    Parameters
    ----------
    points : numpy.ndarray
        Standardized points.
    log_size : float
        Logarithm of their size.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.

    Returns
    -------
    density : numpy.ndarray
        Density at each point.
    cumulative : numpy.ndarray
        Probability of a value up to each point.

    Raises
    ------
    axilentra.errors.ConvergenceError
        If no ray is suitable for a point.
    """
    angles, ends, phases = _choose_rays(points, log_size, stability, skew)
    upper, tail, density = find_light_tail(points, stability, skew, angles == _RIGHT_ANGLE)
    lower, lower_tail, lower_density = find_light_tail(
        -points, stability, -skew, angles == -_RIGHT_ANGLE
    )
    cumulative = np.where(lower, lower_tail, 1 - tail)
    density = np.where(lower, lower_density, density)
    rest = ~(upper | lower)
    failed = rest & (phases > _LARGEST_PHASE)
    if failed.any():
        raise PointError("the integral at the point {point} did not converge", points[failed][0])
    if rest.any():
        density[rest], cumulative[rest] = _integrate_rays(
            points[rest], angles[rest], ends[rest], stability, skew
        )
    return density, cumulative


def _evaluate_points(
    points: NDArray[np.float64], stability: float, skew: float
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Compute the density and the cumulative probability.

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
    density : numpy.ndarray
        Density at each point.
    cumulative : numpy.ndarray
        Probability of a value up to each point.
    """
    if stability == 2 and (points > 0).any():
        # This is a normal distribution. The lower half has small relative errors.
        density, cumulative = _evaluate_points(-np.abs(points), 2, 1)
        return density, np.where(points > 0, 1 - cumulative, cumulative)
    if stability == 2:
        skew = 1
    density, cumulative = np.zeros(points.shape), np.zeros(points.shape)
    inside = np.full(points.shape, True)
    if stability < 1 and abs(skew) == 1:
        inside = skew * (points - find_end(stability, skew)) > 0
        cumulative[~inside] = 0 if skew == 1 else 1
    with np.errstate(all="ignore"):
        sizes = np.ceil(np.log10(np.maximum(np.abs(points), 1.0)))
        for size in np.unique(sizes[inside]):
            members = np.flatnonzero(inside & (sizes == size))
            for start in range(0, members.size, _BLOCK_SIZE):
                block = members[start : start + _BLOCK_SIZE]
                density[block], cumulative[block] = _evaluate_block(
                    points[block], size * np.log(10), stability, skew
                )
    return np.maximum(density, 0), np.clip(cumulative, 0, 1)


def _find_lower_quantiles(
    levels: NDArray[np.float64],
    stability: float,
    skew: float,
    probabilities: NDArray[np.float64],
) -> NDArray[np.float64]:
    """Find quantiles up to the median by Newton's method within an interval.

    The search compares logarithms of probabilities, and uses the inverse hyperbolic sine of
    the points, because the tails can be very long.

    Parameters
    ----------
    levels : numpy.ndarray
        Probabilities up to 0.5.
    stability : float
        Stability parameter.
    skew : float
        Skewness parameter.
    probabilities : numpy.ndarray
        Probabilities given by the caller, for the error messages.

    Returns
    -------
    numpy.ndarray
        Quantiles.

    Raises
    ------
    OverflowError
        If a quantile exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If a quantile is not found.
    """

    def compare(
        positions: NDArray[np.float64], rows: NDArray[np.intp]
    ) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
        """Compute the difference of the logarithms and its derivative.

        Parameters
        ----------
        positions : numpy.ndarray
            Transformed points.
        rows : numpy.ndarray
            Numbers of the levels.

        Returns
        -------
        differences : numpy.ndarray
            Logarithm of the probability minus that of the level.
        slopes : numpy.ndarray
            Derivative by the position.

        Raises
        ------
        axilentra.errors.ConvergenceError
            If the probability at a point is not found.
        """
        with np.errstate(all="ignore"):
            points = np.sinh(positions)
            try:
                density, cumulative = _evaluate_points(points, stability, skew)
            except PointError as error:
                failed = rows[np.argmin(np.abs(points - error.point))]
                raise ConvergenceError(
                    f"the quantile for the probability {probabilities[failed]} did not converge"
                ) from error
            differences = np.log(np.maximum(cumulative, 1e-320)) - np.log(levels[rows])
            return differences, density * np.cosh(positions) / cumulative

    low, high = np.full(levels.shape, -1.0), np.full(levels.shape, 1.0)
    everything = np.arange(levels.size)
    for ends, sign in ((low, 1), (high, -1)):
        rows = everything
        while True:
            rows = rows[sign * compare(ends[rows], rows)[0] > 0]
            if not rows.size:
                break
            if (np.abs(ends[rows]) >= _LARGEST_POSITION).any():
                raise OverflowError(
                    f"the quantile for the probability {probabilities[rows][0]} exceeds the "
                    "range of double precision"
                )
            ends[rows] = np.clip(2 * ends[rows], -_LARGEST_POSITION, _LARGEST_POSITION)
    positions = np.clip(0.0, low, high)
    best, mismatches = positions.copy(), np.full(levels.shape, np.inf)
    rows = everything
    for _ in range(_MOST_STEPS):
        current = positions[rows]
        differences, slopes = compare(current, rows)
        better = np.abs(differences) < mismatches[rows]
        best[rows[better]] = current[better]
        mismatches[rows[better]] = np.abs(differences[better])
        low[rows] = np.where(differences < 0, current, low[rows])
        high[rows] = np.where(differences > 0, current, high[rows])
        with np.errstate(all="ignore"):
            new = current - differences / slopes
        inside = (new > low[rows]) & (new < high[rows])
        new = np.where(inside, new, (low[rows] + high[rows]) / 2)
        new = np.where(differences == 0, current, new)
        # The error decreases quadratically, so the next step would only be a rounding error.
        done = inside & (np.abs(new - current) <= 1e-9 * np.abs(new))
        done &= np.abs(differences) < _LARGEST_MISMATCH
        done |= differences == 0
        # Between neighboring numbers, the best point so far is the result.
        closed = ~done & (high[rows] - low[rows] <= 4e-16 * np.abs(new))
        positions[rows] = np.where(closed, best[rows], new)
        rows = rows[~(done | closed)]
        if not rows.size:
            break
    wrong = ~(mismatches < _LARGEST_MISMATCH)
    wrong[rows] = True
    if wrong.any():
        raise ConvergenceError(
            f"the quantile for the probability {probabilities[wrong][0]} did not converge"
        )
    return np.asarray(np.sinh(positions), dtype=np.float64)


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
    if quantity != "quantile":
        density, cumulative = _evaluate_points(values, stability, skew)
        return density if quantity == "density" else cumulative
    # The mirrored distribution gives the quantiles above the median.
    upper = values > 0.5
    result = np.empty(values.shape)
    result[~upper] = _find_lower_quantiles(values[~upper], stability, skew, values[~upper])
    result[upper] = -_find_lower_quantiles(1 - values[upper], stability, -skew, values[upper])
    return result


def stable_distribution(
    quantity: str, values: NDArray[np.float64] | None, parameters: Mapping[str, Any]
) -> Any:
    """Evaluate a stable distribution.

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
    return run_stable(_evaluate_standard, quantity, values, parameters)
