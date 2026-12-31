"""Public interface of Lepski's selection."""

from __future__ import annotations

from typing import Any, SupportsIndex, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import (
    check_axis,
    check_declared_type,
    check_number,
    count_dimensions,
)


def lepski_selection(
    estimates: ArrayLike,
    standard_errors: ArrayLike,
    threshold: float | np.floating[Any],
    *,
    axis: SupportsIndex = 0,
    backend: str | None = None,
) -> int | NDArray[np.int64]:
    r"""Select the widest window whose estimate agrees with all narrower ones.

    This function is experimental and may change between releases.

    Parameters
    ----------
    estimates : array_like
        Estimates of the same quantity, ordered along ``axis`` from the narrowest window,
        with the smallest bias and the largest error, to the widest one. Other axes hold
        separate problems, for example different places. Elements are finite booleans,
        integers or floating-point numbers of at most 64 bits; Python integers of any size
        are converted to ``float``. Masked arrays, and complex, text and object data are
        not accepted.
    standard_errors : array_like
        Standard error of each estimate, not of a single observation: numbers of the same
        kind that are not negative, with the same shape as ``estimates``.
    threshold : float
        Positive finite number. Each estimate gets an interval of this many standard
        errors on both sides. There is no value that suits all data; larger values select
        wider windows.
    axis : int, default 0
        Axis of the candidates.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    int or numpy.ndarray
        Position of the selected candidate, counted from 0. For more than one dimension, an
        ``int64`` array with one position per problem and without ``axis``.

    Raises
    ------
    TypeError
        If an argument has an unsupported type, or ``estimates`` is a single number.
    ValueError
        If the shapes differ, there are no candidates, a value is ``NaN`` or infinite, a
        standard error is negative, ``threshold`` is not positive and finite, or ``axis``
        is out of range.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.

    Notes
    -----
    For the estimates :math:`f_i`, the standard errors :math:`s_i` and the threshold
    :math:`\Gamma`, the result is the largest :math:`i` for which the intervals

    .. math::

        [f_j - \Gamma s_j, \; f_j + \Gamma s_j], \qquad j = 0, \dots, i

    have a common point. This variant of Lepski's method is called the *intersection of
    confidence intervals*. Other variants compare pairs of estimates and need other
    thresholds.

    If even the narrowest window contains a change, all estimates can be wrong and agree. The
    function does not notice this and can select a wide window there.

    The function cannot check the order of the candidates. If it is reversed, the result has
    no meaning.

    The data also decide which estimate is selected, so its standard error does not describe
    the uncertainty of the selected estimate.

    The calculation takes :math:`O(n)` time and memory for :math:`n` estimates.

    See :doc:`/theory/statistics/lepski_selection` for the theory and a worked example.

    Examples
    --------
    The third interval, from 8 to 10, does not contain any number from 3 to 4, the common
    part of the first two:

    >>> from axilentra.statistics import lepski_selection
    >>> lepski_selection([0, 5, 9], [4, 2, 1], 1)
    1
    """
    check_declared_type(estimates, "estimates")
    check_declared_type(standard_errors, "standard_errors")
    threshold = check_number(threshold, "threshold", above=0)
    dimensions = count_dimensions(estimates, "estimates")
    run = resolve_backend(
        "statistics.lepski_selection", backend, dimensions=dimensions, parameters=("axis",)
    )
    return cast(
        "int | NDArray[np.int64]",
        run(estimates, standard_errors, threshold, check_axis(axis, dimensions)),
    )
