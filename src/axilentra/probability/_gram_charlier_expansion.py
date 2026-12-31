"""Public interface of the Gram-Charlier expansion."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_single_variable


def gram_charlier_expansion(
    points: ArrayLike, cumulants: ArrayLike, *, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Approximate a density by the Gram-Charlier expansion around the normal density.

    This function is experimental and may change between releases.

    Parameters
    ----------
    points : array_like
        One-dimensional sequence of points at which the density is computed. Elements
        are finite booleans, integers or floating-point numbers of at most 64 bits;
        Python integers of any size are converted to ``float``. Masked arrays, and
        complex, text and object data are not accepted.
    cumulants : array_like
        One-dimensional sequence of real numbers of the same types: the cumulants of the
        orders 1, 2, and so on, without gaps. The first two are the mean and the
        variance, not the standard deviation, and they are required. Moments and data are
        not suitable. For a standard deviation ``s``, a skewness, and an excess kurtosis,
        pass ``[mean, s**2, skewness * s**3, kurtosis * s**4]``. The number of cumulants,
        at most 90, sets the number of terms.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with the value of the expansion at each point.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If a number is ``NaN`` or infinite, there are fewer than 2 or more than 90
        cumulants, the variance is not positive, or rounding errors can spoil the result
        because there are too many cumulants or one is too large for the variance.
    OverflowError
        If a Python integer or an intermediate result exceeds the range of double
        precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the points or the cumulants do not have exactly one dimension.

    See Also
    --------
    edgeworth_expansion : Order the same terms by their size.
    gauss_hermite_series : Estimate a density from data without cumulants.
    axilentra.statistics.cumulant : Compute a cumulant from data.
    axilentra.statistics.moment_cumulant_conversion : Compute cumulants from moments.

    Notes
    -----
    With the mean :math:`\kappa_1`, the standard deviation
    :math:`\sigma = \sqrt{\kappa_2}`, the distance :math:`z = (x - \kappa_1) / \sigma`,
    and the normalized cumulants :math:`\lambda_n = \kappa_n / \sigma^n`, the expansion
    for :math:`K` cumulants is

    .. math::

        f(x) = \frac{e^{-z^2/2}}{\sigma \sqrt{2\pi}} \sum_{n=0}^{K} b_n He_n(z), \qquad
        b_n = \frac{1}{n!} \operatorname{E}[He_n(z)] ,

    where :math:`He_n` are the Hermite polynomials for the weight :math:`e^{-z^2/2}`. The
    averages follow from the cumulants. For four cumulants, the sum is

    .. math::

        1 + \frac{\lambda_3}{6} He_3(z) + \frac{\lambda_4}{24} He_4(z) .

    This is the expansion of type A. For up to three cumulants, it equals
    `edgeworth_expansion`, which groups the terms by their size and is usually more
    accurate for sums of independent variables.

    The integral of the expansion is 1, and its first :math:`K` cumulants are the given
    ones. A truncated expansion can be negative, and it is suitable only for
    distributions close to the normal distribution, that is, with small normalized
    cumulants. Far from it, more terms can make the result worse. For cumulants computed
    from data, 4 to 6 are usually enough, because higher ones are very uncertain.

    The function estimates its rounding error from the cumulants. It raises an error if
    the estimate exceeds 0.0001 of the peak of the normal density with the same variance.
    The estimate rests on trials, not on a proof. It does not cover the difference
    between the expansion and the true density.

    The calculation takes :math:`O(K^2 + m K)` time and :math:`O(K + m)` memory for
    :math:`m` points.

    See :doc:`/theory/probability/gram_charlier_expansion` for the theory and worked examples.

    Examples
    --------
    The sum of four waiting times with the mean 1 has the cumulants 4, 4, 8 and 24. Its
    density at 4 and 6 is 0.1954 and 0.0892.

    >>> from axilentra.probability import gram_charlier_expansion
    >>> gram_charlier_expansion([4, 6], [4, 4, 8, 24]).round(4).tolist()
    [0.2369, 0.0655]
    """
    check_single_variable(points, "points")
    check_single_variable(cumulants, "cumulants")
    run = resolve_backend("probability.gram_charlier_expansion", backend)
    return cast("NDArray[np.float64]", run(points, cumulants))
