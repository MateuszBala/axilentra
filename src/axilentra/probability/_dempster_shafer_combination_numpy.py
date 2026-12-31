"""Combination of evidence with Dempster's rule based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    PROBABILITY_TOLERANCE,
    check_finite,
    to_real_array,
)
from axilentra.results import DempsterShaferCombination

# Below this agreement of two sources, double precision starts to lose digits, and an
# underflow cannot be distinguished from a contradiction.
_SMALLEST_AGREEMENT = float(np.finfo(np.float64).tiny / np.finfo(np.float64).eps)

# Largest number of outcomes that are expanded at once. The expansion has 3 elements for
# each outcome, multiplied, so more outcomes would need much more memory.
_BLOCK_OUTCOMES = 10


def _to_masses(masses: ArrayLike) -> NDArray[np.float64]:
    """Convert the masses of all sources and check them.

    Parameters
    ----------
    masses : array_like
        Table with one source per row and one subset per column.

    Returns
    -------
    numpy.ndarray
        New ``float64`` array of the same shape.

    Raises
    ------
    TypeError
        If the elements are booleans or not supported real numbers.
    ValueError
        If the shape or a number is unsuitable, or the sum of a row is not 1.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    numbers = to_real_array(masses, "masses")
    if numbers.dtype == np.bool_:
        raise TypeError("masses must be real numbers, not booleans")
    table = np.asarray(numbers, dtype=np.float64)
    sources, subsets = table.shape
    if sources == 0:
        raise ValueError("masses must have at least one row: give one row for each source")
    if subsets < 2 or subsets.bit_count() != 1:
        raise ValueError(
            f"masses must have one column for each subset of the outcomes, so 2, 4, 8, 16, ... "
            f"columns, not {subsets}"
        )
    check_finite(table, "masses")
    if (table < 0).any():
        source, position = np.argwhere(table < 0)[0].tolist()
        raise ValueError(
            f"masses must not be negative: source {source} has {float(table[source, position])} "
            f"at position {position}. If this is a rounding error, use numpy.maximum(masses, 0)"
        )
    if table[:, 0].any():
        source = int(np.flatnonzero(table[:, 0])[0])
        raise ValueError(
            f"masses must be 0 at position 0, the empty set, but source {source} has "
            f"{float(table[source, 0])}: the outcome i alone has the position 2**i, and all "
            "outcomes together have the last position"
        )
    with np.errstate(over="ignore"):
        sums = table.sum(axis=1)
    wrong = np.flatnonzero(~(np.abs(sums - 1) <= PROBABILITY_TOLERANCE))
    if len(wrong) > 0:
        raise ValueError(
            f"the masses of each source must have the sum 1, but those of source {wrong[0]} have "
            f"the sum {sums[wrong[0]]:.9g}: give the missing mass to the set of all outcomes, "
            "the last position, if it stands for missing knowledge"
        )
    # Remove the sign of negative zeros, and do not share memory with the input.
    return np.abs(table)


def _intersect(first: NDArray[np.float64], second: NDArray[np.float64]) -> NDArray[np.float64]:
    """Add the products of the masses of all pairs of sets by their intersection.

    For one outcome, let ``a0`` and ``a1`` be the masses of the sets without and with it.
    The result is ``a0 * (b0 + b1) + a1 * b0`` for the sets without the outcome, and
    ``a1 * b1`` for those with it. These are three smaller tasks instead of four, and
    nothing is subtracted, so small masses keep all digits and zeros stay exact.

    Parameters
    ----------
    first, second : numpy.ndarray
        Masses of all subsets, in the documented order.

    Returns
    -------
    numpy.ndarray
        New array with the mass of each intersection.
    """
    size = len(first)
    if not first.any() or not second.any():
        return np.zeros(size)
    outcomes = size.bit_length() - 1
    if outcomes > _BLOCK_OUTCOMES:
        half = size // 2
        a0, a1, b0, b1 = first[:half], first[half:], second[:half], second[half:]
        without = _intersect(a0, b0 + b1) + _intersect(a1, b0)
        return np.concatenate((without, _intersect(a1, b1)))
    for number in range(outcomes):
        a = first.reshape(3**number, 2, -1)
        b = second.reshape(3**number, 2, -1)
        first = np.stack((a[:, 0], a[:, 1], a[:, 1]), axis=1)
        second = np.stack((b[:, 0] + b[:, 1], b[:, 0], b[:, 1]), axis=1)
    products = first * second
    for number in reversed(range(outcomes)):
        parts = products.reshape(3**number, 3, -1)
        products = np.stack((parts[:, 0] + parts[:, 1], parts[:, 2]), axis=1)
    return products.reshape(-1)


def _add_subsets(masses: NDArray[np.float64]) -> NDArray[np.float64]:
    """Add the masses of all subsets of each set.

    Parameters
    ----------
    masses : numpy.ndarray
        Masses of all subsets.

    Returns
    -------
    numpy.ndarray
        New array with one sum for each set.
    """
    sums = masses.copy()
    for outcome in range(len(masses).bit_length() - 1):
        parts = sums.reshape(-1, 2, 1 << outcome)
        parts[:, 1] += parts[:, 0]
    return sums


def _add_overlapping_sets(masses: NDArray[np.float64]) -> NDArray[np.float64]:
    """Add the masses of all sets that have a common outcome with each set.

    The difference of 1 and the belief in the other outcomes would lose the digits of
    small sums.

    Parameters
    ----------
    masses : numpy.ndarray
        Masses of all subsets.

    Returns
    -------
    numpy.ndarray
        New array with one sum for each set.
    """
    # Sets that have, and do not have, a common outcome among the outcomes seen so far.
    overlapping, separate = np.zeros(len(masses)), masses.copy()
    for outcome in range(len(masses).bit_length() - 1):
        found = overlapping.reshape(-1, 2, 1 << outcome)
        rest = separate.reshape(-1, 2, 1 << outcome)
        total = found[:, 0] + found[:, 1]
        found[:, 0] = total
        found[:, 1] = total + rest[:, 1]
        without = rest[:, 0].copy()
        rest[:, 0] += rest[:, 1]
        rest[:, 1] = without
    return overlapping


def dempster_shafer_combination(masses: ArrayLike) -> DempsterShaferCombination:
    """Combine the masses of independent sources.

    Parameters
    ----------
    masses : array_like
        Table with one source per row and one subset per column.

    Returns
    -------
    axilentra.results.DempsterShaferCombination
        Masses, beliefs, plausibilities, and the conflict.

    Raises
    ------
    TypeError
        If the elements are booleans or not supported real numbers.
    ValueError
        If the masses are unsuitable, or the sources contradict each other completely.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    table = _to_masses(masses)
    combined, conflict = table[0], 0.0
    with np.errstate(under="ignore"):
        for source in table[1:]:
            products = _intersect(combined, source)
            agreement = float(products[1:].sum())
            if agreement < _SMALLEST_AGREEMENT:
                raise ValueError(
                    "the sources contradict each other completely, or too strongly for double "
                    "precision: leave some mass of each source on the set of all outcomes"
                )
            # With sums that differ slightly from 1, this ratio stays correct.
            conflict += (1 - conflict) * (float(products[0]) / (float(products[0]) + agreement))
            products[0] = 0
            combined = products / agreement
        belief = np.minimum(_add_subsets(combined), 1.0)
        plausibility = np.clip(_add_overlapping_sets(combined), belief, 1.0)
    # The set of all outcomes contains the true one by assumption.
    belief[-1] = plausibility[-1] = 1
    return DempsterShaferCombination(combined, belief, plausibility, min(conflict, 1.0))
