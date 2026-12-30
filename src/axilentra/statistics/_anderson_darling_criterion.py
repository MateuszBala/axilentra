"""Public interface of the two-sample Anderson-Darling criterion."""

from __future__ import annotations

from numpy.typing import ArrayLike

from axilentra.statistics._distribution_comparison import run_comparison


def anderson_darling_criterion(x: ArrayLike, y: ArrayLike, *, backend: str | None = None) -> float:
    r"""Compute the two-sample Anderson-Darling criterion.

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
        Criterion, at least 0.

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
    :math:`F(t)` is the share of the values in ``x`` that are at most :math:`t`. For
    :math:`n` and :math:`m` values, let :math:`H` be the distribution function of both
    samples together. The criterion is

    .. math::

        \frac{nm}{n + m} \int \frac{( F(t) - G(t) )^2}{H(t)\,(1 - H(t))} \, dH(t) ,

    where the integral is the average over the values of both samples. The largest value,
    where :math:`H = 1`, contributes 0. Differences in the tails have more weight than in
    `cramer_von_mises_criterion`.

    The result depends only on the order of the values. It grows with the sizes of the
    samples if the distributions differ, so do not compare results of samples with other
    sizes. For samples from the same distribution without equal values, the mean is 1.
    The function does not test whether a difference is significant.

    If values occur several times, the difference counts only at the upper end of each
    step. The result is then exactly 0 for equal shares of the values, but it can
    change if the sign of all values is changed. `scipy.stats.anderson_ksamp` returns
    a standardized statistic, and by default another version of the criterion.

    Infinite values count as the smallest or the largest ones. If a value is ``NaN``,
    the result is ``NaN``. Integers beyond
    :math:`2^{53}` can become equal when they are converted to double precision.

    The calculation takes :math:`O(N \log N)` time and :math:`O(N)` memory for :math:`N`
    observations in both samples together.

    See :doc:`/theory/statistics/anderson_darling_criterion` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.statistics import anderson_darling_criterion
    >>> round(anderson_darling_criterion([1, 2, 4], [2, 3]), 4)
    0.3889
    """
    return run_comparison("anderson_darling_criterion", x, y, backend)
