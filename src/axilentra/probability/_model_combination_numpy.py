"""Weights and combinations of several models based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    check_distribution,
    check_finite,
    scale_to_unit,
    to_observations,
    to_real_array,
)
from axilentra.results import BayesianModelAveraging

# Errors count as linearly dependent if the smallest singular value is at most this
# fraction of the largest one. Dependent columns of up to 16 models that were rounded to
# single precision always stay below it.
_SMALLEST_SINGULAR_VALUE = 2.0**-22


def akaike_weights(criteria: ArrayLike) -> NDArray[np.float64]:
    """Compute the weights of models from an information criterion.

    Parameters
    ----------
    criteria : array_like
        One value for each model; lower is better.

    Returns
    -------
    numpy.ndarray
        Weight of each model.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no models, a value is ``NaN`` or minus infinity, or all are infinite.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    values = np.asarray(to_real_array(criteria, "criteria"), dtype=np.float64)
    if len(values) == 0:
        raise ValueError("criteria must not be empty: give one number for each model")
    if np.isnan(values).any() or (values == -np.inf).any():
        raise ValueError("criteria must not contain NaN or minus infinity")
    smallest = values.min()
    if smallest == np.inf:
        raise ValueError("criteria must contain at least one finite number")
    with np.errstate(all="ignore"):
        # The best model gets exactly 1, so the sum can neither overflow nor be 0.
        weights = np.exp((smallest - values) / 2)
        normalized: NDArray[np.float64] = weights / weights.sum()
    return normalized


def _to_scaled_errors(errors: ArrayLike) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Divide the errors of each model by a power of two.

    Parameters
    ----------
    errors : array_like
        Table with one observation per row and one model per column.

    Returns
    -------
    scaled : numpy.ndarray
        Table in which the largest magnitude of each column is from 0.5 to 1.
    factors : numpy.ndarray
        For each model, the ratio of its scaled to its original errors, relative to the
        model with the largest ratio. It can underflow to 0.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the table is empty, a number is not finite, or a model has no errors.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    table = to_observations(to_real_array(errors, "errors"), "errors")
    check_finite(table, "errors")
    perfect = np.flatnonzero(~table.any(axis=0))
    if len(perfect) > 0:
        raise ValueError(
            f"all errors in column {perfect[0]} (counted from 0) are 0, so its weight is not "
            "defined: check the data, or use this model alone"
        )
    scaled, exponents = scale_to_unit(table, axis=0)
    with np.errstate(under="ignore"):
        factors = np.ldexp(1.0, exponents.min() - exponents[0])
    return scaled, factors


def inverse_error_weighting(errors: ArrayLike) -> NDArray[np.float64]:
    """Compute weights in inverse proportion to the mean square errors.

    Parameters
    ----------
    errors : array_like
        Table with one observation per row and one model per column.

    Returns
    -------
    numpy.ndarray
        Weight of each model.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the table is empty, a number is not finite, or a model has no errors.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    scaled, factors = _to_scaled_errors(errors)
    with np.errstate(under="ignore"):
        weights = np.square(factors) / np.square(scaled).sum(axis=0)
        normalized: NDArray[np.float64] = weights / weights.sum()
    return normalized


def bates_granger_combination(errors: ArrayLike) -> NDArray[np.float64]:
    """Compute the weights that minimize the mean square error of the combination.

    Parameters
    ----------
    errors : array_like
        Table with one observation per row and one model per column.

    Returns
    -------
    numpy.ndarray
        Weight of each model.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the table is empty or has too few rows, a number is not finite, a model has
        no errors, or the errors depend linearly on each other.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    scaled, factors = _to_scaled_errors(errors)
    observations, models = scaled.shape
    if models == 1:
        return np.ones(1)
    if observations <= models:
        raise ValueError(
            f"errors must have more rows than columns, not {observations} rows for {models} "
            "models: give one observation per row, or use inverse_error_weighting or the best "
            "single model"
        )
    with np.errstate(under="ignore"):
        lengths = np.sqrt(np.square(scaled).sum(axis=0))
        # The matrix of the mean products is not formed: this would square the effect of
        # rounding errors.
        _, sizes, directions = np.linalg.svd(scaled / lengths, full_matrices=False)
        if sizes[-1] <= _SMALLEST_SINGULAR_VALUE * sizes[0]:
            raise ValueError(
                "the errors of the models are linearly dependent, or almost: remove a model "
                "that repeats or combines others"
            )
        reciprocals = factors / lengths
        weights = reciprocals * (directions.T @ (directions @ reciprocals / np.square(sizes)))
        normalized: NDArray[np.float64] = weights / weights.sum()
    return normalized


