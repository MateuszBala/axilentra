"""Public interface of the independent component analysis."""

from __future__ import annotations

from typing import SupportsIndex, cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_integer, count_dimensions
from axilentra.results import IndependentComponentAnalysis


def independent_component_analysis(
    values: ArrayLike, *, seed: SupportsIndex = 0, backend: str | None = None
) -> IndependentComponentAnalysis:
    r"""Separate mixed quantities into sources that are as independent as possible.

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
    seed : int, default 0
        Non-negative seed of the random starts. Equal input and seeds give equal
        results with the same versions of the packages.
    backend : str or None, default None
        ``"sklearn"``, or ``None`` for the same. It needs the
        ``scikit-learn`` extra: ``pip install "axilentra[scikit-learn]"``.

    Returns
    -------
    axilentra.results.IndependentComponentAnalysis
        The ``sources``, the ``mixing`` and ``unmixing`` matrices, and the
        ``mean`` of the variables.

    Raises
    ------
    TypeError
        If the values, ``seed`` or ``backend`` have an unsupported type.
    ValueError
        If there are not more observations than variables, a value is ``NaN`` or
        infinite, a variable is constant, the variables depend linearly on one
        another, ``seed`` is negative, or rows have unequal lengths.
    OverflowError
        If a Python integer or a result exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the calculation did not converge. This can happen if several sources
        are normally distributed.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If the backend needs a package that is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    The model is :math:`x = \mu + A s` with independent sources :math:`s`. The
    data are first whitened: made uncorrelated with variance 1. FastICA then
    looks for a rotation whose sources differ much from normal data. Of 10 random
    starts, the function uses the result with the largest sum of
    :math:`(\operatorname{E} \log \cosh s - \operatorname{E} \log \cosh z)^2`
    for a standard normal :math:`z`. This is not always the largest possible sum,
    especially for fewer than about 1000 observations.

    The sources can be found only if at most one of them is normally
    distributed. Otherwise the result is arbitrary, and there need not be an error. The same
    can happen for few observations. Compare the sources of two halves of the data
    to notice this; equal results for several seeds do not prove it.

    The data determine neither the scale of a source, nor its sign, nor the
    order. Here, each source has the variance 1, and the first of the largest
    elements of its column in ``mixing``, relative to the spreads of the variables,
    is positive.

    There are as many sources as variables. If there are fewer sources, reduce the
    data with `principal_component_analysis` first and pass the scores of the
    components to keep.

    For :math:`n` observations of :math:`d` variables, each step takes
    :math:`O(n d^2 + d^3)` time. The calculation needs :math:`O(n d)` memory.

    See :doc:`/theory/statistics/independent_component_analysis` for the theory and
    worked examples.

    Examples
    --------
    >>> from axilentra.statistics import independent_component_analysis
    >>> table = [[3, 3], [1, -1], [-1, 1], [-3, -3]]
    >>> result = independent_component_analysis(table)
    >>> abs(result.sources).round(6).tolist()
    [[1.0, 1.0], [1.0, 1.0], [1.0, 1.0], [1.0, 1.0]]
    >>> sorted(result.mixing.round(6).T.tolist())
    [[1.0, 2.0], [2.0, 1.0]]
    """
    check_declared_type(values)
    seed = check_integer(seed, "seed", minimum=0)
    run = resolve_backend(
        "statistics.independent_component_analysis", backend, dimensions=count_dimensions(values)
    )
    return cast("IndependentComponentAnalysis", run(values, seed))
