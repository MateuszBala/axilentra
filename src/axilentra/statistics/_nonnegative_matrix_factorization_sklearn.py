"""Nonnegative matrix factorization based on scikit-learn."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray
from sklearn.decomposition import NMF

from axilentra._warnings import hide_warnings
from axilentra.array_tools import check_finite, check_overflow, scale_to_unit, to_observations
from axilentra.errors import ConvergenceError
from axilentra.results import NonnegativeMatrixFactorization
from axilentra.statistics._singular_value_decomposition_numpy import singular_value_decomposition

# The error has many local minima. Short runs from many starts find the promising ones,
# longer runs from the best of these choose one, and a long run improves it.
_STARTS = 20
_SHORT_RUN = 200
_SHORT_TOLERANCE = 1e-4
_REFINED = 4
_MIDDLE_RUN = 5000
_MIDDLE_VIOLATION = 1e-6
_LONG_RUN = 200_000
_LONG_VIOLATION = 1e-8
# Largest accepted violation of the conditions of a minimum.
_LARGEST_VIOLATION = 1e-5
# Smaller errors, relative to the length of the data, count as an exact solution.
_SMALLEST_ERROR = 1e-4
# Errors that differ by a smaller share count as equal, so that rounding does not choose.
_EQUAL_ERRORS = 1e-9
# Largest accepted error of a row or column, relative to its length, if an exact solution
# is known.
_LARGEST_LOSS = 1e-6

_Factors = tuple[NDArray[np.float64], NDArray[np.float64]]


def nonnegative_matrix_factorization(
    values: ArrayLike, components: int, seed: int
) -> NonnegativeMatrixFactorization:
    """Run the coordinate descent of scikit-learn from many starts.

    Parameters
    ----------
    values : array_like
        Table with one observation per row.
    components : int
        Positive number of components.
    seed : int
        Seed of the random starts.

    Returns
    -------
    NonnegativeMatrixFactorization
        Solution with the smallest error found.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the table is empty, a value is negative or not finite, or there are too many
        components.
    OverflowError
        If a result exceeds the range of double precision.
    ConvergenceError
        If the solution does not satisfy the conditions of a minimum.
    """
    table = to_observations(values)
    check_finite(table)
    if (table < 0).any():
        raise ValueError("values must not be negative")
    count, variables = table.shape
    if components > min(count, variables):
        raise ValueError(
            f"components must be at most {min(count, variables)} for {count} rows and "
            f"{variables} columns, not {components}"
        )
    # The starts of scikit-learn depend on the units, so the largest value becomes 1.
    scaled, exponent = scale_to_unit(table)
    # The result is checked below, whatever the solver reports.
    with np.errstate(all="ignore"):
        peak = scaled.max()
        scaled = scaled / (peak if peak > 0 else 1.0)
        if not table.any():
            factors = np.zeros((count, components)), np.zeros((components, variables))
        elif components == 1:
            # The best approximation of rank 1 has no negative elements.
            row = np.abs(singular_value_decomposition(scaled).right_vectors[:, :1].T)
            factors = scaled @ row.T, row
        else:
            factors = _search(scaled, components, seed)
            if components == min(table.shape) and not (
                _measure_violation(scaled, factors) <= _LARGEST_VIOLATION
                and _reproduces_small_values(scaled, factors)
            ):
                # The table itself is a factor of an exact solution.
                identity = np.eye(components)
                factors = (scaled, identity) if components == variables else (identity, scaled)
            # The comparison also rejects NaN.
            if not _measure_violation(scaled, factors) <= _LARGEST_VIOLATION:
                raise ConvergenceError(
                    "the factorization did not reach the required accuracy; divide each column "
                    "by its largest value, subtract the minimum of each column, or use fewer "
                    "components"
                )
        scores, rows = _normalize(factors)
        order = np.argsort(-np.linalg.norm(scores, axis=0), kind="stable")
        scores = np.ldexp(scores[:, order] * peak, exponent)
    check_overflow(scores, table)
    return NonnegativeMatrixFactorization(scores=scores, components=rows[order].T)


def _search(table: NDArray[np.float64], components: int, seed: int) -> _Factors:
    """Return the best solution of many starts.

    Parameters
    ----------
    table : numpy.ndarray
        Table without negative values, with the largest value 1.
    components : int
        Number of components, at least 2.
    seed : int
        Seed of the random starts.

    Returns
    -------
    tuple of numpy.ndarray
        Scores and components, the latter in rows.
    """
    seeds = np.random.default_rng(seed).integers(2**31, size=_STARTS).tolist()
    runs = []
    # scikit-learn 1.8 cannot start with "nndsvda" if there are more columns than rows. The
    # factors of the transposed table are the same, in the other order.
    wide = table.shape[0] < table.shape[1]
    tall = np.ascontiguousarray(table.T) if wide else table
    for number, random_state in enumerate(seeds):
        model = NMF(
            components,
            init="random" if number else "nndsvda",
            tol=_SHORT_TOLERANCE,
            max_iter=_SHORT_RUN,
            random_state=random_state,
        )
        # Short runs usually end before convergence, and scikit-learn warns about it.
        with hide_warnings():
            scores, rows = model.fit_transform(tall), model.components_
        if wide:
            scores, rows = np.ascontiguousarray(rows.T), np.ascontiguousarray(scores.T)
        runs.append((scores, rows))
    runs.sort(key=lambda factors: _measure_error(table, factors))
    directions = singular_value_decomposition(table).right_vectors[:, :components]
    best = _find_smallest_error(table, runs, directions)
    if best is None:
        runs = [_continue(table, run, _MIDDLE_VIOLATION, _MIDDLE_RUN) for run in runs[:_REFINED]]
        best = _find_smallest_error(table, runs, directions)
    if best is None:
        errors = [_measure_error(table, factors) for factors in runs]
        limit = min(errors) * (1 + _EQUAL_ERRORS)
        best = next(run for run, error in zip(runs, errors, strict=True) if error <= limit)
        best = _continue(table, best, _LONG_VIOLATION, _LONG_RUN)
    return best


def _find_smallest_error(
    table: NDArray[np.float64], runs: list[_Factors], directions: NDArray[np.float64]
) -> _Factors | None:
    """Turn a solution into one with the error of the best approximation of low rank.

    No factorization has a smaller error. If this error is possible, there are usually many
    such solutions, and coordinate descent approaches them very slowly. Therefore, the
    components of a run are projected onto the space of the best approximation. Then, each
    component moves away from the mean of the rows until one of its elements is 0. This
    makes room for rows that would need negative scores.

    Parameters
    ----------
    table : numpy.ndarray
        Table without negative values, with at least one value above 0.
    runs : list of tuple of numpy.ndarray
        Solutions to try, each with scores and with components in rows.
    directions : numpy.ndarray
        First right singular vectors of the table as columns, one per component.

    Returns
    -------
    tuple of numpy.ndarray or None
        The first solution found, or ``None``.
    """
    coordinates = table @ directions
    center = directions @ coordinates.sum(axis=0)
    center /= center.sum()
    for _, rows in runs:
        projected = rows @ directions @ directions.T
        shifts = projected / projected.sum(axis=1, keepdims=True) - center
        distances = np.where(shifts < 0, -center / shifts, np.inf).min(axis=1, keepdims=True)
        moved = np.maximum(center + distances * shifts, 0)
        if not np.isfinite(moved).all():
            continue
        try:
            scores = np.linalg.solve((moved @ directions).T, coordinates.T).T
        except np.linalg.LinAlgError:
            continue
        # Negative scores that are not rounding errors lead to a violation.
        factors = np.maximum(scores, 0), moved
        if _measure_violation(table, factors) <= _LONG_VIOLATION:
            return factors
    return None


def _continue(table: NDArray[np.float64], factors: _Factors, target: float, limit: int) -> _Factors:
    """Improve a solution until it satisfies the conditions of a minimum.

    The tolerance of scikit-learn refers to the first step of each call, so it cannot
    decide whether a good start needs more steps. The runs become longer and longer,
    because the check costs about as much as a few steps.

    Parameters
    ----------
    table : numpy.ndarray
        Table without negative values.
    factors : tuple of numpy.ndarray
        Scores and components, the latter in rows.
    target : float
        Violation of the conditions at which the calculation ends.
    limit : int
        Largest number of steps.

    Returns
    -------
    tuple of numpy.ndarray
        Improved scores and components.
    """
    done, steps = 0, _SHORT_RUN
    while done < limit and _measure_violation(table, factors) > target:
        steps = min(steps, limit - done)
        model = NMF(len(factors[1]), init="custom", tol=0.0, max_iter=steps)
        scores = model.fit_transform(table, W=factors[0], H=factors[1])
        factors = scores, model.components_
        done += steps
        steps = done
    return factors


def _measure_error(table: NDArray[np.float64], factors: _Factors) -> float:
    """Compute the length of the difference between a table and its factorization.

    Parameters
    ----------
    table : numpy.ndarray
        Table of finite values.
    factors : tuple of numpy.ndarray
        Scores and components, the latter in rows.

    Returns
    -------
    float
        Square root of the sum of the squared errors.
    """
    return float(np.linalg.norm(table - factors[0] @ factors[1]))


def _reproduces_small_values(table: NDArray[np.float64], factors: _Factors) -> bool:
    """Check the error of each row and column relative to its own length.

    The error of the whole table hides a lost column if its values are much smaller than
    those of the other columns.

    Parameters
    ----------
    table : numpy.ndarray
        Table of finite values.
    factors : tuple of numpy.ndarray
        Scores and components, the latter in rows.

    Returns
    -------
    bool
        ``True`` if the errors of all rows and columns are small.
    """
    difference = table - factors[0] @ factors[1]
    for axis in (0, 1):
        # Without this scaling, the squares of very small values would vanish.
        peaks = table.max(axis=axis, keepdims=True)
        peaks[peaks == 0] = 1.0
        errors = np.linalg.norm(difference / peaks, axis=axis)
        if not (errors <= _LARGEST_LOSS * np.linalg.norm(table / peaks, axis=axis)).all():
            return False
    return True


def _normalize(factors: _Factors) -> _Factors:
    """Give each component the length 1, or 0 if it is not used.

    Parameters
    ----------
    factors : tuple of numpy.ndarray
        Scores and components, the latter in rows.

    Returns
    -------
    tuple of numpy.ndarray
        Factors with the same product.
    """
    scores, rows = factors
    # Without this scaling, the squares of very small values would vanish.
    peaks = rows.max(axis=1)
    peaks[peaks == 0] = 1.0
    scores, rows = scores * peaks, rows / peaks[:, np.newaxis]
    lengths = np.linalg.norm(rows, axis=1)
    used = (lengths > 0) & scores.any(axis=0)
    divisors = np.where(used, lengths, 1.0)
    return np.where(used, scores * lengths, 0.0), np.where(used, rows.T / divisors, 0.0).T


def _measure_violation(table: NDArray[np.float64], factors: _Factors) -> float:
    """Measure how much the conditions of a minimum are violated.

    At a minimum, each element of a factor is 0 or has the gradient 0, and no gradient is
    negative. For each gradient, the other factor has the length 1, so the result does not
    depend on how the size of the product is divided between the factors.

    Parameters
    ----------
    table : numpy.ndarray
        Table without negative values, with at least one value above 0.
    factors : tuple of numpy.ndarray
        Scores and components, the latter in rows.

    Returns
    -------
    float
        Largest violation without a unit; 0 at a minimum.
    """
    scores, rows = _normalize(factors)
    sizes = np.linalg.norm(scores, axis=0)
    directions = scores / np.where(sizes > 0, sizes, 1.0)
    length = np.linalg.norm(table)
    difference = scores @ rows - table
    # A gradient is a product of the error and a direction. Relative to the data, it would
    # be small for every good fit, also before convergence.
    unit = max(float(np.linalg.norm(difference)), _SMALLEST_ERROR * float(length))
    violations = [
        np.abs(np.minimum(scores / length, difference @ rows.T / unit)).max(),
        np.abs(
            np.minimum(sizes[:, np.newaxis] * rows / length, directions.T @ difference / unit)
        ).max(),
    ]
    if not sizes.all():
        # An unused component could still reduce the largest positive error.
        violations.append(-difference.min() / unit)
    return float(max(violations))
