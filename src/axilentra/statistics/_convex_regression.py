"""Public interface of convex regression."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_single_variable


def convex_regression(
    x: ArrayLike, y: ArrayLike, *, convex: bool | np.bool_ = True, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Fit values on a curve whose slope never decreases.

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
    convex : bool, default True
        ``True`` fits a convex curve, whose slope never decreases. ``False`` fits a concave
        curve, whose slope never increases.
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
        If the data, ``convex`` or ``backend`` have an unsupported type.
    ValueError
        If the samples are empty or have different lengths, or a value is ``NaN`` or
        infinite.
    OverflowError
        If a Python integer or a result exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the result may be too far from the minimum.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If ``x`` or ``y`` does not have exactly one dimension.
    axilentra.errors.BackendUnavailableError
        If SciPy is not installed.

    Notes
    -----
    The result minimizes the sum of the squared distances to ``y``. For the different values
    :math:`x_1 < \dots < x_m` of ``x``, the fitted values :math:`f_k` satisfy

    .. math::

        \frac{f_2 - f_1}{x_2 - x_1} \le \dots \le \frac{f_m - f_{m-1}}{x_m - x_{m-1}} .

    There is exactly one such result. Between the observed ``x``, the method does not
    determine the curve; straight lines are one possibility. Near the first and the last
    ``x``, the result is less certain than in the middle.

    Values of ``x`` that are not exactly equal count as different, and the curve can be very
    steep between them. Round ``x`` first if small differences have no meaning.

    An active-set method finds the points at which the slope changes. A bound of the
    remaining squared error is checked: for up to 10000 observations, the root mean square
    distance to the exact result is at most about 1e-5 times the largest distance of ``y``
    from its median. In tests, it was close to the rounding error.

    Each step solves equations in :math:`O(n)` time, once or several times. The memory is
    :math:`O(n)`, plus the knots of all steps. The number of steps depends on the data. It is
    usually small, but it can reach thousands for large samples with a long part that bends in
    the wrong direction.

    See :doc:`/theory/statistics/convex_regression` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import convex_regression
    >>> convex_regression([0, 1, 2, 3, 4], [5, 1, 3, 2, 6]).round(6).tolist()
    [5.0, 1.5, 2.0, 2.5, 6.0]
    """
    check_single_variable(x, "x")
    check_single_variable(y, "y")
    if not isinstance(convex, bool | np.bool_):
        raise TypeError("convex must be True or False")
    run = resolve_backend("statistics.convex_regression", backend, parameters=("convex",))
    return cast("NDArray[np.float64]", run(x, y, bool(convex)))
