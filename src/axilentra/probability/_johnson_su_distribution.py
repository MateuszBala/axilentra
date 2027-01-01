"""Public interface of the Johnson SU distribution."""

from __future__ import annotations

from typing import Any

import numpy as np

from axilentra.array_tools import check_number
from axilentra.probability._distribution_tools import create_distribution
from axilentra.results import Distribution


def johnson_su_distribution(
    skew: float | np.floating[Any],
    tail: float | np.floating[Any],
    *,
    location: float | np.floating[Any] = 0,
    scale: float | np.floating[Any] = 1,
    backend: str | None = None,
) -> Distribution:
    r"""Create the Johnson SU distribution.

    This function is experimental and may change between releases.

    Parameters
    ----------
    skew : float
        Any number. Be careful with the sign: a positive number makes the *left* tail longer,
        and a negative one the right tail. This is the opposite of the other distributions of
        this module. 0 gives two equal sides.
    tail : float
        Number above 0. A smaller number means heavier tails.
    location : float, default 0
        Shift of the distribution. It is the median and the mean only for ``skew=0``.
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
        ``tail`` is not positive.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If SciPy is not installed.

    Notes
    -----
    With ``skew`` as :math:`\gamma`, ``tail`` as :math:`\delta`, ``location`` as :math:`\xi`,
    and ``scale`` as :math:`\lambda`, the variable

    .. math::

        Z = \gamma + \delta \, \operatorname{arsinh}\left(\frac{X - \xi}{\lambda}\right)

    has the standard normal distribution. The median of :math:`X` is
    :math:`\xi - \lambda \sinh(\gamma / \delta)`.

    The sign of the skewness follows the literature and SciPy, so published parameters can be
    used without a change.

    See :doc:`/theory/probability/johnson_su_distribution` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.probability import distribution_quantile, johnson_su_distribution
    >>> distribution = johnson_su_distribution(-1, 2)
    >>> distribution_quantile(distribution, [0.01, 0.5, 0.99]).round(2).tolist()
    [-0.71, 0.52, 2.54]
    """
    skew = check_number(skew, "skew")
    tail = check_number(tail, "tail", above=0)
    return create_distribution(
        "johnson_su_distribution",
        {"skew": skew, "tail": tail},
        location=location,
        scale=scale,
        backend=backend,
    )
