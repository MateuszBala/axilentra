"""Ledoit-Wolf covariance estimate based on scikit-learn."""

from __future__ import annotations

import numpy as np
import sklearn.covariance
from numpy.typing import ArrayLike

from axilentra.array_tools import (
    check_finite,
    check_overflow,
    scale_deviations,
    scale_to_unit,
    to_observations,
)
from axilentra.results import LedoitWolfCovariance


def ledoit_wolf_covariance(values: ArrayLike) -> LedoitWolfCovariance:
    """Evaluate `sklearn.covariance.ledoit_wolf` for scaled deviations.

    The weight does not depend on a common unit of the variables, but scikit-learn
    returns a wrong weight or fails for very small or large values.

    Parameters
    ----------
    values : array_like
        Table with one observation per row.

    Returns
    -------
    LedoitWolfCovariance
        Estimate and weight.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are fewer than two observations, no variables, or a value is
        not finite.
    OverflowError
        If a result exceeds the range of double precision.
    """
    table = to_observations(values)
    check_finite(table)
    if len(table) < 2:
        raise ValueError("at least two observations are required")
    deviations, scale = scale_deviations(table, axis=0)
    unit, exponent = scale_to_unit(scale)
    covariance, shrinkage = sklearn.covariance.ledoit_wolf(deviations * unit, assume_centered=True)
    with np.errstate(over="ignore"):
        covariance = np.ldexp(covariance, 2 * exponent)
    check_overflow(covariance, table)
    return LedoitWolfCovariance(covariance=covariance, shrinkage=float(shrinkage))
