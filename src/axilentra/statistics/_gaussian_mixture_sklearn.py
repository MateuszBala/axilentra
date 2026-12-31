"""Gaussian mixture model based on scikit-learn."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray
from sklearn.mixture import GaussianMixture as Estimator

from axilentra._warnings import hide_warnings
from axilentra.array_tools import (
    check_finite,
    check_overflow,
    scale_deviations,
    sum_real_array,
    to_observations,
)
from axilentra.errors import ConvergenceError
from axilentra.results import GaussianMixture

# The likelihood has many local maxima. Short runs from many starts find the
# promising ones, and long runs from the best of these reach the maximum.
_STARTS = 20
_SHORT_RUN = 100
# The short runs of larger tables use a random part of this size.
_SEARCHED_ROWS = 10_000
_REFINED = 4
_LONG_RUN = 5000
# A run ends when a step improves the mean log-likelihood by less than this.
_SHORT_TOLERANCE = 1e-5
_LONG_TOLERANCE = 1e-9
# Added to variances of data with variance 1. It only avoids a division by 0.
_SMALLEST_VARIANCE = 1e-12
# The likelihood has no upper bound: a component around almost equal values
# makes it arbitrarily large. Solutions with such components are not used.
_COLLAPSED_VARIANCE = 1e-10
_FEWEST_OBSERVATIONS = 2.5
_FEWEST_ROWS = 3


def gaussian_mixture(values: ArrayLike, components: int, seed: int) -> GaussianMixture:
    """Run the expectation-maximization algorithm of scikit-learn from many starts.

    Parameters
    ----------
    values : array_like
        Table with one observation per row.
    components : int
        Positive number of components.
    seed : int
        Seed of the random starts.

    Returns
    -------
    GaussianMixture
        Solution with the largest likelihood found.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the table is empty or has too few rows, a value is not finite, a
        variable is constant, or every solution has a collapsed component.
    OverflowError
        If a result exceeds the range of double precision.
    ConvergenceError
        If the best solution did not converge.
    """
    table = to_observations(values)
    check_finite(table)
    count = len(table)
    if count < _FEWEST_ROWS * components:
        raise ValueError(
            f"at least three observations per component are required, "
            f"got {count} observations for {components} components"
        )
    # Equal variances make the result independent of the units.
    deviations, scale = scale_deviations(table, axis=0)
    spread = np.sqrt(np.square(deviations).mean(axis=0))
    if not spread.all():
        raise ValueError("every variable must have at least two different values")
    data = deviations / spread

    generator = np.random.default_rng(seed)
    seeds = generator.integers(2**31, size=_STARTS if components > 1 else 1)
    searched = data
    if count > _SEARCHED_ROWS:
        searched = data[generator.permutation(count)[:_SEARCHED_ROWS]]
    with np.errstate(all="ignore"):
        starts: list[tuple[float, Estimator]] = []
        for number in seeds.tolist():
            model = Estimator(
                components,
                covariance_type="diag",
                init_params="k-means++",
                random_state=number,
                tol=_SHORT_TOLERANCE,
                max_iter=_SHORT_RUN,
                reg_covar=_SMALLEST_VARIANCE,
            )
            _add_solution(starts, model, searched)
        solutions: list[tuple[float, Estimator]] = []
        for _, start in sorted(starts, key=lambda item: -item[0]):
            model = Estimator(
                components,
                covariance_type="diag",
                weights_init=start.weights_ / start.weights_.sum(),
                means_init=start.means_,
                precisions_init=start.precisions_,
                random_state=0,
                tol=_LONG_TOLERANCE,
                max_iter=_LONG_RUN,
                reg_covar=_SMALLEST_VARIANCE,
            )
            _add_solution(solutions, model, data)
            if len(solutions) == _REFINED:
                break
    if not solutions:
        raise ValueError(
            "a component collapsed onto almost equal values or very few observations "
            "in every attempt; use fewer components"
        )
    mean_log_likelihood, best = max(solutions, key=lambda item: item[0])
    if not best.converged_:
        raise ConvergenceError(
            f"the likelihood still grew after {_LONG_RUN} steps; use fewer components"
        )

    order = np.lexsort((best.means_[:, 0], -best.weights_.round(9)))
    unit = (scale * spread)[0]
    with np.errstate(all="ignore"):
        means = sum_real_array(table, axis=0) / count + best.means_[order] * unit
        variances = np.square(np.sqrt(best.covariances_[order]) * unit)
    for result in (means, variances):
        check_overflow(result, table)
    log_unit = math.fsum(np.log(scale[0]).tolist()) + math.fsum(np.log(spread).tolist())
    return GaussianMixture(
        weights=best.weights_[order],
        means=means,
        variances=variances,
        responsibilities=best.predict_proba(data)[:, order],
        log_likelihood=count * (mean_log_likelihood - log_unit),
    )


def _add_solution(
    solutions: list[tuple[float, Estimator]], model: Estimator, data: NDArray[np.float64]
) -> None:
    """Fit a model and keep it unless one of its components collapsed.

    Parameters
    ----------
    solutions : list of tuple
        Mean log-likelihoods and fitted models. A new solution is appended.
    model : sklearn.mixture.GaussianMixture
        Model to fit.
    data : numpy.ndarray
        Finite table with one observation per row.
    """
    try:
        # Convergence is checked at the end, and collapsed components below.
        with hide_warnings():
            model.fit(data)
    except ValueError:
        # scikit-learn reports variances of 0 in this way.
        return
    if (
        model.covariances_.min() > _COLLAPSED_VARIANCE
        and (len(data) * model.weights_).min() >= _FEWEST_OBSERVATIONS
    ):
        solutions.append((float(model.score(data)), model))
