"""Independent component analysis based on scikit-learn."""

from __future__ import annotations

import math
import warnings

import numpy as np
from numpy.typing import ArrayLike, NDArray
from sklearn.decomposition import fastica

from axilentra.array_tools import (
    check_finite,
    check_overflow,
    scale_deviations,
    sum_real_array,
    to_observations,
)
from axilentra.errors import ConvergenceError
from axilentra.results import IndependentComponentAnalysis
from axilentra.statistics._singular_value_decomposition_numpy import (
    find_signs,
    singular_value_decomposition,
)

# FastICA can end in different solutions, so the best of several runs is used.
_STARTS = 10
_STEPS = 1000
_TOLERANCE = 1e-12
# Smallest singular value, relative to the largest one, of independent variables.
_SMALLEST_SINGULAR_VALUE = 1e-10
# Mean of log(cosh(x)) for a normal variable with mean 0 and variance 1.
_NORMAL_CONTRAST = 0.3745672075


def independent_component_analysis(values: ArrayLike, seed: int) -> IndependentComponentAnalysis:
    """Whiten the data and rotate them with FastICA from several starts.

    Parameters
    ----------
    values : array_like
        Table with one observation per row.
    seed : int
        Seed of the random starts.

    Returns
    -------
    IndependentComponentAnalysis
        Solution whose sources differ most from normal data.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the table is empty, a value is not finite, or the variables are
        constant or linearly dependent.
    OverflowError
        If a result exceeds the range of double precision.
    ConvergenceError
        If no run converged.
    """
    table = to_observations(values)
    check_finite(table)
    count, variables = table.shape
    dependent = ValueError(
        "the variables must not be constant or depend linearly on one another, and there "
        "must be more observations than variables; reduce the variables with "
        "principal_component_analysis first"
    )
    if count <= variables:
        raise dependent
    # Equal variances make the check of the rank independent of the units.
    deviations, scale = scale_deviations(table, axis=0)
    spread = np.sqrt(np.square(deviations).mean(axis=0))
    if not spread.all():
        raise dependent
    parts = singular_value_decomposition(deviations / spread)
    singular_values = parts.singular_values
    if singular_values[-1] < _SMALLEST_SINGULAR_VALUE * singular_values[0]:
        raise dependent
    # The columns are uncorrelated and have variance 1. Only a rotation is unknown.
    white = parts.left_vectors * math.sqrt(count)
    rotation = _find_rotation(white, np.random.default_rng(seed))

    lengths = singular_values / math.sqrt(count)
    mixing = parts.right_vectors * lengths @ rotation.T
    signs = find_signs(mixing)
    mixing, rotation = mixing * signs, rotation * signs[:, np.newaxis]
    unit = (scale * spread)[0]
    with np.errstate(all="ignore"):
        mixing = mixing * unit[:, np.newaxis]
        unmixing = rotation / lengths @ parts.right_vectors.T / unit
        mean = sum_real_array(table, axis=0) / count
    for result in (mixing, unmixing):
        check_overflow(result, table)
    return IndependentComponentAnalysis(
        mean=mean, mixing=mixing, unmixing=unmixing, sources=white @ rotation.T
    )


def _find_rotation(
    white: NDArray[np.float64], generator: np.random.Generator
) -> NDArray[np.float64]:
    """Return the rotation with the largest contrast, sorted by it.

    Parameters
    ----------
    white : numpy.ndarray
        Table with uncorrelated columns of variance 1.
    generator : numpy.random.Generator
        Source of random numbers.

    Returns
    -------
    numpy.ndarray
        Orthogonal matrix with one source per row.

    Raises
    ------
    ConvergenceError
        If no run converged.
    """
    variables = white.shape[1]
    best: NDArray[np.float64] | None = None
    largest = -math.inf
    for _ in range(_STARTS if variables > 1 else 1):
        with warnings.catch_warnings(), np.errstate(all="ignore"):
            # The number of steps tells whether the run converged.
            warnings.simplefilter("ignore")
            _, rotation, sources, steps = fastica(
                white,
                whiten=False,
                fun="logcosh",
                max_iter=_STEPS,
                tol=_TOLERANCE,
                w_init=generator.normal(size=(variables, variables)),
                return_n_iter=True,
            )
        if steps >= _STEPS:
            continue
        # Stable form of the mean of log(cosh(x)).
        magnitudes = np.abs(sources)
        means = (magnitudes + np.log1p(np.exp(-2 * magnitudes)) - math.log(2)).mean(axis=0)
        contrasts = np.square(means - _NORMAL_CONTRAST)
        total = float(contrasts.sum())
        if total > largest:
            best, largest = rotation[np.argsort(-contrasts, kind="stable")], total
    if best is None:
        raise ConvergenceError(
            "FastICA did not converge; there may be too few observations or several normal "
            "sources, such as noise; pass only the largest scores of "
            "principal_component_analysis"
        )
    return best
