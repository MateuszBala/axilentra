"""Minimum covariance determinant with quantiles from SciPy."""

from __future__ import annotations

import numpy as np
import scipy.stats
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, check_overflow, scale_to_unit, to_observations
from axilentra.results import MinimumCovarianceDeterminant

# Settings of the search, as proposed for the FAST-MCD algorithm.
_STARTS = 500
_CANDIDATES = 10
# Larger tables are searched in a random part of this size first.
_SEARCHED_ROWS = 1500
# Observations with a larger squared distance do not count in the final estimate.
_CUTOFF_PROBABILITY = 0.975
# Smallest share of the variance of a variable that the others do not explain.
_SMALLEST_SHARE = 1e-12
# Squares of larger values could overflow. They are outliers in any case.
_LARGEST = 1e100
# A larger variance of a subset, in robust units, comes from distant outliers.
_OUTLIER_VARIANCE = 1e4

type _Estimate = tuple[NDArray[np.float64], NDArray[np.float64]]


def minimum_covariance_determinant(values: ArrayLike, seed: int) -> MinimumCovarianceDeterminant:
    """Search the subset with the smallest determinant and reweight the data.

    The search follows the FAST-MCD algorithm. It starts from small random
    subsets, because a subset without outliers is then much more likely than
    among random halves of the data.

    Parameters
    ----------
    values : array_like
        Table with one observation per row.
    seed : int
        Seed of the random subsets.

    Returns
    -------
    MinimumCovarianceDeterminant
        Reweighted location and covariance.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the table is empty, a value is not finite, or half of the
        observations lie on a line, a plane or a hyperplane.
    OverflowError
        If a result exceeds the range of double precision.
    """
    table = to_observations(values)
    check_finite(table)
    observations, variables = table.shape
    size = (observations + variables + 1) // 2
    if observations <= variables:
        raise ValueError(f"at least {variables + 1} observations are required")

    # Robust units: at least `size` deviations of each variable are at most 1.
    unit, exponents = scale_to_unit(table, axis=0)
    center = np.median(unit, axis=0)
    spread = np.partition(np.abs(unit - center), size - 1, axis=0)[size - 1]
    if not spread.all():
        raise _degenerate(size)
    with np.errstate(over="ignore"):
        deviations = (unit - center) / spread
    data = np.clip(deviations, -_LARGEST, _LARGEST)

    subset = _search(data, size, np.random.default_rng(seed))
    location, factor = _final_estimate(data[subset])
    factor = factor * np.sqrt(_consistency_factor(size / observations, variables))
    squares = _distances(data, location, factor) ** 2
    support = squares <= scipy.stats.chi2.ppf(_CUTOFF_PROBABILITY, variables)
    location, factor = _final_estimate(data[support])
    factor = factor * np.sqrt(_consistency_factor(_CUTOFF_PROBABILITY, variables))

    with np.errstate(over="ignore", invalid="ignore"):
        distances = _distances(deviations, location, factor)
        rows, powers = scale_to_unit(spread[:, np.newaxis] * factor, axis=1)
        powers = powers + exponents.T
        covariance = np.ldexp(rows @ rows.T, powers + powers.T)
        location = np.ldexp(center + spread * location, exponents[0])
    for result in (location, covariance, distances):
        check_overflow(result, table)
    return MinimumCovarianceDeterminant(
        location=location, covariance=covariance, distances=distances, support=support
    )


class _DegenerateSubset(Exception):
    """Signal a subset whose covariance matrix has the determinant 0.

    Parameters
    ----------
    rows : numpy.ndarray
        Observations of the subset.
    """

    def __init__(self, rows: NDArray[np.float64]) -> None:
        """Keep the observations.

        Parameters
        ----------
        rows : numpy.ndarray
            Observations of the subset.
        """
        super().__init__()
        self.rows = rows


