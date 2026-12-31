"""Public interface of the singular value decomposition."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, count_dimensions
from axilentra.results import SingularValueDecomposition


def singular_value_decomposition(
    values: ArrayLike, *, backend: str | None = None
) -> SingularValueDecomposition:
    r"""Decompose a matrix into singular values and singular vectors.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Matrix with two dimensions. Elements are booleans, integers or floating-point
        numbers of at most 64 bits; Python integers of any size are converted to
        ``float``. Masked arrays, and complex, text and object data are not
        accepted. A pandas ``DataFrame`` is accepted if every value is such a
        number, even if its columns have nullable types.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    axilentra.results.SingularValueDecomposition
        Left vectors, singular values and right vectors. Both sets of vectors
        are stored as columns.

    Raises
    ------
    TypeError
        If the values or ``backend`` have an unsupported type.
    ValueError
        If there are no rows or no columns, a value is ``NaN`` or infinite,
        or rows have unequal lengths.
    OverflowError
        If a Python integer or a singular value exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the calculation does not converge, which is very rare for finite
        values.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    A matrix :math:`A` with :math:`m` rows and :math:`n` columns is written as
    :math:`A = U \operatorname{diag}(s) V^\mathsf{T}`. The function returns the
    reduced form with :math:`k = \min(m, n)` singular values.

    The signs of a pair of vectors :math:`u_i, v_i` are not determined by the
    matrix. Here, the first of the elements of :math:`v_i` with the largest
    magnitude is positive. The vectors of equal singular values, and those of
    singular values that are zero up to rounding, are not unique.

    The truncated decomposition keeps the first columns of both arrays of vectors and the
    first singular values. `low_rank_approximation` returns the matrix that belongs to it.

    The calculation takes :math:`O(m n k)` time and :math:`O(m n)` memory.

    See :doc:`/theory/statistics/singular_value_decomposition` for the theory and a
    worked example.

    Examples
    --------
    >>> from axilentra.statistics import singular_value_decomposition
    >>> result = singular_value_decomposition([[0, 2], [3, 0]])
    >>> result.singular_values.tolist()
    [3.0, 2.0]
    >>> matrix = (result.left_vectors * result.singular_values) @ result.right_vectors.T
    >>> matrix.round(12).tolist()
    [[0.0, 2.0], [3.0, 0.0]]
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    run = resolve_backend("statistics.singular_value_decomposition", backend, dimensions=dimensions)
    return cast(SingularValueDecomposition, run(values))
