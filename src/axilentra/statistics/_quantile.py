"""Public interface of the empirical quantiles."""

from __future__ import annotations

from typing import SupportsIndex, cast, overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import (
    check_axis,
    check_declared_type,
    check_probabilities,
    count_dimensions,
)


@overload
def quantile(
    values: ArrayLike, probabilities: float, *, axis: None = None, backend: str | None = None
) -> float: ...


@overload
def quantile(
    values: ArrayLike,
    probabilities: ArrayLike,
    *,
    axis: SupportsIndex | None = None,
    backend: str | None = None,
) -> float | NDArray[np.float64]: ...


def quantile(
    values: ArrayLike,
    probabilities: ArrayLike,
    *,
    axis: SupportsIndex | None = None,
    backend: str | None = None,
) -> float | NDArray[np.float64]:
    r"""Compute empirical quantiles of real numbers.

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
    probabilities : array_like
        One number or a one-dimensional sequence of numbers from 0 to 1, for
        example 0.5 for the median.
    axis : int or None, default None
        Axis along which the values form one sample; negative values count from
        the last axis. ``None`` uses all values as one sample.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    float or numpy.ndarray
        For one probability: a ``float`` if ``axis`` is ``None`` or the input has
        one dimension, otherwise a ``float64`` array with the shape of the input
        without ``axis``. For a sequence of probabilities: a ``float64`` array of
        such results, with the probabilities along its first axis.

    Raises
    ------
    TypeError
        If the values, ``probabilities``, ``axis`` or ``backend`` have an
        unsupported type.
    ValueError
        If there are no values, ``probabilities`` are outside 0 to 1 or have more
        than one dimension, ``axis`` is out of range, or nested sequences have
        unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.

    Notes
    -----
    Let :math:`x_{(1)} \le \dots \le x_{(n)}` be the ordered values. The quantile
    at :math:`p` interpolates linearly between the two values next to position
    :math:`1 + p(n - 1)`. This is type 7 of Hyndman and Fan, the default of
    `numpy.quantile` and R. Other definitions give other results, mainly for
    small samples.

    The median of several forecasts, with one forecast per row and ``axis=0``, is called a
    median ensemble.

    Missing values are not skipped: if a value of a sample is ``NaN``, the result
    is ``NaN``. ``pandas.NA`` gives ``NaN`` or raises `TypeError`, depending on how
    pandas converts it. Infinities are ordered like other values; the
    result is ``NaN`` if it lies strictly between both infinities.

    The calculation takes :math:`O(n)` time and memory for :math:`n` values and a
    fixed number of probabilities.

    See :doc:`/theory/statistics/quantile` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import quantile
    >>> quantile([1, 2, 4, 8], 0.5)
    3.0
    >>> quantile([1, 2, 4, 8], [0, 0.25, 1]).tolist()
    [1.0, 1.75, 8.0]
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    axis = None if axis is None else check_axis(axis, dimensions)
    levels = check_probabilities(probabilities)
    run = resolve_backend(
        "statistics.quantile",
        backend,
        dimensions=dimensions,
        parameters=() if axis is None else ("axis",),
    )
    return cast("float | NDArray[np.float64]", run(values, levels, axis=axis))
