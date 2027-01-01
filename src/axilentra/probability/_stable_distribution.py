"""Public interface of the stable distribution."""

from __future__ import annotations

from typing import Any, Literal

import numpy as np

from axilentra.array_tools import check_number
from axilentra.probability._distribution_tools import create_distribution
from axilentra.results import Distribution


def stable_distribution(
    stability: float | np.floating[Any],
    skew: float | np.floating[Any],
    *,
    location: float | np.floating[Any] = 0,
    scale: float | np.floating[Any] = 1,
    parameterization: Literal["S0", "S1"] = "S1",
    backend: str | None = None,
) -> Distribution:
    r"""Create a stable distribution, also called alpha-stable or Lévy stable.

    This function is experimental and may change between releases.

    Parameters
    ----------
    stability : float
        Number above 0 and at most 2, often called alpha. A smaller number means heavier
        tails. 2 gives a normal distribution, and 1 with ``skew=0`` the Cauchy distribution.
    skew : float
        Number from -1 to 1, often called beta. A positive number makes the right tail
        heavier, and a negative one the left tail. It has no effect for the stability 2.
    location : float, default 0
        Shift of the distribution. Its meaning depends on ``parameterization``.
    scale : float, default 1
        Width of the distribution, above 0. It is not the standard deviation, also not for
        the stability 2.
    parameterization : {"S0", "S1"}, default "S1"
        Meaning of the location. ``"S1"`` is common in the literature: for a stability above
        1, the location is the mean. ``"S0"`` changes smoothly with the stability. Use it if
        the stability is close to 1 and the skewness is not 0.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same, is the algorithm of Axilentra. It is part of
        every installation. ``"scipy"`` uses `scipy.stats.levy_stable`; install it with the
        extra ``scipy``. The notes compare both. The distribution keeps this choice for all
        calculations.

    Returns
    -------
    axilentra.results.Distribution
        Distribution for `distribution_density`, `distribution_cumulative`, and
        `distribution_quantile`.

    Raises
    ------
    TypeError
        If a parameter has an unsupported type.
    ValueError
        If a parameter is ``NaN`` or infinite, ``scale`` is not positive, ``stability`` or
        ``skew`` is outside its limits, or ``parameterization`` is unknown.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If the backend is ``"scipy"`` and SciPy is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If ``stability`` is below 0.1, or differs from 1 by less than 0.007 for the backend
        ``"scipy"``.

    See Also
    --------
    student_t_distribution : Heavy tails with a finite variance, and a simple formula.

    Notes
    -----
    There is no simple formula for the density. The distribution is defined by its
    characteristic function :math:`\psi(t)`. With ``stability`` as :math:`\alpha`, ``skew``
    as :math:`\beta`, the location 0, the scale 1, and :math:`t > 0`, it is for ``"S1"``

    .. math::

        \ln \psi(t) = \begin{cases}
        -t^\alpha \left(1 - i \beta \tan(\pi \alpha / 2)\right) & \alpha \ne 1 \\
        -t \left(1 + i \beta \, (2 / \pi) \ln t\right) & \alpha = 1 .
        \end{cases}

    The location for ``"S0"`` is that for ``"S1"`` plus
    :math:`\beta \sigma \tan(\pi \alpha / 2)` for the scale :math:`\sigma`, or plus
    :math:`\beta \sigma (2 / \pi) \ln \sigma` for the stability 1.

    The variance does not exist for a stability below 2, and the mean does not exist for a
    stability of at most 1. For the stability 2, the variance is :math:`2 \sigma^2`.

    **Backends.** The default ``"numpy"`` is an own algorithm, because `scipy.stats.levy_stable`
    (checked with SciPy 1.18.1) returns wrong values for ordinary parameters without a
    warning. The cumulative probability is wrong by up to 0.002 near the center. With a
    skewness and a stability from about 0.5 to 1.15, this also happens farther away: up to
    tens of scales for a stability close to 1. Far in the tail, the probability can drop to 0.
    The density can be wrong by a factor of more than 2, and for a stability close to 1, SciPy
    calculates another distribution.

    Choose ``"scipy"`` to compare results with other software that uses SciPy. That backend
    raises `axilentra.errors.ConvergenceError` when it detects a wrong result, but it cannot
    detect all of them, and it never checks a density. One wrong result stops the calculation
    for the whole array. This is common for quantiles of small probabilities: below about 3e-5
    for the stability 1.5 without skewness, and already below 0.002 for the stability 1 with
    the skewness 0.5. It also happens for about one in several hundred ordinary quantiles,
    those very close to the center.

    With the default backend, 100,000 points take about ten seconds, and 1,000 quantiles
    about one second. For a stability below about 0.3 and a skewness that is 1 or -1, or
    almost, quantiles extremely close to the end of the distribution raise
    `axilentra.errors.ConvergenceError`. Above 0.17, this concerns only probabilities below
    about 1e-22.

    See :doc:`/theory/probability/stable_distribution` for the theory, worked examples, and a
    detailed comparison of the backends.

    Examples
    --------
    >>> from axilentra.probability import distribution_cumulative, stable_distribution
    >>> distribution = stable_distribution(1.5, 1)
    >>> round(distribution_cumulative(distribution, 0), 6)
    0.666667
    """
    stability = check_number(stability, "stability", above=0)
    if stability > 2:
        raise ValueError(f"stability must be above 0 and at most 2, not {stability}")
    skew = check_number(skew, "skew")
    if abs(skew) > 1:
        raise ValueError(f"skew must be from -1 to 1, not {skew}")
    if not isinstance(parameterization, str):
        raise TypeError("parameterization must be a string")
    if parameterization not in ("S0", "S1"):
        raise ValueError(f"parameterization must be 'S0' or 'S1', not {parameterization!r}")
    return create_distribution(
        "stable_distribution",
        {"stability": stability, "skew": skew},
        location=location,
        scale=scale,
        backend=backend,
        options={"parameterization": parameterization},
    )
