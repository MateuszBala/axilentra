"""Public interface of the hexosis."""

from __future__ import annotations

from typing import SupportsIndex, overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.statistics._normalized_cumulant import run_method


@overload
def hexosis(values: ArrayLike, *, axis: None = None, backend: str | None = None) -> float: ...


@overload
def hexosis(
    values: ArrayLike, *, axis: SupportsIndex, backend: str | None = None
) -> float | NDArray[np.float64]: ...


def hexosis(
    values: ArrayLike, *, axis: SupportsIndex | None = None, backend: str | None = None
) -> float | NDArray[np.float64]:
    r"""Compute the hexosis, the normalized cumulant of order 6.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Real numbers: a sequence such as a list or tuple, or an array with at
        least one dimension. Elements are booleans, integers or floating-point
        numbers of at most 64 bits; Python integers of any size are converted
        to ``float``. Iterators, masked arrays, and complex, text and object
        data are not accepted. A pandas ``DataFrame`` is accepted if every value
        is such a number, even if its columns have nullable types.
    axis : int or None, default None
        Axis along which the values form one sample; negative values count from
        the last axis. ``None`` uses all values as one sample.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    float or numpy.ndarray
        A ``float`` if ``axis`` is ``None`` or the input has one dimension.
        Otherwise, a ``float64`` array with the shape of the input without
        ``axis``. The result has no unit.

    Raises
    ------
    TypeError
        If the values, ``axis`` or ``backend`` have an unsupported type.
    ValueError
        If there are no values, ``axis`` is out of range, or nested sequences
        have unequal lengths.
    OverflowError
        If a Python integer, or a sum or a deviation of finite values, exceeds
        the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.

    Notes
    -----
    With the cumulants :math:`\kappa_n` of the values, see `cumulant`, the hexosis is

    .. math::

        \lambda_6 = \frac{\kappa_6}{\kappa_2^3}
        = \frac{m_6}{m_2^3} - 15 \lambda_4 - 10 \lambda_3^2 - 15 ,

    where :math:`m_n` are the central moments, :math:`\lambda_3` the skewness and
    :math:`\lambda_4` the excess kurtosis.

    It is 0 for a normal distribution. The name is uncommon, and its source gives several
    definitions with different divisors. This one divides by a power of the variance, as
    for `skewness` and `kurtosis`.

    **The result needs a lot of data.** A few extreme values determine it. For 1000 values
    from a normal distribution, the result has a standard deviation of about 0.85
    instead of being 0.

    This is the hexosis of the given values. As an estimate for a population, it is biased.

    The result does not change if all values are shifted or multiplied by a positive
    number, up to rounding. If all values of a sample are equal, it is ``NaN``, without a
    warning.

    Missing values are not skipped: if a value of a sample is ``NaN`` or infinite, the
    result is ``NaN``. ``pandas.NA`` gives ``NaN`` or raises `TypeError`, depending on how
    pandas converts it.

    The calculation takes :math:`O(N)` time and memory.

    See :doc:`/theory/statistics/higher_normalized_cumulants` for the theory and worked examples.

    Examples
    --------
    >>> from axilentra.statistics import hexosis
    >>> round(hexosis([0, 0, 0, 4]), 4)
    -11.5556
    """
    return run_method("statistics.hexosis", values, axis, backend)
