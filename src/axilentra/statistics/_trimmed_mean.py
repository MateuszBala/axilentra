"""Public interface of the trimmed mean."""

from __future__ import annotations

from typing import Any, SupportsIndex, cast, overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import (
    check_axis,
    check_declared_type,
    check_number,
    count_dimensions,
)


@overload
def trimmed_mean(
    values: ArrayLike,
    proportion: float | np.floating[Any],
    *,
    axis: None = None,
    backend: str | None = None,
) -> float: ...


@overload
def trimmed_mean(
    values: ArrayLike,
    proportion: float | np.floating[Any],
    *,
    axis: SupportsIndex,
    backend: str | None = None,
) -> float | NDArray[np.float64]: ...


def trimmed_mean(
    values: ArrayLike,
    proportion: float | np.floating[Any],
    *,
    axis: SupportsIndex | None = None,
    backend: str | None = None,
) -> float | NDArray[np.float64]:
    r"""Compute the mean without the smallest and the largest values.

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
    proportion : float
        Share of the values to remove from **each** side, at least 0 and below
        0.5. For example, 0.1 removes the smallest 10% and the largest 10%.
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
        If the values, ``proportion``, ``axis`` or ``backend`` have an
        unsupported type.
    ValueError
        If there are no values, ``proportion`` or ``axis`` is out of range, or
        nested sequences have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.

    Notes
    -----
    Let :math:`x_{(1)} \le \dots \le x_{(n)}` be the ordered values and
    :math:`\alpha` the proportion. The result is

    .. math::

        \frac{1}{n - 2g} \sum_{i=g+1}^{n-g} x_{(i)} ,
        \qquad g = \lfloor n \alpha \rfloor .

    If :math:`n \alpha` is below 1 (see the rounding rule below), no value is removed,
    and the result is the mean. Up to
    :math:`g` arbitrarily wrong values cannot move the result out of the range of the
    other values. For skewed data, the result estimates another quantity than the mean.

    A product :math:`n \alpha` that differs from an integer by less than a relative
    :math:`2^{-48}` counts as this integer. So 0.29 removes 29 of 100 values from each
    side. ``scipy.stats.trim_mean`` removes 28, because ``0.29 * 100`` is rounded down
    to a number below 29.

    Missing values are not skipped: if a value of a sample is ``NaN``, the result
    is ``NaN``, even if the value would be removed. ``pandas.NA`` gives ``NaN`` or
    raises `TypeError`, depending on how pandas converts it. Infinities are ordered
    like other values and matter only if they remain. If both infinities remain, the
    result is ``NaN``.

    The calculation takes :math:`O(n)` time and memory for :math:`n` values.

    See :doc:`/theory/statistics/trimmed_mean` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import trimmed_mean
    >>> trimmed_mean([2, 3, 4, 7, 95], 0.2)
    4.666666666666667
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    axis = None if axis is None else check_axis(axis, dimensions)
    proportion = check_number(proportion, "proportion", minimum=0, below=0.5)
    run = resolve_backend(
        "statistics.trimmed_mean",
        backend,
        dimensions=dimensions,
        parameters=() if axis is None else ("axis",),
    )
    return cast("float | NDArray[np.float64]", run(values, proportion, axis=axis))
