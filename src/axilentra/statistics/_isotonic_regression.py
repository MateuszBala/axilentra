"""Public interface of isotonic regression."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_single_variable


def isotonic_regression(
    x: ArrayLike, y: ArrayLike, *, increasing: bool | np.bool_ = True, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Fit values that never decrease when ``x`` increases.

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
    increasing : bool, default True
        ``True`` fits values that never decrease; ``False`` fits values that never increase.
    backend : str or None, default None
        ``"scipy"``, or ``None`` for the same. It needs the ``scipy`` extra:
        ``pip install "axilentra[scipy]"``.

    Returns
    -------
    numpy.ndarray
        One fitted value per observation, in the order of the input, as ``float64``.
        Observations with equal ``x`` have equal values.

    Raises
    ------
    TypeError
        If the data, ``increasing`` or ``backend`` have an unsupported type.
    ValueError
        If the samples are empty or have different lengths, or a value is ``NaN`` or
        infinite.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If ``x`` or ``y`` does not have exactly one dimension.
    axilentra.errors.BackendUnavailableError
        If SciPy is not installed.

    Notes
    -----
    Among all values :math:`f_i` with :math:`f_i \le f_j` if :math:`x_i \le x_j`, the result
    minimizes

    .. math::

        \sum_{i=1}^{n} (y_i - f_i)^2 .

    There is exactly one such result. It consists of blocks: neighbors that break the order
    get their common mean. The method does not say which values lie between the observed
    ``x``.

    Only the order of ``x`` matters, not its distances. A single extreme ``y`` can shift a
    whole block.

    SciPy finds the exact solution without iterations. The calculation takes
    :math:`O(n \log n)` time, because it sorts ``x``, and :math:`O(n)` memory.

    See :doc:`/theory/statistics/isotonic_regression` for the theory and a worked example.

    Examples
    --------
    The third value is smaller than the second one, so both get their mean:

    >>> from axilentra.statistics import isotonic_regression
    >>> isotonic_regression([0, 1, 2, 3], [1, 3, 0, 4]).tolist()
    [1.0, 1.5, 1.5, 4.0]
    """
    check_single_variable(x, "x")
    check_single_variable(y, "y")
    if not isinstance(increasing, bool | np.bool_):
        raise TypeError("increasing must be True or False")
    run = resolve_backend("statistics.isotonic_regression", backend, parameters=("increasing",))
    return cast("NDArray[np.float64]", run(x, y, bool(increasing)))
