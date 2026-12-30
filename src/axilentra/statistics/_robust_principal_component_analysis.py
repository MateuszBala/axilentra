"""Public interface of the robust principal component analysis."""

from __future__ import annotations

from typing import Any, cast

import numpy as np
from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_number, count_dimensions
from axilentra.results import RobustPrincipalComponentAnalysis


def robust_principal_component_analysis(
    values: ArrayLike,
    *,
    penalty: float | np.floating[Any] | None = None,
    backend: str | None = None,
) -> RobustPrincipalComponentAnalysis:
    r"""Split a matrix into a part of low rank and a few large errors.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Matrix of real numbers with two dimensions. Elements are booleans, integers or
        floating-point numbers of at most 64 bits; Python integers of any size are
        converted to ``float``. Masked arrays, and complex, text and object data are not
        accepted. A pandas ``DataFrame`` is accepted if every value is such a number,
        even if its columns have nullable types.
    penalty : float or None, default None
        Weight of the errors: a positive finite number without a unit. Larger values give
        fewer errors and a higher rank. ``None`` uses 1 divided by the square root of the
        larger one of the numbers of rows and columns.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    axilentra.results.RobustPrincipalComponentAnalysis
        The part of low rank as ``low_rank`` and the errors as ``sparse``.

    Raises
    ------
    TypeError
        If the values, ``penalty`` or ``backend`` have an unsupported type.
    ValueError
        If there are no rows or no columns, a value is ``NaN`` or infinite, rows have
        unequal lengths, or ``penalty`` is not positive and finite.
    OverflowError
        If a Python integer or a result exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the required accuracy is not reached after 20,000 steps.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    The parts :math:`L` and :math:`S` of the data :math:`M` minimize
    :math:`\lVert L \rVert_* + \lambda \sum_{ij} \lvert S_{ij} \rvert` with
    :math:`L + S = M`. Here, :math:`\lVert L \rVert_*` is the sum of the singular values,
    and :math:`\lambda` is ``penalty``. This is called principal component pursuit.

    The sum of the parts agrees with the data up to :math:`10^{-6}` of their length, the
    square root of the sum of squares. The minimized quantity is at most about
    :math:`10^{-6}` of its size above the minimum. ``sparse`` contains exact zeros.

    The method suits errors in **single, scattered** elements. It cannot repair a row or
    column that is wrong as a whole. Noise in all elements ends up in both parts. For one
    row or one column with several values and the default penalty, all data count as
    errors.

    The mean is **not** subtracted. If the columns have large means, subtract their
    medians first. The result depends on the units of the columns. For the components,
    pass ``low_rank`` to `principal_component_analysis`.

    For :math:`m` rows and :math:`n` columns, one step takes :math:`O(m n \min(m, n))`
    time. Data of low rank with errors need tens of steps, and smooth tables, such as decay
    curves, thousands. The calculation needs :math:`O(m n)` memory.

    See :doc:`/theory/statistics/robust_principal_component_analysis` for the theory and a
    worked example.

    Examples
    --------
    One of 16 equal values is wrong:

    >>> from axilentra.statistics import robust_principal_component_analysis
    >>> values = [[11, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1]]
    >>> result = robust_principal_component_analysis(values)
    >>> result.low_rank.round(4)[0].tolist()
    [1.0, 1.0, 1.0, 1.0]
    >>> result.sparse.round(4)[0].tolist()
    [10.0, 0.0, 0.0, 0.0]
    """
    check_declared_type(values)
    if penalty is not None:
        penalty = check_number(penalty, "penalty", above=0)
    run = resolve_backend(
        "statistics.robust_principal_component_analysis",
        backend,
        dimensions=count_dimensions(values),
    )
    return cast("RobustPrincipalComponentAnalysis", run(values, penalty))
