"""Public interface of the kernel mean embedding."""

from __future__ import annotations

from typing import Any, Literal, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_number, count_dimensions


def kernel_mean_embedding(
    values: ArrayLike,
    points: ArrayLike,
    bandwidth: float | np.floating[Any],
    *,
    kernel: Literal["gaussian", "laplacian"] = "gaussian",
    backend: str | None = None,
) -> NDArray[np.float64]:
    r"""Compute the mean similarity between a sample and each point.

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
        Points at which the embedding is computed, with the same number of
        dimensions as ``values`` and, for a table, the same columns.
    bandwidth : float
        Positive width :math:`\sigma` of the kernel, in the unit of the values. It is the
        same for all variables. Compare two samples only with the same bandwidth.
        There is no automatic choice, because it would differ between the samples.
    kernel : {"gaussian", "laplacian"}, default "gaussian"
        Similarity of two observations; see the notes.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with one result between 0 and 1 per point.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If there are no observations or no variables, the shapes do not match,
        ``bandwidth`` is not positive and finite, or ``kernel`` is unknown.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the values do not have one or two dimensions.

    Notes
    -----
    For :math:`n` observations :math:`x_i`, the embedding is the function

    .. math::

        \hat{\mu}(t) = \frac{1}{n} \sum_{i=1}^{n} k(x_i, t) ,

    with one of the kernels

    .. math::

        k(x, t) = \exp\left( -\frac{\sum_l (x_l - t_l)^2}{2 \sigma^2} \right)
        \quad \text{or} \quad
        k(x, t) = \exp\left( -\frac{\sum_l |x_l - t_l|}{\sigma} \right) .

    The first one is ``"gaussian"`` and the second one ``"laplacian"``. For both,
    different distributions have different embeddings. This holds for the complete
    function, not for its values at a few points.

    The embedding is not a probability density and does not integrate to 1; see
    `kernel_density` for one. If a value is ``NaN`` or infinite, all results are ``NaN``.
    If a point is, only its own result is.

    The calculation for :math:`m` points and :math:`d` variables takes :math:`O(n m d)`
    time and :math:`O((n + m) d)` memory.

    See :doc:`/theory/statistics/kernel_mean_embedding` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.statistics import kernel_mean_embedding
    >>> kernel_mean_embedding([0, 1, 3], [1, 10], 1.0).round(4).tolist()
    [0.5806, 0.0]
    """
    check_declared_type(values)
    dimensions = count_dimensions(values)
    width = check_number(bandwidth, "bandwidth", above=0)
    if not isinstance(kernel, str):
        raise TypeError("kernel must be a string")
    if kernel not in ("gaussian", "laplacian"):
        raise ValueError(f"kernel must be 'gaussian' or 'laplacian', not {kernel!r}")
    run = resolve_backend(
        "statistics.kernel_mean_embedding", backend, dimensions=dimensions, parameters=("kernel",)
    )
    return cast("NDArray[np.float64]", run(values, points, width, kernel=kernel))
