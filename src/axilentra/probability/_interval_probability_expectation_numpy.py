"""Limits of an expected value for intervals of probabilities based on NumPy."""

from __future__ import annotations

import math
from bisect import bisect_right
from itertools import chain

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    PROBABILITY_TOLERANCE,
    check_finite,
    to_numbers,
    to_real_array,
)
from axilentra.results import Interval


def _check_ends(lower: NDArray[np.float64], upper: NDArray[np.float64]) -> None:
    """Require that the ends are probabilities in the right order.

    Parameters
    ----------
    lower, upper : numpy.ndarray
        Finite ends of the intervals of the probabilities.

    Raises
    ------
    ValueError
        If an end is outside 0 to 1, or a lower end exceeds its upper end.
    """
    checks = (
        (
            lower < 0,
            "lower must not be negative",
            "Limit a probability minus a margin with numpy.maximum(lower, 0)",
        ),
        (
            upper > 1,
            "upper must be at most 1",
            "Divide percentages by 100, and limit a probability plus a margin with "
            "numpy.minimum(upper, 1)",
        ),
        (
            lower > upper,
            "lower must not exceed upper",
            "Check whether the ends are swapped. If they differ only by rounding, use "
            "numpy.maximum(lower, upper) as upper",
        ),
    )
    for wrong, rule, advice in checks:
        if wrong.any():
            outcome = int(np.flatnonzero(wrong)[0])
            raise ValueError(
                f"{rule}: outcome {outcome}, counted from 0, has lower {float(lower[outcome])} "
                f"and upper {float(upper[outcome])}. {advice}"
            )


def _fill_in_order(
    order: NDArray[np.intp], lower: NDArray[np.float64], upper: NDArray[np.float64]
) -> NDArray[np.float64]:
    """Find the distribution with as much probability as possible for the first outcomes.

    All probabilities except one are exactly an end of their interval, and the last one is
    rounded only once. For this reason, errors do not grow with the number of outcomes.

    Parameters
    ----------
    order : numpy.ndarray
        Indices of the outcomes, the preferred ones first.
    lower, upper : numpy.ndarray
        Ends of the intervals. The sum of the lower ends is at most 1, and the sum of the
        upper ends at least 1.

    Returns
    -------
    numpy.ndarray
        Probability of each outcome, in the original order.
    """
    sorted_lower, sorted_upper = lower[order], upper[order]
    low, high = sorted_lower.tolist(), sorted_upper.tolist()
    count = len(low)

    def excess(number: int) -> float:
        """Return the sum minus 1 if only the first outcomes have their upper end.

        Parameters
        ----------
        number : int
            Number of outcomes with their upper end.

        Returns
        -------
        float
            Exact difference, rounded once.
        """
        return math.fsum(chain((-1.0,), high[:number], low[number:]))

    # Find the largest number of outcomes with their upper end for which the sum is at most
    # 1. The rounded sums usually give the right place, and the exact ones confirm it.
    remaining = 1 - math.fsum(low)
    guess = int(np.searchsorted(np.cumsum(sorted_upper - sorted_lower), remaining, side="right"))
    first, last = max(guess - 1, 0), min(guess + 2, count + 1)
    if excess(first) > 0 or (last <= count and excess(last) <= 0):
        first, last = 0, count + 1
    full = bisect_right(range(count + 1), 0.0, first, last, key=excess) - 1
    chosen = high[:full] + low[full:]
    if full < count:
        chosen[full] = 0.0
        chosen[full] = -math.fsum(chain((-1.0,), chosen))
    probabilities = np.empty(count)
    probabilities[order] = chosen
    return probabilities


def _average(values: NDArray[np.float64], probabilities: NDArray[np.float64]) -> float:
    """Compute the expected value for one distribution.

    Parameters
    ----------
    values : numpy.ndarray
        Value of each outcome.
    probabilities : numpy.ndarray
        Probability of each outcome; the sum is 1.

    Returns
    -------
    float
        Expected value, between the smallest and the largest value that is possible.
    """
    used = probabilities > 0
    values, probabilities = values[used], probabilities[used]
    # Enlarge small values, but divide large ones only so far that the sum cannot overflow:
    # they must not push small values below the range.
    exponent = min(int(np.frexp(np.abs(values).max())[1]), 2)
    # Rounding can also lift the result above the largest number, which clip corrects.
    with np.errstate(under="ignore", over="ignore"):
        total = math.fsum((probabilities * np.ldexp(values, -exponent)).tolist())
        return float(np.clip(np.ldexp(total, exponent), values.min(), values.max()))


def interval_probability_expectation(
    values: ArrayLike, lower: ArrayLike, upper: ArrayLike
) -> Interval:
    """Find the smallest and the largest expected value.

    Parameters
    ----------
    values : array_like
        Value of each outcome.
    lower, upper : array_like
        Ends of the interval of each probability.

    Returns
    -------
    axilentra.results.Interval
        Smallest and largest expected value.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers, or the ends are booleans.
    ValueError
        If the lengths differ, there are no outcomes, a number is unsuitable, or no
        distribution fits the intervals.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    numbers = np.asarray(to_real_array(values, "values"), dtype=np.float64)
    low, high = to_numbers(lower, "lower"), to_numbers(upper, "upper")
    if not len(numbers) == len(low) == len(high):
        raise ValueError(
            "values, lower, and upper must have one number for each outcome, but have "
            f"{len(numbers)}, {len(low)}, and {len(high)} numbers"
        )
    if len(numbers) == 0:
        raise ValueError("values must not be empty: give at least one outcome")
    for array, name in ((numbers, "values"), (low, "lower"), (high, "upper")):
        check_finite(array, name)
    _check_ends(low, high)
    for ends, name, limit, sign in ((low, "lower", "most", 1), (high, "upper", "least", -1)):
        excess = sign * math.fsum(chain((-1.0,), ends.tolist()))
        if excess > PROBABILITY_TOLERANCE:
            raise ValueError(
                f"no distribution fits: the sum of {name} is {1 + sign * excess:.9g}, but must be "
                f"at {limit} 1. Use wider intervals, or divide rounded probabilities by their sum"
            )
        if excess > 0:
            # Only rounding prevents a fit. Dividing changes each probability by at most
            # the tolerance, also a small one that belongs to a huge value.
            with np.errstate(under="ignore"):
                probabilities = ends / math.fsum(ends.tolist())
            result = _average(numbers, probabilities)
            return Interval(result, result)
    order = np.argsort(numbers, kind="stable")
    smallest, largest = (
        _average(numbers, _fill_in_order(indices, low, high)) for indices in (order, order[::-1])
    )
    return Interval(smallest, max(smallest, largest))
