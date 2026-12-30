"""Quantile regression based on SciPy."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import scipy.optimize
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, check_overflow, scale_to_unit, to_sample
from axilentra.errors import ConvergenceError
from axilentra.results import QuantileRegression

# Smallest singular value of the scaled variables, relative to the largest one. The
# rounding errors of the coefficients are about 1e-16 divided by this ratio.
_SMALLEST_SINGULAR_VALUE = 1e-7
# The strictest tolerance of the solver, for data with magnitudes around 1.
_TOLERANCE = 1e-10
# Residuals beyond this multiple of a typical one are cut off in each round.
_CUTOFF = 1e3
# Accepted distance of the loss from its lower bound, relative to the loss.
_GAP = 1e-9
_ROUNDS = 30


def quantile_regression(x: ArrayLike, y: ArrayLike, level: float) -> QuantileRegression:
    """Solve the dual linear program with `scipy.optimize.linprog`.

    The dual program has one bounded variable per observation and only one
    constraint per coefficient. The solver finds it much faster than the
    original program. Its Lagrange multipliers are the coefficients. The
    interior-point method is as accurate here as the simplex method, because it
    ends at a vertex too, and it needs far fewer steps for large samples.

    Parameters
    ----------
    x : array_like
        One-dimensional sample, or table with one observation per row.
    y : array_like
        One response per observation.
    level : float
        Level of the quantile, between 0 and 1.

    Returns
    -------
    axilentra.results.QuantileRegression
        Intercept and coefficients with the smallest loss.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the shapes do not match, a value is not finite, or the variables do
        not vary in every direction.
    OverflowError
        If a result or an intermediate result exceeds double precision.
    axilentra.errors.ConvergenceError
        If the solver does not find a solution, or it is not accurate enough.
    """
    if np.ndim(y) != 1:
        raise ValueError("y must have one dimension")
    table, response = to_sample(x, "x"), to_sample(y, "y")
    if len(table) != len(response):
        raise ValueError("x and y must have the same number of observations")
    check_finite(table, "x")
    check_finite(response, "y")

    # Use medians, because a huge value would make a mean too inaccurate for the
    # other values.
    variables, x_exponent = scale_to_unit(table, axis=0)
    x_center = np.median(variables, axis=0)
    variables = variables - x_center
    x_scale = np.abs(variables).max(axis=0)
    variables /= np.where(x_scale == 0, 1.0, x_scale)
    # The intercept is a parameter, too: columns that add up to a constant, such as
    # one column per category, do not determine the model.
    design = np.column_stack((np.ones(len(variables)), variables))
    if len(design) < design.shape[1] or not _is_determined(design):
        raise ValueError(
            "x must vary in every direction: a variable is constant or depends "
            "linearly on others or on a constant, there are too few observations, or one "
            "row has extremely large values in several variables, such as a code for "
            "missing data"
        )
    target, y_exponent = scale_to_unit(response[:, 0])
    y_center = np.median(target)
    # Uncorrelated combinations of the columns. The solver ignores differences below
    # its tolerance, which matter if the variables are strongly related.
    directions, triangle = np.linalg.qr(design)
    unit = math.sqrt(len(design))
    fitted = _fit(unit * directions, target - y_center, level)
    fitted = np.linalg.solve(triangle, unit * fitted)

    slopes = fitted[1:] / x_scale
    with np.errstate(all="ignore"):
        coefficients = np.ldexp(slopes, y_exponent - x_exponent[0])
        intercept = np.ldexp(y_center + fitted[0] - np.sum(slopes * x_center), y_exponent)
    check_overflow(np.append(coefficients, intercept), table)
    return QuantileRegression(intercept=float(intercept.item()), coefficients=coefficients)


def _is_determined(design: NDArray[np.float64]) -> bool:
    """Check whether the columns differ clearly from linear combinations of the others.

    Parameters
    ----------
    design : numpy.ndarray
        Table with a column of ones and the scaled variables.

    Returns
    -------
    bool
        Whether the smallest singular value is large enough.
    """
    lengths = np.linalg.svd(design, compute_uv=False)
    return bool(lengths[-1] > _SMALLEST_SINGULAR_VALUE * lengths[0])


def _fit(design: NDArray[np.float64], target: NDArray[np.float64], level: float) -> Any:
    """Fit the residuals of the previous round until the loss is minimal.

    The solver uses absolute tolerances, so it needs residuals with magnitudes
    around 1. A single huge value must not decide the scale, and it does not
    have to: only the side of the model on which it lies matters. Each round
    therefore cuts off the residuals that are far away. One round is enough
    unless the magnitudes in the data differ widely.

    Parameters
    ----------
    design : numpy.ndarray
        Table with a column of ones and the scaled variables.
    target : numpy.ndarray
        Scaled response.
    level : float
        Level of the quantile.

    Returns
    -------
    numpy.ndarray
        One parameter per column of the design.

    Raises
    ------
    axilentra.errors.ConvergenceError
        If the solver fails or the loss does not reach its lower bound.
    """
    fitted = np.zeros(design.shape[1])
    residuals = target
    for _ in range(_ROUNDS):
        magnitudes = np.abs(residuals)
        if not magnitudes.any():
            return fitted
        typical = np.median(magnitudes[magnitudes > 0])
        solution = scipy.optimize.linprog(
            -np.clip(residuals / typical, -_CUTOFF, _CUTOFF),
            A_eq=design.T,
            b_eq=(1 - level) * design.sum(axis=0),
            bounds=(0, 1),
            method="highs-ipm",
            options={
                "primal_feasibility_tolerance": _TOLERANCE,
                "dual_feasibility_tolerance": _TOLERANCE,
            },
        )
        if not solution.success:
            raise ConvergenceError(f"the solver found no solution: {solution.message}")
        fitted = fitted - typical * solution.eqlin.marginals
        residuals = target - design @ fitted

        # The dual solution gives a lower bound of the loss for the full residuals.
        above, below = np.maximum(residuals, 0), np.maximum(-residuals, 0)
        loss = np.sum(level * above + (1 - level) * below)
        gap = np.sum((1 - solution.x) * above + solution.x * below)
        rounding = 2.0**-50 * np.sum(np.abs(target) + np.abs(design) @ np.abs(fitted))
        if gap <= max(_GAP * loss, rounding):
            return fitted
    raise ConvergenceError(
        "the loss did not reach its minimum; the magnitudes in the data may differ too much"
    )
