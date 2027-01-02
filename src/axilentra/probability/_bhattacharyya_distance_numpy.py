"""Bhattacharyya distance based on NumPy."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike

from axilentra.array_tools import check_distribution_pair


def bhattacharyya_distance(p: ArrayLike, q: ArrayLike) -> float:
    """Compute the Bhattacharyya distance between two discrete distributions.

    Parameters
    ----------
    p, q : array_like
        Probabilities of the same cells.

    Returns
    -------
    float
        Distance from 0 to infinity.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If an argument is not a distribution, or the lengths differ.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    first, second = check_distribution_pair(p, q)
    with np.errstate(all="ignore"):
        first_roots, second_roots = np.sqrt(first), np.sqrt(second)
        # The product of the roots does not underflow, unlike the root of the product. The
        # factor keeps all digits of the smallest products.
        overlap = float((first_roots * 2.0**500 * second_roots).sum())
        roots = first_roots + second_roots
        # This equals the difference of the roots, without the error of their rounding.
        differences = (first - second) / np.where(roots == 0, 1.0, roots)
        separation = float(np.square(differences).sum()) / 2
    if overlap == 0:
        return math.inf
    # The coefficient and the separation (the squared Hellinger distance) add up to the
    # mean of both sums, which is 1. The logarithm of 1 + separation / coefficient thus
    # equals the definition, but is accurate for close distributions and never negative.
    root = math.sqrt(overlap) * 2.0**-250
    ratio = separation / root / root
    if ratio < 1:
        return math.log1p(ratio)
    # The ratio can exceed the range of double precision, but its root cannot.
    return 2 * math.log(math.sqrt(separation + root * root) / root)
