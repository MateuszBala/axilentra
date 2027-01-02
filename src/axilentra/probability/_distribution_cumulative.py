"""Public interface of the cumulative probability of a distribution."""

from __future__ import annotations

from typing import overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.probability._distribution_tools import evaluate_points
from axilentra.results import Distribution


@overload
def distribution_cumulative(distribution: Distribution, points: float) -> float: ...


@overload
def distribution_cumulative(
    distribution: Distribution, points: ArrayLike
) -> float | NDArray[np.float64]: ...


def distribution_cumulative(
    distribution: Distribution, points: ArrayLike
) -> float | NDArray[np.float64]:
    r"""Compute the probability of a value up to a point.

    This function is experimental and may change between releases.

    Parameters
    ----------
    distribution : axilentra.results.Distribution
        Distribution from a function such as `student_t_distribution`.
    points : array_like
        One point, or an array of points with any shape. Elements are booleans, integers or
        floating-point numbers of at most 64 bits; Python integers of any size are converted
        to ``float``. Masked arrays, and complex, text and object data are not accepted.

    Returns
    -------
    float or numpy.ndarray
        Probability of a value up to each point. It is 0 at minus infinity and 1 at infinity.
        A ``float`` for one point, or a ``float64`` array with the shape of ``points``.
        ``NaN`` gives ``NaN``.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If nested sequences have unequal lengths.
    OverflowError
        If a Python integer, or a point divided by the scale, exceeds the range of double
        precision.
    axilentra.errors.ConvergenceError
        If a result cannot be computed accurately.
    axilentra.errors.UnknownBackendError
        If the backend stored in the distribution does not exist in this version.
    axilentra.errors.BackendUnavailableError
        If the package of the backend is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If the backend cannot compute this quantity, or does not support the parameters.
    axilentra.errors.UnknownMethodError
        If the function named in the distribution does not exist in this version.

    See Also
    --------
    distribution_density : Density at a point.
    distribution_quantile : Point below which a given part of the values lies.

    Notes
    -----
    The result is :math:`F(x) = P(X \le x)`. The probability of a value from :math:`a` to
    :math:`b` is :math:`F(b) - F(a)`.

    For the small probability of a value above a high point, ``1 - F(x)`` loses digits. Use
    the mirrored distribution at ``-x`` instead. For all distributions of this version, it has
    the location and the skewness with the opposite sign, and the same other parameters.

    The calculation uses the backend that was selected when the distribution was created.

    Examples
    --------
    >>> from axilentra.probability import distribution_cumulative, student_t_distribution
    >>> round(distribution_cumulative(student_t_distribution(4), 1.5), 6)
    0.896

    The probability of a value above 10,000, with all digits:

    >>> print(f"{distribution_cumulative(student_t_distribution(4), -10_000):.3g}")
    3e-16
    """
    return evaluate_points(distribution, points, "cumulative")
