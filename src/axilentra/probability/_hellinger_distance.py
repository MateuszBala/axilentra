"""Public interface of the Hellinger distance."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_single_variable


def hellinger_distance(p: ArrayLike, q: ArrayLike, *, backend: str | None = None) -> float:
    r"""Compute the Hellinger distance between two discrete distributions.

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
        cell.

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
    total_variation_distance : The share of the probability that must move.
    bhattacharyya_distance : Adds up over independent observations, but is not a metric.
    minkowski_distance : Differences with a chosen weight for large ones, also for densities.
    axilentra.statistics.kolmogorov_smirnov_distance : Compare two samples without cells.
    axilentra.statistics.energy_distance : Compare two samples without cells.

    Notes
    -----
    The result is

    .. math::

        H(p, q) = \sqrt{\frac{1}{2} \sum_i \left(\sqrt{p_i} - \sqrt{q_i}\right)^2} .

    Some sources omit the factor :math:`1/2`; their distance is :math:`\sqrt{2}` times
    larger.

    The order of the cells and the distance between them do not matter. For this reason,
    a table of probabilities can be flattened, for example with ``numpy.ravel``. Two
    samples from the same distribution usually give a distance above 0, because their
    histograms differ by chance.

    The calculation takes :math:`O(k)` time and memory for :math:`k` cells.

    See :doc:`/theory/probability/hellinger_distance` for the theory and worked examples.

    Examples
    --------
    >>> from axilentra.probability import hellinger_distance
    >>> round(hellinger_distance([0.36, 0.64], [0.64, 0.36]), 12)
    0.2
    """
    advice = "flatten a table with numpy.ravel"
    check_single_variable(p, "p", advice)
    check_single_variable(q, "q", advice)
    run = resolve_backend("probability.hellinger_distance", backend)
    return cast("float", run(p, q))
