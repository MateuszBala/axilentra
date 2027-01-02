"""PyMC backend of the no-U-turn sampler."""

from __future__ import annotations

from typing import Any

from axilentra.probability._pymc_tools import (
    UNDEFINED_ADVICE,
    check_model,
    describe_undefined,
    diagnose_chains,
    failure,
    find_hint,
    find_undefined,
    judge_chains,
    run_chains,
    warn_of_convergence,
)
from axilentra.results import MarkovChainSample

_ADVICE = (
    "{}. If that does not help, write the model in another form, see "
    "https://axilentra.readthedocs.io/en/latest/theory/probability/no_u_turn_sampling.html"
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
    unknown = [v.name for v in model.free_RVs]
    failed, reasons = judge_chains(
        result.convergence_ratios,
        result.effective_sizes,
        int(divergences.sum()),
        lambda name: name not in unknown,  # a derived value can be constant
    )
    if find_undefined(values, unknown, 2):
        failed, reasons = True, ["some draws are not finite", *reasons]
    undefined = describe_undefined(values, [v.name for v in model.deterministics], 2)
    # More draws do not help if the steps are too long for a part of the distribution.
    advice = _ADVICE.format(
        "Use a target_accept closer to 1" if divergences.any() else "Use more draws and warmup"
    )
    advice += find_hint(model)
    if failed:
        raise failure("The draws are not usable", reasons + undefined, advice, result)
    # Nothing that the advice names can repair a formula.
    warn_of_convergence(reasons + undefined, advice if reasons else UNDEFINED_ADVICE)
    return result
