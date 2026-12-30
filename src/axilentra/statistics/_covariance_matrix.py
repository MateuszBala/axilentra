"""Public interface of the covariance matrix."""

from __future__ import annotations

from typing import SupportsIndex, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_integer, count_dimensions


def covariance_matrix(
    values: ArrayLike, *, ddof: SupportsIndex = 1, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Compute the covariance matrix of the columns of a table.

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
    ddof : int, default 1
        Number subtracted from the number of observations :math:`n` in the
        divisor. 1 estimates the covariance of a population from a sample; 0
        describes the given observations.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        Symmetric ``float64`` matrix with one row and column per variable. The
        diagonal contains the variances.

    Raises
    ------
    TypeError
        If the values, ``ddof`` or ``backend`` have an unsupported type.
    ValueError
        If there are no observations or no variables, ``ddof`` is negative or not
        smaller than the number of observations, or rows have unequal lengths.
    OverflowError
        If a Python integer, a covariance of finite values, or an intermediate
        sum exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    The covariance of the variables :math:`j` and :math:`k` is
    :math:`\sum_i (x_{ij} - \bar{x}_j)(x_{ik} - \bar{x}_k) / (n - m)`, where
    :math:`\bar{x}_j` is the mean of column :math:`j` and :math:`m` is ``ddof``.

    Missing values are not skipped. A column with ``NaN`` or an infinity gives
    ``NaN`` in its row and column of the result; the other results are not
    affected. ``pandas.NA`` gives ``NaN`` or raises `TypeError`, depending on how
    pandas converts it.

    Rows are observations. `numpy.cov` expects them in columns by default.

    For :math:`n` observations of :math:`d` variables, the calculation takes
    :math:`O(n d^2)` time and :math:`O(n d + d^2)` memory.

    See :doc:`/theory/statistics/covariance_matrix` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import covariance_matrix
    >>> covariance_matrix([[1, 2], [2, 4], [3, 9]]).tolist()
    [[1.0, 3.5], [3.5, 13.0]]
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    ddof = check_integer(ddof, "ddof", minimum=0)
    run = resolve_backend(
        "statistics.covariance_matrix", backend, dimensions=dimensions, parameters=("ddof",)
    )
    return cast("NDArray[np.float64]", run(values, ddof=ddof))
