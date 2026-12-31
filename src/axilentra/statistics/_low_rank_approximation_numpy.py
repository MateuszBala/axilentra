"""Best approximation of low rank based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, check_overflow, scale_to_unit, to_observations
from axilentra.statistics._singular_value_decomposition_numpy import singular_value_decomposition


def low_rank_approximation(values: ArrayLike, rank: int) -> NDArray[np.float64]:
    """Keep the largest singular values of a matrix.

    Parameters
    ----------
    values : array_like
        Matrix of finite real numbers.
    rank : int
        Number of singular values to keep, at least 0.

    Returns
    -------
    numpy.ndarray
        ``float64`` matrix with the shape of ``values``.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the input is not a matrix with values, a value is not finite, or the rank is
        too large.
    OverflowError
        If a result exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the singular value decomposition does not converge.
    """
    matrix = to_observations(values)
    check_finite(matrix)
    rows, columns = matrix.shape
    if rank > min(rows, columns):
        raise ValueError(
            f"rank must be at most {min(rows, columns)} for {rows} rows and {columns} columns, "
            f"not {rank}"
        )
    scaled, exponent = scale_to_unit(matrix)
    parts = singular_value_decomposition(scaled)
    with np.errstate(all="ignore"):
        left = parts.left_vectors[:, :rank] * parts.singular_values[:rank]
        result: NDArray[np.float64] = np.ldexp(left @ parts.right_vectors[:, :rank].T, exponent)
    check_overflow(result, matrix)
    return result
