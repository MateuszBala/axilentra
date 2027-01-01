"""Public interface of the Student's t-distribution."""

from __future__ import annotations

from typing import Any

import numpy as np

from axilentra.array_tools import check_number
from axilentra.probability._distribution_tools import create_distribution
from axilentra.results import Distribution


def student_t_distribution(
    degrees_of_freedom: float | np.floating[Any],
    *,
    location: float | np.floating[Any] = 0,
    scale: float | np.floating[Any] = 1,
    backend: str | None = None,
) -> Distribution:
    r"""Create Student's t-distribution.

    This function is experimental and may change between releases.

    Parameters
    ----------
    degrees_of_freedom : float
        Number above 0. A small number means heavy tails, so extreme values are common. A
        large number gives nearly the normal distribution.
    location : float, default 0
        Center of the distribution. It is the median, and the mean if there is one.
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
        ``degrees_of_freedom`` is not positive.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If SciPy is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If ``degrees_of_freedom`` is below 0.1.

    See Also
    --------
    skewed_student_t_distribution : A version with two different sides.

    Notes
    -----
    For the location 0 and the scale 1, the density for :math:`\nu` degrees of freedom is

    .. math::

        f(x) = \frac{\Gamma((\nu + 1) / 2)}{\sqrt{\nu \pi} \, \Gamma(\nu / 2)}
        \left(1 + \frac{x^2}{\nu}\right)^{-(\nu + 1) / 2} .

    The mean exists for :math:`\nu > 1`. The variance is
    :math:`\text{scale}^2 \, \nu / (\nu - 2)` for :math:`\nu > 2`, and does not exist
    otherwise. For the standard deviation :math:`s`, use the scale
    :math:`s \sqrt{(\nu - 2) / \nu}`.

    Some quantiles for extremely small probabilities, such as 1e-164 for three degrees of
    freedom, cannot be computed and raise `axilentra.errors.ConvergenceError`. Very close to
    the center, for 1 and 4 degrees of freedom, SciPy has errors up to about 3e-9 of the
    cumulative probability and 3e-8 scales of the quantile.

    See :doc:`/theory/probability/student_t_distribution` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.probability import distribution_quantile, student_t_distribution
    >>> distribution = student_t_distribution(4)
    >>> round(distribution_quantile(distribution, 0.01), 3)
    -3.747
    """
    degrees_of_freedom = check_number(degrees_of_freedom, "degrees_of_freedom", above=0)
    return create_distribution(
        "student_t_distribution",
        {"degrees_of_freedom": degrees_of_freedom},
        location=location,
        scale=scale,
        backend=backend,
    )
