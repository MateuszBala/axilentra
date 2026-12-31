"""Public interface of the correlations with a time lag."""

from __future__ import annotations

from typing import SupportsIndex, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_table


def lagged_correlation_matrix(
    values: ArrayLike, lag: SupportsIndex | ArrayLike, *, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Compute the correlations between the columns of a table with a time lag.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Table of real numbers with two dimensions: each row is a time and each column a
        variable. The rows are ordered by time and equally spaced.
        Elements are booleans, integers or floating-point numbers of at most 64 bits;
        Python integers of any size are converted to ``float``. Masked arrays, and
        complex, text and object data are not accepted. A pandas ``DataFrame`` is
        accepted if every value is such a number, even if its columns have nullable
        types.
    lag : int or array_like of int
        Number of rows between the later and the earlier value, or a one-dimensional
        sequence of such numbers. For :math:`n` rows, a lag is from :math:`-(n - 1)` to
        :math:`n - 1`.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``float64`` matrix with one row and column per variable and values from -1 to 1.
        Element ``[i, j]`` relates variable ``i`` at the time ``t + lag`` to variable
        ``j`` at the time ``t``: for a positive lag, **the row is later**. Several lags
        give one matrix per lag along the first axis, in the given order.

    Raises
    ------
    TypeError
        If an argument has an unsupported type, for example a lag that is not an integer.
    ValueError
        If there are no observations or no variables, rows have unequal lengths, a lag is
        too large for the number of rows, or ``lag`` has more than one dimension.
    OverflowError
        If a Python integer, or a sum or a deviation of finite values, exceeds the
        range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If ``values`` does not have two dimensions.

    Notes
    -----
    For a lag :math:`h \ge 0`, the result is

    .. math::

        R_{ij}(h) = \frac{\sum_{t=1}^{n-h} (x_{t+h,i} - \bar x_i)(x_{t,j} - \bar x_j)}
        {\sqrt{\sum_{t=1}^{n} (x_{t,i} - \bar x_i)^2 \sum_{t=1}^{n} (x_{t,j} - \bar x_j)^2}} ,

    and :math:`R(-h) = R(h)^\mathsf{T}`. A lag of 0 gives `correlation_matrix`. The
    diagonal holds the autocorrelations.

    The means and the denominator use all rows, but the sum in the numerator has only
    :math:`n - h` terms. So the results shrink for large lags, and a delayed copy of a
    variable usually gives less than 1. For the correlation of the overlapping rows
    alone, use ``cross_correlation_matrix(values[h:], values[:-h])`` with :math:`h > 0`.

    The correlation with a constant variable is undefined and given as ``NaN`` without a
    warning. Missing values are not skipped. A variable with ``NaN`` or an infinity gives
    ``NaN`` in its row and column for every lag. ``pandas.NA`` gives ``NaN`` or raises
    `TypeError`, depending on how pandas converts it.

    For :math:`n` rows, :math:`p` variables and :math:`k` lags, the calculation takes
    :math:`O(k n p^2)` time and :math:`O(n p + p^2)` memory besides the result.

    See :doc:`/theory/statistics/lagged_correlation_matrix` for the theory and a worked
    example.

    Examples
    --------
    >>> from axilentra.statistics import lagged_correlation_matrix
    >>> values = [[1, 5], [2, 2], [3, 1], [4, 4], [5, 3]]
    >>> lagged_correlation_matrix(values, 1).round(12).tolist()
    [[0.4, -0.2], [0.4, -0.2]]
    >>> lagged_correlation_matrix(values, [0, 1, 2]).shape
    (3, 2, 2)
    """
    check_table(values)
    run = resolve_backend("statistics.lagged_correlation_matrix", backend, dimensions=2)
    return cast("NDArray[np.float64]", run(values, lag))
