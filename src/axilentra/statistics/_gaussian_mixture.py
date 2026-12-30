"""Public interface of the Gaussian mixture model."""

from __future__ import annotations

from typing import SupportsIndex, cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_integer, count_dimensions
from axilentra.results import GaussianMixture


def gaussian_mixture(
    values: ArrayLike,
    components: SupportsIndex,
    *,
    seed: SupportsIndex = 0,
    backend: str | None = None,
) -> GaussianMixture:
    r"""Describe a table as a mixture of groups with normal distributions.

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
    components : int
        Positive number of groups.
    seed : int, default 0
        Non-negative seed of the random starts. Equal input and seeds give equal
        results with the same versions of the packages.
    backend : str or None, default None
        ``"sklearn"``, or ``None`` for the same. It needs the
        ``scikit-learn`` extra: ``pip install "axilentra[scikit-learn]"``.

    Returns
    -------
    axilentra.results.GaussianMixture
        ``weights``, ``means`` and ``variances`` of the components, the
        ``responsibilities`` of the components for the observations, and the
        ``log_likelihood``.

    Raises
    ------
    TypeError
        If the values, ``components``, ``seed`` or ``backend`` have an
        unsupported type.
    ValueError
        If ``components`` is not positive, ``seed`` is negative, there are fewer
        than three observations per component, a value is ``NaN`` or infinite, a
        variable is constant, rows have unequal lengths, or a component
        collapsed onto almost equal values in every attempt.
    OverflowError
        If a Python integer or a result exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the calculation did not converge. This can happen if there are more
        components than groups in the data.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If the backend needs a package that is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If the input does not have two dimensions.

    Notes
    -----
    The density of an observation is
    :math:`\sum_k w_k \prod_j \mathcal{N}(x_j \mid \mu_{kj}, \sigma^2_{kj})`.
    Within a component, the variables are independent: the covariance matrix is
    diagonal. Groups that are stretched in an oblique direction need several
    components.

    The expectation-maximization algorithm finds a local maximum of the
    likelihood. This function uses the best result of 20 random starts, which
    need not be the global maximum. If another ``seed`` changes the result, the
    data do not determine the components well.

    The likelihood grows without limit if a component contracts to a single
    point. Results with a component of fewer than about three observations, or
    with a variance below :math:`10^{-10}` times the variance of all data, are
    therefore not used. So groups whose distance is more than about 100,000 times
    their spread cannot be described together.

    To compare numbers of components :math:`k`, use the Bayesian information
    criterion, :math:`-2 \ell + (2 k d + k - 1) \ln n`, for the log-likelihood
    :math:`\ell` of :math:`n` observations of :math:`d` variables. Smaller
    values are better.

    Each step takes :math:`O(n k d)` time. The calculation needs
    :math:`O(n (k + d))` memory.

    See :doc:`/theory/statistics/gaussian_mixture` for the theory and worked examples.

    Examples
    --------
    >>> from axilentra.statistics import gaussian_mixture
    >>> result = gaussian_mixture([[1], [2], [3], [2], [21], [22], [23]], 2)
    >>> result.weights.round(4).tolist()
    [0.5714, 0.4286]
    >>> result.means.round(4).tolist()
    [[2.0], [22.0]]
    >>> result.variances.round(4).tolist()
    [[0.5], [0.6667]]
    """
    check_declared_type(values)
    components = check_integer(components, "components", minimum=1)
    seed = check_integer(seed, "seed", minimum=0)
    run = resolve_backend(
        "statistics.gaussian_mixture", backend, dimensions=count_dimensions(values)
    )
    return cast("GaussianMixture", run(values, components, seed))
