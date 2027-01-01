"""Public interface of the skewed t-distribution of Hansen."""

from __future__ import annotations

from typing import Any

import numpy as np

from axilentra.array_tools import check_number
from axilentra.probability._distribution_tools import create_distribution
from axilentra.results import Distribution


def skewed_student_t_distribution(
    degrees_of_freedom: float | np.floating[Any],
    skew: float | np.floating[Any],
    *,
    location: float | np.floating[Any] = 0,
    scale: float | np.floating[Any] = 1,
    backend: str | None = None,
) -> Distribution:
    r"""Create the skewed t-distribution of Hansen.

    This function is experimental and may change between releases.

    Parameters
    ----------
    degrees_of_freedom : float
        Number above 2. A small number means heavy tails.
    skew : float
        Number between -1 and 1, without both limits. A positive number makes the right tail
        longer, and a negative one the left tail. 0 gives Student's t-distribution.
    location : float, default 0
        Mean of the distribution.
    scale : float, default 1
        Standard deviation of the distribution, above 0.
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
        If a parameter is ``NaN`` or infinite, ``scale`` is not positive, or a
        shape parameter is outside its limits.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If SciPy is not installed.

    See Also
    --------
    student_t_distribution : The version with two equal sides.

    Notes
    -----
    For the mean 0 and the variance 1, the density for :math:`\eta` degrees of freedom and the
    skewness :math:`\lambda` is

    .. math::

        f(z) = b c \left(1 + \frac{1}{\eta - 2}
        \left(\frac{b z + a}{1 \mp \lambda}\right)^2\right)^{-(\eta + 1) / 2} ,

    with the minus sign for :math:`z < -a / b`, and the plus sign otherwise. Here,

    .. math::

        c = \frac{\Gamma((\eta + 1) / 2)}{\sqrt{\pi (\eta - 2)} \, \Gamma(\eta / 2)}, \qquad
        a = 4 \lambda c \, \frac{\eta - 2}{\eta - 1}, \qquad b^2 = 1 + 3 \lambda^2 - a^2 .

    The parameters differ from those of `student_t_distribution`: ``location`` and ``scale``
    are the mean and the standard deviation. With ``skew=0``, the result is Student's
    t-distribution with the scale :math:`\sqrt{(\eta - 2) / \eta}`.

    The skewness parameter is not the skewness of `axilentra.statistics.skewness`.

    See :doc:`/theory/probability/skewed_student_t_distribution` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.probability import distribution_cumulative, skewed_student_t_distribution
    >>> distribution = skewed_student_t_distribution(5, -0.3)
    >>> round(distribution_cumulative(distribution, 0), 3)
    0.442
    """
    degrees_of_freedom = check_number(degrees_of_freedom, "degrees_of_freedom", above=2)
    skew = check_number(skew, "skew", above=-1, below=1)
    return create_distribution(
        "skewed_student_t_distribution",
        {"degrees_of_freedom": degrees_of_freedom, "skew": skew},
        location=location,
        scale=scale,
        backend=backend,
    )
