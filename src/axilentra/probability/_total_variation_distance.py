"""Public interface of the total variation distance."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_single_variable


def total_variation_distance(p: ArrayLike, q: ArrayLike, *, backend: str | None = None) -> float:
    r"""Compute the total variation distance between two discrete distributions.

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
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    float
        Distance from 0 for equal distributions to 1 for distributions without a common
        cell, up to the error of the sums.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If a number is negative, ``NaN`` or infinite, a sum is not 1, there are no
        numbers, or the lengths differ.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If an argument does not have exactly one dimension.

    See Also
    --------
    hellinger_distance : A distance that reacts more strongly to changes of rare cells.
    bhattacharyya_distance : Plan how many observations tell two known distributions apart.
    minkowski_distance : The same without the factor 1/2 for the power 1.

    Notes
    -----
    The result is

    .. math::

        V(p, q) = \frac{1}{2} \sum_i |p_i - q_i| .

    It is the smallest share of the probability that must move to other cells to turn
    :math:`p` into :math:`q`, and the largest difference between the probabilities that
    the two distributions give to the same set of cells. Some sources omit the factor
    :math:`1/2`; their distance is two times larger.

    The order of the cells and the distance between them do not matter. Two samples from
    the same distribution usually give a distance above 0, because their shares differ by
    chance. Wider cells can hide a difference, so compare only results for the same cells.

    The calculation takes :math:`O(k)` time and memory for :math:`k` cells.

    See :doc:`/theory/probability/total_variation_distance` for the theory and worked examples.

    Examples
    --------
    >>> from axilentra.probability import total_variation_distance
    >>> round(total_variation_distance([0.5, 0.3, 0.2], [0.4, 0.25, 0.35]), 12)
    0.15
    """
    advice = "flatten a table with numpy.ravel"
    check_single_variable(p, "p", advice)
    check_single_variable(q, "q", advice)
    run = resolve_backend("probability.total_variation_distance", backend)
    return cast("float", run(p, q))
