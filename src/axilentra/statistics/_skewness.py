"""Public interface of the skewness."""

from __future__ import annotations

from typing import SupportsIndex, overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.statistics._normalized_cumulant import run_method


@overload
def skewness(values: ArrayLike, *, axis: None = None, backend: str | None = None) -> float: ...


@overload
def skewness(
    values: ArrayLike, *, axis: SupportsIndex, backend: str | None = None
) -> float | NDArray[np.float64]: ...


def skewness(
    values: ArrayLike, *, axis: SupportsIndex | None = None, backend: str | None = None
) -> float | NDArray[np.float64]:
    r"""Compute the skewness, a measure of asymmetry.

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
    For the central moments :math:`m_n = \frac{1}{N} \sum_i (x_i - \bar{x})^n` of the
    :math:`N` values, the skewness is

    .. math::

        \lambda_3 = \frac{m_3}{m_2^{3/2}} .

    It is 0 for symmetric data, usually positive if the tail with larger values is longer,
    and usually negative if the other one is. A skewness of 0 does not prove symmetry.

    This is the skewness of the given values. As an estimate for a population, it is
    biased. For :math:`N > 2`, the factor :math:`\sqrt{N(N-1)}/(N-2)` gives the adjusted
    version that some programs show; it is 1.02 for 100 values.

    The result does not change if all values are shifted or multiplied by a positive
    number, up to rounding. If all values of a sample are equal, it is ``NaN``, without a
    warning.

    Missing values are not skipped: if a value of a sample is ``NaN`` or infinite, the
    result is ``NaN``. ``pandas.NA`` gives ``NaN`` or raises `TypeError`, depending on how
    pandas converts it.

    The calculation takes :math:`O(N)` time and memory.

    See :doc:`/theory/statistics/skewness` for the theory and worked examples.

    Examples
    --------
    >>> from axilentra.statistics import skewness
    >>> round(skewness([0, 0, 0, 4]), 4)
    1.1547
    """
    return run_method("statistics.skewness", values, axis, backend)
