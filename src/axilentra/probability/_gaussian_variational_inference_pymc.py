"""PyMC backend of the Gaussian variational inference."""

from __future__ import annotations

from typing import Any

import numpy as np
from numpy.typing import NDArray

from axilentra.errors import ConvergenceError
from axilentra.probability._pymc_tools import (
    UNDEFINED_ADVICE,
    check_model,
    describe_start,
    describe_undefined,
    exact_arithmetic,
    failure,
    find_hint,
    hide_log,
    warn_of_convergence,
)
from axilentra.results import GaussianVariationalInference

# Number of draws for all diagnostics. With fewer, the shape can be large for good approximations.
_SIZE = 50_000
_LARGEST_SLOPE = 0.25
# The limit of the shape comes from Yao et al. (2018), the others from our own trials.
_LARGEST_SHAPE = 0.7
_SMALLEST_RELATIVE_SIZE = 0.99
_LARGEST_CORRECTION = 0.15
_ADVICE = "Use no_u_turn_sampling to check or replace this approximation"


def _find_rate(part: float) -> float:
    """Return the step size of the optimizer.

    It is 1 in the first quarter of the run, falls to 0.001 until the end of the third quarter,
    and then stays there.

    Parameters
    ----------
    part : float
        Finished part of the run, from 0 to 1.

    Returns
    -------
    float
        Step size.
    """
    return float(0.001 ** min(1.0, max(0.0, (part - 0.25) / 0.5)))


def _fit(
    model: Any, iterations: int, seed: int
) -> tuple[Any, NDArray[np.float64], NDArray[np.float64]]:
    """Maximize the lower bound.

    Parameters
    ----------
    model : pymc.Model
        Checked model.
    iterations : int
        Number of steps of the optimizer.
    seed : int
        Seed below 2**32. PyMC does not accept a generator here.

    Returns
    -------
    approximation : pymc.Approximation
        Result of PyMC, with the order of the variables and the lower bounds.
    location : numpy.ndarray
        Mean of each coordinate, averaged over the last eighth of the run.
    scale : numpy.ndarray
        Standard deviation of each coordinate, averaged in the same way.

    Raises
    ------
    ConvergenceError
        If a number became infinite or ``NaN``.
    KeyboardInterrupt
        If the user stopped the calculation.
    """
    import pymc as pm
    import pytensor

    rate = pytensor.shared(np.asarray(_find_rate(0)), name="rate")
    eighth = iterations // 8
    sums: list[Any] = [0.0, 0.0]
    done = 0

    def follow(approximation: Any, losses: object, step: int) -> None:
        """Change the step size, and add the parameters near the end.

        Parameters
        ----------
        approximation : pymc.Approximation
            Current approximation.
        losses : object
            Values of the objective so far; not used.
        step : int
            Number of finished steps.
        """
        nonlocal done
        done = step
        rate.set_value(np.asarray(_find_rate(step / iterations)))
        if step > iterations - eighth:
            for i, parameter in enumerate(approximation.params):  # vectorization: ok - only two
                sums[i] = sums[i] + parameter.get_value()

    try:
        with hide_log("pymc.variational.inference"):
            approximation = pm.fit(
                iterations,
                method="advi",
                model=model,
                random_seed=seed,
                progressbar=False,
                callbacks=[follow],
                obj_optimizer=pm.adam(learning_rate=rate),
                obj_n_mc=10,
            )
    except FloatingPointError as error:
        raise ConvergenceError(
            "The approximation became infinite or NaN. Write the variables of model in units in "
            "which they are about 1"
        ) from error
    if done != iterations:  # PyMC hides KeyboardInterrupt
        raise KeyboardInterrupt
    return approximation, sums[0] / eighth, np.logaddexp(0, sums[1] / eighth)


def _evaluate(
    model: Any, approximation: Any, flat: NDArray[np.float64]
) -> tuple[NDArray[np.float64], NDArray[np.float64], dict[str, NDArray[Any]]]:
    """Evaluate the model at draws from the approximation.

    Parameters
    ----------
    model : pymc.Model
        Checked model.
    approximation : pymc.Approximation
        Approximation that knows the place of each variable in a row.
    flat : numpy.ndarray
        One draw per row, in the unlimited coordinates of the optimizer.

    Returns
    -------
    log_density : numpy.ndarray
        Log density of the model for each row, without its constant.
    slopes : numpy.ndarray
        Derivatives of the log density, with the shape of ``flat``.
    values : dict of str to numpy.ndarray
        Variables of the model in their own units, one draw per row.
    """
    ordering = approximation.groups[0].ordering  # name -> (name, slice, shape, dtype)
    places = [ordering[v.name] for v in model.value_vars]
    points = [flat[:, place[1]].reshape(len(flat), *place[2]) for place in places]
    density = model.compile_fn(
        [model.logp(), model.dlogp()], inputs=model.value_vars, point_fn=False
    )
    variables = [*model.free_RVs, *model.deterministics]
    transform = model.compile_fn(
        model.replace_rvs_by_values(variables),
        inputs=model.value_vars,
        point_fn=False,
        on_unused_input="ignore",
    )
    # vectorization: ok - a model of PyMC is compiled for one point
    pairs = [density(*point) for point in zip(*points, strict=True)]
    # vectorization: ok - a model of PyMC is compiled for one point
    rows = zip(*(transform(*point) for point in zip(*points, strict=True)), strict=True)
    slopes = np.empty_like(flat)
    columns = np.concatenate([np.arange(flat.shape[1])[place[1]] for place in places])
    slopes[:, columns] = np.array([pair[1] for pair in pairs])
    values = {v.name: np.stack(row) for v, row in zip(variables, rows, strict=True)}
    return np.array([pair[0] for pair in pairs], dtype=np.float64), slopes, values


