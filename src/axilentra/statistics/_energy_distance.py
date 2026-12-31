"""Public interface of the energy distance."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, count_dimensions


def energy_distance(x: ArrayLike, y: ArrayLike, *, backend: str | None = None) -> float:
    r"""Compute the energy distance between the distributions of two samples.

    This function is experimental and may change between releases.

    Parameters
    ----------
    x, y : array_like
        Samples of real numbers, which can have different sizes. One dimension
        holds the values of one variable. Two dimensions hold a table: each row is
        an observation and each column a variable. Both samples need the same
        number of dimensions and the same columns.
        Elements are booleans, integers or floating-point numbers of at most 64
        bits; Python integers of any size are converted to ``float``. Masked
        arrays, and complex, text and object data are not accepted. A pandas
        ``DataFrame`` is accepted if every value is such a number, even if its
        columns have nullable types.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    float
        Distance, at least 0. Its unit is the square root of the unit of the data.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If a sample is empty, the samples do not have the same number of dimensions
        and columns, or rows have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If a sample does not have one or two dimensions.

    Notes
    -----
    For samples of :math:`n` and :math:`m` observations, the result is the root of

    .. math::

        \frac{2}{nm} \sum_{i,j} |x_i - y_j| - \frac{1}{n^2} \sum_{i,j} |x_i - x_j|
        - \frac{1}{m^2} \sum_{i,j} |y_i - y_j| ,

    where :math:`|\cdot|` is the Euclidean distance. Some sources call the square of
    the result the energy distance.

    The result is 0 if both samples have the same values with the same shares. For
    several variables, rounding can give a very small positive number instead, about
    :math:`10^{-8}` times the root of the size of the values.

    The variables are not scaled. A variable with large values dominates the result;
    see `zscore`. If a value is ``NaN`` or infinite, the result is ``NaN``.

    For one variable, the result is `cramer_distance` times :math:`\sqrt{2}`.

    For one variable, the calculation takes :math:`O((n + m) \log(n + m))` time. For
    :math:`d > 1` variables, it compares all pairs, which takes
    :math:`O((n + m)^2 d)` time but only :math:`O((n + m) d)` memory.

    See :doc:`/theory/statistics/energy_distance` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import energy_distance
    >>> energy_distance([0, 0], [2, 2, 2])
    2.0
    >>> energy_distance([[0, 0]], [[3, 4], [3, 4]]) ** 2
    10.000000000000002
    """
    for name, sample in (("x", x), ("y", y)):
        check_declared_type(sample, name)
        run = resolve_backend(
            "statistics.energy_distance", backend, dimensions=count_dimensions(sample, name)
        )
    return cast("float", run(x, y))
