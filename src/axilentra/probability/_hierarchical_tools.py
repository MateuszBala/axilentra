"""Exact calculations for the hierarchical normal model that do not need PyMC."""

from __future__ import annotations

from typing import NamedTuple

import numpy as np
from numpy.typing import NDArray
from scipy.special import rel_entr

# Number of table entries that are calculated at once, to limit the memory.
_BLOCK = 2**20
# Probability that the grid of `find_mismatch` leaves out at each end.
_OMITTED = 1e-7


def find_scale(estimates: NDArray[np.float64], standard_errors: NDArray[np.float64]) -> float:
    """Estimate the expected spread between groups from the data.

    The square of the result is the sum of the squared median standard error and of the variance
    between groups, estimated by the method of DerSimonian and Laird. A single group with a very
    large or small standard error has little influence.

    Parameters
    ----------
    estimates : numpy.ndarray
        Estimate for each group.
    standard_errors : numpy.ndarray
        Positive standard error of each estimate.

    Returns
    -------
    float
        Positive scale in the units of the estimates, or infinity after an overflow.
    """
    deviations = estimates - estimates[0]
    unit = max(float(np.max(np.abs(deviations))), float(standard_errors.max()))
    y, s = deviations / unit, standard_errors / unit
    weights = (s.min() / s) ** 2
    ordered = np.sort(weights)
    # This is sum(w)^2 - sum(w^2). A sum over pairs avoids the difference of almost equal numbers.
    pairs = 2 * np.sum(ordered[1:] * np.cumsum(ordered)[:-1])
    center = weights @ y / weights.sum()
    excess = weights @ (y - center) ** 2 - (len(y) - 1) * s.min() ** 2
    between = max(0.0, float(excess)) * weights.sum() / pairs
    return float(unit * np.sqrt(np.median(s) ** 2 + between))


def find_log_density(
    points: NDArray[np.float64],
    estimates: NDArray[np.float64],
    standard_errors: NDArray[np.float64],
    scale: float,
) -> NDArray[np.float64]:
    """Calculate the log density of the logarithm of the spread, without its constant.

    It is equation (5.21) of Gelman et al. (2013) with a half-Cauchy prior for the spread.

    Parameters
    ----------
    points : numpy.ndarray
        Logarithms of the spread.
    estimates : numpy.ndarray
        Estimate for each group.
    standard_errors : numpy.ndarray
        Positive standard error of each estimate.
    scale : float
        Scale of the prior.

    Returns
    -------
    numpy.ndarray
        Log density at each point.
    """
    result = np.empty(len(points))
    step = max(1, _BLOCK // len(estimates))
    for first in range(0, len(points), step):  # vectorization: ok - blocks limit the memory
        t = points[first : first + step]
        variances = standard_errors**2 + np.exp(2 * t)[:, np.newaxis]
        precision = (1 / variances).sum(axis=1)
        centers = (estimates / variances).sum(axis=1) / precision
        misfit = np.log(variances) + (estimates - centers[:, np.newaxis]) ** 2 / variances
        prior = t - np.logaddexp(0, 2 * (t - np.log(scale)))
        result[first : first + step] = prior - (np.log(precision) + misfit.sum(axis=1)) / 2
    return result


class Mismatch(NamedTuple):
    """Describe how far draws of the spread are from the exact distribution.

    Parameters
    ----------
    difference : float
        Largest difference between the cumulative probabilities.
    entropy : float
        Largest relative entropy of the cumulative probabilities. Its product with the effective
        size says whether the difference can be a coincidence.
    place : float
        Spread with this relative entropy.
    share : float
        Share of the draws below this spread.
    exact : float
        Exact probability below this spread.
    """

    difference: float
    entropy: float
    place: float
    share: float
    exact: float


def find_mismatch(
    spread: NDArray[np.float64],
    estimates: NDArray[np.float64],
    standard_errors: NDArray[np.float64],
    scale: float,
) -> Mismatch:
    """Compare the cumulative probabilities of draws of the spread with the exact ones.

    The relative entropy of a share p and a probability q is p log(p/q) + (1-p) log((1-p)/(1-q)).
    Unlike the difference p - q, it also shows that a part with a small probability is missing.

    Parameters
    ----------
    spread : numpy.ndarray
        Positive draws of the spread, with any shape.
    estimates : numpy.ndarray
        Estimate for each group.
    standard_errors : numpy.ndarray
        Positive standard error of each estimate.
    scale : float
        Scale of the prior.

    Returns
    -------
    Mismatch
        Largest differences, and where the draws fit worst.
    """
    draws = np.sort(np.log(spread), axis=None)
    low = np.log(min(scale, standard_errors.min())) - 16
    high = np.log(max(scale, standard_errors.max(), np.ptp(estimates))) + 16
    # With many groups, the peak can be narrower than a step of the grid. Quantiles of the draws
    # are points within it, which makes the error of the grid up to four times smaller.
    quantiles = np.quantile(draws, np.linspace(0, 1, 101))
    points = np.unique(np.append(np.linspace(low, high, 2001), quantiles))
    logs = find_log_density(points, estimates, standard_errors, scale)
    for _ in range(40):  # vectorization: ok - each pass refines the grid of the previous one
        density = np.exp(logs - logs.max())
        masses = np.diff(points) * (density[1:] + density[:-1]) / 2
        masses /= masses.sum()
        wide = np.flatnonzero(masses > 0.002)
        if not wide.size:
            break
        steps = np.diff(points)[wide, np.newaxis] * np.array([0.25, 0.5, 0.75])
        new = (points[wide, np.newaxis] + steps).ravel()
        new_logs = find_log_density(new, estimates, standard_errors, scale)
        points = np.append(points, new)  # vectorization: ok - at most 40 passes
        logs = np.append(logs, new_logs)  # vectorization: ok - at most 40 passes
        order = np.argsort(points, kind="stable")
        points, logs = points[order], logs[order]
    cumulative = np.append(0, np.cumsum(masses))
    exact = np.interp(draws, points, cumulative / cumulative[-1])
    exact = np.tile(np.clip(exact, _OMITTED, 1 - _OMITTED), 2)
    count = np.arange(len(draws) + 1) / len(draws)
    share = np.append(count[:-1], count[1:])  # just before and just after each draw
    entropy = rel_entr(share, exact) + rel_entr(1 - share, 1 - exact)
    worst = int(np.argmax(entropy))
    return Mismatch(
        difference=float(np.max(np.abs(share - exact))),
        entropy=float(entropy[worst]),
        place=float(np.exp(draws[worst % len(draws)])),
        share=float(share[worst]),
        exact=float(exact[worst]),
    )
