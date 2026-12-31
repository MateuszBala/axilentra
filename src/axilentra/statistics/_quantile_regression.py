"""Public interface of quantile regression."""

from __future__ import annotations

from typing import Any, cast

import numpy as np
from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import (
    check_declared_type,
    check_number,
    check_single_variable,
    count_dimensions,
)
from axilentra.results import QuantileRegression


def quantile_regression(
    x: ArrayLike, y: ArrayLike, level: float | np.floating[Any], *, backend: str | None = None
) -> QuantileRegression:
    r"""Fit a linear model for a quantile of the response.

    This function is experimental and may change between releases.

    Parameters
    ----------
    x : array_like
        Explanatory variables: a table with one observation per row and one
        variable per column, or a one-dimensional sample of one variable.
        Elements are finite booleans, integers or floating-point numbers of at
        most 64 bits; Python integers of any size are converted to ``float``.
        Iterators, masked arrays, and complex, text and object data are not
        accepted. A pandas ``DataFrame`` is accepted if every value is such a
        number, even if its columns have nullable types. Do not add a column of
        ones: the model has an intercept.
    y : array_like
        Response: a one-dimensional sample of such numbers with one value per
        observation.
    level : float
        Level of the quantile, between 0 and 1 without the limits. 0.5 fits the
        median.
    backend : str or None, default None
        ``"scipy"``, or ``None`` for the same. It needs the ``scipy`` extra:
        ``pip install "axilentra[scipy]"``.

    Returns
    -------
    axilentra.results.QuantileRegression
        Intercept and one coefficient per variable.

    Raises
    ------
    TypeError
        If the data, ``level`` or ``backend`` have an unsupported type.
    ValueError
        If the shapes do not match, a value is ``NaN`` or infinite, ``level`` is
        not between 0 and 1, or a variable is constant or depends linearly on
        the others, also together with a constant. The last also happens if there
        are not more observations than variables.
    OverflowError
        If a Python integer or a result exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If no solution is found, or it is not accurate enough. This can happen if
        the magnitudes within a variable differ by many orders.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If ``x`` has more than two dimensions.
    axilentra.errors.BackendUnavailableError
        If SciPy is not installed.

    Notes
    -----
    For :math:`n` observations, the level :math:`\tau` and the residuals
    :math:`r_i = y_i - b_0 - \sum_j b_j x_{ij}`, the result minimizes

    .. math::

        \sum_{i=1}^{n} \max\bigl(\tau r_i, (\tau - 1) r_i\bigr) .

    Several models can have the smallest loss. The function then returns one of
    them, and which one can depend on the version of SciPy.

    SciPy solves the problem as a linear program with an interior-point method.
    The memory is :math:`O(np)` for :math:`p` variables. The number of steps
    depends on the data.

    The backend is not vectorized: SciPy copies the solution of the solver in a
    Python loop. For large samples this adds time that grows with :math:`n + p`,
    but the solver itself is compiled code.

    See :doc:`/theory/statistics/quantile_regression` for the theory and a worked
    example.

    Examples
    --------
    >>> from axilentra.statistics import quantile_regression
    >>> result = quantile_regression([0, 1, 2, 3], [1, 3, 5, 100], 0.5)
    >>> round(result.intercept, 6), result.coefficients.round(6).tolist()
    (1.0, [2.0])
    """
    check_declared_type(x, "x")
    check_single_variable(y, "y")
    level = check_number(level, "level", above=0, below=1)
    run = resolve_backend(
        "statistics.quantile_regression", backend, dimensions=count_dimensions(x, "x")
    )
    return cast("QuantileRegression", run(x, y, level))