def _search(
    data: NDArray[np.float64], size: int, generator: np.random.Generator
) -> NDArray[np.intp]:
    """Return the indices of the subset with the smallest determinant found.

    Larger tables are searched in a random part first. More than half of this
    part can have the determinant 0 although less than half of the table has.
    Then a larger part is used.

    Parameters
    ----------
    data : numpy.ndarray
        Finite table with one observation per row.
    size : int
        Number of observations in the subset.
    generator : numpy.random.Generator
        Source of random numbers.

    Returns
    -------
    numpy.ndarray
        Indices of the observations in the subset.

    Raises
    ------
    ValueError
        If the smallest determinant is 0.
    """
    count = min(len(data), _SEARCHED_ROWS)
    while True:
        try:
            return _search_part(data, size, count, generator)
        except _DegenerateSubset as error:
            if count == len(data) or _extends(error.rows, data, size):
                raise _degenerate(size) from None
            count = min(4 * count, len(data))


def _extends(rows: NDArray[np.float64], data: NDArray[np.float64], size: int) -> bool:
    """Check whether a degenerate subset has enough observations in all data.

    Parameters
    ----------
    rows : numpy.ndarray
        Observations whose covariance matrix has the determinant 0.
    data : numpy.ndarray
        Finite table with one observation per row.
    size : int
        Number of observations required.

    Returns
    -------
    bool
        Whether ``size`` observations next to the same hyperplane have the
        determinant 0, too.
    """
    location = rows.mean(axis=0)
    normal = np.linalg.svd(rows - location, full_matrices=False)[2][-1]
    offsets = np.abs((data - location) @ normal)
    return _factorize(data[np.argpartition(offsets, size - 1)[:size]]) is None


