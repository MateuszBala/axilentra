"""Hellinger distance based on NumPy."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike

from axilentra.array_tools import check_distribution, scale_to_unit


def hellinger_distance(p: ArrayLike, q: ArrayLike) -> float:
    """Compute the Hellinger distance between two discrete distributions.

    Parameters
    ----------
    p, q : array_like
        Probabilities of the same cells.

    Returns
    -------
    float
        Distance from 0 to 1.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If an argument is not a distribution, or the lengths differ.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    advice = (
        "divide counts or rounded numbers by their sum in float64. If they are densities, first "
        "multiply them by the widths of the cells"
    )
    first, second = check_distribution(p, "p", advice), check_distribution(q, "q", advice)
    if len(first) != len(second):
        raise ValueError(
            f"p and q must describe the same cells, but have {len(first)} and {len(second)} numbers"
        )
    with np.errstate(all="ignore"):
        roots = np.sqrt(first) + np.sqrt(second)
        # This equals the difference of the roots. For close numbers, their difference is
        # exact, but the difference of their rounded roots is not.
        differences = (first - second) / np.where(roots == 0, 1.0, roots)
        scaled, exponent = scale_to_unit(differences)
        distance = math.ldexp(math.sqrt(np.square(scaled).sum() / 2), int(exponent[0]))
    # Sums that differ from 1 within the tolerance could give slightly more than 1.
    return min(distance, 1.0)
