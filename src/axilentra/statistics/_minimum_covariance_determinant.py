"""Public interface of the minimum covariance determinant."""

from __future__ import annotations

from typing import SupportsIndex, cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_integer, count_dimensions
from axilentra.results import MinimumCovarianceDeterminant


def minimum_covariance_determinant(
    values: ArrayLike, *, seed: SupportsIndex = 0, backend: str | None = None
) -> MinimumCovarianceDeterminant:
    r"""Estimate a center and a covariance matrix that outliers hardly affect.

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
    seed : int, default 0
        Non-negative seed of the random search. Equal input and seeds give equal
        results with the same versions of the packages.
    backend : str or None, default None
        ``"scipy"``, or ``None`` for the same. It needs the ``scipy`` extra:
        ``pip install "axilentra[scipy]"``.

    Returns
    -------
    axilentra.results.MinimumCovarianceDeterminant
        ``location``, ``covariance``, the ``distances`` of the observations and
        the mask ``support`` of the observations used.

    Raises
    ------
    TypeError
        If the values, ``seed`` or ``backend`` have an unsupported type.
    ValueError
        If there are not more observations than variables, a value is ``NaN`` or
        infinite, ``seed`` is negative, rows have unequal lengths, or about half
        of the observations have the same value of a variable or depend linearly
        on one another.
    OverflowError
        If a Python integer or a result exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If the backend needs a package that is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    For :math:`n` observations of :math:`p` variables, the method searches the
    :math:`h = \lfloor (n + p + 1) / 2 \rfloor` observations whose covariance
    matrix has the smallest determinant. Their covariance is multiplied by a
    factor that makes it correct for normal data. The result uses all
    observations whose squared distance from this first estimate is at most the
    97.5% quantile of the :math:`\chi^2_p` distribution, again with a factor.

    The search is approximate: it starts from 500 random subsets and can miss
    the best one. If another ``seed`` changes the result clearly, the data do
    not have one distinct majority. Use at least :math:`5p` observations.

    A variable whose variance is explained by the others up to a share of
    :math:`10^{-12}` counts as linearly dependent. Use the difference of two
    variables that are almost equal instead of one of them.

    The calculation takes :math:`O(n p^2)` time per step and :math:`O(n p)`
    memory.

    See :doc:`/theory/statistics/minimum_covariance_determinant` for the theory and
    a worked example.

    Examples
    --------
    >>> from axilentra.statistics import minimum_covariance_determinant
    >>> table = [[0, 0], [1, 0], [0, 1], [1, 1], [2, 1], [1, 2], [2, 2], [90, 9]]
    >>> result = minimum_covariance_determinant(table)
    >>> result.support.tolist()
    [True, True, True, True, True, True, True, False]
    >>> result.location.tolist()
    [1.0, 1.0]
    """
    check_declared_type(values)
    seed = check_integer(seed, "seed", minimum=0)
    run = resolve_backend(
        "statistics.minimum_covariance_determinant", backend, dimensions=count_dimensions(values)
    )
    return cast("MinimumCovarianceDeterminant", run(values, seed))
