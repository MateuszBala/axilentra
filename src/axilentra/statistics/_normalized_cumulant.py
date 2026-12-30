"""Shared call of the public functions for normalized cumulants."""

from __future__ import annotations

from typing import SupportsIndex, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_axis, check_declared_type, count_dimensions


def run_method(
    identifier: str, values: ArrayLike, axis: SupportsIndex | None, backend: str | None
) -> float | NDArray[np.float64]:
    """Check the arguments of a normalized cumulant and run its backend.

    Parameters
    ----------
    identifier : str
        Identifier of the registered method.
    values : array_like
        Real numbers with at least one dimension.
    axis : int or None
        Axis along which the values form one sample; ``None`` uses all values.
    backend : str or None
        Name of the backend; ``None`` uses the default.

    Returns
    -------
    float or numpy.ndarray
        Result of the backend.
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    axis = None if axis is None else check_axis(axis, dimensions)
    run = resolve_backend(
        identifier,
        backend,
        dimensions=dimensions,
        parameters=() if axis is None else ("axis",),
    )
    return cast("float | NDArray[np.float64]", run(values, axis=axis))
