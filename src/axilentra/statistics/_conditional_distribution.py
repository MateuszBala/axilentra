"""Public interface of the conditional empirical distribution."""

from __future__ import annotations

from typing import Any, cast, overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_number, check_single_variable, to_numbers


@overload
def conditional_distribution(
    x: ArrayLike,
    y: ArrayLike,
    points: float,
    thresholds: float,
    *,
    radius: float | np.floating[Any],
    backend: str | None = None,
) -> float: ...


@overload
def conditional_distribution(
    x: ArrayLike,
    y: ArrayLike,
    points: ArrayLike,
    thresholds: ArrayLike,
    *,
    radius: float | np.floating[Any],
    backend: str | None = None,
) -> float | NDArray[np.float64]: ...


def conditional_distribution(
    x: ArrayLike,
    y: ArrayLike,
    points: ArrayLike,
    thresholds: ArrayLike,
    *,
    radius: float | np.floating[Any],
    backend: str | None = None,
) -> float | NDArray[np.float64]:
    r"""Compute the share of small ``y`` values among observations with a similar ``x``.

    This function is experimental and may change between releases.

    Parameters
    ----------
    x, y : array_like
        Pairs of observations: two one-dimensional samples of real numbers with the
        same length. Select one column of a table first.
    points : array_like
        One finite value of ``x`` or a one-dimensional sequence of them, at which the
        distribution of ``y`` is wanted.
    thresholds : array_like
        One number or a one-dimensional sequence of numbers. The result is the share of
        the values of ``y`` that are at most as large. Infinities are allowed.
    radius : float
        Largest distance between ``x`` and a point, in the unit of ``x``. Zero uses only
        the observations with exactly the same ``x``, for example one group.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    float or numpy.ndarray
        A ``float`` for one point and one threshold. Otherwise, a ``float64`` array whose
        shape is the shape of ``thresholds`` followed by the shape of ``points``.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If the samples are empty or have different lengths, ``x`` or ``points`` are
        not finite, ``thresholds`` contain ``NaN``, one of them has more than one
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
    For the threshold :math:`t`, the result is the empirical distribution function

    .. math::

        \hat F(t \mid x_0) = \frac{\#\{i : |x_i - x_0| \le r,\ y_i \le t\}}
        {\#\{i : |x_i - x_0| \le r\}} .

    A larger radius uses more observations, so the result varies less, but it describes a
    wider range of ``x``. The error of a radius that is too large does not become smaller
    with more data.

    An observation belongs to a point :math:`x_0` if :math:`x_0 - r \le x_i \le x_0 + r`
    with the radius :math:`r`. These limits are rounded to double precision. If the
    values of ``x`` lie on a grid of decimal fractions, choose a radius between two
    distances, such as 0.35 instead of 0.3.

    A ``NaN`` in ``y`` gives ``NaN`` for the points that have it within the radius and
    does not affect the others. ``pandas.NA`` gives ``NaN`` or raises `TypeError`,
    depending on how pandas converts it. Infinities in ``y`` are ordered like other values.

    The calculation takes :math:`O((n + m) \log n + k(n + m))` time and :math:`O(n + km)`
    memory for :math:`n` observations, :math:`m` points and :math:`k` thresholds.

    See :doc:`/theory/statistics/conditional_distribution` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import conditional_distribution
    >>> floors = [1, 2, 2, 3, 3, 4, 6]
    >>> minutes = [5, 1, 4, 2, 8, 6, 9]
    >>> conditional_distribution(floors, minutes, 2.5, 4, radius=1)
    0.75
    """
    check_single_variable(x, "x")
    check_single_variable(y, "y")
    places = to_numbers(points, "points")
    levels = to_numbers(thresholds, "thresholds")
    distance = check_number(radius, "radius", minimum=0)
    run = resolve_backend("statistics.conditional_distribution", backend)
    return cast("float | NDArray[np.float64]", run(x, y, places, levels, distance))
