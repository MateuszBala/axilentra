"""Public interface of the optimal shrinkage of singular values."""

from __future__ import annotations

from typing import Any, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_number, count_dimensions


def singular_value_shrinkage(
    values: ArrayLike,
    *,
    noise_level: float | np.floating[Any] | None = None,
    backend: str | None = None,
) -> NDArray[np.float64]:
    r"""Remove noise from a matrix by reducing its singular values.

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
    numpy.ndarray
        ``float64`` matrix with the shape of ``values``: an estimate of the signal
        without the noise.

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
    larger one. With :math:`y = s / (\sqrt{N} \sigma)`, a singular value :math:`s` becomes

    .. math::

        \sqrt{N} \sigma \, \frac{\sqrt{(y^2 - \beta - 1)^2 - 4 \beta}}{y}
        \quad \text{if } y > 1 + \sqrt{\beta},

    and 0 otherwise. For large matrices, this gives the smallest squared error among all
    functions of the singular values. It is not soft thresholding, which subtracts the
    same number from every singular value.

    The noise makes the singular values of a signal larger. The result is therefore
    smaller than the data on purpose. In small matrices, the estimated noise is too
    large. Unequal or related noise gives wrong results. The mean is not subtracted.

    If more than half of the singular values are 0, the estimated noise is 0 and the data
    are returned, up to rounding.

    For :math:`m` rows and :math:`n` columns, the calculation takes
    :math:`O(m n \min(m, n))` time and :math:`O(m n)` memory.

    See :doc:`/theory/statistics/singular_value_shrinkage` for the theory and a worked
    example.

    Examples
    --------
    >>> import numpy as np
    >>> from axilentra.statistics import singular_value_shrinkage
    >>> singular_value_shrinkage(np.diag([5, 3, 1, 0]), noise_level=1).round(12).tolist()
    [[3.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0]]
    """
    check_declared_type(values)
    if noise_level is not None:
        noise_level = check_number(noise_level, "noise_level", above=0)
    dimensions = count_dimensions(values)
    run = resolve_backend("statistics.singular_value_shrinkage", backend, dimensions=dimensions)
    return cast("NDArray[np.float64]", run(values, noise_level))
