"""Public interface of the rolling median absolute deviation."""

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


def rolling_median_absolute_deviation(
    values: ArrayLike,
    window: SupportsIndex,
    *,
    axis: SupportsIndex = 0,
    backend: str | None = None,
) -> NDArray[np.float64]:
    r"""Compute the median absolute deviation of each window of consecutive values.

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
    window : int
        Number of consecutive values per window, from 1 to the length of ``axis``.
    axis : int, default 0
        Axis along which the windows move; negative values count from the last
        axis. By default, the rows of a table are consecutive observations.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with the shape of the input, except that ``axis`` has the
        length ``n - window + 1`` for ``n`` values. Element ``k`` belongs to the values
        from ``k`` to ``k + window - 1``.

    Raises
    ------
    TypeError
        If the values, ``window``, ``axis`` or ``backend`` have an unsupported
        type.
    ValueError
        If there are no values, ``window`` or ``axis`` is out of range, or nested
        sequences have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.

    Notes
    -----
    Each result equals `median_absolute_deviation` of its window. It is not scaled:
    for normally distributed data and large windows, multiply it by about 1.4826 to
    estimate the standard deviation. Small windows give smaller results on average.

    There are no results for incomplete windows at the ends. To assign a result to a
    time, use the last value of its window if later values are not known yet, or the
    middle one for a window with an odd length.

    A ``NaN`` affects only the windows that contain it. ``pandas.NA`` gives ``NaN``
    or raises `TypeError`, depending on how pandas converts it. A result is also
    ``NaN`` if the median of the window is infinite.

    The calculation takes :math:`O(nw)` time for :math:`n` values and the window
    :math:`w`. The memory is :math:`O(n + w)`, because the windows are processed in
    blocks.

    See :doc:`/theory/statistics/rolling_median_absolute_deviation` for the theory and
    a worked example.

    Examples
    --------
    >>> from axilentra.statistics import rolling_median_absolute_deviation
    >>> rolling_median_absolute_deviation([2, 4, 3, 30, 5, 6, 8], 3).tolist()
    [1.0, 1.0, 2.0, 1.0, 1.0]
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    axis = check_axis(axis, dimensions)
    window = check_integer(window, "window", minimum=1)
    run = resolve_backend(
        "statistics.rolling_median_absolute_deviation",
        backend,
        dimensions=dimensions,
        parameters=("axis",),
    )
    return cast("NDArray[np.float64]", run(values, window, axis=axis))
