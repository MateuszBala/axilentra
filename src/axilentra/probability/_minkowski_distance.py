"""Public interface of the Minkowski distance."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_single_variable


def minkowski_distance(
    p: ArrayLike,
    q: ArrayLike,
    power: float,
    *,
    widths: ArrayLike | None = None,
    backend: str | None = None,
) -> float:
    r"""Compute the Minkowski distance between two discrete distributions.

    This function is experimental and may change between releases.

    Parameters
    ----------
    p, q : array_like
        Two one-dimensional sequences with the probabilities of the same cells, in the
        same order. Each needs at least one number, no negative numbers, and the sum 1,
        with a tolerance of :math:`10^{-6}`. Elements are integers or floating-point
        numbers of at most 64 bits; Python integers of any size are converted to
        ``float``. Booleans, masked arrays, and complex, text and object data are not
        accepted. Counts and densities are not suitable: divide
        counts by their sum, and multiply densities by the widths of the cells first.
    power : float
        Number :math:`r` from 1 to infinity. ``1`` adds up all differences, ``2`` gives
        larger differences more weight, and ``math.inf`` returns only the largest one.
    widths : array_like or None, default None
        Width of each cell, in the order of ``p``: a one-dimensional sequence of positive
        finite numbers, one for each cell, with the same types of elements as ``p``. Use
        ``numpy.diff`` of the limits of the cells, not the limits themselves. The function then
        compares the heights of the densities, :math:`p_i / w_i`. With ``None``, it
        compares the probabilities, and the result depends on the number of cells.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    float
        Distance, 0 for equal distributions. Without ``widths``, it is at most
        :math:`2^{1/r}`, up to the error of the sums.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If a probability is negative, ``NaN`` or infinite, a sum is not 1, there are no
        numbers, the lengths differ, ``power`` is below 1 or ``NaN``, or a width is not
        positive and finite.
    OverflowError
        If a Python integer or the result exceeds the range of double precision. The
        result can do so only for extremely small widths.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If ``p``, ``q`` or ``widths`` does not have exactly one dimension.

    See Also
    --------
    total_variation_distance : Half of this distance for the power 1.
    hellinger_distance : A distance that does not depend on the widths of the cells.

    Notes
    -----
    For cells of the widths :math:`w_i`, the result is

    .. math::

        L_r(p, q) = \left( \sum_i w_i
        \left| \frac{p_i}{w_i} - \frac{q_i}{w_i} \right|^r \right)^{1/r} ,
        \qquad L_\infty(p, q) = \max_i \left| \frac{p_i}{w_i} - \frac{q_i}{w_i} \right| .

    Without ``widths``, all :math:`w_i` are 1.

    **The result depends on the cells.** For :math:`r > 1`, compare results without
    ``widths`` only if they belong to the same cells. With ``widths``, the result has a
    unit, and hours instead of minutes change it. For :math:`r = 1`, the widths have no
    influence.

    The function does not correct sums that differ from 1 within the tolerance.

    The calculation takes :math:`O(k)` time and memory for :math:`k` cells.

    See :doc:`/theory/probability/minkowski_distance` for the theory and worked examples.

    Examples
    --------
    >>> import math
    >>> from axilentra.probability import minkowski_distance
    >>> p, q = [0.5, 0.5], [0.25, 0.75]
    >>> minkowski_distance(p, q, 1)
    0.5
    >>> minkowski_distance(p, q, math.inf)
    0.25
    >>> round(minkowski_distance(p, q, 2, widths=[1, 4]), 6)
    0.279508
    """
    advice = "flatten a table with numpy.ravel"
    check_single_variable(p, "p", advice)
    check_single_variable(q, "q", advice)
    if widths is not None:
        check_single_variable(widths, "widths", "flatten the widths like the probabilities")
    run = resolve_backend("probability.minkowski_distance", backend)
    return cast("float", run(p, q, power, widths=widths))
