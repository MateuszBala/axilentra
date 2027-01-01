"""Public interface of the quantile of a distribution."""

from __future__ import annotations

from typing import overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import to_real_array
from axilentra.errors import ConvergenceError
from axilentra.probability._distribution_tools import check_type, evaluate_distribution
from axilentra.results import Distribution


@overload
def distribution_quantile(distribution: Distribution, probabilities: float) -> float: ...


@overload
def distribution_quantile(
    distribution: Distribution, probabilities: ArrayLike
) -> float | NDArray[np.float64]: ...


def distribution_quantile(
    distribution: Distribution, probabilities: ArrayLike
) -> float | NDArray[np.float64]:
    r"""Compute the point below which a given part of the values lies.

    This function is experimental and may change between releases.

    Parameters
    ----------
    distribution : axilentra.results.Distribution
        Distribution from a function such as `student_t_distribution`.
    probabilities : array_like
        One probability from 0 to 1, or an array of them with any shape. For example, 0.95
        gives the point that 95% of the values do not exceed. Elements are integers or
        floating-point numbers of at most 64 bits. Booleans, masked arrays, and complex,
        text and object data are not accepted.

    Returns
    -------
    float or numpy.ndarray
        Quantile of each probability. A ``float`` for one probability, or a ``float64`` array
        with the shape of ``probabilities``. ``NaN`` gives ``NaN``. The probabilities 0 and 1
        give the ends of the distribution, which are often infinite.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If a probability is below 0 or above 1, or nested sequences have unequal lengths.
    OverflowError
        If a quantile exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If a quantile cannot be computed accurately.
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
    axilentra.statistics.quantile : Quantile of data.

    Notes
    -----
    The result is the inverse of `distribution_cumulative`: :math:`F(Q(p)) = p`.

    A probability very close to 1 loses digits: ``1 - 1e-17`` is stored as 1. For such a high
    quantile, use the small probability with the mirrored distribution, and change the sign
    of the result. For all distributions of this version, the mirrored distribution has the
    location and the skewness with the opposite sign, and the same other parameters.

    The calculation uses the backend that was selected when the distribution was created.

    Examples
    --------
    >>> from axilentra.probability import distribution_quantile, student_t_distribution
    >>> round(distribution_quantile(student_t_distribution(4), 0.95), 4)
    2.1318
    """
    check_type(distribution)
    array = to_real_array(probabilities, "probabilities")
    if array.dtype == bool:
        raise TypeError("probabilities must be real numbers, not booleans")
    flat = np.asarray(array, dtype=np.float64).ravel()
    outside = (flat < 0) | (flat > 1)
    if outside.any():
        raise ValueError(f"probabilities must be from 0 to 1, not {flat[outside][0]}")
    result = np.full(flat.shape, np.nan)
    result[flat == 0], result[flat == 1] = evaluate_distribution(distribution, "support")
    inside = (flat > 0) & (flat < 1)
    if inside.any():
        values = evaluate_distribution(distribution, "quantile", flat[inside])
        for wrong, error, reason in (
            (np.isinf(values), OverflowError, "exceeds the range of double precision"),
            (np.isnan(values), ConvergenceError, "cannot be computed"),
        ):
            if wrong.any():
                probability = flat[inside][wrong][0]
                raise error(f"the quantile for the probability {probability} {reason}")
        result[inside] = values
    return result.reshape(array.shape) if array.ndim else float(result[0])
