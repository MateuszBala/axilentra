"""Public interface of the optimal threshold for singular values."""

from __future__ import annotations

from typing import Any, cast

import numpy as np
from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_number, count_dimensions


def optimal_singular_value_threshold(
    values: ArrayLike,
    *,
    noise_level: float | np.floating[Any] | None = None,
    backend: str | None = None,
) -> float:
    r"""Compute the limit that separates singular values of a signal from noise.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Matrix of real numbers with two dimensions. Elements are booleans, integers or
        floating-point numbers of at most 64 bits; Python integers of any size are
        converted to ``float``. Masked arrays, and complex, text and object data are not
        accepted. A pandas ``DataFrame`` is accepted if every value is such a number,
        even if its columns have nullable types.
    noise_level : float or None, default None
        Standard deviation of the noise in one element: a positive finite number in the
        units of the data. ``None`` estimates it from the median of the singular values.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    float
        Threshold in the units of the data. Keep the singular values that are at least
        as large.

    Raises
    ------
    TypeError
        If the values, ``noise_level`` or ``backend`` have an unsupported type.
    ValueError
        If there are no rows or no columns, a value is ``NaN`` or infinite, rows have
        unequal lengths, or ``noise_level`` is not positive and finite. Also if
        ``noise_level`` is ``None`` and there is only one row or one column.
    OverflowError
        If a Python integer or a result exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the singular value decomposition does not converge, which is very rare for
        finite values.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    The model is a matrix of low rank plus independent noise with mean 0 and the same
    standard deviation :math:`\sigma` in every element. Let :math:`N` be the larger one of
    the numbers of rows and columns, and :math:`\beta` the smaller one divided by the
    larger one. The threshold is :math:`\lambda(\beta) \sqrt{N} \sigma` with

    .. math::

        \lambda(\beta)^2 = 2 (\beta + 1)
        + \frac{8 \beta}{\beta + 1 + \sqrt{\beta^2 + 14 \beta + 1}} .

    For large matrices, it gives the smallest squared error among all thresholds. In
    small matrices, and if the signal has many components, the estimated noise is too
    large. Unequal or related noise makes the threshold wrong.

    The mean is not subtracted. If more than half of the singular values are 0, the
    estimated noise and the threshold are 0 up to rounding.

    For :math:`m` rows and :math:`n` columns, the calculation takes
    :math:`O(m n \min(m, n))` time and :math:`O(m n)` memory.

    See :doc:`/theory/statistics/optimal_singular_value_threshold` for the theory and a
    worked example.

    Examples
    --------
    Only the first singular value is larger than expected from noise:

    >>> from axilentra.statistics import optimal_singular_value_threshold
    >>> round(optimal_singular_value_threshold([[10, 0, 0], [0, 1, 0], [0, 0, 1]]), 4)
    2.8584

    Remove the components below the threshold:

    >>> from axilentra.statistics import low_rank_approximation, singular_value_decomposition
    >>> values = [[10, 0, 0], [0, 1, 0], [0, 0, 1]]
    >>> threshold = optimal_singular_value_threshold(values)
    >>> sizes = singular_value_decomposition(values).singular_values
    >>> low_rank_approximation(values, int((sizes >= threshold).sum())).tolist()
    [[10.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
    """
    check_declared_type(values)
    if noise_level is not None:
        noise_level = check_number(noise_level, "noise_level", above=0)
    run = resolve_backend(
        "statistics.optimal_singular_value_threshold",
        backend,
        dimensions=count_dimensions(values),
    )
    return cast("float", run(values, noise_level))
