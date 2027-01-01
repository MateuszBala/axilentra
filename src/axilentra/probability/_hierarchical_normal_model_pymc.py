"""PyMC backend of the hierarchical normal model.

PyMC draws the mean and the spread from ``y ~ Normal(mean, sqrt(s**2 + spread**2))``. The effects
follow from equation (5.17) of Gelman et al. (2013). The draws of the spread are compared with
their exact distribution, equation (5.21).
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from axilentra.array_tools import check_overflow
from axilentra.errors import ConvergenceError
from axilentra.probability._hierarchical_tools import find_mismatch, find_scale
from axilentra.probability._pymc_tools import (
    diagnose_chains,
    judge_chains,
    run_chains,
    warn_of_convergence,
)
from axilentra.results import HierarchicalNormalModel

_CHAINS = 4
_WARMUP = 1000
_TARGET_ACCEPT = 0.99
_SMALLEST_LENGTH = 2000
_LARGEST_FACTOR = 1e100
# Limits for the comparison with the exact distribution. In our trials, good draws did not exceed
# the limit of the mismatch, which is an effective size times a relative entropy.
_LARGEST_DIFFERENCE = 0.1
_LARGEST_MISMATCH = 10.0


def _draw_mean_and_spread(
    estimates: NDArray[np.float64],
    standard_errors: NDArray[np.float64],
    scale: float,
    length: int,
    seed: int,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.bool_]]:
    """Draw the mean and the spread with PyMC.

    Parameters
    ----------
    estimates : numpy.ndarray
        Estimate for each group, in units in which the scale of the data is 1.
    standard_errors : numpy.ndarray
        Standard error of each estimate in the same units.
    scale : float
        Scale of the prior of the spread in the same units.
    length : int
        Number of draws of each chain.
    seed : int
        Seed of the random numbers.

    Returns
    -------
    mean : numpy.ndarray
        Draws of the mean with the shape ``(chains, length)``.
    spread : numpy.ndarray
        Draws of the spread with the same shape.
    divergences : numpy.ndarray
        Booleans with the same shape.
    """
    import pymc as pm
    import pytensor.tensor as pt

    with pm.Model(model=None) as model:  # None: independent of a surrounding model of the caller
        spread = pm.HalfCauchy("spread", scale, initval=1.0)
        # The uncertainty of the mean grows with the spread. In units of this width, it does not,
        # so the sampler needs no steps of very different sizes.
        width = pt.sqrt(standard_errors.min() ** 2 + spread**2)
        mean = pm.Deterministic("mean", width * pm.Flat("mean_in_widths", initval=0.0))
        pm.Potential("flat_mean", pt.log(width))
        deviations = pt.sqrt(standard_errors**2 + spread**2)
        pm.Normal("estimates", mean, deviations, observed=estimates)
    values, divergences = run_chains(
        model, length, warmup=_WARMUP, chains=_CHAINS, target_accept=_TARGET_ACCEPT, seed=seed
    )
    return values["mean"], values["spread"], divergences


def hierarchical_normal_model(
    estimates: NDArray[np.float64],
    standard_errors: NDArray[np.float64],
    draws: int,
    spread_scale: float | None,
    seed: int,
) -> HierarchicalNormalModel:
    """Draw from the posterior distribution of the hierarchical normal model.

    Parameters
    ----------
    estimates : numpy.ndarray
        Finite estimate for each of at least two groups.
    standard_errors : numpy.ndarray
        Positive standard error of each estimate.
    draws : int
        Number of rows of the result.
    spread_scale : float or None
        Expected spread between groups; ``None`` estimates it from the data.
    seed : int
        Seed of the random numbers.

    Returns
    -------
    HierarchicalNormalModel
        Draws of the mean, the spread, and the effects.

    Raises
    ------
    ValueError
        If ``spread_scale`` is extremely far from the data.
    OverflowError
        If the calculation exceeds the range of double precision.
    ConvergenceError
        If the draws are not usable.
    """
    with np.errstate(over="ignore", invalid="ignore"):
        unit = find_scale(estimates, standard_errors)
    if not np.isfinite(unit):
        raise OverflowError("the differences of estimates exceed the range of double precision")
    # The unit never depends on spread_scale, which can be far from the data.
    center = estimates[np.argmin(standard_errors)]
    y, s = (estimates - center) / unit, standard_errors / unit
    scale = 1.0 if spread_scale is None else spread_scale / unit
    if not 1 / _LARGEST_FACTOR <= scale <= _LARGEST_FACTOR:
        raise ValueError(
            f"spread_scale {spread_scale:g} does not fit the data, which suggest about {unit:.3g}; "
            "use the units of estimates"
        )

    rows = -(-draws // _CHAINS)
    length = max(rows, _SMALLEST_LENGTH)
    all_means, all_spreads, divergences = _draw_mean_and_spread(y, s, scale, length, seed)
    found = {"mean": diagnose_chains(all_means), "spread": diagnose_chains(all_spreads)}
    failed, reasons = judge_chains(
        {name: numbers[0] for name, numbers in found.items()},
        {name: numbers[1] for name, numbers in found.items()},
        int(divergences.sum()),
        lambda name: False,
    )

    # Take the rows evenly from each chain, and the chains in turn.
    chosen = np.arange(rows) * (length // rows)
    mean = all_means[:, chosen].T.ravel()[:draws]
    spread = all_spreads[:, chosen].T.ravel()[:draws]
    shrinkage = s**2 / (s**2 + spread[:, np.newaxis] ** 2)
    noise = np.random.default_rng([seed, 1]).standard_normal((draws, len(y)))
    effects = (1 - shrinkage) * y + shrinkage * mean[:, np.newaxis]
    effects += spread[:, np.newaxis] * np.sqrt(shrinkage) * noise
    with np.errstate(over="ignore", under="ignore"):
        result = HierarchicalNormalModel(
            mean=center + unit * mean,
            spread=unit * spread,
            effects=center + unit * effects,
            spread_scale=unit if spread_scale is None else spread_scale,
            effective_size=min(float(numbers[1]) for numbers in found.values()),
        )
    for field in (result.mean, result.spread, result.effects):
        check_overflow(field, estimates)

    mismatch = find_mismatch(all_spreads, y, s, scale)
    size = min(float(found["spread"][1]), all_spreads.size)
    if not size * mismatch.entropy <= _LARGEST_MISMATCH:
        failed = failed or not mismatch.difference <= _LARGEST_DIFFERENCE
        side, share, exact = "below", mismatch.share, mismatch.exact
        if exact > 0.5:
            side, share, exact = "above", 1 - share, 1 - exact
        reasons.insert(
            0,
            f"the draws of the spread do not fit its distribution: {share:.2%} of them are {side} "
            f"{unit * mismatch.place:.3g}, but the exact probability is {exact:.2%}",
        )
    if spread_scale is None:
        advice = "Try another seed, or give spread_scale, the expected difference between groups"
    else:
        advice = (
            f"spread_scale is {spread_scale:g}, and the data suggest about {unit:.3g}. Check that "
            "it has the units of estimates, or leave it out"
        )
    if failed:
        message = f"The draws are not usable: {'; '.join(reasons)}. {advice}"
        raise ConvergenceError(message, result=result)
    warn_of_convergence(reasons, advice)
    return result
