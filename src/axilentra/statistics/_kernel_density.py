"""Public interface of the kernel density estimation."""

from __future__ import annotations

from typing import Any, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_number, count_dimensions


def kernel_density(
    values: ArrayLike,
    points: ArrayLike,
    *,
    bandwidth_factor: float | np.floating[Any] | None = None,
    backend: str | None = None,
) -> NDArray[np.float64]:
    r"""Estimate a probability density with Gaussian kernels.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Sample of real numbers. One dimension holds the values of one variable.
        Two dimensions hold a table: each row is an observation and each column a
        variable. Elements are booleans, integers or floating-point numbers of at
        most 64 bits; Python integers of any size are converted to ``float``.
        Masked arrays, and complex, text and object data are not accepted. A
        pandas ``DataFrame`` is accepted if every value is such a number, even if
        its columns have nullable types.
    points : array_like
        Points at which the density is computed, with the same number of
        dimensions as ``values`` and, for a table, the same columns.
    bandwidth_factor : float or None, default None
        Positive number. The covariance matrix of each kernel is the covariance
        matrix of the values times the square of this factor, so that for one
        variable, the standard deviation of the kernel is that of the values times
        the factor. ``None`` uses Scott's rule :math:`n^{-1/(d+4)}` for :math:`n`
        observations of :math:`d` variables.
    backend : str or None, default None
        ``"scipy"``, or ``None`` for the same. It needs the ``scipy`` extra:
        ``pip install "axilentra[scipy]"``.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with the density at each point.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If there are no observations or no variables, a value or a point is ``NaN``
        or infinite, the shapes do not match, ``bandwidth_factor`` is not
        positive, or the values do not vary in every direction.
    OverflowError
        If a Python integer, a density, or an intermediate result exceeds the
        range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the values have more than two dimensions.
    axilentra.errors.BackendUnavailableError
        If SciPy is not installed.

    See Also
    --------
    axilentra.probability.gauss_hermite_series : Estimate a density by a sum of waves.

    Notes
    -----
    The estimate is the average of :math:`n` normal densities with the covariance
    matrix :math:`H`, centered at the observations :math:`x_i`:

    .. math::

        \hat{f}(x) = \frac{1}{n \sqrt{(2\pi)^d \det H}}
        \sum_{i=1}^{n} \exp\left(
        -\tfrac{1}{2} (x - x_i)^\mathsf{T} H^{-1} (x - x_i) \right) .

    Scott's rule suits data with one peak. It smooths several separate peaks too
    much; choose a smaller factor for them.

    The calculation for :math:`m` points takes :math:`O(n m d + n d^2)` time and
    :math:`O((n + m) d)` memory.

    See :doc:`/theory/statistics/kernel_density` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import kernel_density
    >>> kernel_density([1, 2, 4], [1, 3, 10]).round(4).tolist()
    [0.1917, 0.1842, 0.0]
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    if bandwidth_factor is not None:
        bandwidth_factor = check_number(bandwidth_factor, "bandwidth_factor", above=0)
    run = resolve_backend(
        "statistics.kernel_density",
        backend,
        dimensions=dimensions,
        parameters=() if bandwidth_factor is None else ("bandwidth_factor",),
    )
    return cast("NDArray[np.float64]", run(values, points, bandwidth_factor=bandwidth_factor))
