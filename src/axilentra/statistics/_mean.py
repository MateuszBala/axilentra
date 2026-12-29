"""Public interface of the arithmetic mean."""

from __future__ import annotations

from typing import TYPE_CHECKING, SupportsIndex, cast, overload

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_axis, check_declared_type, count_dimensions

if TYPE_CHECKING:
    import numpy as np
    from numpy.typing import ArrayLike, NDArray


@overload
def mean(values: ArrayLike, *, axis: None = None, backend: str | None = None) -> float: ...


@overload
def mean(
    values: ArrayLike, *, axis: SupportsIndex, backend: str | None = None
) -> float | NDArray[np.float64]: ...


def mean(
    values: ArrayLike, *, axis: SupportsIndex | None = None, backend: str | None = None
) -> float | NDArray[np.float64]:
    r"""Compute the arithmetic mean of real numbers.

    The mean of :math:`x_1, \ldots, x_n` is their sum divided by their count,
    :math:`\bar{x} = \frac{1}{n} \sum_{i=1}^{n} x_i`. Values are converted to
    double precision before they are added. The input is not modified.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Real numbers: a sequence such as a list or tuple, or an array with at
        least one dimension. Elements are booleans, integers or floating-point
        numbers of at most 64 bits; Python integers of any size are converted
        to ``float``. Iterators, masked arrays, and complex, text and object
        data are not accepted. The ``"numpy"`` backend also accepts a pandas
        ``DataFrame`` if every value is such a number, even if its columns have
        nullable types. Missing values (``pandas.NA``) are never skipped: they
        give ``NaN`` or raise `TypeError`, depending on how pandas converts them.
    axis : int or None, default None
        Axis along which the means are computed; negative values count from
        the last axis. ``None`` computes one mean of all values. The
        ``"native"`` backend supports only ``None``.
    backend : str or None, default None
        ``"native"`` uses the standard library and supports one-dimensional
        input. ``"numpy"`` supports any number of dimensions and needs the
        ``numpy`` extra. ``None`` selects ``"native"``. The backend is never
        chosen by input type or replaced with another one.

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
        If there are no values to average, ``axis`` is out of range, or nested
        sequences have unequal lengths.
    OverflowError
        If a finite value or a sum of finite values exceeds the range of
        double precision, even if the mean itself would not. Intermediate sums
        count, so this can depend on the backend and the order of values.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the backend does not support the number of dimensions or ``axis``.
    axilentra.errors.BackendUnavailableError
        If the backend needs a package that is not installed.

    Notes
    -----
    If any averaged value is ``NaN``, or both infinities occur, the result is
    ``NaN``. One kind of infinity gives that infinity.

    The backends round differently. ``"native"`` uses `math.fsum`, which avoids
    the accumulation of rounding errors. ``"numpy"`` uses `numpy.mean` in
    double precision, whose error can be large relative to the result when
    large values cancel.

    Both backends take :math:`O(n)` time for :math:`n` values. ``"native"`` is
    not vectorized: it handles array elements as separate Python objects.

    See :doc:`/theory/statistics/arithmetic_mean` for the theory, accuracy and
    a worked example.

    Examples
    --------
    >>> from axilentra.statistics import mean
    >>> mean([1, 2, 6])
    3.0
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    axis = None if axis is None else check_axis(axis, dimensions)
    run = resolve_backend(
        "statistics.mean",
        backend,
        dimensions=dimensions,
        parameters=() if axis is None else ("axis",),
    )
    result = run(values) if axis is None else run(values, axis=axis)
    return cast("float | NDArray[np.float64]", result)
