"""Generate the figures of the pages on the methods that use PyMC.

The figures of the examples are drawn from the variables of the code on their page, so both always
use the same data. PyMC needs an environment without the group `dev`, and Numba, which it uses,
does not work with NumPy 2.6. Run from the repository root:

    uv run --isolated --no-dev --extra pymc --with matplotlib --with "numpy<2.6" \
        python docs/theory/probability/assets/bayesian_methods.py
"""

import contextlib
import io
import re
import warnings
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pymc as pm

from axilentra.errors import ConvergenceError, ConvergenceWarning
from axilentra.probability import (
    gaussian_variational_inference,
    hierarchical_normal_model,
    no_u_turn_sampling,
)

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
LIGHT = "#9bbfdd"
LEVEL = {"color": "black", "linestyle": "--", "linewidth": 1}
SCHOOLS = (
    np.array([28, 8, -3, 7, -1, 1, 18, 12]),
    np.array([15, 10, 16, 11, 9, 11, 10, 18]),
)
Example = dict[str, Any]

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update(
    {"svg.hashsalt": "axilentra", "axes.grid": True, "axes.axisbelow": True, "grid.alpha": 0.3}
)
warnings.simplefilter("ignore", ConvergenceWarning)


def run_example(page: str, number: int = -1) -> Example:
    """Run one example of a page, by default the last one, and return its variables."""
    text = (ASSETS.parent / f"{page}.md").read_text(encoding="utf-8")
    code = re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)[number]
    variables: Example = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code, page, "exec"), variables)
    return variables


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / f"{name}.svg", metadata={"Date": None})
    plt.close(figure)


def normal(x: np.ndarray, mean: float, deviation: float) -> np.ndarray:
    """Return the density of a normal distribution."""
    return np.exp(-(((x - mean) / deviation) ** 2) / 2) / (deviation * np.sqrt(2 * np.pi))


def follow_path(
    position: np.ndarray, momentum: np.ndarray, precision: np.ndarray, step: float, count: int
) -> tuple[np.ndarray, np.ndarray]:
    """Return the positions and momenta of leapfrog steps for a normal distribution."""
    positions, momenta = [position], [momentum]
    for _ in range(count):
        half = momentum - step / 2 * precision @ position
        position = position + step * half
        momentum = half - step / 2 * precision @ position
        positions.append(position)
        momenta.append(momentum)
    return np.array(positions), np.array(momenta)


