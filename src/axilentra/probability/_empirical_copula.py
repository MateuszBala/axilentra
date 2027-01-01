"""Public interface of the empirical copula."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_table


def empirical_copula(
    values: ArrayLike, points: ArrayLike, *, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Compute the empirical copula, which describes how variables depend on each other.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Table with one observation per row and one variable per column. It needs at least one
        row and two columns. Only the order within each column matters, so any units are
        suitable, and infinite values are the largest or smallest ones. Elements are booleans,
        integers or floating-point numbers of at most 64 bits. All are converted to ``float``,
        so different integers above 2**53 can become equal. Masked arrays, and complex, text and
        object data are not accepted.
    points : array_like
        Table with one point per row and the same columns. Each number is a position within a
        variable, from 0 to 1, and not a value in its unit: 0.1 means the lowest 10%. Write a
        single point as ``[[0.1, 0.1]]``. There can be no points.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        For each point, the share of observations that are at most this high in all variables
        at the same time. The numbers are from 0 to 1. All are ``NaN`` if a value is ``NaN``.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If there are no observations or fewer than two variables, the numbers of columns
        differ, nested sequences have unequal lengths, or a point is ``NaN``, below 0, or
        above 1.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If an argument does not have exactly two dimensions.

    See Also
    --------
    axilentra.statistics.distance_correlation_matrix : Strength of any relation as one number.

    Notes
    -----
    Let :math:`R_{ij}` be the rank of the observation :math:`i` in the variable :math:`j`,
    from 1 to the number of observations :math:`n`. Equal values get the mean of their ranks.
    The position is :math:`\hat u_{ij} = R_{ij} / (n + 1)`, and the result is

    .. math::

        C_n(u) = \frac{1}{n} \sum_{i=1}^{n}
        \mathbf{1}\{\hat u_{i1} \le u_1, \dots, \hat u_{id} \le u_d\} .

    For independent variables, the result is close to the product
    :math:`u_1 \cdots u_d`. A larger number means that low values occur together more often.
    Some sources divide the ranks by :math:`n`. The difference is at most :math:`d / n`
    without equal values.

    The result is an estimate. Its random error is about :math:`0.25 / \sqrt{n}` in the
    middle for two independent variables. It is a probability, not a density. A computed point
    such as ``1 - 0.9`` can be slightly below 0.1 and miss an observation exactly at this limit.
    Calculate the position of the rank ``k`` as ``k / (n + 1)``, as the function does.

    The calculation takes :math:`O(d \, n \log n + m \, n \, d)` time for :math:`m` points and
    :math:`O(n d + m d)` additional memory.

    See :doc:`/theory/probability/empirical_copula` for the theory and worked examples.

    Examples
    --------
    Three of these five observations are in the lower half of both variables, if the middle
    belongs to it.

    >>> from axilentra.probability import empirical_copula
    >>> values = [[4.9, 9.9], [4.4, 8.5], [5.1, 9.6], [4.3, 8.8], [4.7, 9.1]]
    >>> empirical_copula(values, [[0.5, 0.5], [0.2, 0.2]]).tolist()
    [0.6, 0.0]
    """
    check_table(values, "values", "give a table with one variable per column")
    check_table(points, "points", "write a single point as [[0.5, 0.5]]")
    run = resolve_backend("probability.empirical_copula", backend, dimensions=2)
    return cast("NDArray[np.float64]", run(values, points))
