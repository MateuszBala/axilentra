"""Public interface of the z-score."""

from __future__ import annotations

from typing import SupportsIndex, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import (
    check_axis,
    check_declared_type,
    check_integer,
    count_dimensions,
)


def zscore(
    values: ArrayLike,
    *,
    axis: SupportsIndex | None = None,
    ddof: SupportsIndex = 0,
    backend: str | None = None,
) -> NDArray[np.float64]:
    r"""Compute the z-scores of real numbers.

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
    ddof : int, default 0
        Number subtracted from the count :math:`n` in the divisor of the
        variance. 0 describes the given values; 1 estimates the variance of a
        population from a sample.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with the shape of the input.

    Raises
    ------
    TypeError
        If the values, ``axis``, ``ddof`` or ``backend`` have an unsupported type.
    ValueError
        If there are no values, ``axis`` is out of range, ``ddof`` is negative or
        not smaller than the number of values in a sample, or nested sequences
        have unequal lengths.
    OverflowError
        If a Python integer, or a sum or a deviation of finite values, exceeds
        the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.

    Notes
    -----
    The z-score of :math:`x_i` is :math:`z_i = (x_i - \bar{x}) / s` with the mean
    :math:`\bar{x}` and the standard deviation
    :math:`s = \sqrt{\sum_i (x_i - \bar{x})^2 / (n - d)}`, where :math:`d` is ``ddof``.

    All z-scores of a sample are ``NaN`` if its values are all equal, because
    :math:`s = 0`, or if one of them is ``NaN`` or infinite. No warning is given.
    ``pandas.NA`` gives ``NaN`` or raises `TypeError`, depending on how pandas
    converts it.

    The calculation takes :math:`O(n)` time and memory for :math:`n` values.

    See :doc:`/theory/statistics/zscore` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import zscore
    >>> zscore([1, 1, 3, 3]).tolist()
    [-1.0, -1.0, 1.0, 1.0]
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    axis = None if axis is None else check_axis(axis, dimensions)
    ddof = check_integer(ddof, "ddof", minimum=0)
    run = resolve_backend(
        "statistics.zscore",
        backend,
        dimensions=dimensions,
        parameters=("ddof",) if axis is None else ("axis", "ddof"),
    )
    return cast("NDArray[np.float64]", run(values, axis=axis, ddof=ddof))
