"""Total variation distance based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike

from axilentra.array_tools import check_distribution_pair


def total_variation_distance(p: ArrayLike, q: ArrayLike) -> float:
    """Compute the total variation distance between two discrete distributions.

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
    first, second = check_distribution_pair(p, q)
    with np.errstate(all="ignore"):
        distance = float(np.abs(first - second).sum()) / 2
    # Sums that differ from 1 within the tolerance could give slightly more than 1.
    return min(distance, 1.0)
