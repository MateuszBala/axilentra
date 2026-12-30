"""Public interface of the best approximation of low rank."""

from __future__ import annotations

from typing import SupportsIndex, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_integer, count_dimensions


def low_rank_approximation(
    values: ArrayLike, rank: SupportsIndex, *, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Approximate a matrix by one of lower rank, with the smallest squared error.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Matrix of real numbers with two dimensions. Elements are booleans, integers or
        floating-point numbers of at most 64 bits; Python integers of any size are
        converted to ``float``. Masked arrays, and complex, text and object data are not
        accepted. A pandas ``DataFrame`` is accepted if every value is such a number,
        even if its columns have nullable types.
    rank : int
        Number of singular values to keep, from 0 to the smaller one of the numbers of
        rows and columns. 0 gives a matrix of zeros.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``float64`` matrix with the shape of ``values`` and at most the given rank.

    Raises
    ------
    TypeError
        If the values, ``rank`` or ``backend`` have an unsupported type.
    ValueError
        If there are no rows or no columns, a value is ``NaN`` or infinite, rows have
        unequal lengths, or ``rank`` is outside its limits.
    OverflowError
        If a Python integer or a result exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the singular value decomposition does not converge, which is very rare for
        finite values.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    With the singular values :math:`s_1 \ge s_2 \ge \dots` and the singular vectors
    :math:`u_i, v_i`, the result is :math:`\sum_{i \le r} s_i u_i v_i^\mathsf{T}`. No
    matrix of rank :math:`r` is closer to the data: the sum of the squared errors is
    :math:`\sum_{i > r} s_i^2`. If :math:`s_r = s_{r+1} > 0`, several matrices are equally
    close, and the function returns one of them.

    The mean is **not** subtracted. To describe the variation around the mean, use
    `principal_component_analysis`.

    For :math:`m` rows and :math:`n` columns, the calculation takes
    :math:`O(m n \min(m, n))` time and :math:`O(m n)` memory.

    See :doc:`/theory/statistics/low_rank_approximation` for the theory and a worked
    example.

    Examples
    --------
    >>> from axilentra.statistics import low_rank_approximation
    >>> low_rank_approximation([[2, 1], [1, 2]], 1).round(12).tolist()
    [[1.5, 1.5], [1.5, 1.5]]
    """
    check_declared_type(values)
    rank = check_integer(rank, "rank", minimum=0)
    dimensions = count_dimensions(values)
    run = resolve_backend("statistics.low_rank_approximation", backend, dimensions=dimensions)
    return cast("NDArray[np.float64]", run(values, rank))
