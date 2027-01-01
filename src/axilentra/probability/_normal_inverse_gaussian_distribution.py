"""Public interface of the normal inverse Gaussian distribution."""

from __future__ import annotations

from typing import Any

import numpy as np

from axilentra.array_tools import check_number
from axilentra.probability._distribution_tools import create_distribution
from axilentra.results import Distribution


def normal_inverse_gaussian_distribution(
    tail: float | np.floating[Any],
    skew: float | np.floating[Any],
    *,
    location: float | np.floating[Any] = 0,
    scale: float | np.floating[Any] = 1,
    backend: str | None = None,
) -> Distribution:
    r"""Create the normal inverse Gaussian distribution.

    This function is experimental and may change between releases.

    Parameters
    ----------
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
        ``tail`` from 0.01 to 10,000, ``skew`` up to 99% of ``tail`` in size, and a standard
        deviation of at most 5,000 for the scale 1. Also if SciPy
        cannot integrate the density for these parameters.

    See Also
    --------
    generalized_hyperbolic_distribution : The family that contains this distribution.

    Notes
    -----
    For the location 0 and the scale 1, with ``tail`` as :math:`a`, ``skew`` as :math:`b`,
    :math:`g = \sqrt{a^2 - b^2}`, and :math:`r = \sqrt{1 + x^2}`, the density is

    .. math::

        f(x) = \frac{a K_1(a r)}{\pi r} \, e^{g + b x} ,

    where :math:`K_1` is a modified Bessel function of the second kind. The mean is
    :math:`\text{location} + \text{scale} \, b / g`, and the variance is
    :math:`\text{scale}^2 \, a^2 / g^3`.

    Many sources use :math:`\alpha` and :math:`\beta`, which depend on the unit of the data,
    and :math:`\delta` for the scale. Then, ``tail`` is :math:`\alpha \delta`, and ``skew`` is
    :math:`\beta \delta`.

    SciPy computes one point after another, and it integrates the density for the cumulative
    probability and the quantile. So 20,000 points of the cumulative probability or 1,000
    quantiles take about one second. :doc:`/guide/performance` describes the computer.

    See :doc:`/theory/probability/normal_inverse_gaussian_distribution` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.probability import (
    ...     distribution_cumulative,
    ...     normal_inverse_gaussian_distribution,
    ... )
    >>> distribution = normal_inverse_gaussian_distribution(5, 3)
    >>> round(distribution_cumulative(distribution, 0.75), 3)
    0.556
    """
    tail = check_number(tail, "tail", above=0)
    skew = check_number(skew, "skew")
    if abs(skew) >= tail:
        raise ValueError(f"skew must be between -tail and tail, not {skew} for the tail {tail}")
    return create_distribution(
        "normal_inverse_gaussian_distribution",
        {"tail": tail, "skew": skew},
        location=location,
        scale=scale,
        backend=backend,
    )
