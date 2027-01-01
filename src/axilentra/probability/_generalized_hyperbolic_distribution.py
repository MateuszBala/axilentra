"""Public interface of the generalized hyperbolic distribution."""

from __future__ import annotations

from typing import Any

import numpy as np

from axilentra.array_tools import check_number
from axilentra.probability._distribution_tools import create_distribution
from axilentra.results import Distribution


def generalized_hyperbolic_distribution(
    order: float | np.floating[Any],
    tail: float | np.floating[Any],
    skew: float | np.floating[Any],
    *,
    location: float | np.floating[Any] = 0,
    scale: float | np.floating[Any] = 1,
    backend: str | None = None,
) -> Distribution:
    r"""Create the generalized hyperbolic distribution.

    This function is experimental and may change between releases.

    Parameters
    ----------
    order : float
        Any number. It selects a member of the family: 1 gives the hyperbolic distribution,
        and -0.5 the normal inverse Gaussian distribution.
    tail : float
        Number above 0. A smaller number means heavier tails.
    skew : float
        Number between ``-tail`` and ``tail``, without both limits. A positive number makes
        the right tail longer, and a negative one the left tail.
    location : float, default 0
        Shift of the distribution. It is the mean only for ``skew=0``.
    scale : float, default 1
        Width of the distribution, above 0. It is not the standard deviation.
    backend : str or None, default None
        ``"scipy"``, or ``None`` for the same. It needs the optional package SciPy; install it
        with the extra ``scipy``. The distribution keeps this choice for all calculations.

    Returns
    -------
    axilentra.results.Distribution
        Distribution for `distribution_density`, `distribution_cumulative`, and
        `distribution_quantile`.

    Raises
    ------
    TypeError
        If a parameter is not a real number.
    ValueError
        If a parameter is ``NaN`` or infinite, ``scale`` is not positive, or
        ``tail`` or ``skew`` is outside its limits.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If SciPy is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If the parameters are outside the range in which the results were checked:
        ``order`` from -10 to 10, ``tail`` from 0.01 to 10,000, ``skew`` up to 99% of ``tail``
        in size, and a standard deviation of at most 5,000 for the scale 1. Also if SciPy
        cannot integrate the density for these parameters.

    See Also
    --------
    normal_inverse_gaussian_distribution : The member with the order -0.5.

    Notes
    -----
    For the location 0 and the scale 1, with ``order`` as :math:`\lambda`, ``tail`` as
    :math:`a`, ``skew`` as :math:`b`, :math:`g = \sqrt{a^2 - b^2}`, and
    :math:`r = \sqrt{1 + x^2}`, the density is

    .. math::

        f(x) = \frac{g^\lambda}{\sqrt{2 \pi} \, a^{\lambda - 1/2} K_\lambda(g)} \,
        r^{\lambda - 1/2} K_{\lambda - 1/2}(a r) \, e^{b x} ,

    where :math:`K` is the modified Bessel function of the second kind.

    Many sources use :math:`\alpha` and :math:`\beta`, which depend on the unit of the data,
    and :math:`\delta` for the scale. Then, ``tail`` is :math:`\alpha \delta`, and ``skew`` is
    :math:`\beta \delta`.

    Very different parameters can give nearly the same distribution.

    SciPy computes one point after another, and it integrates the density for the cumulative
    probability and the quantile. So 20,000 points of the cumulative probability or 1,000
    quantiles take about one second. :doc:`/guide/performance` describes the computer.

    See :doc:`/theory/probability/generalized_hyperbolic_distribution` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.probability import (
    ...     distribution_density,
    ...     generalized_hyperbolic_distribution,
    ... )
    >>> distribution = generalized_hyperbolic_distribution(1, 5, 3)
    >>> round(distribution_density(distribution, 0.75), 6)
    0.586875
    """
    order = check_number(order, "order")
    tail = check_number(tail, "tail", above=0)
    skew = check_number(skew, "skew")
    if abs(skew) >= tail:
        raise ValueError(f"skew must be between -tail and tail, not {skew} for the tail {tail}")
    return create_distribution(
        "generalized_hyperbolic_distribution",
        {"order": order, "tail": tail, "skew": skew},
        location=location,
        scale=scale,
        backend=backend,
    )
