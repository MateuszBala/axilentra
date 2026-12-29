"""Arithmetic mean based on the Python standard library."""

from __future__ import annotations

from collections.abc import Sequence

from axilentra.array_tools import check_real_elements, sum_real_numbers


def mean(values: Sequence[float]) -> float:
    """Compute the mean of one-dimensional input with `math.fsum`.

    `math.fsum` adds values without accumulating rounding errors, but it works
    on separate Python objects, so this implementation is not vectorized.

    Parameters
    ----------
    values : sequence of real numbers
        One-dimensional sequence or array.

    Returns
    -------
    float
        Arithmetic mean.

    Raises
    ------
    TypeError
        If an element is not a supported real number.
    ValueError
        If the input is empty.
    OverflowError
        If a finite value or an intermediate sum exceeds the range of double
        precision.
    """
    count = len(values)
    if count == 0:
        raise ValueError("mean requires at least one value")
    check_real_elements(values)
    return sum_real_numbers(values) / count
