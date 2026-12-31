"""Public interface of Hotelling's T-squared statistic."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_table


def hotelling_t_squared(values: ArrayLike, mean: ArrayLike, *, backend: str | None = None) -> float:
    r"""Compare the mean of several variables with given numbers.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Table of real numbers with two dimensions: each row is an observation and each
        column a variable. It needs more rows than columns. Elements are booleans, integers or
        floating-point numbers of at most 64 bits; Python integers of any size are
        converted to ``float``. Masked arrays, and complex, text and object data are
        not accepted. A pandas ``DataFrame`` is accepted if every value is such a
        number, even if its columns have nullable types.
    mean : array_like
        Means to compare with: a one-dimensional sequence with one finite number per
        variable, in the order and the units of the columns.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    float
        Statistic :math:`T^2`, at least 0. It has no unit, and is not a p-value.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If there are no observations or no variables, rows have unequal lengths, there
        are not more observations than variables, ``mean`` does not have one number per
        variable, a number is ``NaN`` or infinite, or a variable is constant or depends
        linearly on others.
    OverflowError
        If a Python integer, a result or an intermediate result exceeds the range of
        double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If ``values`` does not have two dimensions.

    Notes
    -----
    For :math:`n` observations of :math:`p` variables with the mean :math:`\bar x` and the
    covariance matrix :math:`S` with the divisor :math:`n - 1`, the result is

    .. math::

        T^2 = n (\bar x - \mu)^\mathsf{T} S^{-1} (\bar x - \mu) .

    For one variable, this is the square of the t statistic. The units of the variables
    do not matter.

    This is the version for one sample. To compare two samples, use a method such as
    `energy_distance`.

    If the observations are independent and normal with the mean :math:`\mu`, then
    :math:`T^2 (n - p) / (p (n - 1))` follows an F distribution with :math:`p` and
    :math:`n - p` degrees of freedom.

    A variable counts as linearly dependent if the smallest singular value of the
    normalized deviations is at most :math:`10^{-10}` times the largest one.

    The calculation takes :math:`O(n p^2)` time and :math:`O(n p)` memory.

    See :doc:`/theory/statistics/hotelling_t_squared` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import hotelling_t_squared
    >>> round(hotelling_t_squared([[1, 1], [2, 3], [3, 2]], [1, 3]), 12)
    12.0
    """
    check_table(values)
    run = resolve_backend("statistics.hotelling_t_squared", backend, dimensions=2)
    return cast("float", run(values, mean))
