"""Public interface of the Edgeworth expansion."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_single_variable


def edgeworth_expansion(
    points: ArrayLike, cumulants: ArrayLike, *, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Approximate a density by the Edgeworth expansion around the normal density.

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
    gram_charlier_expansion : Order the same terms by the degree of the polynomials.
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

        f(x) = \frac{e^{-z^2/2}}{\sigma \sqrt{2\pi}} \Bigl[ 1 + \sum_{s=1}^{K-2}
        \sum_{k_1 + 2 k_2 + \dots + s k_s = s} He_{s+2r}(z) \prod_{m=1}^{s}
        \frac{1}{k_m!} \Bigl( \frac{\lambda_{m+2}}{(m+2)!} \Bigr)^{k_m} \Bigr] ,

    where :math:`r = k_1 + \dots + k_s`, and :math:`He_n` are the Hermite polynomials for
    the weight :math:`e^{-z^2/2}`. For four cumulants, the bracket is

    .. math::

        1 + \frac{\lambda_3}{6} He_3(z) + \frac{\lambda_4}{24} He_4(z)
        + \frac{\lambda_3^2}{72} He_6(z) .

    The integral of the expansion is 1, and its first :math:`K` cumulants are the given
    ones. A truncated expansion can be negative, and it is suitable only for
    distributions close to the normal distribution, that is, with small normalized
    cumulants. Far from it, more terms can make the result worse. For cumulants computed
    from data, 4 to 6 are usually enough, because higher ones are very uncertain.

    The function estimates its rounding error from the cumulants. It raises an error if
    the estimate exceeds 0.0001 of the peak of the normal density with the same variance.
    The estimate rests on trials, not on a proof. It does not cover the difference
    between the expansion and the true density.

    The calculation takes :math:`O(K^3 + m K)` time and :math:`O(K^2 + m)` memory for
    :math:`m` points.

    See :doc:`/theory/probability/edgeworth_expansion` for the theory and worked examples.

    Examples
    --------
    The sum of four waiting times with the mean 1 has the cumulants 4, 4, 8 and 24. Its
    density at 4 and 6 is 0.1954 and 0.0892.

    >>> from axilentra.probability import edgeworth_expansion
    >>> edgeworth_expansion([4, 6], [4, 4, 8, 24]).round(4).tolist()
    [0.1953, 0.0924]
    """
    check_single_variable(points, "points")
    check_single_variable(cumulants, "cumulants")
    run = resolve_backend("probability.edgeworth_expansion", backend)
    return cast("NDArray[np.float64]", run(points, cumulants))
