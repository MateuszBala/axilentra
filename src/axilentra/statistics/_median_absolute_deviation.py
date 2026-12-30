"""Public interface of the median absolute deviation."""

from __future__ import annotations

from typing import SupportsIndex, cast, overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_axis, check_declared_type, count_dimensions


@overload
def median_absolute_deviation(
    values: ArrayLike, *, axis: None = None, backend: str | None = None
) -> float: ...


@overload
def median_absolute_deviation(
    values: ArrayLike, *, axis: SupportsIndex, backend: str | None = None
) -> float | NDArray[np.float64]: ...


def median_absolute_deviation(
    values: ArrayLike, *, axis: SupportsIndex | None = None, backend: str | None = None
) -> float | NDArray[np.float64]:
    r"""Compute the median absolute deviation from the median.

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
        ``axis``.

    Raises
    ------
    TypeError
        If the values, ``axis`` or ``backend`` have an unsupported type.
    ValueError
        If there are no values, ``axis`` is out of range, or nested sequences
        have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.

    Notes
    -----
    The deviation is :math:`\operatorname{med}_i |x_i - \operatorname{med}_j x_j|`.
    The median of an even number of values is the mean of the two middle ones.
    The result is not scaled: multiply it by about 1.4826 to estimate the
    standard deviation of normally distributed data.

    Missing values are not skipped: if a value of a sample is ``NaN``, the result
    is ``NaN``. ``pandas.NA`` gives ``NaN`` or raises `TypeError`, depending on how
    pandas converts it. If the median is infinite, the result is
    also ``NaN``. Otherwise, infinities count as infinitely distant values.

    The calculation takes :math:`O(n)` time and memory for :math:`n` values.

    See :doc:`/theory/statistics/median_absolute_deviation` for the theory and a
    worked example.

    Examples
    --------
    >>> from axilentra.statistics import median_absolute_deviation
    >>> median_absolute_deviation([1, 2, 3, 4, 100])
    1.0
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    axis = None if axis is None else check_axis(axis, dimensions)
    run = resolve_backend(
        "statistics.median_absolute_deviation",
        backend,
        dimensions=dimensions,
        parameters=() if axis is None else ("axis",),
    )
    return cast("float | NDArray[np.float64]", run(values, axis=axis))
