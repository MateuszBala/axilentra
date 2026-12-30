"""Public interface of the Kolmogorov-Smirnov distance."""

from __future__ import annotations

from numpy.typing import ArrayLike

from axilentra.statistics._distribution_comparison import run_comparison


def kolmogorov_smirnov_distance(x: ArrayLike, y: ArrayLike, *, backend: str | None = None) -> float:
    r"""Compute the largest difference between two empirical distribution functions.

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
        Distance between 0 and 1.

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
    distance is

    .. math::

        \sup_t |F(t) - G(t)| .

    It is 0 if both samples have the same values with the same shares, and 1 if they do
    not overlap. It depends only on the order of the values, so it does not show how far
    apart they are; see `cramer_distance` for that.

    Even samples from the same distribution have a positive distance, which is large for
    small samples. The function does not test whether a difference is significant.

    Infinite values count as the smallest or the largest ones. If a value is ``NaN``,
    the result is ``NaN``. Integers beyond
    :math:`2^{53}` can become equal when they are converted to double precision.

    The calculation takes :math:`O(N \log N)` time and :math:`O(N)` memory for :math:`N`
    observations in both samples together.

    See :doc:`/theory/statistics/kolmogorov_smirnov_distance` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.statistics import kolmogorov_smirnov_distance
    >>> kolmogorov_smirnov_distance([1, 2, 4], [2, 3])
    0.3333333333333333
    """
    return run_comparison("kolmogorov_smirnov_distance", x, y, backend)
