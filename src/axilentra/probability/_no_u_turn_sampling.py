"""Public interface of the no-U-turn sampler."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, SupportsIndex, cast

import numpy as np

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_integer, check_number
from axilentra.results import MarkovChainSample

if TYPE_CHECKING:
    import pymc


def no_u_turn_sampling(
    model: pymc.Model,
    draws: SupportsIndex,
    *,
    warmup: SupportsIndex = 1000,
    chains: SupportsIndex = 4,
    target_accept: float | np.floating[Any] = 0.9,
    seed: SupportsIndex = 0,
    backend: str | None = None,
) -> MarkovChainSample:
    r"""Draw from the posterior distribution of a PyMC model with the no-U-turn sampler.

    A model describes what you assume about unknown numbers, and how the data depend on them. The
    posterior distribution says which values of these numbers are plausible after the data are
    known. The function draws such values, and checks whether the draws are reliable. It is
    experimental and may change between releases. It needs the extra ``pymc``.

    Parameters
    ----------
    model : pymc.Model
        Model with at least one unknown variable. All unknown variables must be continuous, and
        the density needs a derivative.
    draws : int
        Number of draws that each chain returns, at least 100. The result has ``chains`` times as
        many.
    warmup : int, default 1000
        Number of earlier steps of each chain, at least 1. They adapt the sampler to the model and
        are not returned.
    chains : int, default 4
        Number of independent runs, at least 2. Their comparison shows whether the sampler works.
    target_accept : float, default 0.9
        Number between 0 and 1. A larger one means smaller steps. This takes longer, and can help if
        draws diverge.
    seed : int, default 0
        Non-negative seed of the random numbers. On the same computer, with the same versions of
        the packages, the same seed gives the same draws.
    backend : str or None, default None
        ``"pymc"``, or ``None`` for the same.

    Returns
    -------
    axilentra.results.MarkovChainSample
        The draws of each variable, and numbers that describe how reliable they are.

    Warns
    -----
    axilentra.errors.ConvergenceWarning
        If R-hat is above 1.01, if the draws are worth fewer than 400 independent ones, or if a
        draw diverged. The single warning contains all reasons.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If a number is outside its limits. Also if the model has no unknown numbers or a discrete
        one, or if its density has no derivative, does not depend on one of the variables, is
        random, or is not finite at any start that the sampler tries.
    axilentra.errors.ConvergenceError
        If R-hat is above 1.1 or a draw is not finite. The draws are then not usable. To find out
        what went wrong, look at them in the attribute ``result`` of the error.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If PyMC is not installed.

    See Also
    --------
    gaussian_variational_inference : Approximate the same distribution.
    hierarchical_normal_model : Combine estimates of several groups without writing a model.

    Notes
    -----
    The sampler moves through the possible values like a ball on a surface without friction. For the
    position :math:`q`, the momentum :math:`p`, and the posterior density :math:`\pi`, the energy is

    .. math::

        H(q, p) = -\log \pi(q) + \tfrac{1}{2} p^T M^{-1} p .

    Each step gives the ball a random momentum, follows its path until the path turns back, and
    chooses one point of the path. A draw diverges if the energy on the path is clearly wrong. Then
    the surface is so steep that a part of the distribution may be missing.

    No warning does not prove that the result is right. If all chains miss the same separate peak of
    the distribution, nothing shows it. If you forget the argument ``observed`` of a variable, the
    model has no data, and the result is only what you assumed before.

    All chains run one after the other in one process. During the calculation, the function
    switches off the PyTensor setting ``numba__fastmath``, and then restores its previous value.
    The whole program shares the settings of PyTensor, so calls in several threads run one after
    the other. If another thread uses PyMC directly at the same time, its results can differ
    slightly, and PyTensor can stay slow until the program ends. Use separate processes in this
    case, and start them before the calculations. A process that is copied during a calculation
    keeps the temporary settings.

    The calculation takes :math:`O(c (w + n) L g)` time for :math:`c` chains, :math:`w` steps of
    warmup, :math:`n` draws, :math:`L` steps per path, at most 1023, and the time :math:`g` for one
    derivative of the density. PyMC first compiles the model, which takes a few seconds.

    See :doc:`/theory/probability/no_u_turn_sampling` for the theory and worked examples.

    Examples
    --------
    We expect a length of about 10, with a standard deviation of 4. A measurement with the error 2
    gives 12. The exact posterior distribution has the mean 11.6 and the standard deviation 1.8.

    >>> import pymc as pm
    >>> from axilentra.probability import no_u_turn_sampling
    >>> with pm.Model() as model:
    ...     length = pm.Normal("length", 10, 4)
    ...     measurement = pm.Normal("measurement", length, 2, observed=12)
    >>> sample = no_u_turn_sampling(model, 1000)
    >>> sample.draws["length"].shape
    (4, 1000)
    >>> bool(abs(sample.draws["length"].mean() - 11.6) < 0.3)
    True
    """
    count = check_integer(draws, "draws", minimum=100)
    steps = check_integer(warmup, "warmup", minimum=1)
    runs = check_integer(chains, "chains", minimum=2)
    target = check_number(target_accept, "target_accept", above=0, below=1)
    start = check_integer(seed, "seed", minimum=0)
    run = resolve_backend(
        "probability.no_u_turn_sampling",
        backend,
        parameters=("warmup", "chains", "target_accept", "seed"),
    )
    return cast(MarkovChainSample, run(model, count, steps, runs, target, start))
