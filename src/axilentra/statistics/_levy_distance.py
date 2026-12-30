"""Public interface of the Lévy distance."""

from __future__ import annotations

from numpy.typing import ArrayLike

from axilentra.statistics._distribution_comparison import run_comparison


def levy_distance(x: ArrayLike, y: ArrayLike, *, backend: str | None = None) -> float:
    r"""Compute the Lévy distance between the distributions of two samples.

    This function is experimental and may change between releases.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of real numbers, which can have different sizes.
        Select one column of a table first.
        Elements are booleans, integers or floating-point numbers of at most 64
        bits; Python integers of any size are converted to ``float``. Masked
        arrays, and complex, text and object data are not accepted.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    float
        Distance between 0 and 1. It depends on the unit of the data; see the notes.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If a sample is empty or contains sequences of unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If a sample does not have exactly one dimension.

    Notes
    -----
    Let :math:`F` and :math:`G` be the empirical distribution functions of the samples:
    :math:`F(t)` is the share of the values in ``x`` that are at most :math:`t`. The
    distance is the smallest :math:`h \ge 0` for which

    .. math::

        G(t - h) - h \le F(t) \le G(t + h) + h \quad \text{for every } t .

    It allows a shift of the values and a difference of the shares at the same time. Small
    changes of the values, such as rounding, therefore give a small distance, unlike in
    `kolmogorov_smirnov_distance`, which is never smaller.

    The definition compares a shift in the unit of the data with a share. Choose the
    unit so that a shift by 1 is as important as a difference of all observations. In a
    very small unit, the result is close to the Kolmogorov-Smirnov distance. In a very
    large unit, it is close to 0.

    The result is exact except for the rounding of single differences; no iteration
    approximates it.

    If a value is ``NaN`` or infinite, the result is ``NaN``. Integers beyond
    :math:`2^{53}` can become equal when they are converted to double precision.

    The calculation takes :math:`O(N \log N)` time and :math:`O(N)` memory for :math:`N`
    observations in both samples together.

    See :doc:`/theory/statistics/levy_distance` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.statistics import levy_distance
    >>> levy_distance([1, 2, 4], [2, 3])
    0.3333333333333333
    >>> round(levy_distance([0.1, 0.2, 0.4], [0.2, 0.3]), 10)
    0.1
    """
    return run_comparison("levy_distance", x, y, backend)
