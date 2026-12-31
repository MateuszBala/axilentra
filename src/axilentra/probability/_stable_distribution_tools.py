"""Shared parts of the backends of the stable distribution.

A backend computes only the form S0 with the location 0 and the scale 1, because this form
changes smoothly with the stability.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from axilentra.errors import UnsupportedCapabilityError
from axilentra.probability._distribution_backends import (
    evaluate_standardized,
    name_original_point,
    standardize,
)

# For a smaller stability, rounding a point changes its probability noticeably.
_SMALLEST_STABILITY = 0.1
# Function of the quantity, of the points or probabilities, and of the stability and the skew.
StandardStable = Callable[[str, NDArray[np.float64], float, float], NDArray[np.float64]]


def find_tangent(stability: float) -> float:
    """Compute the tangent of pi / 2 times the stability.

    Parameters
    ----------
    stability : float
        Number from 0 to 2, but not 1.

    Returns
    -------
    float
        Tangent, with all digits also for a stability close to 1.
    """
    return float(-1 / np.tan(np.pi / 2 * (stability - 1)))


def find_end(stability: float, skew: float) -> float:
    """Find the finite end of a distribution of the form S0.

    Parameters
    ----------
    stability : float
        Number below 1.
    skew : float
        Either -1, for an upper end, or 1, for a lower end.

    Returns
    -------
    float
        End of the distribution.
    """
    return -skew * find_tangent(stability)


def run_stable(
    standard: StandardStable,
    quantity: str,
    values: NDArray[np.float64] | None,
    parameters: Mapping[str, Any],
) -> Any:
    """Evaluate a stable distribution with any location, scale, and parameterization.

    Parameters
    ----------
    standard : callable
        Function for the form S0 with the location 0 and the scale 1.
    quantity : {"density", "cumulative", "quantile", "support"}
        What to compute.
    values : numpy.ndarray or None
        Points, probabilities, or ``None`` for the support.
    parameters : mapping
        Parameters of the distribution.

    Returns
    -------
    numpy.ndarray or tuple of float
        One result per value, or both ends for the support.

    Raises
    ------
    axilentra.errors.UnsupportedCapabilityError
        If the stability is too small.
    """
    stability, skew = parameters["stability"], parameters["skew"]
    location, scale = parameters["location"], parameters["scale"]
    if stability < _SMALLEST_STABILITY:
        raise UnsupportedCapabilityError(
            f"stability must be at least {_SMALLEST_STABILITY} for an accurate result, not "
            f"{stability}"
        )
    # Location in the form S0 minus the location in the form S1, divided by the scale.
    shift = 0.0
    if parameters["parameterization"] == "S1" and stability != 2:
        shift = skew * (2 / np.pi * np.log(scale) if stability == 1 else find_tangent(stability))
    if quantity == "support":
        low, high = -np.inf, np.inf
        if stability < 1 and abs(skew) == 1:
            end = location + scale * (find_end(stability, skew) + shift)
            low, high = (end, high) if skew == 1 else (low, end)
        return low, high
    assert values is not None
    with name_original_point(location, scale, shift):
        if quantity == "quantile":
            with np.errstate(over="ignore", under="ignore"):
                return location + scale * (standard("quantile", values, stability, skew) + shift)
        return evaluate_standardized(
            lambda name, points: standard(name, points, stability, skew),
            quantity,
            standardize(values, location, scale) - shift,
            scale,
        )
