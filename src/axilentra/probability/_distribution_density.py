"""Public interface of the density of a distribution."""

from __future__ import annotations

from typing import overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.probability._distribution_tools import evaluate_points
from axilentra.results import Distribution


@overload
def distribution_density(distribution: Distribution, points: float) -> float: ...


@overload
def distribution_density(
    distribution: Distribution, points: ArrayLike
) -> float | NDArray[np.float64]: ...


def distribution_density(
    distribution: Distribution, points: ArrayLike
) -> float | NDArray[np.float64]:
    r"""Compute the density of a distribution.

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
        Density at each point. It is 0 at minus infinity and infinity.
        A ``float`` for one point, or a ``float64`` array with the shape of ``points``.
        ``NaN`` gives ``NaN``.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If nested sequences have unequal lengths.
    OverflowError
        If a density or a Python integer exceeds the range of double precision.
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
    distribution_cumulative : Probability of a value up to a point.
    distribution_quantile : Point below which a given part of the values lies.

    Notes
    -----
    The density shows where values are common. It is not a probability and can be larger than
    1. The probability of a range is the difference of two values of `distribution_cumulative`.

    A density that is too small for double precision becomes 0. If the scale is extremely small,
    such as 1e-80, a larger density far from the center can also lose digits or become 0. Use a
    unit in which the scale is closer to 1 then.

    The calculation uses the backend that was selected when the distribution was created.

    Examples
    --------
    >>> from axilentra.probability import distribution_density, student_t_distribution
    >>> round(distribution_density(student_t_distribution(4), 0), 6)
    0.375
    """
    return evaluate_points(distribution, points, "density")
