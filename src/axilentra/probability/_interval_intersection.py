"""Public interface of the intersection of intervals."""

from __future__ import annotations

from typing import SupportsIndex, cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_axis, check_declared_type, count_dimensions
from axilentra.results import Interval


def interval_intersection(
    lower: ArrayLike,
    upper: ArrayLike,
    *,
    axis: SupportsIndex = 0,
    backend: str | None = None,
) -> Interval:
    r"""Find the numbers that belong to all given intervals.

    This function is experimental and may change between releases.

    Parameters
    ----------
    lower, upper : array_like
        Lower and upper ends of closed intervals, with the same shape and at least one
        dimension. Give first all lower ends and then all upper ends: for the intervals
        from 14 to 18 and from 16 to 20, these are ``[14, 16]`` and ``[18, 20]``. Infinite ends are
        allowed for intervals without a limit on one side or both. ``NaN`` marks an
        interval that is empty or unknown. Elements are booleans, integers or
        floating-point numbers of at most 64 bits; Python integers of any size are
        converted to ``float``. Masked arrays, and complex, text and object data are not
        accepted.
    axis : int, default 0
        Axis along which the intervals of the same quantity follow each other. With the
        default, each row of a table holds one interval for each quantity. Use 1 if each
        row holds all intervals of one quantity. A wrong axis often gives ``NaN``, as if
        the intervals had no common number. Negative values count from the last axis.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    axilentra.results.Interval
        Ends of the intersection: two ``float`` for one dimension, otherwise two arrays
        without ``axis``. Both ends are ``NaN`` if the intervals have no common number, or
        an end is ``NaN``.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If the shapes differ, ``axis`` is out of range or contains no intervals, a lower
        end exceeds its upper end, a lower end is plus infinity, or an upper end is minus
        infinity.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.

    Notes
    -----
    The result for the intervals :math:`[l_k, u_k]` is

    .. math::

        \bigcap_k [l_k, u_k] = \left[\max_k l_k, \, \min_k u_k\right] ,

    or no number if the first end exceeds the second one. Intervals that only touch have
    one common number. There is no tolerance for rounding errors of the ends.

    The intersection of confidence intervals has a smaller confidence than each of them.
    If the interval :math:`k` misses the true value with a probability of at most
    :math:`\alpha_k`, the intersection misses it with a probability of at most
    :math:`\sum_k \alpha_k`. A narrow intersection does not mean a precise result: it
    often means that the intervals hardly agree.

    The calculation takes time and memory proportional to the number of intervals.

    See :doc:`/theory/probability/interval_intersection` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.probability import interval_intersection
    >>> interval_intersection([1, 2, 0], [5, 6, 4])
    Interval(lower=2.0, upper=4.0)
    >>> interval_intersection([0, 2], [1, 3])
    Interval(lower=nan, upper=nan)
    """
    check_declared_type(lower, "lower")
    check_declared_type(upper, "upper")
    dimensions = count_dimensions(lower, "lower")
    count_dimensions(upper, "upper")
    axis = check_axis(axis, dimensions)
    run = resolve_backend(
        "probability.interval_intersection", backend, dimensions=dimensions, parameters=("axis",)
    )
    return cast("Interval", run(lower, upper, axis))
