"""Public interface of the conditional empirical quantiles."""

from __future__ import annotations

from typing import Any, cast, overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import (
    check_number,
    check_probabilities,
    check_single_variable,
    to_numbers,
)


@overload
def conditional_quantile(
    x: ArrayLike,
    y: ArrayLike,
    points: float,
    probabilities: float,
    *,
    radius: float | np.floating[Any],
    backend: str | None = None,
) -> float: ...


@overload
def conditional_quantile(
    x: ArrayLike,
    y: ArrayLike,
    points: ArrayLike,
    probabilities: ArrayLike,
    *,
    radius: float | np.floating[Any],
    backend: str | None = None,
) -> float | NDArray[np.float64]: ...


def conditional_quantile(
    x: ArrayLike,
    y: ArrayLike,
    points: ArrayLike,
    probabilities: ArrayLike,
    *,
    radius: float | np.floating[Any],
    backend: str | None = None,
) -> float | NDArray[np.float64]:
    r"""Compute quantiles of ``y`` among observations with a similar ``x``.

    This function is experimental and may change between releases.

    Parameters
    ----------
    x, y : array_like
        Pairs of observations: two one-dimensional samples of real numbers with the
        same length. Select one column of a table first.
    points : array_like
        One finite value of ``x`` or a one-dimensional sequence of them, at which the
        quantile of ``y`` is wanted.
    probabilities : array_like
        One number or a one-dimensional sequence of numbers from 0 to 1, for example 0.5
        for the median.
    radius : float
        Largest distance between ``x`` and a point, in the unit of ``x``. Zero uses only
        the observations with exactly the same ``x``, for example one group.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    float or numpy.ndarray
        A ``float`` for one point and one probability. Otherwise, a ``float64`` array whose
        shape is the shape of ``probabilities`` followed by the shape of ``points``.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If the samples are empty or have different lengths, ``x`` or ``points`` are
        not finite, ``probabilities`` are outside 0 to 1, one of them has more than one
        dimension, ``radius`` is
        negative or not finite, or a point has no observation within the radius.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If ``x`` or ``y`` does not have exactly one dimension.

    Notes
    -----
    The result is `quantile` of the values :math:`y_i` that belong to a point. It
    interpolates between observations, so it is not the exact inverse of
    `conditional_distribution`. For :math:`N` different values and a probability strictly
    between 0 and 1, the share of the values up to the result differs from the probability
    by less than :math:`1/N`. For equal values, the difference can be much larger.

    A larger radius uses more observations, so the result varies less, but it describes a
    wider range of ``x``. A probability close to 0 or 1 needs many observations.

    An observation belongs to a point :math:`x_0` if :math:`x_0 - r \le x_i \le x_0 + r`
    with the radius :math:`r`. These limits are rounded to double precision. If the
    values of ``x`` lie on a grid of decimal fractions, choose a radius between two
    distances, such as 0.35 instead of 0.3.

    A ``NaN`` in ``y`` gives ``NaN`` for the points that have it within the radius and
    does not affect the others. ``pandas.NA`` gives ``NaN`` or raises `TypeError`,
    depending on how pandas converts it. Infinities in ``y`` are ordered like other values;
    the result is ``NaN`` if it lies strictly between both infinities.

    The calculation takes :math:`O(n \log n + S)` time for :math:`n` observations and a
    fixed number of probabilities, where :math:`S` is the number of observations of all
    points together. The memory is :math:`O(n)` plus the result for a fixed
    number of probabilities, because the points are processed in blocks.

    See :doc:`/theory/statistics/conditional_quantile` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import conditional_quantile
    >>> floors = [1, 2, 2, 3, 3, 4, 6]
    >>> minutes = [5, 1, 4, 2, 8, 6, 9]
    >>> conditional_quantile(floors, minutes, 2.5, 0.5, radius=1)
    3.0
    """
    check_single_variable(x, "x")
    check_single_variable(y, "y")
    places = to_numbers(points, "points")
    levels = check_probabilities(probabilities)
    distance = check_number(radius, "radius", minimum=0)
    run = resolve_backend("statistics.conditional_quantile", backend)
    return cast("float | NDArray[np.float64]", run(x, y, places, levels, distance))
