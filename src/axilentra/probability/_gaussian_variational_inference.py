"""Public interface of the Gaussian variational inference."""

from __future__ import annotations

from typing import TYPE_CHECKING, SupportsIndex, cast

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_integer
from axilentra.results import GaussianVariationalInference

if TYPE_CHECKING:
    import pymc


def gaussian_variational_inference(
    model: pymc.Model,
    *,
    iterations: SupportsIndex = 20_000,
    draws: SupportsIndex = 4000,
    seed: SupportsIndex = 0,
    backend: str | None = None,
) -> GaussianVariationalInference:
    r"""Approximate the posterior distribution of a PyMC model by independent normal ones.

    The function does not draw from the posterior distribution. It searches for the normal
    distributions that are closest to it. The means are often good, but the standard deviations are
    wrong if variables are related. Start with `no_u_turn_sampling`, and use this function only if
    the sampling takes too long. The function is experimental and may change between releases. It
    needs the extra ``pymc``.

    Parameters
    ----------
    model : pymc.Model
        Model with at least one unknown variable. All unknown variables must be continuous, and
        the density needs a derivative.
    iterations : int, default 20000
        Number of steps of the optimizer, at least 1000.
    draws : int, default 4000
        Number of draws from the approximation in the result, at least 1. It does not change the
        approximation.
    seed : int, default 0
        Non-negative seed of the random numbers. On the same computer, with the same versions of
        the packages, the same seed gives the same result.
    backend : str or None, default None
        ``"pymc"``, or ``None`` for the same.

    Returns
    -------
    axilentra.results.GaussianVariationalInference
        The means, standard deviations, and draws of each variable, and numbers that describe how
        good the approximation is.

    Warns
    -----
    axilentra.errors.ConvergenceWarning
        If a mean or standard deviation of a variable seems to be wrong by more than 15% of the
        standard deviation, or if the approximation misses a part of the distribution.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If a number is outside its limits. Also if the model has no unknown numbers or a discrete
        one, or if its density has no derivative, does not depend on one of the variables, is
        random, or is not finite at the start.
    axilentra.errors.ConvergenceError
        If the optimizer did not reach the best approximation. If there is a result, the attribute
        ``result`` of the error contains it.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If PyMC is not installed.

    See Also
    --------
    no_u_turn_sampling : Draw from the posterior distribution itself.

    Notes
    -----
    A variable with limits is first changed to one without limits, for example a positive one to its
    logarithm. For these coordinates :math:`\zeta`, the data :math:`x`, and the approximation
    :math:`q`, the function maximizes the lower bound

    .. math::

        \text{ELBO}(q) = E_q[\log p(x, \zeta)] - E_q[\log q(\zeta)] \leq \log p(x), \qquad
        q(\zeta) = \prod_i N(\zeta_i; m_i, w_i^2) .

    The bound differs from :math:`\log p(x)` by the Kullback–Leibler divergence between :math:`q`
    and the posterior distribution, so the largest bound belongs to the closest approximation. The
    optimizer is Adam, with steps that become smaller.

    For two normal variables with the correlation :math:`\rho`, the standard deviations are too
    small by the factor :math:`\sqrt{1 - \rho^2}`. For skewed distributions, they can also be too
    large.

    ``correction`` covers only the variables of the model. Sums, differences, and means that you
    calculate later from ``draws`` can have a much too small or too large uncertainty, without a
    warning. To judge such a quantity, add it to the model, for example
    ``pm.Deterministic("total", pm.math.sum(x))``, and call the function again. This does not
    correct it: after a warning, use `no_u_turn_sampling`. A prediction needs a new random variable,
    for example ``pm.Normal("prediction", mean, sd)``, because ``pm.Deterministic`` leaves out the
    noise of a single measurement.

    No warning does not prove that the standard deviations are right. Heavy tails and a missed
    separate peak can stay hidden. If you forget the argument ``observed`` of a variable, the model
    has no data, and the result is only what you assumed before.

    The function is not always faster than `no_u_turn_sampling`. In our measurements, it needed
    between a quarter of its time and four times its time. It was clearly faster only for closely
    related unknown numbers, for which the standard deviations were wrong, with a warning.

    During the calculation, the function switches off the PyTensor setting ``numba__fastmath``, and
    then restores its previous value. The whole program shares the settings of PyTensor, so calls
    in several threads run one after the other. If another thread uses PyMC directly at the same
    time, its results can differ slightly, and PyTensor can stay slow until the program ends. Use
    separate processes in this case, and start them before the calculations. A process that is
    copied during a calculation keeps the temporary settings.

    The calculation takes :math:`O((10 I + S) g)` time for :math:`I` iterations, at least
    :math:`S = 50000` draws for the diagnostics, and the time :math:`g` for one derivative of the
    density.

    See :doc:`/theory/probability/gaussian_variational_inference` for the theory and worked
    examples.

    Examples
    --------
    We expect a length of about 10, with a standard deviation of 4. A measurement with the error 2
    gives 12. The posterior distribution is normal, so the approximation is exact here: the mean is
    11.6, and the standard deviation 1.8.

    >>> import pymc as pm
    >>> from axilentra.probability import gaussian_variational_inference
    >>> with pm.Model() as model:
    ...     length = pm.Normal("length", 10, 4)
    ...     measurement = pm.Normal("measurement", length, 2, observed=12)
    >>> result = gaussian_variational_inference(model)
    >>> bool(abs(result.means["length"] - 11.6) < 0.1)
    True
    >>> bool(abs(result.standard_deviations["length"] - 1.79) < 0.1)
    True
    """
    steps = check_integer(iterations, "iterations", minimum=1000)
    count = check_integer(draws, "draws", minimum=1)
    start = check_integer(seed, "seed", minimum=0)
    run = resolve_backend(
        "probability.gaussian_variational_inference",
        backend,
        parameters=("iterations", "draws", "seed"),
    )
    return cast(GaussianVariationalInference, run(model, steps, count, start))
