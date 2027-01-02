"""Public interface of the Bhattacharyya distance."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_single_variable


def bhattacharyya_distance(p: ArrayLike, q: ArrayLike, *, backend: str | None = None) -> float:
    r"""Compute the Bhattacharyya distance between two discrete distributions.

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
        Distance from 0 for equal distributions to infinity. It is infinite only if no
        cell has a positive probability in both distributions.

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
    hellinger_distance : A metric based on the same sum, with values from 0 to 1.
    total_variation_distance : The share of the probability that must move.

    Notes
    -----
    The result is

    .. math::

        B(p, q) = -\ln \sum_i \sqrt{p_i q_i} .

    This distance is not a metric: the direct way from :math:`p` to :math:`q` can be longer
    than the way through a third distribution. Use `hellinger_distance` if a method needs
    a metric, or if an infinite result would spoil a mean of several distances.

    The distances of independent features add up. :math:`n` independent observations
    therefore have the distance :math:`n B`.

    The function divides :math:`\sum_i \sqrt{p_i q_i}` by the mean of both sums. If all numbers of a
    list are too large or too small by the same factor, within the tolerance, the result
    therefore changes by less than :math:`10^{-12}`. An error in a single cell can change
    it more, above all in a cell that should be empty.

    The order of the cells and the distance between them do not matter.

    The calculation takes :math:`O(k)` time and memory for :math:`k` cells.

    See :doc:`/theory/probability/bhattacharyya_distance` for the theory and worked examples.

    Examples
    --------
    >>> from axilentra.probability import bhattacharyya_distance
    >>> round(bhattacharyya_distance([0.36, 0.64], [0.64, 0.36]), 6)
    0.040822
    >>> bhattacharyya_distance([1, 0], [0, 1])
    inf
    """
    advice = "flatten a table with numpy.ravel"
    check_single_variable(p, "p", advice)
    check_single_variable(q, "q", advice)
    run = resolve_backend("probability.bhattacharyya_distance", backend)
    return cast("float", run(p, q))