def draw_path() -> None:
    """Draw a path that turns back, and the error of the energy for several steps."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 4))
    precision = np.linalg.inv(np.array([[1, 0.7], [0.7, 1]]))
    positions, momenta = follow_path(
        np.array([2.0, 1.2]), np.array([-0.6, 0.6]), precision, 0.2, 60
    )
    sums = np.cumsum(momenta, axis=0)
    turned = (np.sum(sums * momenta, axis=1) <= 0) | (sums @ momenta[0] <= 0)
    end = int(np.argmax(turned))
    x, y = np.meshgrid(np.linspace(-3, 3, 200), np.linspace(-3, 3, 200))
    points = np.stack([x, y], axis=-1)
    height = np.einsum("...i,ij,...j", points, precision, points) / 2
    left.contour(x, y, height, levels=[0.25, 1, 2.25, 4], colors=LIGHT, linewidths=1)
    left.plot(*positions[: end + 1].T, "o-", color=BLUE, markersize=4, label="path")
    left.plot(*positions[0], "s", color=ORANGE, markersize=9, label="start")
    left.plot(*positions[end], "D", color="black", markersize=7, label="turns back")
    left.set(xlabel="first unknown number", ylabel="second unknown number", aspect="equal")
    left.legend(loc="upper left")
    for step, color in ((0.5, BLUE), (1.9, GRAY), (2.1, ORANGE)):
        found = follow_path(np.array([1.0]), np.array([0.5]), np.eye(1), step, 14)
        energy = (found[0][:, 0] ** 2 + found[1][:, 0] ** 2) / 2
        error = np.abs(energy - energy[0])[1:]
        right.semilogy(range(1, 15), error, color=color, label=f"step {step}")
    right.axhline(1000, **LEVEL)
    right.annotate("limit 1000", (1, 1300), va="bottom")
    right.set(xlabel="number of steps", ylabel="error of the energy", ylim=(1e-4, 1e6))
    right.legend(loc="upper left", bbox_to_anchor=(0, 0.66))
    save(figure, "no_u_turn_sampling_path")


def draw_funnel() -> None:
    """Draw the spread and one effect of a model of groups in two forms."""
    figure, axes = plt.subplots(1, 2, figsize=(9, 4), sharex=True, sharey=True)
    estimates, errors = SCHOOLS
    for axis, title in zip(axes, ("centered", "non-centered"), strict=True):
        with pm.Model() as model:
            mean = pm.Normal("mean", 0, 20)
            spread = pm.HalfCauchy("spread", 10)
            if title == "centered":
                effects = pm.Normal("effects", mean, spread, shape=8)
            else:
                units = pm.Normal("units", 0, 1, shape=8)
                effects = pm.Deterministic("effects", mean + spread * units)
            pm.Normal("estimates", effects, errors, observed=estimates)
        try:
            sample = no_u_turn_sampling(model, 1000)
        except ConvergenceError as error:
            sample = error.result
        x, y = sample.draws["effects"][..., 0], sample.draws["spread"]
        bad = sample.divergences
        axis.semilogy(x[~bad], y[~bad], ".", color=BLUE, markersize=2, alpha=0.6, rasterized=True)
        axis.semilogy(x[bad], y[bad], "o", color=ORANGE, markersize=3, label="divergent")
        axis.set(title=title, xlabel="effect of the first school", xlim=(-20, 45), ylim=(0.01, 100))
    axes[0].set_ylabel("spread")
    axes[0].legend(loc="lower right")
    save(figure, "no_u_turn_sampling_funnel")


def draw_peaks() -> None:
    """Draw a distribution with two peaks and draws that found only one."""
    with pm.Model() as model:
        pm.NormalMixture("position", [0.5, 0.5], [-5, 5], [1, 1])
    draws = no_u_turn_sampling(model, 1000).draws["position"].ravel()
    figure, axis = plt.subplots(figsize=(7, 3.5))
    x = np.linspace(-9, 9, 400)
    axis.hist(draws, bins=40, density=True, color=LIGHT, label="draws of all four chains")
    axis.plot(x, (normal(x, -5, 1) + normal(x, 5, 1)) / 2, color=GRAY, label="exact density")
    axis.set(xlabel="unknown number", ylabel="density")
    axis.legend()
    save(figure, "no_u_turn_sampling_peaks")


def draw_lake() -> None:
    """Draw the simple example of the sampler."""
    lake = run_example("no_u_turn_sampling", 1)["lake"]
    figure, axis = plt.subplots(figsize=(7, 4))
    x = np.linspace(0, 22, 400)
    axis.hist(lake, bins=50, density=True, color=LIGHT, label="draws")
    axis.plot(x, normal(x, 11.6, np.sqrt(3.2)), color=BLUE, label="exact result")
    axis.plot(x, normal(x, 10, 4), color=GRAY, label="before the measurement")
    axis.plot(x, normal(x, 12, 2), "--", color=ORANGE, label="measurement alone")
    axis.axvline(12, color=ORANGE, linestyle=":")
    axis.set(xlabel="temperature of the lake in °C", ylabel="density")
    axis.legend()
    save(figure, "no_u_turn_sampling_simple")


def draw_seals() -> None:
    """Draw the data and the result of the advanced example of the sampler."""
    found = run_example("no_u_turn_sampling")
    pressure, share = found["pressure"], found["broken"] / 10
    figure, axis = plt.subplots(figsize=(7, 3.5))
    axis.plot(pressure, share, "o", color=BLUE)
    axis.axhline(0.05, **LEVEL)
    axis.annotate("limit 5%", (7, 0.07), ha="right")
    axis.set(xlabel="pressure in bar", ylabel="share of broken seals")
    save(figure, "no_u_turn_sampling_seals_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 4))
    x = np.linspace(1, 8, 200)
    lines = found["level"][:, None] + found["slope"][:, None] * (x - found["middle"])
    chances = 1 / (1 + np.exp(-lines))
    low, high = np.quantile(chances, [0.025, 0.975], axis=0)
    left.fill_between(x, low, high, color=LIGHT, alpha=0.6, label="95% of all curves")
    left.plot(x, chances.mean(axis=0), color=BLUE, label="mean")
    left.plot(pressure, share, "o", color=ORANGE, label="tests")
    left.axhline(0.05, **LEVEL)
    left.set(xlabel="pressure in bar", ylabel="chance that a seal breaks")
    left.legend()
    few = found["find_pressure"](0.05, found["level"], found["slope"])
    right.hist(few, bins=np.linspace(0, 4.2, 60), color=LIGHT)
    right.axvline(np.median(few), color=GRAY, linestyle="--", label="median")
    right.axvline(found["allowed"], color=ORANGE, label="allowed pressure")
    right.set(xlabel="pressure in bar at which 5% break", ylabel="draws")
    right.legend(loc="upper left")
    save(figure, "no_u_turn_sampling_seals_result")


def find_spread_density(
    spread: np.ndarray, estimates: np.ndarray, errors: np.ndarray, scale: float
) -> tuple[np.ndarray, np.ndarray]:
    """Return equation (5.21) for the logarithm of the spread, and the mean of equation (5.20)."""
    variances = errors**2 + spread[:, None] ** 2
    precision = np.sum(1 / variances, axis=1)
    mean = np.sum(estimates / variances, axis=1) / precision
    logarithm = np.log(spread) - np.log1p((spread / scale) ** 2) - np.log(precision) / 2
    logarithm -= np.sum(np.log(variances) + (estimates - mean[:, None]) ** 2 / variances, 1) / 2
    density = np.exp(logarithm - logarithm.max())
    return density / np.trapezoid(density, np.log(spread)), mean


def draw_spread() -> None:
    """Draw the expected effects for each spread, and the density of the spread."""
    estimates, errors = SCHOOLS
    spread = np.linspace(0.01, 30, 600)
    density, mean = find_spread_density(spread, estimates, errors, 11)
    weight = errors**2 / (errors**2 + spread[:, None] ** 2)
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(7, 6), sharex=True, height_ratios=[2, 1])
    effects = (1 - weight) * estimates + weight * mean[:, None]
    top.plot(spread, effects, color=BLUE)
    shifts = (0, 0.5, -0.7, -0.5, 0.7, 0, 0, 0)  # Separate labels that would overlap.
    for letter, effect, estimate, shift in zip(
        "ABCDEFGH", effects[-1], estimates, shifts, strict=True
    ):
        top.annotate(f"{letter} ({estimate})", (30.5, effect + shift), va="center")
    top.set(ylabel="expected effect", title="schools A to H, estimates in brackets")
    bottom.fill_between(spread, density / spread, color=LIGHT)
    bottom.set(xlabel="spread between the schools", ylabel="density", xlim=(0, 34), ylim=(0, None))
    save(figure, "hierarchical_normal_model_spread")


def draw_units() -> None:
    """Draw the two peaks that a scale in wrong units creates."""
    estimates, errors, scale = np.array([0, 9]), np.array([1, 1]), 3e-6
    spread = np.geomspace(1e-8, 1e4, 4000)
    density, _ = find_spread_density(spread, estimates, errors, scale)
    draws = hierarchical_normal_model(estimates, errors, 8000, spread_scale=scale).spread
    figure, axis = plt.subplots(figsize=(7, 3.5))
    step = np.log(10) / 8
    edges = np.exp(np.arange(np.log(1e-8), np.log(1e4), step))
    counts = np.histogram(draws, edges)[0] / (len(draws) * step)
    axis.stairs(counts, edges, fill=True, color=LIGHT, label="draws")
    axis.plot(spread, density, color=BLUE, label="exact density")
    axis.annotate(
        "3% of the\nprobability", (3e-6, 0.02), (3e-6, 0.3), ha="center", arrowprops={"width": 0.5}
    )
    axis.set(xscale="log", xlabel="spread (logarithmic scale)", ylabel="density of the logarithm")
    axis.legend(loc="upper left")
    save(figure, "hierarchical_normal_model_units")


def draw_workshops() -> None:
    """Draw the simple example of the hierarchical model."""
    found = run_example("hierarchical_normal_model", 1)
    estimates, errors, result = found["estimates"], found["standard_errors"], found["result"]
    figure, axis = plt.subplots(figsize=(7, 3.5))
    rows = np.arange(3)
    axis.errorbar(
        estimates, rows - 0.12, xerr=1.96 * errors, fmt="o", color=GRAY, capsize=3, label="estimate"
    )
    middle = result.effects.mean(axis=0)
    ends = np.quantile(result.effects, [0.025, 0.975], axis=0)
    axis.errorbar(
        middle,
        rows + 0.12,
        xerr=np.abs(ends - middle),
        fmt="o",
        color=BLUE,
        capsize=3,
        label="effect",
    )
    axis.axvline(np.median(result.mean), **LEVEL)
    axis.set(xlabel="minutes saved", yticks=rows, yticklabels=["1", "2", "3"], ylabel="workshop")
    axis.invert_yaxis()
    axis.legend()
    save(figure, "hierarchical_normal_model_simple")


def draw_trials() -> None:
    """Draw the data and the result of the advanced example of the hierarchical model."""
    found = run_example("hierarchical_normal_model")
    estimates, errors, result = found["estimates"], found["standard_errors"], found["result"]
    order = np.argsort(-errors)
    rows = np.arange(len(order))
    labels = [str(trial + 1) for trial in order]
    figure, axis = plt.subplots(figsize=(7, 5.5))
    axis.errorbar(estimates[order], rows, xerr=1.96 * errors[order], fmt="o", color=BLUE)
    axis.axvline(0, **LEVEL)
    axis.set(xlabel="logarithm of the ratio of the odds", ylabel="trial", yticks=rows)
    axis.set_yticklabels(labels)
    axis.invert_yaxis()
    save(figure, "hierarchical_normal_model_trials_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 5))
    effects = result.effects.mean(axis=0)
    left.hlines(rows, estimates[order], effects[order], color=GRAY, linewidth=1)
    left.plot(estimates[order], rows, "o", color=GRAY, markersize=5, label="estimate")
    left.plot(effects[order], rows, "o", color=BLUE, markersize=6, label="effect")
    left.axvline(0, **LEVEL)
    left.set(xlabel="logarithm of the ratio of the odds", ylabel="trial", yticks=rows)
    left.set_yticklabels(labels)
    left.invert_yaxis()
    left.legend(loc="upper left")
    bins = np.linspace(-0.9, 0.4, 66)
    right.hist(found["new"], bins, density=True, color=ORANGE, alpha=0.6, label="next hospital")
    right.hist(result.mean, bins, density=True, color=BLUE, alpha=0.6, label="mean")
    right.axvline(0, **LEVEL)
    right.set(xlabel="logarithm of the ratio of the odds", ylabel="density")
    right.legend(loc="upper left")
    save(figure, "hierarchical_normal_model_trials_result")


def draw_misfit() -> None:
    """Draw two distributions that a normal approximation does not fit."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 3.8))
    # The best approximation of the exponential distribution, in the logarithm of the number.
    x = np.linspace(0.001, 5, 500)
    left.plot(x, np.exp(-x), color=GRAY, label="exact")
    left.plot(x, normal(np.log(x), -0.5, 1) / x, color=BLUE, label="approximation")
    left.set(xlabel="positive number", ylabel="density", title="skewed distribution")
    left.legend()
    with pm.Model() as model:
        pm.NormalMixture("position", [0.5, 0.5], [-5, 5], [1, 1])
    found = gaussian_variational_inference(model)
    mean, deviation = found.means["position"], found.standard_deviations["position"]
    x = np.linspace(-9, 9, 500)
    right.plot(x, (normal(x, -5, 1) + normal(x, 5, 1)) / 2, color=GRAY, label="exact")
    right.plot(x, normal(x, mean, deviation), color=BLUE, label="approximation")
    right.set(xlabel="unknown number", title="two peaks")
    right.legend(loc="upper left")
    save(figure, "gaussian_variational_inference_misfit")