def bayesian_model_averaging(
    log_evidences: ArrayLike,
    means: ArrayLike,
    variances: ArrayLike,
    prior: ArrayLike | None,
) -> BayesianModelAveraging:
    """Combine the predictions of models by their probabilities.

    Parameters
    ----------
    log_evidences : array_like
        Natural logarithm of the evidence of each model.
    means, variances : array_like
        Mean and variance of the prediction of each model, along the last axis.
    prior : array_like or None
        Probability of each model before the data, or ``None`` for equal ones.

    Returns
    -------
    axilentra.results.BayesianModelAveraging
        Weights, mean, and variance.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the numbers or shapes are unsuitable, or no model is possible.
    OverflowError
        If a result or an intermediate result exceeds double precision.
    """
    evidences = np.asarray(to_real_array(log_evidences, "log_evidences"), dtype=np.float64)
    centers = np.asarray(to_real_array(means, "means"), dtype=np.float64)
    spreads = np.asarray(to_real_array(variances, "variances"), dtype=np.float64)
    count = len(evidences)
    if count == 0:
        raise ValueError("log_evidences must not be empty: give one number for each model")
    if np.isnan(evidences).any() or (evidences == np.inf).any():
        raise ValueError("log_evidences must not contain NaN or plus infinity")
    if centers.shape != spreads.shape:
        raise ValueError(
            f"means and variances must have the same shape, not {centers.shape} and {spreads.shape}"
        )
    if centers.shape[-1] != count:
        raise ValueError(
            f"means must have one column for each of the {count} models, not "
            f"{centers.shape[-1]}: rows are points, and columns are models"
        )
    check_finite(centers, "means")
    check_finite(spreads, "variances")
    if (spreads < 0).any():
        raise ValueError("variances must not be negative")
    probabilities = (
        np.full(count, 1 / count) if prior is None else check_distribution(prior, "prior")
    )
    if len(probabilities) != count:
        raise ValueError(
            f"prior must have one number for each of the {count} models, not {len(probabilities)}"
        )
    allowed = probabilities > 0
    largest = evidences[allowed].max()
    if largest == -np.inf:
        raise ValueError(
            "log_evidences must be finite for at least one model with a positive prior"
        )
    with np.errstate(all="ignore"):
        logarithms = np.full(count, -np.inf)
        # Subtract first: a large evidence would swallow the digits of the prior.
        logarithms[allowed] = (evidences[allowed] - largest) + np.log(probabilities[allowed])
        weights = np.exp(logarithms - logarithms.max())
        weights /= weights.sum()
        # Models with the weight 0 must not take part: their numbers can have any size.
        used = weights > 0
        shares, centers, spreads = weights[used], centers[..., used], spreads[..., used]
        # Relative to the most probable model, equal means differ by exactly 0.
        reference = centers[..., [int(shares.argmax())]]
        differences = centers - reference
        shift = (differences @ shares)[..., np.newaxis]
        mean = (reference + shift)[..., 0]
        # Scale after weighting, because a tiny weight can belong to a huge difference.
        scaled, exponents = scale_to_unit(np.sqrt(shares) * (differences - shift), axis=-1)
        between = np.ldexp(np.square(scaled).sum(axis=-1), 2 * exponents[..., 0])
        variance = spreads @ shares + between
    if not (np.isfinite(mean).all() and np.isfinite(variance).all()):
        raise OverflowError("a result or an intermediate result exceeds double precision")
    if centers.ndim == 1:
        return BayesianModelAveraging(weights, float(mean), float(variance))
    return BayesianModelAveraging(weights, mean, variance)
