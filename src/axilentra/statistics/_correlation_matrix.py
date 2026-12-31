"""Public interface of the correlation matrix."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, count_dimensions


def correlation_matrix(values: ArrayLike, *, backend: str | None = None) -> NDArray[np.float64]:
    r"""Compute the Pearson correlation matrix of the columns of a table.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Table of real numbers with two dimensions: each row is an observation and
        each column a variable. Elements are booleans, integers or
        floating-point numbers of at most 64 bits; Python integers of any size
        are converted to ``float``. Masked arrays, and complex, text and object
        data are not accepted. A pandas ``DataFrame`` is accepted if every value
        is such a number, even if its columns have nullable types.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        Symmetric ``float64`` matrix with one row and column per variable and
        values from -1 to 1. The diagonal is exactly 1, or ``NaN`` for an
        undefined variable.

    Raises
    ------
    TypeError
        If the values or ``backend`` have an unsupported type.
    ValueError
        If there are no observations or no variables, or rows have unequal
        lengths.
    OverflowError
        If a Python integer, or a sum or a deviation of finite values, exceeds
        the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    The correlation of two variables is their covariance divided by the product
    of their standard deviations. The divisor of the covariance cancels, so there
    is no ``ddof``.

    The correlation with a constant variable is undefined and given as ``NaN``,
    also on the diagonal and without a warning.
    Missing values are not skipped. A column with ``NaN`` or an infinity gives
    ``NaN`` in its row and column of the result; the other results are not
    affected. ``pandas.NA`` gives ``NaN`` or raises `TypeError`, depending on how
    pandas converts it.

    `cross_correlation_matrix` compares the columns of two tables, and
    `lagged_correlation_matrix` looks for relations with a delay.

    Rows are observations. `numpy.corrcoef` expects them in columns by default.

    For :math:`n` observations of :math:`d` variables, the calculation takes
    :math:`O(n d^2)` time and :math:`O(n d + d^2)` memory.

    See :doc:`/theory/statistics/correlation_matrix` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import correlation_matrix
    >>> correlation_matrix([[1, 6], [2, 4], [3, 2]]).round(12).tolist()
    [[1.0, -1.0], [-1.0, 1.0]]
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    run = resolve_backend("statistics.correlation_matrix", backend, dimensions=dimensions)
    return cast("NDArray[np.float64]", run(values))
