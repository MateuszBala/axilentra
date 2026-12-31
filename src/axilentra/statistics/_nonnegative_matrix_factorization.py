"""Public interface of the nonnegative matrix factorization."""

from __future__ import annotations

from typing import SupportsIndex, cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_integer, count_dimensions
from axilentra.results import NonnegativeMatrixFactorization


def nonnegative_matrix_factorization(
    values: ArrayLike,
    components: SupportsIndex,
    *,
    seed: SupportsIndex = 0,
    backend: str | None = None,
) -> NonnegativeMatrixFactorization:
    r"""Describe a table without negative numbers as a sum of nonnegative parts.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Table of numbers that are at least 0, with two dimensions: each row is an
        observation and each column a variable. Elements are booleans, integers or
        floating-point numbers of at most 64 bits; Python integers of any size are
        converted to ``float``. Masked arrays, and complex, text and object data are not
        accepted. A pandas ``DataFrame`` is accepted if every value is such a number,
        even if its columns have nullable types.
    components : int
        Number of parts, from 1 to the smaller one of the numbers of rows and columns.
    seed : int, default 0
        Seed of the random starts, at least 0. Equal seeds give equal results for the
        same versions of the packages on the same computer.
    backend : str or None, default None
        ``"sklearn"``, or ``None`` for the same. It needs the ``scikit-learn`` extra:
        ``pip install "axilentra[scikit-learn]"``.

    Returns
    -------
    axilentra.results.NonnegativeMatrixFactorization
        The amount of each part in each row as ``scores``, and the parts as the columns of
        ``components``.

    Raises
    ------
    TypeError
        If the values, ``components``, ``seed`` or ``backend`` have an unsupported type.
    ValueError
        If there are no rows or no columns, a value is negative, ``NaN`` or infinite, rows
        have unequal lengths, ``components`` is outside its limits, or ``seed`` is
        negative.
    OverflowError
        If a Python integer or a result exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If no sufficiently accurate solution was found. This is more likely for columns of
        very different size, and for more components than the data contain.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If the backend needs a package that is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    The scores :math:`W` and the components :math:`H` minimize the sum of the squares of
    :math:`X - W H^\mathsf{T}`, with :math:`W \ge 0` and :math:`H \ge 0`. Each component
    has the length 1, so the scores have the units of the data. The components are ordered
    from the largest score column to the smallest. If fewer components would be enough,
    the others usually divide the parts further. Rarely, one contains only zeros.

    The problem has many local minima. The function starts 20 times, continues the four
    best attempts, and checks the conditions of a minimum. This does not guarantee the best
    of all solutions, unless the error equals that of `low_rank_approximation`, which is
    the smallest possible one. Even then, several solutions can be equally good, and the
    function returns one of them. In this case, each of two or more components usually
    contains a 0.

    Solutions are often **not unique**: compare the components for several seeds before you
    interpret them.

    The mean is not subtracted, because this would give negative numbers. If a large
    constant part hides the variation, subtract the minimum of each column first.

    Columns with small values hardly count, because the squares are added up. If the sizes
    of the columns differ by a factor of about 1000 or more, the result can miss the small
    columns completely, without an error. Divide each column by its largest value first.

    One step takes :math:`O(n p k)` time for :math:`n` rows, :math:`p` columns and
    :math:`k` components. The many starts make the method slow. Depending on the data and
    the computer, it takes from less than one second to more than ten for 200 x 100 values
    and 10 components, and from a few seconds to several minutes for 2000 x 200 values and
    20 components. It needs
    :math:`O(n p + (n + p) k)` memory.

    See :doc:`/theory/statistics/nonnegative_matrix_factorization` for the theory and a
    worked example.

    Examples
    --------
    The third row contains twice the first row and half of the second row:

    >>> from axilentra.statistics import nonnegative_matrix_factorization
    >>> result = nonnegative_matrix_factorization([[3, 4, 0], [0, 0, 2], [6, 8, 1]], 2)
    >>> result.components.round(6).tolist()
    [[0.6, 0.0], [0.8, 0.0], [0.0, 1.0]]
    >>> result.scores.round(6).tolist()
    [[5.0, 0.0], [0.0, 2.0], [10.0, 1.0]]
    """
    check_declared_type(values)
    components = check_integer(components, "components", minimum=1)
    seed = check_integer(seed, "seed", minimum=0)
    run = resolve_backend(
        "statistics.nonnegative_matrix_factorization",
        backend,
        dimensions=count_dimensions(values),
    )
    return cast("NonnegativeMatrixFactorization", run(values, components, seed))
