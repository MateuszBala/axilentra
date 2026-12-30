"""Public interface of the empirical characteristic function."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, count_dimensions


def empirical_characteristic_function(
    values: ArrayLike, points: ArrayLike, *, backend: str | None = None
) -> NDArray[np.complex128]:
    r"""Compute the characteristic function of a sample.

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
        Real arguments :math:`t` of the function, with the same number of dimensions
        as ``values`` and, for a table, the same columns. Their unit is the inverse of
        the unit of the values.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``complex128`` array with one result per point.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If there are no observations or no variables, or the shapes do not match.
    OverflowError
        If a Python integer, the product of a finite point and a finite value, or an
        intermediate sum of such products exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the values do not have one or two dimensions.

    Notes
    -----
    For :math:`n` observations :math:`x_j`, the function is the average

    .. math::

        c_n(t) = \frac{1}{n} \sum_{j=1}^{n} e^{i\, t \cdot x_j} .

    Some sources use :math:`e^{-2 \pi i\, t \cdot x}` instead. The magnitude is at most 1,
    apart from rounding, and the result for :math:`t = 0` is 1. For independent
    observations, the result scatters around the characteristic function of the
    distribution by about :math:`1/\sqrt{n}`, so smaller magnitudes carry little
    information.

    If a value is ``NaN`` or infinite, all results are ``NaN``. If a point is, only its own
    result is.

    Rounding changes the phase :math:`t \cdot x` by up to about :math:`10^{-16}` times its size. For
    several variables, the size is the sum of the magnitudes of all products of coordinates.
    For values far from 0, such as times in seconds since 1970, subtract a constant
    first. This does not change the magnitude of the result.

    The calculation for :math:`m` points and :math:`d` variables takes :math:`O(n m d)`
    time and :math:`O((n + m) d)` memory.

    See :doc:`/theory/statistics/empirical_characteristic_function` for the theory and
    worked examples.

    Examples
    --------
    >>> import math
    >>> from axilentra.statistics import empirical_characteristic_function
    >>> result = empirical_characteristic_function([0, 1, 2], [0, math.pi / 2])
    >>> result.imag.round(4).tolist()
    [0.0, 0.3333]
    >>> abs(result).round(4).tolist()
    [1.0, 0.3333]
    """
    check_declared_type(values)
    run = resolve_backend(
        "statistics.empirical_characteristic_function",
        backend,
        dimensions=count_dimensions(values),
    )
    return cast("NDArray[np.complex128]", run(values, points))
