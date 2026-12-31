"""Public interface of the cumulant."""

from __future__ import annotations

from typing import SupportsIndex, cast, overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_axis, check_declared_type, check_integer, count_dimensions


@overload
def cumulant(
    values: ArrayLike, order: SupportsIndex, *, axis: None = None, backend: str | None = None
) -> float: ...


@overload
def cumulant(
    values: ArrayLike, order: SupportsIndex, *, axis: SupportsIndex, backend: str | None = None
) -> float | NDArray[np.float64]: ...


def cumulant(
    values: ArrayLike,
    order: SupportsIndex,
    *,
    axis: SupportsIndex | None = None,
    backend: str | None = None,
) -> float | NDArray[np.float64]:
    r"""Compute a cumulant of the values.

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
    order : int
        Order of the cumulant, at least 1. Order 1 is the mean, order 2 the
        variance, and order 3 the third central moment.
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
        ``axis``.

    Raises
    ------
    TypeError
        If the values, ``order``, ``axis`` or ``backend`` have an unsupported type.
    ValueError
        If there are no values, ``order`` is less than 1, ``axis`` is out of
        range, or nested sequences have unequal lengths.
    OverflowError
        If a Python integer, a cumulant of finite values, or an intermediate
        result exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.

    See Also
    --------
    axilentra.probability.edgeworth_expansion : Approximate a density from cumulants.
    axilentra.probability.gram_charlier_expansion : Approximate a density from cumulants.

    Notes
    -----
    The cumulants :math:`\kappa_n` follow from the central moments
    :math:`m_n = \frac{1}{N} \sum_i (x_i - \bar{x})^n` of the :math:`N` values:

    .. math::

        \kappa_1 = \bar{x}, \qquad
        \kappa_n = m_n - \sum_{k=2}^{n-2} \binom{n-1}{k-1} \kappa_k m_{n-k}
        \quad (n \ge 2) .

    These are the cumulants of the given values. As estimates for a population,
    they are biased for :math:`n \ge 2`; for example, order 2 divides by
    :math:`N` and not by :math:`N - 1`.

    `skewness` and `kurtosis` are the cumulants of order 3 and 4 without units.

    Cumulants of high order are small differences of large terms and depend
    strongly on a few extreme values.

    Missing values are not skipped: if a value of a sample is ``NaN``, the result
    is ``NaN``. ``pandas.NA`` gives ``NaN`` or raises `TypeError`, depending on how
    pandas converts it. A sample with an infinity gives ``NaN`` for
    orders from 2; for order 1, the result is that of the mean.

    The calculation takes :math:`O(N n + n^2)` time and :math:`O(N)` memory.

    See :doc:`/theory/statistics/cumulant` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import cumulant
    >>> cumulant([0, 0, 0, 4], 3)
    6.0
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    axis = None if axis is None else check_axis(axis, dimensions)
    order = check_integer(order, "order", minimum=1)
    run = resolve_backend(
        "statistics.cumulant",
        backend,
        dimensions=dimensions,
        parameters=() if axis is None else ("axis",),
    )
    return cast("float | NDArray[np.float64]", run(values, order, axis=axis))