def draw_bound() -> None:
    """Draw the lower bound during the search."""
    bounds = run_example("gaussian_variational_inference", 0)["result"].lower_bounds
    figure, axis = plt.subplots(figsize=(7, 3.5))
    axis.plot(np.arange(0, len(bounds), 20), bounds[::20], color=BLUE, linewidth=0.8, label="ELBO")
    axis.axhline(-np.log(2 * np.pi * 20) / 2 - 0.1, label="logarithm of the evidence", **LEVEL)
    axis.set(xlabel="iteration", ylabel="lower bound", ylim=(-5, -1.5))
    axis.legend(loc="lower right")
    save(figure, "gaussian_variational_inference_bound")


def draw_parcels() -> None:
    """Draw the exact and the approximate distribution of two weights."""
    found = run_example("gaussian_variational_inference", 1)["result"]
    figure, axis = plt.subplots(figsize=(6, 5.5))
    angle = np.linspace(0, 2 * np.pi, 200)
    circle = np.stack([np.cos(angle), np.sin(angle)])
    factor = np.linalg.cholesky(np.array([[2.0, -1.6], [-1.6, 2.0]]) / 0.9)
    widths = np.array([[found.standard_deviations[name]] for name in ("first", "second")])
    center = np.array([[found.means[name]] for name in ("first", "second")])
    for share, style in ((0.5, "-"), (0.95, "--")):
        radius = np.sqrt(-2 * np.log(1 - share))
        label = f"{share:.0%} of the"
        x, y = np.array([[9], [12]]) + radius * factor @ circle
        axis.plot(x, y, style, color=GRAY, label=f"{label} exact distribution")
        x, y = center + radius * widths * circle
        axis.plot(x, y, style, color=BLUE, label=f"{label} approximation")
    axis.axvline(11, color=ORANGE, linestyle="--", linewidth=1)
    axis.axhline(14, color=ORANGE, linestyle="--", linewidth=1)
    axis.axline((9, 11.5), slope=-1, color=ORANGE, linestyle=":")
    axis.set(xlabel="first parcel in kg", ylabel="second parcel in kg", aspect="equal")
    axis.set(xlim=(4, 15), ylim=(7, 18))
    axis.legend(loc="upper right", fontsize=8)
    save(figure, "gaussian_variational_inference_simple")


