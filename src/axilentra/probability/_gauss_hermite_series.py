"""Public interface of the Gauss-Hermite series."""

from __future__ import annotations

from typing import SupportsIndex, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_integer, count_dimensions


def gauss_hermite_series(
    values: ArrayLike,
    points: ArrayLike,
    degree: SupportsIndex,
    *,
    backend: str | None = None,
) -> NDArray[np.float64]:
    r"""Estimate a density from data by a sum of Hermite functions.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        One-dimensional sample with at least two different values. Elements are finite
        booleans, integers or floating-point numbers of at most 64 bits; Python integers
        of any size are converted to ``float``. Masked arrays, and complex, text and
        object data are not accepted.
    points : array_like
        One-dimensional sequence of points at which the density is computed, with
        elements of the same types.
    degree : int
        Largest degree of the Hermite functions, at least 0. The series has
        ``degree + 1`` terms. A higher degree shows more detail, and more noise.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with the value of the series at each point.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If a value or a point is ``NaN`` or infinite, all values are equal, there are no
        values, the points do not have one dimension, or ``degree`` is negative.
    OverflowError
        If a Python integer, a density, or an intermediate result exceeds the range of
        double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the values do not have exactly one dimension.

    See Also
    --------
    edgeworth_expansion : Approximate a density from its cumulants.
    gram_charlier_expansion : Approximate a density from its cumulants.
    axilentra.statistics.kernel_density : Estimate a density that is never negative.

    Notes
    -----
    With the mean :math:`\bar{x}` and the standard deviation :math:`\sigma` of the
    :math:`N` values, and :math:`z = (x - \bar{x}) / \sigma`, the series is

    .. math::

        h(x) = \frac{1}{\sigma} \sum_{n=0}^{\text{degree}} c_n \varphi_n(z), \qquad
        c_n = \frac{1}{N} \sum_{i=1}^{N} \varphi_n(z_i), \qquad
        \varphi_n(z) = \frac{H_n(z) e^{-z^2/2}}{\sqrt{2^n n! \sqrt{\pi}}} ,

    where :math:`H_n` are the Hermite polynomials for the weight :math:`e^{-z^2}`. The
    standard deviation has the divisor :math:`N`, as in `axilentra.statistics.zscore`.

    The result can be negative, and its integral is usually not exactly 1. Because the
    mean and the standard deviation come from the data, a single very distant value
    can spoil the result.

    The calculation takes :math:`O((N + m) (\text{degree} + 1))` time and
    :math:`O(N + m)` memory for :math:`m` points.

    See :doc:`/theory/probability/gauss_hermite_series` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.probability import gauss_hermite_series
    >>> gauss_hermite_series([-1, 1], [0, 1], 2).round(4).tolist()
    [0.1711, 0.3113]
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    degree = check_integer(degree, "degree", minimum=0)
    run = resolve_backend("probability.gauss_hermite_series", backend, dimensions=dimensions)
    return cast("NDArray[np.float64]", run(values, points, degree))
