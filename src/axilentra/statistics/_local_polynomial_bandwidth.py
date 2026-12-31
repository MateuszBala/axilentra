"""Public interface of the bandwidth selection for local polynomials."""

from __future__ import annotations

from typing import SupportsIndex, cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_integer, check_single_variable, count_dimensions, to_numbers
from axilentra.results import LocalPolynomialBandwidth


def local_polynomial_bandwidth(
    x: ArrayLike,
    y: ArrayLike,
    bandwidths: ArrayLike,
    *,
    degree: SupportsIndex = 1,
    backend: str | None = None,
) -> LocalPolynomialBandwidth:
    r"""Select the bandwidth that best predicts observations from their neighbors.

    This function is experimental and may change between releases.

    Parameters
    ----------
    x : array_like
        Explanatory variable: a one-dimensional sample of finite real numbers in any order.
        Elements are booleans, integers or floating-point numbers of at most 64 bits; Python
        integers of any size are converted to ``float``. Masked arrays, and complex, text and
        object data are not accepted. Select one column of a table first.
    y : array_like
        Response: a sample of such numbers with one value per observation.
    bandwidths : array_like
        Candidates: a one-dimensional sequence of positive finite numbers in the unit of
        ``x``, in any order. Only neighbors closer than the bandwidth are used.
    degree : int, default 1
        Degree of the polynomials, at least 0. 0 gives a weighted mean and 1 a straight
        line. Degrees above 3 are rarely useful.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    axilentra.results.LocalPolynomialBandwidth
        Selected bandwidth and the prediction error of every candidate. The curve itself is
        not returned; the theory page shows how to calculate it.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If the samples are empty or have different lengths, a value is ``NaN`` or infinite,
        ``bandwidths`` is empty, has another number of dimensions or contains a number that
        is not positive, or ``degree`` is negative. Also if no bandwidth gives every
        observation enough neighbors.
    OverflowError
        If a Python integer or a prediction error exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If ``x`` or ``y`` does not have exactly one dimension.

    Notes
    -----
    For the bandwidth :math:`h`, each :math:`y_i` is predicted by a polynomial :math:`P` that
    is fitted to the other observations. It minimizes

    .. math::

        \sum_{j \ne i} \max\left(0, 1 - \frac{(x_j - x_i)^2}{h^2}\right)
        \bigl(y_j - P(x_j)\bigr)^2 .

    These are the weights of the Epanechnikov kernel without its constant factor. The
    prediction error is the root mean square of :math:`y_i - P(x_i)` for all observations.
    The smallest error wins, and the largest bandwidth among errors that are equal up to
    rounding. This is *leave-one-out cross-validation*. The bandwidth does not suit other
    kernels.

    A candidate with a window that does not determine the polynomial has the error infinity.
    This needs more than ``degree`` different ``x`` besides the observation itself. Values
    that are almost equal, compared with the distances in the window, count as one. High
    degrees can also fail because of rounding.
    One isolated observation therefore excludes all small bandwidths.

    Look at all errors: the minimum can be flat. If the largest candidate is selected, add
    larger ones, up to several times the range of ``x``. Observations whose errors are
    related to those of their neighbors, as in many time series, lead to a bandwidth that is
    too small. Check this first if the smallest candidate is selected.

    For :math:`n` observations, :math:`m` observations in the largest window, the degree
    :math:`p` and :math:`k` candidates, the calculation takes :math:`O(k n m (p + 1)^2)` time.
    The memory is :math:`O(k n + m p)` plus blocks of limited size.

    See :doc:`/theory/statistics/local_polynomial_bandwidth` for the theory and a worked
    example.

    Examples
    --------
    With the bandwidth 1.5, the first and the last observation have only one neighbor, which
    does not determine a line:

    >>> from axilentra.statistics import local_polynomial_bandwidth
    >>> result = local_polynomial_bandwidth([0, 1, 2, 3], [0, 1, 0, 3], [1.5, 3, 4])
    >>> result.bandwidth, result.prediction_errors.round(4).tolist()
    (4.0, [inf, 2.4699, 1.7877])
    """
    check_single_variable(x, "x")
    check_single_variable(y, "y")
    dimensions = count_dimensions(bandwidths, "bandwidths")
    if dimensions != 1:
        raise ValueError(f"bandwidths must have one dimension, not {dimensions}")
    candidates = to_numbers(bandwidths, "bandwidths")
    order = check_integer(degree, "degree", minimum=0)
    run = resolve_backend("statistics.local_polynomial_bandwidth", backend, parameters=("degree",))
    return cast("LocalPolynomialBandwidth", run(x, y, candidates, order))
