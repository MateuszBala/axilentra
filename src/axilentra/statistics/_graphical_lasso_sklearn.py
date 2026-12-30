"""Graphical lasso based on scikit-learn."""

from __future__ import annotations

import warnings

import numpy as np
import sklearn.covariance
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    check_finite,
    check_overflow,
    scale_deviations,
    scale_to_unit,
    to_observations,
)
from axilentra.errors import ConvergenceError
from axilentra.results import GraphicalLasso

# scikit-learn stops at these duality gaps or after the number of rounds.
_GAP = 1e-12
_ROUNDS = 100
# Largest accepted error of a covariance, relative to the standard deviations.
_TOLERANCE = 1e-6


def graphical_lasso(values: ArrayLike, penalty: float) -> GraphicalLasso:
    """Evaluate `sklearn.covariance.graphical_lasso` and check the solution.

    Parameters
    ----------
    values : array_like
        Table with one observation per row.
    penalty : float
        Positive finite weight of the absolute values outside the diagonal.

    Returns
    -------
    GraphicalLasso
        Covariance matrix and its inverse.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the table is empty, a value is not finite, or a variable is constant.
    OverflowError
        If a result exceeds the range of double precision.
    ConvergenceError
        If the solution does not satisfy the conditions of the minimum.
    """
    table = to_observations(values)
    check_finite(table)
    deviations, scale = scale_deviations(table, axis=0)
    if not deviations.any(axis=0).all():
        raise ValueError("every variable must have at least two different values")
    # Common units keep the penalty the same for all variables.
    unit, exponent = scale_to_unit(scale)
    deviations = deviations * unit
    sample = deviations.T @ deviations / len(table)
    sample, power = scale_to_unit(sample)
    exponent = 2 * exponent + power
    with np.errstate(over="ignore"):
        scaled_penalty = float(np.ldexp(penalty, -exponent).item())

    variances = sample.diagonal()
    if not variances.all():
        raise ConvergenceError(
            "the units of the variables are too different; standardize the variables"
        )
    if (np.abs(sample - np.diag(variances)) <= scaled_penalty).all():
        covariance, precision = np.diag(variances), np.diag(1 / variances)
    else:
        covariance, precision = _solve(sample, scaled_penalty)
    with np.errstate(over="ignore"):
        covariance = np.ldexp(covariance, exponent)
        precision = np.ldexp(precision, -exponent)
    check_overflow(covariance, table)
    check_overflow(precision, table)
    return GraphicalLasso(covariance=covariance, precision=precision)


def _solve(
    sample: NDArray[np.float64], penalty: float
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return a covariance and its inverse that satisfy the optimality conditions.

    Parameters
    ----------
    sample : numpy.ndarray
        Covariance matrix of the data with positive variances.
    penalty : float
        Positive penalty in the units of ``sample``.

    Returns
    -------
    covariance : numpy.ndarray
        Estimated covariance matrix.
    precision : numpy.ndarray
        Its inverse, with zeros.

    Raises
    ------
    ConvergenceError
        If the solution is not accurate enough.
    """
    message = (
        "the graphical lasso did not reach the required accuracy; "
        "increase the penalty or standardize the variables"
    )
    try:
        with warnings.catch_warnings(), np.errstate(all="ignore"):
            # The result is checked below, whatever the solver reports.
            warnings.simplefilter("ignore")
            _, precision = sklearn.covariance.graphical_lasso(
                sample, penalty, tol=_GAP, enet_tol=_GAP, max_iter=_ROUNDS
            )
        # The factorization fails unless the matrix is positive definite.
        inverse_factor = np.linalg.inv(np.linalg.cholesky(precision))
    except (FloatingPointError, ValueError, np.linalg.LinAlgError) as error:
        raise ConvergenceError(message) from error
    covariance = inverse_factor.T @ inverse_factor

    # At the minimum, the difference is the penalty with the sign of the element
    # of the precision matrix, at most the penalty if this is 0, and 0 on the diagonal.
    difference = covariance - sample
    excess = np.where(
        precision != 0,
        np.abs(difference - penalty * np.sign(precision)),
        np.abs(difference) - penalty,
    )
    np.fill_diagonal(excess, np.abs(difference.diagonal()))
    deviations = np.sqrt(sample.diagonal())
    if not (excess <= _TOLERANCE * np.outer(deviations, deviations)).all():
        raise ConvergenceError(message)
    return covariance, precision
