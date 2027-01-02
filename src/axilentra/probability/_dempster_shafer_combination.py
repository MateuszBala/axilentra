"""Public interface of the combination with Dempster's rule."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_table
from axilentra.results import DempsterShaferCombination


def dempster_shafer_combination(
    masses: ArrayLike, *, backend: str | None = None
) -> DempsterShaferCombination:
    r"""Combine the evidence of independent sources with Dempster's rule.

    This function is experimental and may change between releases.

    Parameters
    ----------
    masses : array_like
        Table with one source per row and one column for each subset of the :math:`d`
        possible outcomes, so :math:`2^d` columns. The outcome :math:`i`, counted from 0,
        belongs to the subset in the column :math:`j` if the bit :math:`i` of :math:`j` is
        1: the outcome :math:`i` alone has the column ``2**i``, and all outcomes together
        have the last column. A mass is the part of the evidence that points to this
        subset and to nothing more precise. Masses must not be negative, the column 0, the
        empty set, must be 0, and the sum of each row must be 1, with a tolerance of
        :math:`10^{-6}`. One source needs a table with one row. A pandas ``DataFrame`` is
        accepted; the order of its columns counts, not their names. Elements are integers or
        floating-point numbers of at most 64 bits; Python integers of any size are
        converted to ``float``. Booleans, masked arrays, and complex, text and object data
        are not accepted.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    axilentra.results.DempsterShaferCombination
        Combined masses, the belief and the plausibility of each subset, and the conflict
        of the sources.

    Raises
    ------
    TypeError
        If the argument has an unsupported type.
    ValueError
        If there are no sources, the rows have different lengths, the number of columns is
        not a power of 2 of at least 2, a number is negative, ``NaN`` or infinite, the empty
        set has a mass, the sum of a row is not 1, or the sources contradict each other
        completely, or too strongly for double precision.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the masses do not have two dimensions.

    See Also
    --------
    interval_probability_expectation : Limits of an expected value for uncertain
        probabilities.

    Notes
    -----
    For the masses :math:`m_1, \dots, m_n` of the sources, the combined mass of a set
    :math:`A` that is not empty is

    .. math::

        m(A) = \frac{1}{1 - K} \sum_{B_1 \cap \dots \cap B_n = A}
               m_1(B_1) \cdots m_n(B_n), \qquad
        K = \sum_{B_1 \cap \dots \cap B_n = \emptyset} m_1(B_1) \cdots m_n(B_n) .

    The conflict :math:`K` is the part of the products that belongs to sources without a
    common outcome. The belief of a set adds the masses of all its subsets. The
    plausibility adds the masses of all sets that have a common outcome with it.

    The sources must be independent. If the same evidence is given twice, the result looks
    more certain than it is. An outcome with the plausibility 0 in one source stays
    impossible, whatever the other sources say. Give to the set of all outcomes the part in
    which a source says nothing. If a source is sometimes wrong, use only single outcomes for
    it: give each one a mass in proportion to how often the source says this when the outcome
    is true. A conflict is not a measure of disagreement: it also grows with the number of
    sources that agree. A conflict of 1.0 means that the agreement is below
    :math:`10^{-16}`.

    The sum of a row can differ from 1 by at most :math:`10^{-6}`. With two or more sources,
    the effect is the same as dividing each row by its sum. The masses of a single source
    are returned unchanged. The order of the sources does not matter, except for rounding
    errors and for extremely small numbers. A combined mass that falls below about
    :math:`10^{-300}` after some of the sources can become 0. If this would change the
    plausibility of a single outcome by more than :math:`10^{-9}`, or if the agreement of a
    source with the earlier ones is below about :math:`10^{-292}`, the function raises
    ``ValueError``. Another order of the sources can then help.

    The calculation takes :math:`O(n \, 3^d)` time, so each additional outcome makes it about
    three times longer. It needs :math:`O(n \, 2^d)` additional memory. For sources with masses for
    many subsets, use at most about 14 outcomes.

    See :doc:`/theory/probability/dempster_shafer_combination` for the theory and worked
    examples.

    Examples
    --------
    Two outcomes have the subsets: none, only 0, only 1, and both.

    >>> from axilentra.probability import dempster_shafer_combination
    >>> result = dempster_shafer_combination([[0, 0.6, 0, 0.4], [0, 0, 0.5, 0.5]])
    >>> result.masses.round(3).tolist()
    [0.0, 0.429, 0.286, 0.286]
    >>> result.belief.round(3).tolist()
    [0.0, 0.429, 0.286, 1.0]
    >>> result.plausibility.round(3).tolist()
    [0.0, 0.714, 0.571, 1.0]
    >>> round(result.conflict, 3)
    0.3
    """
    check_table(masses, "masses", "give a table with one row for each source, also for one source")
    run = resolve_backend("probability.dempster_shafer_combination", backend, dimensions=2)
    return cast("DempsterShaferCombination", run(masses))
