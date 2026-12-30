"""Public interface of the distance correlation matrix."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, count_dimensions


def distance_correlation_matrix(
    values: ArrayLike, *, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Compute the distance correlation of each pair of columns of a table.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Table of real numbers with two dimensions: each row is an observation and
        each column a variable.
        Elements are booleans, integers or floating-point numbers of at most 64
        bits; Python integers of any size are converted to ``float``. Masked
        arrays, and complex, text and object data are not accepted. A pandas
        ``DataFrame`` is accepted if every value is such a number, even if its
        columns have nullable types.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        Symmetric ``float64`` matrix with one row and column per variable and
        numbers from 0 to 1. The diagonal contains 1.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If there are no observations or no variables, or rows have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    Each element is the result of `distance_correlation` for two columns.

    All results of a constant column are 0, also on the diagonal. A column with
    ``NaN`` or an infinity gives ``NaN`` in its row and column of the result; the
    other results are not affected.

    For :math:`n` observations of :math:`d` variables, the calculation takes
    :math:`O(n^2 d^2)` time and :math:`O(n d + d^2)` memory.

    See :doc:`/theory/statistics/distance_correlation_matrix` for the theory and a
    worked example.

    Examples
    --------
    >>> from axilentra.statistics import distance_correlation_matrix
    >>> distance_correlation_matrix([[-1, 1], [0, 0], [1, 1]]).round(4).tolist()
    [[1.0, 0.5623], [0.5623, 1.0]]
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    run = resolve_backend("statistics.distance_correlation_matrix", backend, dimensions=dimensions)
    return cast("NDArray[np.float64]", run(values))
