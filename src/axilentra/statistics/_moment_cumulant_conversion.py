"""Public interface of the conversion between moments and cumulants."""

from __future__ import annotations

from typing import Literal, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, count_dimensions


def moment_cumulant_conversion(
    values: ArrayLike, target: Literal["cumulants", "moments"], *, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Convert the moments of a distribution into its cumulants, or the reverse.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        One-dimensional sequence with the moments or the cumulants of the orders
        1, 2, and so on, without gaps. The moment of order 0, which is always 1, is not
        included. Elements are finite booleans, integers or floating-point numbers of at
        most 64 bits; Python integers of any size are converted to ``float``. Iterators,
        masked arrays, and complex, text and object data are not accepted.
    target : {"cumulants", "moments"}
        What to compute. For ``"cumulants"``, ``values`` are moments; for ``"moments"``,
        they are cumulants.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with the results for the same orders as ``values``.

    Raises
    ------
    TypeError
        If the values, ``target`` or ``backend`` have an unsupported type.
    ValueError
        If there are no values, one of them is ``NaN`` or infinite, or ``target`` is
        neither ``"cumulants"`` nor ``"moments"``.
    OverflowError
        If a Python integer, a result, or an intermediate result exceeds the range of
        double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the values do not have exactly one dimension.

    See Also
    --------
    axilentra.probability.edgeworth_expansion : Approximate a density from cumulants.
    axilentra.probability.gram_charlier_expansion : Approximate a density from cumulants.

    Notes
    -----
    The moments are :math:`m'_n = \operatorname{E}[x^n]`. They belong to the cumulants
    :math:`\kappa_n` through

    .. math::

        m'_n = \sum_{k=1}^{n} \binom{n-1}{k-1} \kappa_k\, m'_{n-k}, \qquad m'_0 = 1 ,

    which the function solves for one of them, order by order. The result of order
    :math:`n` depends only on the orders up to :math:`n`.

    Central moments are the moments of :math:`x - \operatorname{E}[x]`. To convert them,
    pass 0 as the first value. Then the first cumulant is 0 as well, instead of the mean.
    Without this 0, or with the moment of order 0 in front, the results are wrong, and
    the function cannot notice it.

    `axilentra.array_tools.moments_to_cumulants` and
    `axilentra.array_tools.cumulants_to_moments` start at order 0 instead of order 1.

    The function does not check whether a distribution with these moments exists.

    If the mean is large compared with the standard deviation, the cumulants are small
    differences of large moments, and rounding can destroy them. Use central moments
    then. To compute a cumulant from data, use `cumulant`, which does this.

    The calculation takes :math:`O(n^2)` time and :math:`O(n)` memory for :math:`n`
    orders. The backend is not vectorized: each order needs the results of the lower
    ones, and there are few of them.

    See :doc:`/theory/statistics/moment_cumulant_conversion` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.statistics import moment_cumulant_conversion
    >>> moment_cumulant_conversion([1, 2, 5, 15], "cumulants").tolist()
    [1.0, 1.0, 1.0, 1.0]
    >>> moment_cumulant_conversion([0, 1, 0, 0], "moments").tolist()
    [0.0, 1.0, 0.0, 3.0]
    """
    if not isinstance(target, str):
        raise TypeError("target must be a string")
    if target not in ("cumulants", "moments"):
        raise ValueError(f"target must be 'cumulants' or 'moments', not {target!r}")
    check_declared_type(values)
    run = resolve_backend(
        "statistics.moment_cumulant_conversion", backend, dimensions=count_dimensions(values)
    )
    return cast("NDArray[np.float64]", run(values, target))
