"""PyMC backend of the no-U-turn sampler."""

from __future__ import annotations

from typing import Any

import numpy as np

from axilentra.errors import ConvergenceError
from axilentra.probability._pymc_tools import (
    check_model,
    diagnose_chains,
    judge_chains,
    run_chains,
    warn_of_convergence,
)
from axilentra.results import MarkovChainSample

_ADVICE = (
    "Use more draws and warmup, or a target_accept closer to 1. If that does not help, write "
    "the model in another form; see the theory page"
)


def no_u_turn_sampling(
    model: Any, draws: int, warmup: int, chains: int, target_accept: float, seed: int
) -> MarkovChainSample:
    """Draw from the posterior distribution of a PyMC model.

    Parameters
    ----------
    model : pymc.Model
        Model given by the caller.
    draws : int
        Number of draws of each chain.
    warmup : int
        Number of earlier steps of each chain that only adapt the sampler.
    chains : int
        Number of chains.
    target_accept : float
        Aim for the average acceptance probability.
    seed : int
        Seed of the random numbers.

    Returns
    -------
    MarkovChainSample
        Draws and their diagnostics.

    Raises
    ------
    ConvergenceError
        If the chains disagree clearly, or if a draw is not finite.
    """
    check_model(model)
    values, divergences = run_chains(
        model, draws, warmup=warmup, chains=chains, target_accept=target_accept, seed=seed
    )
    found = {name: diagnose_chains(table) for name, table in values.items()}
    result = MarkovChainSample(
        draws=values,
        divergences=divergences,
        convergence_ratios={name: numbers[0] for name, numbers in found.items()},
        effective_sizes={name: numbers[1] for name, numbers in found.items()},
        standard_errors={name: numbers[2] for name, numbers in found.items()},
    )
    unknown = {v.name for v in model.free_RVs}
    failed, reasons = judge_chains(
        result.convergence_ratios,
        result.effective_sizes,
        int(divergences.sum()),
        lambda name: name not in unknown,  # a derived value can be constant
    )
    if not all(np.isfinite(values[name]).all() for name in unknown):
        failed, reasons = True, ["some draws are not finite", *reasons]
    if failed:
        message = f"The draws are not usable: {'; '.join(reasons)}. {_ADVICE}"
        raise ConvergenceError(message, result=result)
    warn_of_convergence(reasons, _ADVICE)
    return result
