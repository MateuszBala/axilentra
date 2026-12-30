"""Singular value decomposition based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, to_observations
from axilentra.errors import ConvergenceError
from axilentra.results import SingularValueDecomposition

# Elements whose magnitudes differ by less than this share count as equal, so
# that rounding does not decide which of them determines the sign.
_SIGN_TOLERANCE = 1e-8


def singular_value_decomposition(values: ArrayLike) -> SingularValueDecomposition:
    """Decompose a matrix with `numpy.linalg.svd` and fix the signs.

    Parameters
    ----------
    values : array_like
        Matrix of finite real numbers.

    Returns
    -------
    axilentra.results.SingularValueDecomposition
        Reduced decomposition. In each right vector, the first of the elements
        with the largest magnitude is positive.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the input is not a matrix with values, or a value is not finite.
    OverflowError
        If a singular value exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the iteration of LAPACK does not converge.
    """
    matrix = to_observations(values)
    check_finite(matrix)
    try:
        left, singular_values, rows = np.linalg.svd(matrix, full_matrices=False)
    except np.linalg.LinAlgError as error:
        raise ConvergenceError("the singular value decomposition did not converge") from error
    if not np.isfinite(singular_values).all():
        raise OverflowError("a singular value exceeds the range of double precision")
    right = rows.T
    signs = find_signs(right)
    return SingularValueDecomposition(
        left_vectors=left * signs, singular_values=singular_values, right_vectors=right * signs
    )


def find_signs(vectors: NDArray[np.float64]) -> NDArray[np.float64]:
    """Return the sign of the first of the largest elements of each column.

    Parameters
    ----------
    vectors : numpy.ndarray
        Finite real numbers with two dimensions.

    Returns
    -------
    numpy.ndarray
        1 or -1 for each column. Multiplied by it, the element is positive.
    """
    magnitudes = np.abs(vectors)
    first = np.argmax(magnitudes >= magnitudes.max(axis=0) * (1 - _SIGN_TOLERANCE), axis=0)
    signs: NDArray[np.float64] = np.copysign(1.0, vectors[first, np.arange(len(first))])
    return signs
