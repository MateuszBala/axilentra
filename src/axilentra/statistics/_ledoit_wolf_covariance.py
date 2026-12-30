"""Public interface of the Ledoit-Wolf covariance estimate."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, count_dimensions
from axilentra.results import LedoitWolfCovariance


def ledoit_wolf_covariance(
    values: ArrayLike, *, backend: str | None = None
) -> LedoitWolfCovariance:
    r"""Estimate a covariance matrix with the shrinkage of Ledoit and Wolf.

    This function is experimental and may change between releases.

    Parameters
    ----------
    values : array_like
        Table of real numbers with two dimensions: each row is an observation and
        each column a variable. Elements are booleans, integers or
        floating-point numbers of at most 64 bits; Python integers of any size
        are converted to ``float``. Masked arrays, and complex, text and object
        data are not accepted. A pandas ``DataFrame`` is accepted if every value
        is such a number, even if its columns have nullable types.
    backend : str or None, default None
        ``"sklearn"``, or ``None`` for the same. It needs the
        ``scikit-learn`` extra: ``pip install "axilentra[scikit-learn]"``.

    Returns
    -------
    axilentra.results.LedoitWolfCovariance
        The estimate as ``covariance`` and the weight as ``shrinkage``.

    Raises
    ------
    TypeError
        If the values or ``backend`` have an unsupported type.
    ValueError
        If there are fewer than two observations or no variables, a value is
        ``NaN`` or infinite, or rows have unequal lengths.
    OverflowError
        If a Python integer or a result exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If the backend needs a package that is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    The estimate is :math:`(1 - \delta) S + \delta m I`. Here, :math:`S` is the
    covariance matrix of the sample with the divisor :math:`n`, :math:`m` the mean
    of its diagonal, and :math:`I` the identity. The weight :math:`\delta` is
    calculated from the data and approaches 0 for large samples.

    Unless all variables are constant, the matrix is invertible if
    ``shrinkage`` is greater than 0, even with more variables than observations.
    The result depends on the units of the variables: standardize them first,
    for example with `zscore`, if the units are not comparable.

    For :math:`n` observations of :math:`d` variables, the calculation takes
    :math:`O(n d^2)` time and :math:`O(n d + d^2)` memory.

    See :doc:`/theory/statistics/ledoit_wolf_covariance` for the theory and a worked example.

    Examples
    --------
    >>> from axilentra.statistics import ledoit_wolf_covariance
    >>> result = ledoit_wolf_covariance([[2, 0], [-2, 0], [0, 1], [0, -1]])
    >>> round(result.shrinkage, 6)
    0.944444
    >>> result.covariance.round(6).tolist()
    [[1.291667, 0.0], [0.0, 1.208333]]
    """
    check_declared_type(values)
    run = resolve_backend(
        "statistics.ledoit_wolf_covariance", backend, dimensions=count_dimensions(values)
    )
    return cast("LedoitWolfCovariance", run(values))
