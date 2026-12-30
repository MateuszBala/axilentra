"""Public interface of the graphical lasso."""

from __future__ import annotations

from typing import Any, cast

import numpy as np
from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_number, count_dimensions
from axilentra.results import GraphicalLasso


def graphical_lasso(
    values: ArrayLike, penalty: float | np.floating[Any], *, backend: str | None = None
) -> GraphicalLasso:
    r"""Estimate a covariance matrix whose inverse contains zeros.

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
    penalty : float
        Positive finite number in the units of a covariance. Larger values give
        more zeros. From the largest covariance between two variables on, all
        elements outside the diagonal are 0.
    backend : str or None, default None
        ``"sklearn"``, or ``None`` for the same. It needs the
        ``scikit-learn`` extra: ``pip install "axilentra[scikit-learn]"``.

    Returns
    -------
    axilentra.results.GraphicalLasso
        The estimate as ``covariance`` and its inverse as ``precision``.

    Raises
    ------
    TypeError
        If the values, ``penalty`` or ``backend`` have an unsupported type.
    ValueError
        If there are no observations or no variables, a value is ``NaN`` or
        infinite, a variable is constant, ``penalty`` is not positive and finite,
        or rows have unequal lengths.
    OverflowError
        If a Python integer or a result exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If no sufficiently accurate solution was found. This can happen for a
        small ``penalty`` if variables are almost dependent or there are more
        variables than observations.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If the backend needs a package that is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    The precision matrix :math:`\Theta` minimizes
    :math:`\operatorname{tr}(S \Theta) - \log \det \Theta
    + \lambda \sum_{j \ne k} |\Theta_{jk}|`. Here, :math:`S` is the covariance
    matrix of the sample with the divisor :math:`n`, and :math:`\lambda` is
    ``penalty``. The diagonal is not penalized, so the variances are those of
    the sample.

    One penalty applies to all variables. Standardize them first, for example
    with `zscore`, unless their units are comparable; the penalty then limits
    correlations.

    For :math:`n` observations of :math:`d` variables, the calculation takes
    :math:`O(n d^2)` time, and :math:`O(d^3)` per step for typical data. It needs
    :math:`O(n d + d^2)` memory.

    See :doc:`/theory/statistics/graphical_lasso` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import graphical_lasso
    >>> result = graphical_lasso([[1, 1], [-1, -1], [1, 0], [-1, 0]], 0.25)
    >>> result.covariance.round(6).tolist()
    [[1.0, 0.25], [0.25, 0.5]]
    >>> graphical_lasso([[1, 1], [-1, -1], [1, 0], [-1, 0]], 0.5).precision.tolist()
    [[1.0, 0.0], [0.0, 2.0]]
    """
    check_declared_type(values)
    penalty = check_number(penalty, "penalty", above=0)
    run = resolve_backend(
        "statistics.graphical_lasso", backend, dimensions=count_dimensions(values)
    )
    return cast("GraphicalLasso", run(values, penalty))
