"""Shared parts of the backends of the distributions."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from typing import Any

import numpy as np
from numpy.typing import NDArray

from axilentra.errors import ConvergenceError

# A standard distribution has the location 0 and the scale 1. The function receives the name
# of the quantity, the values, and the shape parameters.
StandardDistribution = Callable[..., Any]
WHOLE_LINE = (-np.inf, np.inf)
_LARGEST = float(np.finfo(np.float64).max)


class PointError(ConvergenceError):
    """Report a failure at a point of a standard distribution.

    Parameters
    ----------
    message : str
        Message with the field ``{point}``.
    point : float
        Standardized point.
    """

    def __init__(self, message: str, point: float) -> None:
        """Create the error.

        Parameters
        ----------
        self : PointError
            Error to create.
        message : str
            Message with the field ``{point}``.
        point : float
            Standardized point.
        """
        super().__init__(message.format(point=f"{point:.6g}"))
        self.message = message
        self.point = float(point)


@contextmanager
def name_original_point(location: float, scale: float, shift: float = 0.0) -> Iterator[None]:
    """Let the message of an error name the point of the caller, and not the standardized one.

    Parameters
    ----------
    location : float
        Location of the distribution.
    scale : float
        Scale of the distribution.
    shift : float, default 0
        Number that was subtracted from the standardized points.

    Yields
    ------
    None
        Control to the calculation.

    Raises
    ------
    axilentra.errors.ConvergenceError
        If the calculation raises a `PointError`.
    """
    try:
        yield
    except PointError as error:
        point = location + scale * (error.point + shift)
        raise ConvergenceError(error.message.format(point=f"{point:.6g}")) from error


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
        # With an extremely small scale, the density of the standard distribution can lose digits or
        # become 0 before the division by the scale.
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
    with name_original_point(location, scale):
        return evaluate_standardized(
            lambda name, points: standard(name, points, **shape),
            quantity,
            standardize(values, location, scale),
            scale,
        )