def _find_correction(
    values: dict[str, NDArray[Any]], weights: NDArray[np.float64]
) -> tuple[float, str]:
    """Find the mean or standard deviation that changes most if the draws are weighted.

    Parameters
    ----------
    values : dict of str to numpy.ndarray
        Draws of each variable, one per row.
    weights : numpy.ndarray
        Weight of each row, with the sum 1.

    Returns
    -------
    correction : float
        Largest change, as a share of the standard deviation. Elements that are infinite or
        ``NaN`` in a draw are left out.
    name : str
        Name of the variable.
    """
    largest = (0.0, "")
    for name, table in values.items():  # vectorization: ok - the variables have different shapes
        flat = table.reshape(len(table), -1).astype(np.float64)
        flat = flat[:, np.isfinite(flat).all(axis=0)]
        flat = flat[:, flat.min(axis=0) != flat.max(axis=0)]  # constants have no spread
        mean, deviation = flat.mean(axis=0), flat.std(axis=0)
        better = weights @ flat
        better_deviation = np.sqrt(weights @ (flat - better) ** 2)
        change = np.maximum(
            np.abs(better - mean) / deviation, np.abs(better_deviation / deviation - 1)
        )
        change = np.nan_to_num(change, nan=np.inf)
        largest = max(largest, (float(change.max(initial=0)), name))
    return largest


def gaussian_variational_inference(
    model: Any, iterations: int, draws: int, seed: int
) -> GaussianVariationalInference:
    """Approximate the posterior distribution of a PyMC model by independent normal ones.

    Parameters
    ----------
    model : pymc.Model
        Model given by the caller.
    iterations : int
        Number of steps of the optimizer.
    draws : int
        Number of draws in the result.
    seed : int
        Seed of the random numbers.

    Returns
    -------
    GaussianVariationalInference
        Approximation and its diagnostics.

    Raises
    ------
    ValueError
        If the density is not finite at the start.
    ConvergenceError
        If the optimizer did not reach the best approximation.
    """
    from arviz_stats.base import array_stats

    check_model(model)
    if problem := describe_start(model):
        raise ValueError(problem)
    seeds = np.random.default_rng(seed).integers(2**32, size=2)
    with exact_arithmetic():
        approximation, location, scale = _fit(model, iterations, int(seeds[0]))
        size = max(_SIZE, draws)
        noise = np.random.default_rng(int(seeds[1])).standard_normal((size, len(location)))
        log_density, slopes, values = _evaluate(model, approximation, location + scale * noise)

        # Slopes of the lower bound for the location and for the log scale. Both are 0 at the best
        # approximation.
        pulls = scale * slopes
        slope = max(
            float(np.abs(pulls.mean(axis=0)).max(initial=0)),
            float(np.abs((noise * pulls).mean(axis=0) + 1).max(initial=0)),
        )
        logs = log_density + (noise**2).sum(axis=1) / 2  # log(p / q) without its constant
        shape = correction = np.inf
        relative_size, name = 0.0, ""
        if np.isfinite(logs).all():
            smooth, fitted = array_stats.psislw(-logs)  # ArviZ expects log(q / p)
            shape = float(fitted)
            ratios = np.exp(logs - logs.max())
            relative_size = float(ratios.sum() ** 2 / (ratios @ ratios) / size)
            weights = np.exp(smooth - smooth.max())
            correction, name = _find_correction(values, weights / weights.sum())
        result = GaussianVariationalInference(
            means={n: np.asarray(table.mean(axis=0)) for n, table in values.items()},
            standard_deviations={n: np.asarray(table.std(axis=0)) for n, table in values.items()},
            draws={n: table[:draws].copy() for n, table in values.items()},
            lower_bounds=-np.asarray(approximation.hist, dtype=np.float64),
            correction=correction,
            pareto_shape=shape,
            relative_effective_size=relative_size,
        )
    # The conditions are negated, so that NaN is never accepted.
    if not slope <= _LARGEST_SLOPE:
        raise failure(
            "The approximation is not usable",
            [
                "the search has not settled, because its lower bound still changes "
                f"({slope:.2g} instead of at most {_LARGEST_SLOPE})"
            ],
            "Use more iterations and units in which the variables of model are about 1. If the "
            "model is a regression, subtract the mean from its predictors" + find_hint(model),
            result,
        )
    undefined = describe_undefined(
        values, [v.name for v in model.deterministics], 1, draws="internal draws"
    )
    reasons = []
    advice = _ADVICE
    if not name and not np.isfinite(correction):
        reasons.append("the density of model is 0 or infinite for a part of the approximation")
    elif not np.isfinite(correction):
        reasons.append(f"the values of {name!r} are too large to judge the approximation")
    elif not correction <= _LARGEST_CORRECTION:
        reasons.append(
            f"the mean or standard deviation of {name!r} may be wrong by about {correction:.0%} or "
            "more of its standard deviation"
        )
        advice = f"If the model is a regression, subtract the mean from its predictors. {_ADVICE}"
    elif not shape <= _LARGEST_SHAPE and not relative_size >= _SMALLEST_RELATIVE_SIZE:
        reasons.append(f"the approximation misses a part of the distribution (shape {shape:.2f})")
    # Nothing that the advice names can repair a formula.
    advice = advice + find_hint(model) if reasons else UNDEFINED_ADVICE
    warn_of_convergence(reasons + undefined, advice)
    return result
