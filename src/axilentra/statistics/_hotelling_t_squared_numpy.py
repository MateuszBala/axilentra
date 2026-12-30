"""Hotelling's T-squared statistic of one sample, based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike

from axilentra.array_tools import (
    check_declared_type,
    check_finite,
    check_overflow,
    scale_deviations,
    sum_real_array,
    to_observations,
    to_real_array,
)

# Smallest singular value of the normalized deviations, relative to the largest one.
_SMALLEST_SINGULAR_VALUE = 1e-10


def hotelling_t_squared(values: ArrayLike, mean: ArrayLike) -> float:
    """Decompose the deviations instead of inverting the covariance matrix.

    The covariance matrix would lose twice as many digits for strongly related
    variables, and depend on their units.

    Parameters
    ----------
    values : array_like
        Table of real numbers with one observation per row.
    mean : array_like
        One finite number per variable.

    Returns
    -------
    float
        Statistic, at least 0.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the arguments are not suitable, or the values do not vary in every direction.
    OverflowError
        If a result or an intermediate result exceeds double precision.
    """
    table = to_observations(values)
    count, variables = table.shape
    check_declared_type(mean, "mean")
    target = np.asarray(to_real_array(mean, "mean"), dtype=np.float64)
    if target.shape != (variables,):
        raise ValueError(
            f"mean must be a one-dimensional sequence with one number per variable, "
            f"{variables}, not an input of shape {target.shape}"
        )
    check_finite(table)
    check_finite(target, "mean")
    if count <= variables:
        raise ValueError(f"at least {variables + 1} observations are required")
    with np.errstate(all="ignore"):
        deviations, scale = scale_deviations(table, axis=0)
        lengths = np.sqrt(np.square(deviations).sum(axis=0))
        if not lengths.all():
            raise _without_spread()
        _, sizes, directions = np.linalg.svd(deviations / lengths, full_matrices=False)
        if sizes[-1] <= _SMALLEST_SINGULAR_VALUE * sizes[0]:
            raise _without_spread()
        # Subtracting before averaging keeps the digits of a small difference, and
        # scaling before averaging those of numbers near the smallest double.
        difference = sum_real_array((table - target) / scale[0], axis=0) / count
        coordinates = directions @ (difference / lengths) / sizes
        result = count * (count - 1) * np.square(coordinates).sum()
    # An overflow of a difference also ends here, as an infinity or NaN.
    check_overflow(result, table)
    return float(result)


def _without_spread() -> ValueError:
    """Create the error for a covariance matrix that has no inverse.

    Returns
    -------
    ValueError
        Error with an explanation.
    """
    return ValueError(
        "values must vary in every direction: a variable is constant or depends linearly "
        "on others; remove it"
    )
