"""Public interface of the Cramér distance."""

from __future__ import annotations

from numpy.typing import ArrayLike

from axilentra.statistics._distribution_comparison import run_comparison


def cramer_distance(x: ArrayLike, y: ArrayLike, *, backend: str | None = None) -> float:
    r"""Compute the root of the integrated squared difference of two distributions.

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
        Distance, at least 0. Its unit is the square root of the unit of the data.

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

        \sqrt{ \int \bigl( F(t) - G(t) \bigr)^2 \, dt } .

    Some sources call the integral without the root the Cramér distance. The result is 0
    only if both samples have the same values with the same shares. It grows if the
    samples move apart, also when they no longer overlap.

    For one variable, `energy_distance` is this distance times :math:`\sqrt{2}`.
    `cramer_von_mises_criterion` averages the same squared difference over the
    observations instead of integrating over :math:`t`, so it depends only on the order of
    the values.

    If a value is ``NaN`` or infinite, the result is ``NaN``. Integers beyond
    :math:`2^{53}` can become equal when they are converted to double precision.

    The calculation takes :math:`O(N \log N)` time and :math:`O(N)` memory for :math:`N`
    observations in both samples together.

    See :doc:`/theory/statistics/cramer_distance` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.statistics import cramer_distance
    >>> cramer_distance([1, 2, 4], [2, 3])
    0.5
    """
    return run_comparison("cramer_distance", x, y, backend)
