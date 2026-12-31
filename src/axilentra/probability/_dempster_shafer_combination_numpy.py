"""Combination of evidence with Dempster's rule based on NumPy."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    PROBABILITY_TOLERANCE,
    check_finite,
    to_real_array,
)
from axilentra.results import DempsterShaferCombination

# Below this agreement of two sources, the result could depend on masses that lost their
# digits, or became 0, after the earlier sources.
_SMALLEST_AGREEMENT = float(np.finfo(np.float64).tiny / np.finfo(np.float64).eps)

# Smallest number with all digits.
_TINY = float(np.finfo(np.float64).tiny)

# Factor for both sources before they are multiplied, so that products of two small masses
# stay in the range of double precision. The largest possible sum of the products is about 1.
_SCALE = 2.0**500

# Largest accepted change of the plausibility of an outcome by masses that became 0.
_LARGEST_LOSS = 1e-9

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
            "masses must have 2**d columns for d outcomes, one for each set (3 outcomes need 8 "
            f"columns), not {subsets}: the outcome i alone, counted from 0, has the column 2**i"
        )
    check_finite(table, "masses")
    if (table < 0).any():
        source, position = np.argwhere(table < 0)[0].tolist()
        raise ValueError(
            f"masses must not be negative: source {source}, counted from 0, has "
            f"{float(table[source, position])} in the column {position}. If this is a rounding "
            "error, use numpy.maximum(masses, 0)"
        )
    if table[:, 0].any():
        source = int(np.flatnonzero(table[:, 0])[0])
        raise ValueError(
            f"masses must be 0 in the column 0, the empty set, but source {source}, counted from "
            f"0, has {float(table[source, 0])}: the outcome i alone, counted from 0, has the "
            "column 2**i, and all outcomes together have the last column"
        )
    with np.errstate(over="ignore"):
        sums = table.sum(axis=1)
    wrong = np.flatnonzero(~(np.abs(sums - 1) <= PROBABILITY_TOLERANCE))
    if len(wrong) > 0:
        total = float(sums[wrong[0]])
        advice = "divide rounded numbers or percentages by their sum"
        if total < 1:
            advice = (
                "give the missing mass to the set of all outcomes, the last column, if it stands "
                f"for missing knowledge, or {advice}"
            )
        raise ValueError(
            f"the masses of each source must have the sum 1, but those of source {wrong[0]}, "
            f"counted from 0, have the sum {total:.9g}: {advice}"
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


def _find_single_plausibilities(table: NDArray[np.float64]) -> NDArray[np.float64]:
    """Compute the plausibility of each single outcome in each source.

    Parameters
    ----------
    table : numpy.ndarray
        Masses with one source per row.

    Returns
    -------
    numpy.ndarray
        Array with one row per source and one column per outcome.
    """
    sources, subsets = table.shape
    outcomes = subsets.bit_length() - 1
    plausibilities = np.empty((sources, outcomes))
    for outcome in range(outcomes):
        parts = table.reshape(sources, -1, 2, 1 << outcome)
        plausibilities[:, outcome] = parts[:, :, 1].sum(axis=(1, 2))
    return plausibilities


def _check_lost_masses(
    table: NDArray[np.float64], plausibility: NDArray[np.float64], agreements: list[float]
) -> None:
    """Require that masses below the range of double precision do not matter.

    The plausibility of a single outcome is the product of its plausibilities in all
    sources, divided by all agreements. Logarithms of these numbers cannot underflow. Each
    mass that became 0 belongs to at least one outcome and reduces its plausibility. Nothing
    can hide this, because tiny masses become 0 and are never rounded up.

    Parameters
    ----------
    table : numpy.ndarray
        Masses with one source per row.
    plausibility : numpy.ndarray
        Plausibility of each set after the combination.
    agreements : list of float
        Agreement in each step.

    Raises
    ------
    ValueError
        If the plausibility of an outcome is wrong by more than the accepted loss.
    """
    # Exact sums keep the rounding errors small, also for very many sources.
    log_agreement = math.fsum(np.log(agreements).tolist())
    with np.errstate(divide="ignore", over="ignore", under="ignore"):
        logarithms = np.log(_find_single_plausibilities(table)).T.tolist()
        expected = np.exp([math.fsum(outcome) - log_agreement for outcome in logarithms])
    actual = plausibility[1 << np.arange(len(expected))]
    if not (np.abs(expected - actual) <= _LARGEST_LOSS).all():
        raise ValueError(
            "some masses fell below the range of double precision, but would matter after the "
            "later sources: give the sources in another order, so that sources that contradict "
            "each other are neighbors"
        )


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
    agreements: list[float] = []
    with np.errstate(under="ignore"):
        for source in table[1:]:
            products = _intersect(combined * _SCALE, source * _SCALE)
            agreement = float(products[1:].sum())
            if agreement < _SMALLEST_AGREEMENT * _SCALE**2:
                if (_find_single_plausibilities(table) == 0).any(axis=0).all():
                    raise ValueError(
                        "the sources contradict each other completely, because each outcome is "
                        "impossible in at least one source: leave some mass of each source on "
                        "the set of all outcomes"
                    )
                raise ValueError(
                    "the sources contradict each other too strongly for double precision: give "
                    "them in another order, or leave more mass of each source on the set of all "
                    "outcomes"
                )
            # With sums that differ slightly from 1, this ratio stays correct.
            conflict += (1 - conflict) * (float(products[0]) / (float(products[0]) + agreement))
            agreements.append(agreement / _SCALE**2)
            products[0] = 0
            combined = products / agreement
            # Smaller numbers have fewer digits and could be rounded up.
            combined[combined < _TINY] = 0
        belief = np.minimum(_add_subsets(combined), 1.0)
        plausibility = _add_overlapping_sets(combined)
        _check_lost_masses(table, plausibility, agreements)
        plausibility = np.clip(plausibility, belief, 1.0)
    # The set of all outcomes contains the true one by assumption.
    belief[-1] = plausibility[-1] = 1
    return DempsterShaferCombination(combined, belief, plausibility, conflict)