def draw_gas() -> None:
    """Draw the data and the result of the advanced example of the approximation."""
    found = run_example("gaussian_variational_inference")
    temperature, middle = found["temperature"], found["middle"]
    natural, centered, sample = found["natural"], found["centered"], found["sample"]
    x = np.linspace(0, 15, 100)
    figure, axis = plt.subplots(figsize=(7, 4))
    axis.plot(temperature, found["gas"], "o", color=BLUE, label="40 days")
    line = centered.means["level"] + centered.means["slope"] * (x - middle)
    axis.plot(x, line, color=GRAY, label="line of the centered model")
    axis.plot(0, line[0], "o", color=ORANGE, markerfacecolor="white", markersize=10)
    axis.set(xlabel="outside temperature in °C", ylabel="gas use in m³")
    axis.legend()
    save(figure, "gaussian_variational_inference_gas_data")

    figure, axis = plt.subplots(figsize=(7, 4))
    level, slope = (sample.draws[name].ravel()[:, None] for name in ("level", "slope"))
    exact = (level + slope * (x - middle)).std(axis=0)
    axis.plot(x, exact, color=GRAY, linewidth=4, alpha=0.6, label="no-U-turn sampling")
    for result, center, color, label in (
        (centered, middle, BLUE, "centered"),
        (natural, 0, ORANGE, "natural"),
    ):
        widths = result.standard_deviations
        both = np.sqrt(widths["level"] ** 2 + (widths["slope"] * (x - center)) ** 2)
        axis.plot(x, both, color=color, label=f"approximation, {label}")
    axis.set(xlabel="outside temperature in °C", ylabel="standard deviation in m³", ylim=(0, 0.9))
    axis.legend()
    save(figure, "gaussian_variational_inference_gas_result")


if __name__ == "__main__":
    draw_path()
    draw_funnel()
    draw_peaks()
    draw_lake()
    draw_seals()
    draw_spread()
    draw_units()
    draw_workshops()
    draw_trials()
    draw_misfit()
    draw_bound()
    draw_parcels()
    draw_gas()
