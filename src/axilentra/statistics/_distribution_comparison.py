"""Shared call of the methods that compare the distributions of two samples."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, count_dimensions
from axilentra.errors import UnsupportedCapabilityError


def run_comparison(name: str, x: ArrayLike, y: ArrayLike, backend: str | None) -> float:
    """Check both samples and run the backend.

    Parameters
    ----------
    name : str
        Name of the public function.
    x, y : array_like
        Samples as given by the user.
    backend : str or None
        Name of the backend, or ``None`` for the default.

    Returns
    -------
    float
        Result of the backend.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If a sample is not suitable.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If a sample does not have exactly one dimension.
    """
    run = resolve_backend(f"statistics.{name}", backend)
    for label, sample in (("x", x), ("y", y)):
        check_declared_type(sample)
        dimensions = count_dimensions(sample)
        if dimensions != 1:
            raise UnsupportedCapabilityError(
                f"{label} must have one dimension, not {dimensions}: select one column of a table"
            )
    return cast("float", run(x, y))
