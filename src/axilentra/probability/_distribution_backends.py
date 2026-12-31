"""Shared parts of the backends of the distributions."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

# A standard distribution has the location 0 and the scale 1. The function receives the name
# of the quantity, the values, and the shape parameters.
StandardDistribution = Callable[..., Any]
WHOLE_LINE = (-np.inf, np.inf)
_LARGEST = float(np.finfo(np.float64).max)


def standardize(points: NDArray[np.float64], location: float, scale: float) -> NDArray[np.float64]:
    """Subtract the location and divide by the scale.

    Parameters
    ----------
    points : numpy.ndarray
        Finite points.
    location : float
        Location of the distribution.
    scale : float
        Scale of the distribution.

    Returns
    -------
    numpy.ndarray
        Standardized points. They are infinite beyond the range of double precision.
    """
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):
        difference = points - location
        # The difference of two finite numbers can be too large, although the quotient is not.
        return np.where(
            np.isfinite(difference), difference / scale, points / scale - location / scale
        )


def scale_density(density: NDArray[np.float64], scale: float) -> NDArray[np.float64]:
    """Divide the density of a standard distribution by the scale.

    Parameters
    ----------
    density : numpy.ndarray
        Density of the standard distribution. It can be infinite.
    scale : float
        Scale of the distribution.

    Returns
    -------
    numpy.ndarray
        Density of the distribution.

    Raises
    ------
    OverflowError
        If a finite density becomes too large for double precision.
    """
    with np.errstate(over="ignore", under="ignore"):
        result: NDArray[np.float64] = density / scale
    if (np.isinf(result) & np.isfinite(density)).any():
        raise OverflowError("a density exceeds the range of double precision")
    return result


def evaluate_standardized(
    function: Callable[[str, NDArray[np.float64]], NDArray[np.float64]],
    quantity: str,
    points: NDArray[np.float64],
    scale: float,
) -> NDArray[np.float64]:
    """Compute the density or the cumulative probability at standardized points.

    Parameters
    ----------
    function : callable
        Function of the quantity and of finite points, for the scale 1.
    quantity : {"density", "cumulative"}
        What to compute.
    points : numpy.ndarray
        Standardized points. They are infinite beyond the range of double precision.
    scale : float
        Scale of the distribution.

    Returns
    -------
    numpy.ndarray
        One result per point.

    Raises
    ------
    OverflowError
        If a density, or a point at which the distribution has not ended, exceeds the range
        of double precision.
    """
    inside = np.isfinite(points)
    if quantity == "density":
        # The density of a standard distribution is below 1e-300 at points this large.
        density = np.zeros(points.shape)
        density[inside] = function("density", points[inside])
        return scale_density(density, scale)
    result = function("cumulative", np.clip(points, -_LARGEST, _LARGEST))
    if ((result[~inside] > 0) & (result[~inside] < 1)).any():
        raise OverflowError("a point divided by the scale exceeds the range of double precision")
    return result


def run_standard(
    standard: StandardDistribution,
    quantity: str,
    values: NDArray[np.float64] | None,
    parameters: Mapping[str, float],
) -> Any:
    """Evaluate a distribution that is a shifted and scaled standard distribution.

    Parameters
    ----------
    standard : callable
        Function for the location 0 and the scale 1.
    quantity : {"density", "cumulative", "quantile", "support"}
        What to compute.
    values : numpy.ndarray or None
        Points, probabilities, or ``None`` for the support.
    parameters : mapping
        Shape parameters, and ``location`` and ``scale``.

    Returns
    -------
    numpy.ndarray or tuple of float
        One result per value, or both ends for the support.
    """
    shape = dict(parameters)
    location, scale = shape.pop("location"), shape.pop("scale")
    if quantity == "support":
        low, high = standard("support", None, **shape)
        return location + scale * low, location + scale * high
    if quantity == "quantile":
        with np.errstate(over="ignore", under="ignore"):
            return location + scale * standard("quantile", values, **shape)
    assert values is not None
    return evaluate_standardized(
        lambda name, points: standard(name, points, **shape),
        quantity,
        standardize(values, location, scale),
        scale,
    )
