"""Public interface of the correlations between two tables."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_table


def cross_correlation_matrix(
    x: ArrayLike, y: ArrayLike, *, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Compute the Pearson correlation of each column of one table with each of another.

    This function is experimental and may change between releases.

    Parameters
    ----------
    x, y : array_like
        Tables of real numbers with the same number of rows: the same row of both is
        the same observation, and each column is a variable. The numbers of columns can
        differ. Elements are booleans, integers or
        floating-point numbers of at most 64 bits; Python integers of any size are
        converted to ``float``. Masked arrays, and complex, text and object data are
        not accepted. A pandas ``DataFrame`` is accepted if every value is such a
        number, even if its columns have nullable types.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``float64`` matrix with one row per column of ``x``, one column per column of
        ``y``, and values from -1 to 1.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If there are no observations or no variables, the numbers of rows differ, or
        rows have unequal lengths.
    OverflowError
        If a Python integer, or a sum or a deviation of finite values, exceeds the
        range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If ``x`` or ``y`` does not have two dimensions.

    Notes
    -----
    The result is the upper right block of the correlation matrix of both tables next to
    each other. Rows are matched by their position, also for pandas objects. The
    calculation has no time lag; see `lagged_correlation_matrix`.

    In signal processing, a cross-correlation is often a sum of products without a
    subtracted mean. Here, it is the Pearson correlation.

    The correlation with a constant variable is undefined and given as ``NaN`` without a
    warning. Missing values are not skipped. A column with ``NaN`` or an infinity gives
    ``NaN`` in its row or column of the result; the other results are not affected.
    ``pandas.NA`` gives ``NaN`` or raises `TypeError`, depending on how pandas converts
    it.

    The same column in both tables can give a number slightly below 1, because of
    rounding.

    For :math:`n` observations of :math:`p` and :math:`q` variables, the calculation takes
    :math:`O(n p q)` time and :math:`O(n (p + q))` memory besides the result.

    See :doc:`/theory/statistics/cross_correlation_matrix` for the theory and a worked
    example.

    Examples
    --------
    >>> from axilentra.statistics import cross_correlation_matrix
    >>> x = [[1, 5], [2, 2], [3, 1], [4, 4], [5, 3]]
    >>> y = [[8], [6], [4], [2], [0]]
    >>> cross_correlation_matrix(x, y).round(12).tolist()
    [[-1.0], [0.2]]
    """
    check_table(x, "x")
    check_table(y, "y")
    run = resolve_backend("statistics.cross_correlation_matrix", backend, dimensions=2)
    return cast("NDArray[np.float64]", run(x, y))