def _search_part(
    data: NDArray[np.float64], size: int, count: int, generator: np.random.Generator
) -> NDArray[np.intp]:
    """Search a random part of the data and improve the best results with all data.

    Parameters
    ----------
    data : numpy.ndarray
        Finite table with one observation per row.
    size : int
        Number of observations in the subset.
    count : int
        Number of observations in the random part.
    generator : numpy.random.Generator
        Source of random numbers.

    Returns
    -------
    numpy.ndarray
        Indices of the observations in the subset.

    Raises
    ------
    _DegenerateSubset
        If a subset has the determinant 0.
    """
    searched, searched_size = data, size
    if count < len(data):
        searched = data[generator.permutation(len(data))[:count]]
        searched_size = -(-count * size // len(data))
    candidates: list[tuple[float, int, _Estimate]] = []
    for _ in range(_STARTS):
        estimate = _start(searched, generator)
        for _ in range(2):
            if estimate is not None:
                estimate = _estimate(searched[_closest(searched, estimate, searched_size)])
        if estimate is not None:
            candidates.append((_log_determinant(estimate), len(candidates), estimate))

    best, smallest = None, np.inf
    for _, _, candidate in sorted(candidates)[:_CANDIDATES]:
        estimate, previous = candidate, np.inf
        while estimate is not None:
            subset = _closest(data, estimate, size)
            estimate = _estimate(data[subset])
            determinant = np.inf if estimate is None else _log_determinant(estimate)
            if determinant < smallest:
                best, smallest = subset, determinant
            # The determinant cannot grow, so equal values end the search.
            if not determinant < previous:
                break
            previous = determinant
    if best is None:
        raise _DegenerateSubset(data)
    return best


def _start(data: NDArray[np.float64], generator: np.random.Generator) -> _Estimate | None:
    """Estimate from a random subset, enlarged until it varies in every direction.

    Parameters
    ----------
    data : numpy.ndarray
        Finite table with one observation per row.
    generator : numpy.random.Generator
        Source of random numbers.

    Returns
    -------
    tuple of numpy.ndarray or None
        Center and Cholesky factor, or ``None`` if all data together have none.
    """
    order = generator.permutation(len(data))
    count = data.shape[1] + 1
    while True:
        estimate = _factorize(data[order[:count]])
        if estimate is not None or count >= len(data):
            return estimate
        count *= 2


def _factorize(rows: NDArray[np.float64]) -> _Estimate | None:
    """Return the mean and the Cholesky factor of the covariance, if it is regular.

    Parameters
    ----------
    rows : numpy.ndarray
        Observations of the subset, one per row.

    Returns
    -------
    tuple of numpy.ndarray or None
        Center and Cholesky factor, or ``None`` if the covariance is almost singular.
    """
    location = rows.mean(axis=0)
    centered = rows - location
    covariance = centered.T @ centered / len(rows)
    try:
        factor = np.linalg.cholesky(covariance)
    except np.linalg.LinAlgError:
        return None
    shares = factor.diagonal() ** 2 / covariance.diagonal()
    return (location, factor) if (shares > _SMALLEST_SHARE).all() else None


def _estimate(rows: NDArray[np.float64]) -> _Estimate | None:
    """Return the estimate of a subset, or None if distant outliers prevent it.

    Next to the variance of distant outliers, the variance of the other values
    is lost to rounding. Such a subset does not have the smallest determinant.
    Without them, a subset with no estimate has the determinant 0.

    Parameters
    ----------
    rows : numpy.ndarray
        Observations of the subset, one per row.

    Returns
    -------
    tuple of numpy.ndarray or None
        Center and Cholesky factor, or ``None`` because of distant outliers.

    Raises
    ------
    _DegenerateSubset
        If the covariance matrix has the determinant 0.
    """
    estimate = _factorize(rows)
    if estimate is None and rows.var(axis=0).max() < _OUTLIER_VARIANCE:
        raise _DegenerateSubset(rows)
    return estimate


def _final_estimate(rows: NDArray[np.float64]) -> _Estimate:
    """Return the estimate of a subset that must have one.

    Parameters
    ----------
    rows : numpy.ndarray
        Observations of the subset, one per row.

    Returns
    -------
    tuple of numpy.ndarray
        Center and Cholesky factor.

    Raises
    ------
    ValueError
        If the covariance matrix has the determinant 0.
    """
    estimate = _factorize(rows)
    if estimate is None:
        # The best subset has a volume, but the others can lose it when the
        # observations far from the center are left out.
        raise ValueError(
            f"the {len(rows)} observations closest to the center, almost half of all or "
            "more, have the same value of a variable or depend linearly on one another"
        )
    return estimate


def _degenerate(size: int) -> ValueError:
    """Create the error for data whose smallest determinant is 0.

    Parameters
    ----------
    size : int
        Size of the smallest majority.

    Returns
    -------
    ValueError
        Error for the caller to raise.
    """
    return ValueError(
        f"at least {size} observations, about half of them, have the same value of a "
        "variable or depend linearly on one another; the smallest determinant is 0"
    )


def _log_determinant(estimate: _Estimate) -> float:
    """Return half the logarithm of the determinant of the covariance.

    Parameters
    ----------
    estimate : tuple of numpy.ndarray
        Center and Cholesky factor of a covariance matrix.

    Returns
    -------
    float
        Sum of the logarithms of the diagonal of the factor.
    """
    return float(np.log(estimate[1].diagonal()).sum())


def _closest(data: NDArray[np.float64], estimate: _Estimate, size: int) -> NDArray[np.intp]:
    """Return the indices of the observations with the smallest distances.

    Parameters
    ----------
    data : numpy.ndarray
        Finite table with one observation per row.
    estimate : tuple of numpy.ndarray
        Center and Cholesky factor of a covariance matrix.
    size : int
        Number of observations to select.

    Returns
    -------
    numpy.ndarray
        Indices in no particular order.
    """
    return np.argpartition(_distances(data, *estimate), size - 1)[:size]


def _distances(
    data: NDArray[np.float64], location: NDArray[np.float64], factor: NDArray[np.float64]
) -> NDArray[np.float64]:
    """Compute the Mahalanobis distance of each row.

    Parameters
    ----------
    data : numpy.ndarray
        Finite table with one observation per row.
    location : numpy.ndarray
        Center.
    factor : numpy.ndarray
        Lower triangular Cholesky factor of the covariance matrix.

    Returns
    -------
    numpy.ndarray
        One distance per row.
    """
    whitened = np.abs(np.linalg.solve(factor, (data - location).T))
    largest = whitened.max(axis=0)
    largest[largest == 0] = 1
    result: NDArray[np.float64] = largest * np.sqrt(np.square(whitened / largest).sum(axis=0))
    return result


def _consistency_factor(share: float, variables: int) -> float:
    """Correct the covariance of the share of normal data closest to the center.

    Parameters
    ----------
    share : float
        Share of the observations, above 0.
    variables : int
        Number of variables.

    Returns
    -------
    float
        Factor for the covariance matrix; 1 if all observations are used.
    """
    if share >= 1:
        return 1.0
    quantile = scipy.stats.chi2.ppf(share, variables)
    return float(share / scipy.stats.chi2.cdf(quantile, variables + 2))
