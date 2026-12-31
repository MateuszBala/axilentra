"""Shared parts of the functions that create and evaluate distributions."""

from __future__ import annotations

from typing import Any, Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend, select_backend
from axilentra._registry import METHOD_REGISTRY
from axilentra.array_tools import check_number, to_real_array
from axilentra.errors import ConvergenceError
from axilentra.results import Distribution

Quantity = Literal["density", "cumulative", "quantile", "support"]


def create_distribution(
    name: str,
    shape: dict[str, float],
    *,
    location: object,
    scale: object,
    backend: str | None,
    options: dict[str, str] | None = None,
) -> Distribution:
    """Create a distribution after its shape parameters were checked.

    The backend is loaded and asked for the ends of the distribution. So a missing package
    and parameters that the backend cannot use are reported here, and not at the first point.

    Parameters
    ----------
    name : str
        Name of the public function.
    shape : dict
        Checked shape parameters.
    location : object
        Location given by the caller.
    scale : object
        Scale given by the caller.
    backend : str or None
        Requested backend; ``None`` selects the default.
    options : dict or None, default None
        Checked text parameters.

    Returns
    -------
    axilentra.results.Distribution
        Distribution with the name of the selected backend.
    """
    parameters: dict[str, float | str | Distribution] = {
        **shape,
        "location": check_number(location, "location"),
        "scale": check_number(scale, "scale", above=0),
        **(options or {}),
    }
    selected = select_backend(METHOD_REGISTRY.get(f"probability.{name}"), backend).name
    distribution = Distribution(name, tuple(parameters.items()), selected)
    evaluate_distribution(distribution, "support")
    return distribution


def check_type(distribution: object) -> None:
    """Require a distribution.

    Parameters
    ----------
    distribution : object
        Argument given by the caller.

    Raises
    ------
    TypeError
        If it is not a distribution.
    """
    if not isinstance(distribution, Distribution):
        raise TypeError(
            "distribution must be a Distribution, for example student_t_distribution(4), not "
            f"{type(distribution).__name__}"
        )


def evaluate_distribution(
    distribution: Distribution, quantity: Quantity, values: NDArray[np.float64] | None = None
) -> Any:
    """Run the backend of a distribution.

    Parameters
    ----------
    distribution : axilentra.results.Distribution
        Distribution to evaluate.
    quantity : {"density", "cumulative", "quantile", "support"}
        What to compute.
    values : numpy.ndarray or None, default None
        One-dimensional array of finite points, or of probabilities between 0 and 1 without
        both limits; ``None`` for the support.

    Returns
    -------
    numpy.ndarray or tuple of float
        One result per value, or the lower and the upper end for the support.
    """
    run = resolve_backend(f"probability.{distribution.name}", distribution.backend)
    return run(quantity, values, distribution.parameters)


def evaluate_points(
    distribution: Distribution, points: ArrayLike, quantity: Literal["density", "cumulative"]
) -> float | NDArray[np.float64]:
    """Compute the density or the cumulative probability at each point.

    Parameters
    ----------
    distribution : axilentra.results.Distribution
        Distribution to evaluate.
    points : array_like
        Points given by the caller.
    quantity : {"density", "cumulative"}
        What to compute.

    Returns
    -------
    float or numpy.ndarray
        Result with the shape of the points.

    Raises
    ------
    axilentra.errors.ConvergenceError
        If the backend returns no number for a point.
    """
    check_type(distribution)
    array = np.asarray(to_real_array(points, "points"), dtype=np.float64)
    flat = array.ravel()
    result = np.full(flat.shape, np.nan)
    result[flat == -np.inf] = 0
    result[flat == np.inf] = 0 if quantity == "density" else 1
    finite = np.isfinite(flat)
    if finite.any():
        values = evaluate_distribution(distribution, quantity, flat[finite])
        if np.isnan(values).any():
            point = flat[finite][np.isnan(values)][0]
            raise ConvergenceError(f"the {quantity} at the point {point} cannot be computed")
        result[finite] = values
    return result.reshape(array.shape) if array.ndim else float(result[0])
