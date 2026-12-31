"""Public interface of the expected value for intervals of probabilities."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_single_variable
from axilentra.results import Interval


def interval_probability_expectation(
    values: ArrayLike, lower: ArrayLike, upper: ArrayLike, *, backend: str | None = None
) -> Interval:
    r"""Find the limits of an expected value if probabilities are known only as intervals.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        One-dimensional sequence with the value of each possible outcome, such as a profit.
        Exactly one outcome happens. For the probability of an event, give 1 for the
        outcomes that belong to it and 0 for the others. Elements are finite booleans,
        integers or floating-point numbers of at most 64 bits; Python integers of any size
        are converted to ``float``. Masked arrays, and complex, text and object data are not
        accepted.
    lower, upper : array_like
        Lower and upper ends of the probability of each outcome, from 0 to 1, in the same
        order. At least one distribution must fit: the sum of ``lower`` must be at most 1,
        and the sum of ``upper`` at least 1, with a tolerance of :math:`10^{-6}`. Booleans
        are not accepted.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    axilentra.results.Interval
        Smallest and largest expected value as two ``float``, in the unit of ``values``.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If the lengths differ, there are no outcomes, a number is ``NaN`` or infinite, a
        probability is outside 0 to 1, a lower end exceeds its upper end, or no
        distribution fits the intervals.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If an argument does not have exactly one dimension.

    See Also
    --------
    dempster_shafer_combination : Combine the evidence of independent sources.

    Notes
    -----
    For the values :math:`v_i` and the ends :math:`l_i` and :math:`u_i`, the results are the
    minimum and the maximum of

    .. math::

        \sum_i p_i v_i \quad \text{for all } p \text{ with } l_i \le p_i \le u_i
        \text{ and } \sum_i p_i = 1 .

    The result is not a confidence interval: it is certain if the given intervals are
    certain, and its middle is not the best estimate. To compare two decisions that depend on
    the same outcomes, give the difference of their values. Subtracting two results can give
    limits that are too wide, because the ends belong to different distributions.

    If the lower ends add up to more than 1, or the upper ends to less than 1, by at most
    :math:`10^{-6}`, no distribution fits exactly. The function then divides these ends by
    their sum and uses them as the probabilities, so both ends of the result are equal.

    The calculation takes :math:`O(n \log n)` time and :math:`O(n)` memory for :math:`n`
    outcomes.

    See :doc:`/theory/probability/interval_probability_expectation` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.probability import interval_probability_expectation
    >>> result = interval_probability_expectation([-10, 5, 20], [0.1, 0.3, 0.2], [0.4, 0.6, 0.5])
    >>> round(result.lower, 12), round(result.upper, 12)
    (2.0, 11.0)
    """
    check_single_variable(values, "values")
    check_single_variable(lower, "lower")
    check_single_variable(upper, "upper")
    run = resolve_backend("probability.interval_probability_expectation", backend)
    return cast("Interval", run(values, lower, upper))
