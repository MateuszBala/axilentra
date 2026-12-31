"""Public interface of the principal component analysis."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, count_dimensions
from axilentra.results import PrincipalComponentAnalysis


def principal_component_analysis(
    values: ArrayLike, *, backend: str | None = None
) -> PrincipalComponentAnalysis:
    r"""Find the directions in which the rows of a table vary most.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Table with two dimensions: each row is an observation and each column a
        variable. Elements are booleans, integers or floating-point
        numbers of at most 64 bits; Python integers of any size are converted to
        ``float``. Masked arrays, and complex, text and object data are not
        accepted. A pandas ``DataFrame`` is accepted if every value is such a
        number, even if its columns have nullable types.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    axilentra.results.PrincipalComponentAnalysis
        Mean, components, variances, shares of the total variance, and scores.
        The components are stored as columns.

    Raises
    ------
    TypeError
        If the values or ``backend`` have an unsupported type.
    ValueError
        If there are fewer than two observations or no variables, a value is ``NaN`` or infinite,
        or rows have unequal lengths.
    OverflowError
        If a Python integer or a variance exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the calculation does not converge, which is very rare for finite
        values.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    The components are the right singular vectors of the deviations from the mean.
    The variances use the divisor :math:`n - 1` for :math:`n` observations.

    The variables are not scaled, so the result depends on their units. To give
    all variables the same weight, pass ``zscore(values, axis=0, ddof=1)``.

    The sign of a component is not determined by the data. Here, the first of its
    elements with the largest magnitude is positive. Components with equal
    variances, and those with a variance that is zero up to rounding, are not
    unique. If :math:`n \le p` for :math:`p` variables, at least one variance is
    zero up to rounding.

    ``mean + scores[:, :q] @ components[:, :q].T`` reconstructs the table from the first
    ``q`` components. `robust_principal_component_analysis` resists wrong single values.

    The calculation takes :math:`O(n p \min(n, p))` time and :math:`O(n p)` memory.

    See :doc:`/theory/statistics/principal_component_analysis` for the theory and a
    worked example.

    Examples
    --------
    >>> from axilentra.statistics import principal_component_analysis
    >>> result = principal_component_analysis([[1, 1], [2, 2], [3, 3]])
    >>> result.variance_shares.round(12).tolist()
    [1.0, 0.0]
    >>> result.components[:, 0].round(4).tolist()
    [0.7071, 0.7071]
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    run = resolve_backend("statistics.principal_component_analysis", backend, dimensions=dimensions)
    return cast(PrincipalComponentAnalysis, run(values))
