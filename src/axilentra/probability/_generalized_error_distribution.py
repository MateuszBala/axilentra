"""Public interface of the generalized error distribution."""

from __future__ import annotations

from typing import Any

import numpy as np

from axilentra.array_tools import check_number
from axilentra.probability._distribution_tools import create_distribution
from axilentra.results import Distribution


def generalized_error_distribution(
    shape: float | np.floating[Any],
    *,
    location: float | np.floating[Any] = 0,
    scale: float | np.floating[Any] = 1,
    backend: str | None = None,
) -> Distribution:
    r"""Create the generalized error distribution.

    This function is experimental and may change between releases.

    Parameters
    ----------
    shape : float
        Number above 0 that sets the form: 1 gives the Laplace distribution, 2 the normal
        distribution, and a large number nearly the uniform distribution. A smaller number
        means heavier tails.
    location : float, default 0
        Center of the distribution. It is the mean and the median.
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
        ``shape`` is not positive.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If SciPy is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If ``shape`` is above 20.

    Notes
    -----
    For the location 0 and the scale 1, the density for the shape :math:`p` is

    .. math::

        f(x) = \frac{\exp(-|x|^p)}{2 \, \Gamma(1 + 1 / p)} .

    The variance is :math:`\text{scale}^2 \, \Gamma(3 / p) / \Gamma(1 / p)`. For the shape 2,
    this is half of the squared scale, so the normal distribution with the standard deviation
    :math:`s` has the scale :math:`s \sqrt{2}`.

    Other sources write the same distribution with other parameters. Compare the formula
    before you use their numbers.

    See :doc:`/theory/probability/generalized_error_distribution` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.probability import distribution_quantile, generalized_error_distribution
    >>> normal = generalized_error_distribution(2, scale=2**0.5)
    >>> round(distribution_quantile(normal, 0.975), 2)
    1.96
    """
    shape = check_number(shape, "shape", above=0)
    return create_distribution(
        "generalized_error_distribution",
        {"shape": shape},
        location=location,
        scale=scale,
        backend=backend,
    )
