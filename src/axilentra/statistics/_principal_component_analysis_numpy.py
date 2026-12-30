"""Principal component analysis based on NumPy."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike

from axilentra.array_tools import (
    check_finite,
    check_overflow,
    scale_deviations,
    sum_real_array,
    to_observations,
)
from axilentra.results import PrincipalComponentAnalysis
from axilentra.statistics._singular_value_decomposition_numpy import singular_value_decomposition


def principal_component_analysis(values: ArrayLike) -> PrincipalComponentAnalysis:
    """Decompose the deviations from the mean, without the covariance matrix.

    Squaring the data for a covariance matrix would lose the accuracy of small
    variances.

    Parameters
    ----------
    values : array_like
        Table of finite real numbers with one observation per row.

    Returns
    -------
    axilentra.results.PrincipalComponentAnalysis
        Components in the order of their variances.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the input is not a table with at least two rows, or a value is not
        finite.
    OverflowError
        If a variance or an intermediate result exceeds double precision.
    axilentra.errors.ConvergenceError
        If the iteration of LAPACK does not converge.
    """
    table = to_observations(values)
    check_finite(table)
    count = len(table)
    if count < 2:
        raise ValueError("at least two observations are required")
    deviations, scale = scale_deviations(table, axis=0)
    # Use one scale for all variables, because separate ones change the result.
    largest = scale.max()
    deviations *= scale / (largest or 1.0)
    decomposition = singular_value_decomposition(deviations)
    singular_values = decomposition.singular_values
    squares = np.square(singular_values)
    with np.errstate(all="ignore"):
        variances = np.square(singular_values / math.sqrt(count - 1) * largest)
        check_overflow(variances, table)
        return PrincipalComponentAnalysis(
            mean=sum_real_array(table, axis=0) / count,
            components=decomposition.right_vectors,
            variances=variances,
            variance_shares=squares / squares.sum(),
            scores=decomposition.left_vectors * singular_values * largest,
        )
