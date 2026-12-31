"""Lepski's selection based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, to_real_array


def lepski_selection(
    estimates: ArrayLike, standard_errors: ArrayLike, threshold: float, axis: int
) -> int | NDArray[np.int64]:
    """Count the candidates whose intervals have a common point.

    Parameters
    ----------
    estimates, standard_errors : array_like
        Arrays of the same shape with at least one dimension.
    threshold : float
        Positive number.
    axis : int
        Axis of the candidates.

    Returns
    -------
    int or numpy.ndarray
        Position of the last allowed candidate; one per element of the other axes.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the shapes differ, there are no candidates, a value is not finite, or a
        standard error is negative.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    centers = np.asarray(to_real_array(estimates, "estimates"), dtype=np.float64)
    errors = np.asarray(to_real_array(standard_errors, "standard_errors"), dtype=np.float64)
    if centers.shape != errors.shape:
        raise ValueError(
            "estimates and standard_errors must have the same shape, "
            f"not {centers.shape} and {errors.shape}"
        )
    if not centers.shape[axis]:
        raise ValueError("estimates must contain at least one candidate")
    check_finite(centers, "estimates")
    check_finite(errors, "standard_errors")
    if (errors < 0).any():
        raise ValueError("standard_errors must not be negative")
    # An infinite limit is correct: it does not exclude any number.
    with np.errstate(over="ignore", under="ignore"):
        widths = threshold * errors
        lowest = np.maximum.accumulate(centers - widths, axis=axis)
        highest = np.minimum.accumulate(centers + widths, axis=axis)
    # Once the common part is empty, it stays empty.
    selected = np.count_nonzero(lowest <= highest, axis=axis) - 1
    return np.asarray(selected, dtype=np.int64) if centers.ndim > 1 else int(selected)
