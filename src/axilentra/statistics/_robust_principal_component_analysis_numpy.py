"""Robust principal component analysis based on NumPy."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, check_overflow, scale_to_unit, to_observations
from axilentra.errors import ConvergenceError
from axilentra.results import RobustPrincipalComponentAnalysis

# Largest relative distance to the minimum, and largest error of the sum of both parts
# relative to the length of the data.
_TOLERANCE = 1e-6
_STEPS = 20_000
# The stopping rule needs two more norms, so it is evaluated only in every tenth step.
_CHECKED = 10
# The step size changes only up to this step, and less and less often. After that, the
# algorithm is the one with a constant step size, for which convergence is known.
_TUNED = 10_000
_TUNING_SHARE = 5
# The error of the sum may be this much smaller than the change of the sparse part.
_BALANCE = 10


def robust_principal_component_analysis(
    values: ArrayLike, penalty: float | None
) -> RobustPrincipalComponentAnalysis:
    """Solve principal component pursuit with alternating directions.

    Parameters
    ----------
    values : array_like
        Matrix of finite real numbers.
    penalty : float or None
        Positive weight of the sparse part, or ``None`` for the default.

    Returns
    -------
    RobustPrincipalComponentAnalysis
        Part of low rank and sparse part.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the input is not a matrix with values, or a value is not finite.
    OverflowError
        If a result exceeds the range of double precision.
    ConvergenceError
        If the required accuracy is not reached.
    """
    matrix = to_observations(values)
    check_finite(matrix)
    if penalty is None:
        penalty = 1 / math.sqrt(max(matrix.shape))
    # The sum of the magnitudes is at least the sum of the singular values, and at most
    # this sum times the root of the number of elements. This settles both extremes.
    if penalty >= 1 or not matrix.any():
        return RobustPrincipalComponentAnalysis(
            low_rank=matrix.copy(), sparse=np.zeros_like(matrix)
        )
    if penalty <= 1 / math.sqrt(matrix.size):
        return RobustPrincipalComponentAnalysis(
            low_rank=np.zeros_like(matrix), sparse=matrix.copy()
        )
    scaled, exponent = scale_to_unit(matrix)
    try:
        with np.errstate(all="ignore"):
            low_rank, sparse = _solve(scaled, penalty)
            low_rank, sparse = np.ldexp(low_rank, exponent), np.ldexp(sparse, exponent)
    except np.linalg.LinAlgError as error:
        raise ConvergenceError("the singular value decomposition did not converge") from error
    check_overflow(low_rank, matrix)
    check_overflow(sparse, matrix)
    return RobustPrincipalComponentAnalysis(low_rank=low_rank, sparse=sparse)


def _solve(
    matrix: NDArray[np.float64], penalty: float
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Alternate between both parts until the duality gap is small.

    Parameters
    ----------
    matrix : numpy.ndarray
        Finite matrix with a value other than 0 and magnitudes of at most 1.
    penalty : float
        Positive weight of the sparse part.

    Returns
    -------
    low_rank : numpy.ndarray
        Part of low rank.
    sparse : numpy.ndarray
        Sparse part with exact zeros.

    Raises
    ------
    ConvergenceError
        If the number of steps is not sufficient.
    """
    length = float(np.linalg.norm(matrix))
    step_size = matrix.size / (4 * float(np.abs(matrix).sum()))
    sparse = np.zeros_like(matrix)
    multipliers = np.zeros_like(matrix)
    next_change = _CHECKED
    for step in range(1, _STEPS + 1):
        left, sizes, rows = np.linalg.svd(
            matrix - sparse + multipliers / step_size, full_matrices=False
        )
        sizes = np.maximum(sizes - 1 / step_size, 0)
        rank = np.count_nonzero(sizes)
        low_rank = (left[:, :rank] * sizes[:rank]) @ rows[:rank]
        # The limit of the multipliers gives exact zeros in the sparse part.
        rest = matrix - low_rank
        total = step_size * rest + multipliers
        multipliers = np.clip(total, -penalty, penalty)
        previous, sparse = sparse, (total - multipliers) / step_size
        if step % _CHECKED:
            continue

        error = float(np.linalg.norm(rest - sparse)) / length
        # The value for the parts L and M - L is above the minimum, and the value for the
        # multipliers, divided by their largest singular value if it exceeds 1, below it.
        above = sizes.sum() + penalty * np.abs(rest).sum()
        below = (matrix * multipliers).sum() / max(1.0, np.linalg.norm(multipliers, 2))
        if error <= _TOLERANCE and above - below <= _TOLERANCE * above:
            return low_rank, sparse
        if next_change <= step <= _TUNED:
            next_change = step + max(_CHECKED, step // _TUNING_SHARE)
            change = step_size * float(np.linalg.norm(sparse - previous))
            change /= max(float(np.linalg.norm(multipliers)), np.finfo(np.float64).tiny)
            factor = math.sqrt(_BALANCE * error / change) if change > 0 else 2.0
            step_size *= min(2.0, max(0.5, factor))
    raise ConvergenceError(
        f"the accuracy was not reached after {_STEPS} steps; subtract the median of each "
        "column or use similar units for all columns"
    )
