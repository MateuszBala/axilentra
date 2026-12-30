"""Correlations between earlier and later rows of a table, based on NumPy."""

from __future__ import annotations

from typing import Any, SupportsIndex, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    check_declared_type,
    check_integer,
    normalize_deviations,
    to_observations,
)


def lagged_correlation_matrix(
    values: ArrayLike, lag: SupportsIndex | ArrayLike
) -> NDArray[np.float64]:
    """Multiply the normalized deviations of later and earlier rows for each lag.

    Parameters
    ----------
    values : array_like
        Table of real numbers with one time per row.
    lag : int or array_like
        One lag or a one-dimensional sequence of lags.

    Returns
    -------
    numpy.ndarray
        ``float64`` matrix, or one matrix per lag along the first axis.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers or a lag is not an integer.
    ValueError
        If the input is not a table with values, or a lag is not possible.
    OverflowError
        If a sum or a deviation of finite values exceeds double precision.
    """
    table = to_observations(values)
    count, variables = table.shape
    lags = check_lags(lag, count)
    deviations = normalize_deviations(table)
    result: NDArray[np.float64] = np.empty((len(lags), variables, variables))
    for matrix, step in zip(result, lags, strict=True):
        rows = abs(step)
        with np.errstate(all="ignore"):
            product = deviations[rows:].T @ deviations[: count - rows]
        # Rounding can move a result slightly outside the interval.
        np.clip(product if step >= 0 else product.T, -1.0, 1.0, out=matrix)
        if step == 0:
            diagonal = np.diagonal(matrix)
            np.fill_diagonal(matrix, np.where(np.isnan(diagonal), np.nan, 1.0))
    return result if np.ndim(cast("ArrayLike", lag)) else result[0]


def check_lags(lag: Any, count: int) -> list[int]:
    """Convert one or several lags to Python integers.

    Python integers exclude an overflow, unlike small NumPy integers: the magnitude of
    ``np.int8(-128)`` is -128.

    Parameters
    ----------
    lag : int or array_like
        One lag or a one-dimensional sequence of lags.
    count : int
        Number of rows of the table.

    Returns
    -------
    list of int
        Lags in the given order.

    Raises
    ------
    TypeError
        If a lag is not an integer. Booleans are not accepted.
    ValueError
        If there is more than one dimension, or no pair of rows has this lag.
    """
    # Before a conversion: a masked element inside a list would raise another error.
    for part in (lag, *lag) if isinstance(lag, (list, tuple)) else (lag,):
        check_declared_type(part, "lag")
    dimensions = np.ndim(lag)
    if dimensions > 1:
        raise ValueError("lag must be one integer or a one-dimensional sequence of integers")
    # Each element is checked: a conversion to an array would turn True into 1.
    elements = lag.tolist() if hasattr(lag, "tolist") else lag
    lags = []
    for element in elements if dimensions else [elements]:
        step = check_integer(element, "lag", minimum=1 - count)
        if step >= count:
            raise ValueError(f"lag must be at most {count - 1} for {count} rows, not {step}")
        lags.append(step)
    return lags
