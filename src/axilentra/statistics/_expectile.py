"""Public interface of the expectile."""

from __future__ import annotations

from typing import Any, SupportsIndex, cast, overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_axis, check_declared_type, check_number, count_dimensions


@overload
def expectile(
    values: ArrayLike,
    level: float | np.floating[Any],
    *,
    axis: None = None,
    backend: str | None = None,
) -> float: ...


@overload
def expectile(
    values: ArrayLike,
    level: float | np.floating[Any],
    *,
    axis: SupportsIndex,
    backend: str | None = None,
) -> float | NDArray[np.float64]: ...


def expectile(
    values: ArrayLike,
    level: float | np.floating[Any],
    *,
    axis: SupportsIndex | None = None,
    backend: str | None = None,
) -> float | NDArray[np.float64]:
    r"""Compute an expectile of the values.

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
    level : float
        Weight of the values above the result, between 0 and 1 without the
        limits. 0.5 gives the mean.
    axis : int or None, default None
        Axis along which the values form one sample; negative values count from
        the last axis. ``None`` uses all values as one sample.
    backend : str or None, default None
        ``"scipy"``, or ``None`` for the same. It needs the ``scipy`` extra:
        ``pip install "axilentra[scipy]"``.

    Returns
    -------
    float or numpy.ndarray
        A ``float`` if ``axis`` is ``None`` or the input has one dimension.
        Otherwise, a ``float64`` array with the shape of the input without
        ``axis``.

    Raises
    ------
    TypeError
        If the values, ``level``, ``axis`` or ``backend`` have an unsupported type.
    ValueError
        If there are no values, ``level`` is not between 0 and 1, ``axis`` is out
        of range, or nested sequences have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If SciPy is not installed.

    Notes
    -----
    The expectile at the level :math:`\alpha` is the number :math:`t` that solves

    .. math::

        \alpha \sum_i \max(x_i - t, 0) = (1 - \alpha) \sum_i \max(t - x_i, 0) .

    Missing values are not skipped: if a value of a sample is ``NaN``, the result
    is ``NaN``. ``pandas.NA`` gives ``NaN`` or raises `TypeError`, depending on how
    pandas converts it. If a sample contains infinities of one sign, the
    result is that infinity; with both signs, it is ``NaN``.

    SciPy solves the equation iteratively. Each step takes :math:`O(n)` time and
    memory for :math:`n` values; the number of steps does not grow with
    :math:`n`.

    See :doc:`/theory/statistics/expectile` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import expectile
    >>> round(expectile([0, 0, 4], 0.8), 6)
    2.666667
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    axis = None if axis is None else check_axis(axis, dimensions)
    level = check_number(level, "level", above=0, below=1)
    run = resolve_backend(
        "statistics.expectile",
        backend,
        dimensions=dimensions,
        parameters=() if axis is None else ("axis",),
    )
    return cast("float | NDArray[np.float64]", run(values, level, axis=axis))
