"""Generate the figures of the advanced examples of the theory pages.

Each figure is drawn from the variables of the code on its page, so both always use the same
data. Run from the repository root:

    uv run --all-extras --with matplotlib python docs/theory/statistics/assets/advanced_examples.py
"""

import contextlib
import io
import math
import random
import re
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.statistics import (
    conditional_distribution,
    conditional_quantile,
    correlation_matrix,
    covariance_matrix,
    cumulant,
    kernel_mean_embedding,
    kurtosis,
    skewness,
    trimmed_mean,
)

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
LIGHT = "#9bbfdd"
Example = dict[str, Any]

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update({"svg.hashsalt": "axilentra", "axes.grid": True, "grid.alpha": 0.3})


def run_example(page: str) -> Example:
    """Run the last example of a page and return its variables."""
    text = (ASSETS.parent / f"{page}.md").read_text(encoding="utf-8")
    code = re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)[-1]
    variables: Example = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code, page, "exec"), variables)
    return variables


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / f"{name}.svg", metadata={"Date": None})
    plt.close(figure)


def draw_mean(example: Example) -> None:
    """Show the delivery times, the regions, and their means."""
    deliveries, regions = example["deliveries"], example["regions"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8), width_ratios=(1.5, 1))
    styles = (("before", GRAY, "--", -0.2), ("after", BLUE, "-", 0.2))
    for period, color, style, shift in styles:
        times = np.concatenate(list(deliveries[period].values()))
        left.hist(
            times, np.arange(0, 85, 3), histtype="step", color=color, linestyle=style, label=period
        )
        counts = [len(values) for values in deliveries[period].values()]
        right.bar(np.arange(3) + shift, counts, 0.4, color=color, label=period)
    left.set(xlabel="duration (minutes)", ylabel="deliveries", title="Delivery times")
    right.set(ylabel="deliveries", title="Deliveries per region")
    right.set_xticks(range(3), regions)
    left.legend()
    right.legend()
    save(figure, "arithmetic_mean_data")

    figure, axes = plt.subplots(figsize=(7, 4.4))
    means, shares = example["region_means"], example["shares"]
    for number, region in enumerate(regions):
        values = [means["before"][number], means["after"][number]]
        axes.plot([0, 1], values, "o-", color=LIGHT)
        axes.annotate(region, (1, values[1]), (8, -4), textcoords="offset points")
    overall = [shares[period] @ means[period] for period in ("before", "after")]
    axes.plot([0, 1], overall, "s-", color=ORANGE, linewidth=3)
    axes.annotate("all deliveries", (1, overall[1]), (8, -4), textcoords="offset points")
    axes.plot([0, 1], [overall[0], example["same_mix"]], "D:", color=BLUE)
    axes.annotate("all, same mix", (1, example["same_mix"]), (8, -4), textcoords="offset points")
    axes.set_xticks([0, 1], ["before", "after"])
    axes.set(xlim=(-0.15, 1.45), ylabel="mean duration (minutes)", title="Means of both periods")
    save(figure, "arithmetic_mean_advanced")


def draw_quantile(example: Example) -> None:
    """Show all response times and the quantiles of the hours and the day."""
    generator = random.Random(0)
    figure, axes = plt.subplots(figsize=(9, 4))
    for hour, times in enumerate(example["hours"]):
        # A random shift to the side keeps equal values apart.
        places = [hour + generator.uniform(-0.35, 0.35) for _ in times]
        # Pixels instead of thousands of separate marks keep the file small.
        axes.plot(places, times, ".", color=BLUE, markersize=2, alpha=0.6, rasterized=True)
    axes.set_yscale("log")
    axes.set(xlabel="hour", ylabel="response time (ms)", title="All requests of the day")
    axes.set_xticks(range(0, 24, 3))
    save(figure, "quantile_data")

    figure, axes = plt.subplots(figsize=(9, 4))
    axes.plot(range(24), example["hourly"], "o", color=BLUE, label="99% quantile of the hour")
    mean, overall = example["hourly"].mean(), example["overall"]
    axes.axhline(mean, color=ORANGE, linestyle="--", label=f"mean of the points, {mean:.0f} ms")
    axes.axhline(overall, color=GRAY, label=f"quantile of all requests, {overall:.0f} ms")
    axes.axhspan(*example["interval"](example["everything"], 0.99), color=GRAY, alpha=0.2)
    axes.set(xlabel="hour", ylabel="time (ms)", title="99% quantiles", ylim=(0, None))
    axes.set_xticks(range(0, 24, 3))
    axes.legend(loc="upper center")
    save(figure, "quantile_advanced")


def draw_interquartile_range(example: Example) -> None:
    """Show the records on both scales and the fences of both rules."""
    recorded, wrong = example["recorded"], example["wrong"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8))
    scales = ((left, np.linspace(0, 1500, 31)), (right, np.geomspace(0.5, 1e5, 40)))
    for axes, bins in scales:
        groups = [recorded[~wrong], recorded[wrong]]
        axes.hist(groups, bins, stacked=True, color=[BLUE, ORANGE], label=["correct", "wrong"])
        axes.set(xlabel="electricity (kWh)", ylabel="households")
        axes.legend()
    beyond = int((recorded > 1500).sum())
    left.set_title(f"Usual scale ({beyond} records beyond 1500 kWh)")
    right.set_xscale("log")
    right.set_title("Logarithmic scale")
    save(figure, "interquartile_range_data")

    generator = random.Random(0)
    figure, axes = plt.subplots(figsize=(9, 3.8))
    fences = (
        (1, [example["upper"]]),
        (0, [math.exp(example["log_lower"]), math.exp(example["log_upper"])]),
    )
    for row, limits in fences:
        places = np.array([row + generator.uniform(-0.25, 0.25) for _ in recorded])
        axes.plot(recorded[~wrong], places[~wrong], ".", color=BLUE, markersize=3)
        axes.plot(recorded[wrong], places[wrong], "x", color=ORANGE)
        axes.vlines(limits, row - 0.4, row + 0.4, color=GRAY, linestyle="--")
    axes.set_xscale("log")
    axes.set_yticks([0, 1], ["fences from\nlogarithms", "fences from\nraw values"])
    axes.set(xlabel="electricity (kWh)", title="Records and fences (crosses: wrong records)")
    save(figure, "interquartile_range_advanced")


def draw_median_absolute_deviation(example: Example) -> None:
    """Show the readings over time and both kinds of scores."""
    readings, wrong = example["readings"], example["wrong"]
    days = np.arange(720) / 24 + 1
    figure, axes = plt.subplots(figsize=(10, 3.8))
    axes.plot(days, readings.ravel(), color=BLUE, linewidth=0.8, label="readings")
    axes.plot(
        days[wrong.ravel()], readings[wrong], "x", color=ORANGE, markeredgewidth=2, label="faulty"
    )
    axes.set(xlabel="day", ylabel="temperature (°C)", title="Hourly readings of 30 days")
    axes.set_ylim(4, 30)
    axes.legend(loc="upper right", ncols=2)
    save(figure, "median_absolute_deviation_data")

    pooled = np.abs(example["residuals"]) / (
        1.4826 * example["median_absolute_deviation"](example["residuals"])
    )
    figure, plots = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    hours = np.tile(example["hours"], (30, 1))
    titles = ("One median for all readings", "One median per hour")
    for axes, scores, title in zip(plots, (example["whole"], pooled), titles, strict=True):
        axes.plot(hours[~wrong], scores[~wrong], ".", color=BLUE, markersize=3, label="correct")
        axes.plot(hours[wrong], scores[wrong], "x", color=ORANGE, markeredgewidth=2, label="faulty")
        axes.axhline(3.5, color=GRAY, linestyle="--", label="limit 3.5")
        axes.set(xlabel="hour of the day", title=title)
    plots[0].set_ylabel("score")
    plots[0].legend()
    save(figure, "median_absolute_deviation_advanced")


def draw_zscore(example: Example) -> None:
    """Show both groups of parts and the mean scores of the batch."""
    names, reference, batch = example["names"], example["reference"], example["batch"]
    figure, plots = plt.subplots(1, 3, figsize=(11, 3.6))
    for axes, name, old, new in zip(plots, names, reference.T, batch.T, strict=True):
        both = np.concatenate([old, new])
        bins = np.linspace(both.min(), both.max(), 16)
        for values, style in (
            (old, {"color": LIGHT, "label": "reference"}),
            (new, {"color": ORANGE, "histtype": "step", "linewidth": 2, "label": "batch"}),
        ):
            axes.hist(values, bins, weights=np.full(len(values), 1 / len(values)), **style)
        axes.set(xlabel=name)
    plots[0].set_ylabel("share of the parts")
    plots[0].legend()
    save(figure, "zscore_data")

    figure, axes = plt.subplots(figsize=(8, 3.6))
    rows = np.arange(3)
    axes.errorbar(
        example["scores"].mean(axis=0),
        rows + 0.12,
        xerr=2 * example["error"],
        fmt="o",
        color=BLUE,
        capsize=4,
        label="scale of the reference",
    )
    axes.plot(
        example["own"].mean(axis=0), rows - 0.12, "x", color=ORANGE, label="scale of the batch"
    )
    axes.axvline(0, color=GRAY, linestyle="--")
    axes.set_yticks(rows, names)
    axes.set(xlabel="mean score of the 60 parts", title="The batch on two scales", ylim=(-0.6, 3))
    axes.legend(loc="upper right")
    save(figure, "zscore_advanced")


def draw_matrix(
    figure: plt.Figure, axes: plt.Axes, matrix: np.ndarray, names: list[str], lowest: float
) -> None:
    """Draw a matrix of correlations with its scale."""
    colors = "RdBu_r" if lowest < 0 else "Blues"
    image = axes.imshow(matrix, cmap=colors, vmin=lowest, vmax=1)
    axes.set_xticks(range(len(names)), names, rotation=45, ha="right")
    axes.set_yticks(range(len(names)), names)
    axes.grid(visible=False)
    figure.colorbar(image, ax=axes, shrink=0.8)


def draw_covariance(example: Example) -> None:
    """Show the power of the sites and the variation of the totals."""
    known, later, names = example["known"], example["later"], example["names"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4), width_ratios=(1.7, 1))
    days = np.arange(1, 61)
    for site, color, style in ((0, BLUE, "-"), (1, LIGHT, "-"), (4, ORANGE, "--")):
        left.plot(days, known[:60, site], style, color=color, label=names[site])
    left.set(xlabel="day", ylabel="power (MW)", title="First 60 days", ylim=(None, 95))
    left.legend(loc="upper right", ncols=3)
    draw_matrix(figure, right, correlation_matrix(known), names, -1)
    right.set_title("Correlations of the year")
    save(figure, "covariance_matrix_data")

    figure, axes = plt.subplots(figsize=(8, 4))
    places = np.arange(4)
    own = known[:, 1:].std(axis=0, ddof=1)
    total = (known[:, [0]] + known[:, 1:]).std(axis=0, ddof=1)
    following = (later[:, [0]] + later[:, 1:]).std(axis=0, ddof=1)
    for bars, shift, color, label in (
        (own, -0.2, LIGHT, "site itself"),
        (total, 0.2, BLUE, "total with north 1"),
    ):
        axes.bar_label(axes.bar(places + shift, bars, 0.4, color=color, label=label), fmt="%.1f")
    axes.plot(places + 0.33, following, "D", color=ORANGE, label="total, next year")
    axes.set_xticks(places, names[1:])
    axes.set(ylabel="standard deviation (MW)", title="Choice of the second site", ylim=(0, 25))
    axes.legend(loc="upper right", ncols=3)
    save(figure, "covariance_matrix_advanced")


def draw_correlation(example: Example) -> None:
    """Show the variables over time and their relations without the season."""
    table, names = example["table"], example["names"]
    figure, plots = plt.subplots(3, 1, figsize=(10, 5.4), sharex=True)
    for axes, name, values, color in zip(plots, names, table.T, (BLUE, ORANGE, GRAY), strict=True):
        axes.plot(example["months"] / 12 + 1, values, ".-", color=color, linewidth=1)
        axes.set_ylabel(name)
    plots[0].set_title("Monthly values of ten years")
    plots[2].set_xlabel("year")
    plots[2].set_xticks(range(1, 12))
    save(figure, "correlation_matrix_data")

    figure, plots = plt.subplots(2, 2, figsize=(9, 6.4))
    rows = (
        ("raw values", table, example["raw"]),
        ("without season", example["adjusted"], example["within"]),
    )
    for line, (title, values, matrix) in zip(plots, rows, strict=True):
        for axes, other in zip(line, (1, 2), strict=True):
            axes.plot(values[:, 0], values[:, other], ".", color=BLUE)
            axes.set(xlabel="ice cream", ylabel=names[other])
            axes.set_title(f"{title}, r = {matrix[0, other]:.2f}".replace("-", "−"))
    save(figure, "correlation_matrix_advanced")


def draw_decomposition(example: Example) -> None:
    """Show the spectra, the singular values, and a spectrum with less noise."""
    spectra, wavelengths = example["spectra"], example["wavelengths"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4))
    for number, spectrum in enumerate(spectra[:6]):
        left.plot(wavelengths, spectrum, linewidth=1, label=f"{number + 1}")
    left.set(xlabel="wavelength (nm)", ylabel="absorption", title="Six liquids")
    left.legend(title="liquid", ncols=2, fontsize="small")
    image = right.imshow(spectra, aspect="auto", cmap="viridis", extent=(400, 700, 50.5, 0.5))
    right.set(xlabel="wavelength (nm)", ylabel="liquid", title="All 50 liquids")
    right.grid(visible=False)
    figure.colorbar(image, ax=right, label="absorption")
    save(figure, "singular_value_decomposition_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4))
    count = example["count"]
    numbers = np.arange(1, 51)
    for part, color in ((slice(0, count), BLUE), (slice(count, 50), GRAY)):
        left.plot(numbers[part], example["values"][part], "o", color=color, markersize=4)
    limit = example["limit"]
    left.axhline(limit, color=ORANGE, linestyle="--", label=f"limit for noise, {limit:.2f}")
    left.set_yscale("log")
    left.set(xlabel="number", ylabel="singular value", title="Singular values")
    left.legend()
    right.plot(wavelengths, spectra[0], color=GRAY, linewidth=0.8, label="measured")
    right.plot(wavelengths, example["rebuild"](3)[0], color=BLUE, linewidth=2.5, label="3 parts")
    right.plot(wavelengths, example["exact"][0], "--", color=ORANGE, label="exact")
    right.set(xlabel="wavelength (nm)", ylabel="absorption", title="First liquid")
    right.legend()
    save(figure, "singular_value_decomposition_advanced")


def draw_components(example: Example) -> None:
    """Show the sensors, the size of the scores, and the distances."""
    values = example["temperatures"]
    days = np.arange(1, 301)
    normal, fault = slice(0, 200), slice(200, 300)
    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4), width_ratios=(1.5, 1))
    for sensor, color in ((1, LIGHT), (6, GRAY), (4, BLUE)):
        left.plot(days, values[:, sensor - 1], color=color, linewidth=0.9, label=f"sensor {sensor}")
    left.axvspan(200.5, 300, color=ORANGE, alpha=0.15)
    left.set(xlabel="day", ylabel="temperature (°C)", title="Three sensors", ylim=(None, 76))
    left.legend(loc="upper left", ncols=3)
    for part, marker, color, name in (
        (normal, "o", BLUE, "days 1–200"),
        (fault, "x", ORANGE, "days 201–300"),
    ):
        style = {"color": color, "markersize": 3.5, "label": name}
        right.plot(values[part, 0], values[part, 3], marker, **style)
    right.set(xlabel="sensor 1 (°C)", ylabel="sensor 4 (°C)", title="Two sensors")
    right.legend()
    save(figure, "principal_component_analysis_data")

    figure, plots = plt.subplots(2, 1, figsize=(10, 5.4), sharex=True)
    titles = ("Size of the first two components", "Distance from their plane")
    for axes, measure, title in zip(
        plots, (example["size"], example["distances"]), titles, strict=True
    ):
        axes.plot(days[normal], measure[normal], "o", color=BLUE, markersize=3)
        axes.plot(days[fault], measure[fault], "x", color=ORANGE, markersize=4)
        limit = example["quantile"](measure[:150], 0.99)
        axes.axhline(limit, color=GRAY, linestyle="--")
        axes.set(title=title, ylim=(0, None))
    plots[0].set_ylabel("standard deviations")
    plots[1].set(xlabel="day (crosses: sensor 4 is faulty)", ylabel="°C")
    save(figure, "principal_component_analysis_advanced")


def draw_cumulant(example: Example) -> None:
    """Show the claims, the totals, and the scatter of the cumulants."""
    figure, axes = plt.subplots(figsize=(8, 3.6))
    axes.hist(example["claims"], 60, color=BLUE)
    axes.set_yscale("log")
    axes.set(xlabel="amount (thousand euros)", ylabel="claims", title="2000 claims")
    save(figure, "cumulant_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4), width_ratios=(1.6, 1))
    left.hist(example["totals"], 80, density=True, color=LIGHT, label="simulated years")
    average, deviation = example["average"], example["deviation"]
    grid = np.linspace(average - 4 * deviation, average + 5 * deviation, 300)
    curve = np.exp(-(((grid - average) / deviation) ** 2) / 2) / (
        deviation * math.sqrt(2 * math.pi)
    )
    left.plot(grid, curve, color=GRAY, label="normal distribution")
    for name, style, color in (("normal", "--", ORANGE), ("corrected", "-", BLUE)):
        left.axvline(
            example[name], linestyle=style, color=color, label=f"{name} limit, {example[name]:.0f}"
        )
    left.set(xlabel="total (thousand euros)", ylabel="density", title="Total of 40 claims")
    left.legend(fontsize="small")
    for order, exact in ((2, 8), (3, 64), (4, 768)):
        ratio = cumulant(example["parts"], order, axis=1) / exact
        right.plot([order] * 10, ratio, "o", color=BLUE, alpha=0.6)
    right.axhline(1, color=GRAY, linestyle="--", label="exact")
    right.set_yscale("log")
    right.set_yticks([0.2, 0.5, 1, 2, 5], ["0.2", "0.5", "1", "2", "5"])
    right.minorticks_off()
    right.set_xticks([2, 3, 4])
    right.set(xlabel="order", ylabel="estimate / exact value", title="Ten parts of 200 claims")
    right.legend()
    save(figure, "cumulant_advanced")


def draw_expectile(example: Example) -> None:
    """Show the demand, the reserves, and the cost of each plan."""
    outside, rest, cold = example["outside"], example["rest"], example["cold"]
    figure, axes = plt.subplots(figsize=(8, 4))
    axes.plot(outside, example["demand"], ".", color=BLUE, markersize=4)
    axes.axvline(0, color=GRAY, linestyle="--")
    axes.set(xlabel="outside temperature (°C)", ylabel="demand (MWh)", title="600 known days")
    save(figure, "expectile_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4), width_ratios=(1.2, 1))
    left.plot(outside, rest, ".", color=LIGHT, markersize=4)
    expectile = example["expectile"]
    one = expectile(rest, 0.9)
    left.plot([-10, 15], [one, one], "--", color=ORANGE, linewidth=2, label="one reserve")
    for ends, group, label in (((-10, 0), cold, "two reserves"), ((0, 15), ~cold, None)):
        reserve = expectile(rest[group], 0.9)
        left.plot(ends, [reserve, reserve], color=BLUE, linewidth=2.5, label=label)
    left.set(xlabel="outside temperature (°C)", ylabel="demand − trend (MWh)", title="Reserves")
    left.legend(loc="lower right")
    plans = example["plans"]
    costs = [example["cost"](example["new_demand"], prepared) for prepared in plans.values()]
    bars = right.barh(range(len(plans)), costs, color=[GRAY, LIGHT, LIGHT, LIGHT, BLUE])
    right.bar_label(bars, fmt="%.2f", padding=3)
    right.set_yticks(range(len(plans)), list(plans))
    right.invert_yaxis()
    right.set(xlabel="mean cost on new days", title="Plans", xlim=(0, 2.9))
    save(figure, "expectile_advanced")


def draw_density(example: Example) -> None:
    """Show the waiting times, the densities, and the choice of the factor."""
    waiting, grid = example["waiting"], example["grid"]
    figure, axes = plt.subplots(figsize=(8, 3.8))
    axes.hist(waiting, np.arange(0, 82, 2), color=BLUE)
    axes.plot(waiting, np.full(len(waiting), -2.5), "|", color=ORANGE, markersize=6)
    axes.set(xlabel="waiting time (minutes)", ylabel="patients", title="400 patients")
    save(figure, "kernel_density_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4), width_ratios=(1.5, 1))
    left.plot(grid, example["curves"]["default"], "--", color=ORANGE, label="default")
    inside = grid >= 0
    left.plot(grid[inside], example["curves"]["mirrored"][inside], color=BLUE, label="mirrored")
    left.plot(grid[inside], example["exact"][inside], ":", color="black", label="exact")
    left.axvline(0, color=GRAY, linewidth=0.8)
    left.set(xlabel="waiting time (minutes)", ylabel="density", title="Densities", xlim=(-15, 60))
    left.legend()
    right.plot(example["factors"], example["scores"], "o-", color=BLUE)
    right.plot(example["best"], max(example["scores"]), "D", color=ORANGE, label="best factor")
    right.set(xlabel="bandwidth factor", ylabel="mean logarithm", title="Left-out patients")
    right.legend(loc="lower center")
    save(figure, "kernel_density_advanced")


def draw_tests(
    axes: plt.Axes, results: dict[str, tuple[float, list[float], float]], label: str
) -> None:
    """Show observed values and those for random orders, one row per test."""
    generator = random.Random(0)
    for row, (observed, by_chance, _) in enumerate(results.values()):
        places = [row + generator.uniform(-0.2, 0.2) for _ in by_chance]
        chance = "random" if row == 0 else None
        axes.plot(by_chance, places, ".", color=GRAY, alpha=0.5, markersize=4, label=chance)
        name = "observed" if row == 0 else None
        axes.plot(observed, row, "D", color=ORANGE, markersize=8, label=name)
    axes.set_yticks(range(len(results)), list(results))
    axes.invert_yaxis()
    axes.set(xlabel=label, xlim=(0, None))
    axes.legend(loc="best")


def draw_energy(example: Example) -> None:
    """Show both weeks and the tests of their distances."""
    first, second = example["first"], example["second"]
    labels = ("temperature (°C)", "pressure (bar)", "thickness (µm)")
    figure, plots = plt.subplots(2, 3, figsize=(11, 6.4))
    for axes, label, one, two in zip(plots[0], labels, first.T, second.T, strict=True):
        both = np.concatenate([one, two])
        bins = np.linspace(both.min(), both.max(), 16)
        axes.hist(one, bins, histtype="step", color=BLUE, linewidth=2, label="week 1")
        axes.hist(two, bins, histtype="step", color=ORANGE, linestyle="--", label="week 2")
        axes.set(xlabel=label, ylabel="parts")
    plots[0, 0].legend(fontsize="small")
    weeks = ((first, "week 1", BLUE, "o"), (second, "week 2", ORANGE, "x"))
    for axes, (week, title, color, marker) in zip(plots[1], weeks, strict=False):
        axes.plot(week[:, 0], week[:, 1], marker, color=color, markersize=3.5)
        axes.set(xlabel=labels[0], ylabel=labels[1], title=title)
        axes.set(xlim=(183, 217), ylim=(2.35, 3.65))
    plots[1, 2].axis("off")
    save(figure, "energy_distance_data")

    figure, axes = plt.subplots(figsize=(9, 4))
    draw_tests(axes, example["results"], "energy distance of the two weeks")
    save(figure, "energy_distance_advanced")


def draw_distance_correlation(example: Example) -> None:
    """Show the fields and the tests of the distance correlations."""
    dose, harvest = example["dose"], example["harvest"]
    figure, axes = plt.subplots(figsize=(8, 4))
    axes.plot(dose, harvest, "o", color=BLUE, markersize=4, label="field")
    axes.plot(dose[:10], harvest[:10], "D", color=ORANGE, markersize=7, label="first 10 fields")
    axes.set(xlabel="fertilizer (kg/ha)", ylabel="harvest (t/ha)", title="150 fields")
    axes.legend()
    save(figure, "distance_correlation_data")

    figure, axes = plt.subplots(figsize=(9, 3.8))
    draw_tests(axes, example["results"], "distance correlation of dose and harvest")
    save(figure, "distance_correlation_advanced")


def draw_distance_correlation_matrix(example: Example) -> None:
    """Show six pairs of the machine and both matrices with their limits."""
    table, names = example["table"], example["names"]
    figure, plots = plt.subplots(2, 3, figsize=(10, 6.2))
    pairs = ((0, 3), (1, 2), (3, 4), (0, 5), (2, 5), (6, 7))
    for axes, (j, k) in zip(plots.flat, pairs, strict=True):
        axes.plot(table[:, j], table[:, k], ".", color=BLUE, markersize=4)
        axes.set(xlabel=names[j], ylabel=names[k])
    save(figure, "distance_correlation_matrix_data")

    figure, plots = plt.subplots(1, 2, figsize=(11, 5))
    for axes, (title, (matrix, limit)) in zip(plots, example["found"].items(), strict=True):
        draw_matrix(figure, axes, matrix, names, 0)
        for j, k in example["pairs"]:
            if matrix[j, k] > limit:
                for place in ((j - 0.5, k - 0.5), (k - 0.5, j - 0.5)):
                    axes.add_patch(
                        plt.Rectangle(place, 1, 1, fill=False, edgecolor=ORANGE, linewidth=2.5)
                    )
        axes.set_title(f"{title.capitalize()}, limit {limit:.2f}")
    save(figure, "distance_correlation_matrix_advanced")


def draw_quantile_regression(example: Example) -> None:
    """Show the days, both limits, and how often they are kept."""
    outside, demand = example["outside"], example["demand"]
    figure, axes = plt.subplots(figsize=(8, 4))
    axes.plot(outside, demand, ".", color=BLUE, markersize=4)
    axes.set(xlabel="outside temperature (°C)", ylabel="demand (MWh)", title="800 known days")
    save(figure, "quantile_regression_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4.2), width_ratios=(1.4, 1))
    left.plot(outside, demand, ".", color=GRAY, alpha=0.4, markersize=4)
    grid = np.linspace(-15, 25, 201)
    groups = example["groups"]
    new = example["new_outside"]
    for name, prepare, style, color, marker in (
        ("temperature", example["line"], "--", ORANGE, "s"),
        ("degrees below 15", example["bend"], "-", BLUE, "o"),
    ):
        model = example["models"][name]

        def limit(x: np.ndarray, model: Any = model, prepare: Any = prepare) -> np.ndarray:
            return model.intercept + model.coefficients[0] * prepare(x)

        left.plot(grid, limit(grid), style, color=color, linewidth=2, label=name)
        kept = example["new_demand"] <= limit(new)
        shares = [100 * np.mean(kept[(new >= a) & (new < b)]) for a, b in groups]
        right.plot(range(4), shares, marker, linestyle=style, color=color, label=name)
    left.set(xlabel="outside temperature (°C)", ylabel="demand (MWh)", title="Limits at 0.95")
    left.legend(title="variable of the model")
    right.axhline(95, color=GRAY, linestyle="--", linewidth=1)
    right.set_xticks(range(4), [f"{a} to {b}".replace("-", "−") for a, b in groups])
    right.set(xlabel="outside temperature (°C)", ylabel="new days within the limit (%)")
    right.set(title="Kept limits", ylim=(88, 101))
    right.legend()
    save(figure, "quantile_regression_advanced")


def draw_skewness(example: Example) -> None:
    """Show the samples, and the skewness with and without the wrong value."""
    samples, logs = example["samples"], example["logs"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 3.6))
    left.hist(samples[samples < 30], 50, color=BLUE)
    left.text(
        0.95,
        0.85,
        f"one value at {samples.max():.0f}\nis outside",
        ha="right",
        transform=left.transAxes,
        color=ORANGE,
    )
    left.set(xlabel="concentration (mg/l)", ylabel="samples", title="Concentrations")
    bins = np.linspace(logs.min(), logs.max() + 0.1, 60)
    right.hist(logs[~example["suspicious"]], bins, color=BLUE)
    right.hist(logs[example["suspicious"]], bins, color=ORANGE, label="wrong unit")
    right.set(xlabel="logarithm of the concentration", title="Logarithms")
    right.legend()
    save(figure, "skewness_data")

    figure, axes = plt.subplots(figsize=(8, 3.8))
    heights = [skewness(v) for v in (samples, logs, example["kept"], np.log(example["kept"]))]
    names = ["all values", "logarithms", "without the\nwrong value", "logarithms\nwithout it"]
    bars = axes.bar(names, heights, color=[ORANGE, ORANGE, BLUE, BLUE])
    axes.bar_label(bars, fmt="%.2f")
    axes.axhspan(0.05, example["limit"], color=GRAY, alpha=0.25, label="usual for normal data")
    axes.set_yscale("log")
    axes.set(ylabel="skewness", title="One wrong value of 400", ylim=(0.05, 60))
    axes.legend()
    save(figure, "skewness_advanced")


def draw_kurtosis(example: Example) -> None:
    """Show the errors in time, and the kurtosis of all days and of single ones."""
    errors, noisy = example["errors"], example["noisy"]
    place = np.arange(errors.size).reshape(errors.shape) / errors.shape[1]
    figure, axes = plt.subplots(figsize=(10, 3.6))
    axes.plot(place[~noisy].ravel(), errors[~noisy].ravel(), ".", color=BLUE, markersize=3)
    axes.plot(place[noisy].ravel(), errors[noisy].ravel(), ".", color=ORANGE, markersize=3)
    axes.set(xlabel="day", ylabel="error (°C)", title="All readings")
    save(figure, "kurtosis_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 3.8))
    left.hist(errors.ravel(), 60, density=True, color=LIGHT, label="errors")
    grid, spread = np.linspace(-7, 7, 300), errors.std()
    curve = np.exp(-((grid / spread) ** 2) / 2) / (spread * math.sqrt(2 * math.pi))
    left.plot(grid, curve, color=GRAY, label="normal, same variance")
    left.set_yscale("log")
    left.set(xlabel="error (°C)", ylabel="density", title="All errors", ylim=(1e-4, 1.5))
    left.legend(fontsize="small")
    days = np.arange(len(noisy))
    for chosen, color, name in ((~noisy, BLUE, "quiet day"), (noisy, ORANGE, "noisy day")):
        right.plot(days[chosen], example["by_day"][chosen], "o", color=color, label=name)
    right.axhline(kurtosis(errors), color=GRAY, label="all errors")
    right.axhline(-6 / 51, color=GRAY, linestyle="--", label="expected for normal days")
    right.set(xlabel="day", ylabel="excess kurtosis", title="Each day alone")
    right.legend(fontsize="small", loc="center right")
    save(figure, "kurtosis_advanced")


def draw_higher_cumulants(example: Example) -> None:
    """Show the waiting times and the scatter of the estimates."""
    figure, axes = plt.subplots(figsize=(8, 3.6))
    axes.hist(example["waiting"][0], 50, color=BLUE)
    axes.axvline(8, color=ORANGE, linestyle="--", label="matters most for order 8")
    axes.set_yscale("log")
    axes.set(xlabel="waiting time (mean = 1)", ylabel="values", title="First data set")
    axes.legend()
    save(figure, "higher_normalized_cumulants_data")

    figure, axes = plt.subplots(figsize=(8, 4))
    shifts = np.linspace(-0.25, 0.25, 200)
    for order, ratios in example["spread"].items():
        low, high = np.quantile(ratios, [0.1, 0.9])
        axes.bar(order, high - low, bottom=low, width=0.6, color=LIGHT)
        axes.plot(order + shifts, ratios, ".", color=BLUE, markersize=4)
    axes.axhline(1, color=GRAY, linestyle="--", label="exact")
    axes.set_yscale("symlog", linthresh=2)
    axes.set_yticks([-2, -1, 0, 1, 2, 10], ["−2", "−1", "0", "1", "2", "10"])
    axes.set(xlabel="order", ylabel="estimate / exact value", title="200 data sets")
    axes.legend(loc="upper left")
    save(figure, "higher_normalized_cumulants_advanced")


def draw_conversion(example: Example) -> None:
    """Show both temperatures and the errors of the two calculations."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 3.6))
    left.hist(example["room"], 60, color=BLUE)
    left.set(xlabel="room temperature (K)", ylabel="values", title="First report")
    left.ticklabel_format(useOffset=False)
    right.hist(example["heating"], 60, color=BLUE)
    right.set(xlabel="heating (K)", title="Second report")
    save(figure, "moment_cumulant_conversion_data")

    figure, axes = plt.subplots(figsize=(8, 3.8))
    exact = np.array([4 * 0.25**n + 2 * 0.4**n for n in (2, 3, 4)]) * [1, 2, 6]
    places = np.arange(2, 5)
    for shift, name, label, color in (
        (-0.2, "from_raw", "from raw moments", ORANGE),
        (0.2, "from_shifted", "from moments around 293 K", BLUE),
    ):
        axes.bar(places + shift, np.abs(example[name][1:] - exact), 0.4, color=color, label=label)
    axes.set_yscale("log")
    axes.set_xticks(places)
    axes.set(xlabel="order", ylabel="error of the cumulant", title="Moments with six digits")
    axes.legend()
    save(figure, "moment_cumulant_conversion_advanced")


def draw_shares(axes: plt.Axes, samples: dict[str, Any]) -> None:
    """Show the empirical distribution functions of two samples."""
    for (label, values), color, style in zip(
        samples.items(), (BLUE, ORANGE), ("-", "--"), strict=True
    ):
        ordered = np.sort(values)
        shares = np.arange(1, len(ordered) + 1) / len(ordered)
        axes.step(ordered, shares, style, where="post", color=color, label=label)


def draw_kolmogorov_smirnov(example: Example) -> None:
    """Show the durations of both studies and the tests of their distances."""
    figure, both = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for axes, (name, (old, new)) in zip(both, example["studies"].items(), strict=True):
        draw_shares(axes, {"old route": old, "new route": new})
        axes.set(xlabel="duration (minutes)", title=name)
    both[0].set_ylabel("share of deliveries")
    both[0].legend()
    save(figure, "kolmogorov_smirnov_distance_data")

    figure, axes = plt.subplots(figsize=(9, 2.8))
    draw_tests(axes, example["results"], "Kolmogorov–Smirnov distance")
    save(figure, "kolmogorov_smirnov_distance_advanced")


def draw_cramer(example: Example) -> None:
    """Show the forecasts and both distances."""
    figure, axes = plt.subplots(figsize=(9, 3.8))
    bins = np.arange(22, 98, 1)
    axes.hist(example["actual"], bins, color=GRAY, alpha=0.35, label="actual")
    styles = zip(
        example["forecasts"].items(), (BLUE, ORANGE, "black"), ("-", "--", ":"), strict=True
    )
    for (name, forecast), color, style in styles:
        label = f"service {name}"
        axes.hist(forecast, bins, histtype="step", color=color, linestyle=style, lw=2, label=label)
    axes.set(xlabel="duration (minutes)", ylabel="deliveries")
    axes.legend(loc="upper center")
    save(figure, "cramer_distance_data")

    figure, both = plt.subplots(1, 2, figsize=(9, 3.6))
    names = list(example["results"])
    for column, (axes, title) in enumerate(
        zip(both, ("Kolmogorov–Smirnov", "Cramér"), strict=True)
    ):
        heights = [example["results"][name][column] for name in names]
        bars = axes.bar(names, heights, color=(GRAY, BLUE)[column])
        axes.bar_label(bars, fmt="%.2f")
        axes.set(title=title, xlabel="service", ylim=(0, 1.15 * max(heights)))
    both[0].set_ylabel("distance")
    save(figure, "cramer_distance_advanced")


def draw_levy(example: Example) -> None:
    """Show the rounded temperatures and the distances of each step."""
    steps = example["steps"]
    figure, plots = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
    for axes, step in zip(plots, steps, strict=True):
        samples = {"measured": example["measured"], "rounded": example["rounded"][step]}
        draw_shares(axes, samples)
        axes.set(xlabel="temperature (°C)", title=f"step {step} °C")
    plots[0].set_ylabel("share of values")
    plots[0].legend(loc="upper left", fontsize="small")
    save(figure, "levy_distance_data")

    figure, axes = plt.subplots(figsize=(7, 4.2))
    axes.loglog(steps, example["largest"], "s-", color=ORANGE, label="Kolmogorov–Smirnov")
    axes.loglog(steps, [step / 2 for step in steps], "--", color=GRAY, label="limit: half a step")
    axes.loglog(steps, example["levy"], "o-", color=BLUE, label="Lévy")
    axes.set(xlabel="step of rounding (°C)", ylabel="distance")
    axes.legend()
    save(figure, "levy_distance_advanced")


def draw_cramer_von_mises(example: Example) -> None:
    """Show the materials, and the criterion against the sample size."""
    grid = np.linspace(-4, 4.3, 300)
    figure, axes = plt.subplots(figsize=(7, 3.6))
    for mean, color, style in ((0, BLUE, "-"), (0.3, ORANGE, "--")):
        density = np.exp(-((grid - mean) ** 2) / 2) / math.sqrt(2 * math.pi)
        axes.plot(grid, density, style, color=color, label=f"material with the mean {mean}")
    axes.set(xlabel="strength (standard deviations)", ylabel="density", ylim=(0, 0.52))
    axes.legend(loc="upper left")
    save(figure, "cramer_von_mises_criterion_data")

    figure, both = plt.subplots(1, 2, figsize=(10, 4))
    sizes = np.array(example["sizes"])
    results = (("different", ORANGE, "different materials"), ("same", GRAY, "same material"))
    for axes, divisor in zip(both, (np.ones(len(sizes)), sizes / 2), strict=True):
        for key, color, label in results:
            values = np.array([example[key][n] for n in sizes]) / divisor[:, np.newaxis]
            axes.plot(sizes, values, ".", color=color, alpha=0.3, markersize=4)
            axes.plot(sizes, values.mean(axis=1), "o-", color=color, label=label)
        axes.set(xscale="log", yscale="log", xlabel="samples per material")
        axes.set_xticks(sizes, [str(n) for n in sizes])
        axes.minorticks_off()
    both[0].set(ylabel="criterion", title="Criterion")
    both[1].set(title="Divided by n/2")
    both[0].legend(loc="upper left")
    save(figure, "cramer_von_mises_criterion_advanced")


def draw_anderson_darling(example: Example) -> None:
    """Show the deviations of both machines and the tests of three measures."""
    old, new = np.array(example["old"]), np.array(example["new"])
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8))
    limit = max(abs(old).max(), abs(new).max())
    bins = np.arange(-math.ceil(limit), math.ceil(limit) + 0.1, 0.5)
    left.hist(old, bins, histtype="step", color=BLUE, lw=2, label="old machine")
    left.hist(new, bins, histtype="step", color=ORANGE, ls="--", lw=2, label="new machine")
    left.set(xlabel="deviation (0.01 mm)", ylabel="parts")
    left.legend(loc="upper left", fontsize="small")
    pooled = np.sort(np.concatenate([old, new]))
    shares = [
        np.searchsorted(np.sort(values), pooled, side="right") / 1000 for values in (old, new)
    ]
    right.plot(np.arange(1, 2001) / 2000, shares[0] - shares[1], color=BLUE)
    right.axhline(0, color=GRAY, lw=1)
    right.set(xlabel="share H of all parts", ylabel="F − G (old minus new)")
    save(figure, "anderson_darling_criterion_data")

    figure, axes = plt.subplots(figsize=(9, 3.2))
    relative = {}
    for name, (observed, by_chance, share) in example["results"].items():
        typical = sum(by_chance) / len(by_chance)
        relative[name] = (observed / typical, [value / typical for value in by_chance], share)
    draw_tests(axes, relative, "result divided by its mean by chance")
    save(figure, "anderson_darling_criterion_advanced")


def draw_characteristic_function(example: Example) -> None:
    """Show both samples and the magnitudes of their characteristic functions."""
    samples = (("exact", BLUE), ("suspicious", ORANGE))
    figure, both = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
    for axes, (name, color) in zip(both, samples, strict=True):
        axes.hist(example[name], np.arange(42.75, 58, 1), color=color)
        axes.set(xlabel="weight (g)", title=f"{name} scale")
    both[0].set_ylabel("weights")
    save(figure, "empirical_characteristic_function_data")

    figure, both = plt.subplots(2, 1, figsize=(9, 5), sharex=True, sharey=True)
    for axes, (name, color) in zip(both, samples, strict=True):
        axes.plot(example["inverse_steps"], example["spectra"][name], color=color)
        axes.axhline(example["noise"], color=GRAY, ls="--")
        axes.set(ylabel="magnitude", title=f"{name} scale")
    both[1].set_xlabel("1 / step (1/g)")
    save(figure, "empirical_characteristic_function_advanced")


def draw_embedding(example: Example) -> None:
    """Show the errors of both lines and their embeddings for three bandwidths."""
    lines = (("single", BLUE, "-", "one setting"), ("switching", ORANGE, "--", "two settings"))
    figure, both = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
    for axes, (name, color, _, title) in zip(both, lines, strict=True):
        axes.hist(example[name], np.arange(-3, 3.1, 0.25), color=color)
        axes.set(xlabel="error (ml)", title=title)
    both[0].set_ylabel("fillings")
    save(figure, "kernel_mean_embedding_data")

    grid = np.linspace(-3, 3, 1201)
    figure, plots = plt.subplots(1, 3, figsize=(11, 3.6))
    for axes, bandwidth in zip(plots, example["results"], strict=True):
        for name, color, style, title in lines:
            curve = kernel_mean_embedding(example[name], grid, bandwidth)
            width = 0.7 if bandwidth < 0.1 else 2
            axes.plot(grid, curve, style, color=color, lw=width, label=title)
        axes.set(xlabel="error (ml)", title=f"bandwidth {bandwidth} ml")
        axes.set_ylim(0, None if bandwidth < 100 else 1.1)
    plots[0].set_ylabel("embedding")
    plots[2].legend(loc="lower center")
    save(figure, "kernel_mean_embedding_advanced")


def draw_trimmed_mean(example: Example) -> None:
    """Show both samples and the effect of the proportion."""
    readings, costs = example["readings"], example["costs"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8))
    left.hist(readings, np.arange(0, 211, 5), color=BLUE)
    left.set(xlabel="temperature (°C)", ylabel="readings", title="Readings")
    right.hist(costs, np.arange(0, 10.1, 0.25), color=LIGHT)
    right.axvline(np.mean(costs), color=GRAY, linestyle="--", label="mean")
    right.axvline(trimmed_mean(costs, 0.1), color=ORANGE, label="trimmed mean, 0.1")
    right.set(xlabel="cost (up to 10 shown)", ylabel="repairs", title="Costs")
    right.legend()
    save(figure, "trimmed_mean_data")

    figure, axes = plt.subplots(figsize=(7, 3.8))
    proportions = np.arange(0, 0.5, 0.005)
    axes.plot(proportions, [trimmed_mean(readings, float(p)) for p in proportions], color=BLUE)
    axes.plot(
        example["proportions"], example["results"], "o", color=ORANGE, label="printed results"
    )
    axes.axvline(0.05, color=GRAY, linestyle="--", label="share of the errors")
    axes.set(xlabel="proportion", ylabel="trimmed mean (°C)")
    axes.legend()
    save(figure, "trimmed_mean_advanced")


def draw_rolling_deviation(example: Example) -> None:
    """Show the series, its spikes, and the estimated noise level."""
    series, spikes = example["series"], example["spikes"]
    figure, axes = plt.subplots(figsize=(9, 3.6))
    axes.plot(series, color=BLUE, linewidth=0.7)
    axes.plot(spikes, series[spikes], "o", color=ORANGE, label="spikes")
    axes.set(xlabel="time", ylabel="vibration")
    axes.legend(loc="upper left")
    save(figure, "rolling_median_absolute_deviation_data")

    figure, axes = plt.subplots(figsize=(9, 3.8))
    for window, color, width in ((5, LIGHT, 0.8), (51, ORANGE, 2), (301, BLUE, 2)):
        scale = example["scales"][window]
        times = np.arange(len(scale)) + (window - 1) // 2
        axes.plot(times, scale, color=color, linewidth=width, label=f"window {window}")
    axes.plot(example["noise"], "--", color="black", label="true level")
    axes.set(xlabel="time", ylabel="noise level")
    axes.legend(loc="upper left")
    save(figure, "rolling_median_absolute_deviation_advanced")


def draw_trips(axes: plt.Axes, example: Example) -> None:
    """Draw the simulated trips."""
    axes.plot(example["traffic"], example["delay"], ".", color=LIGHT, markersize=3)
    axes.set(xlabel="traffic", ylabel="delay (minutes)")


def draw_conditional_distribution(example: Example) -> None:
    """Show two neighborhoods and the estimates for many radii."""
    figure, axes = plt.subplots(figsize=(8, 4))
    draw_trips(axes, example)
    for place, limit in ((0.5, 1), (1, 2)):
        axes.axvspan(place - 0.05, place + 0.05, color=GRAY, alpha=0.2)
        axes.hlines(limit, place - 0.05, place + 0.05, color=ORANGE, linewidth=2)
    save(figure, "conditional_distribution_data")

    x, y = np.array(example["traffic"]), np.array(example["delay"])
    radii = np.geomspace(0.005, 1, 80)
    figure, plots = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    cases = (("Middle of the data", 0.5, 1, 0.894), ("End of the data", 1, 2, 0.350))
    for axes, (title, place, limit, true) in zip(plots, cases, strict=True):
        shares = np.array(
            [conditional_distribution(x, y, place, limit, radius=float(r)) for r in radii]
        )
        counts = np.array([np.sum(np.abs(x - place) <= r) for r in radii])
        noise = np.sqrt(shares * (1 - shares) / counts)
        axes.fill_between(radii, shares - noise, shares + noise, color=GRAY, alpha=0.2)
        axes.plot(radii, shares, color=BLUE)
        axes.axhline(true, color=ORANGE, linestyle="--", label="true value")
        axes.set(xscale="log", xlabel="radius", title=title)
    plots[0].set_ylabel("estimated share")
    plots[1].legend(loc="upper left")
    save(figure, "conditional_distribution_advanced")


def draw_conditional_quantile(example: Example) -> None:
    """Compare the local quantile with a line, and show the error of each radius."""
    figure, axes = plt.subplots(figsize=(8, 4.2))
    draw_trips(axes, example)
    places = np.linspace(0, 1, 201)
    local = conditional_quantile(example["traffic"], example["delay"], places, 0.9, radius=0.05)
    line = example["line"]
    true = 10 * (places - 0.5) ** 2 + (0.3 + places) * 1.2816
    axes.plot(places, local, color=ORANGE, label="radius 0.05")
    axes.plot(places, true, "--", color="black", label="true quantile")
    axes.plot(places, line.intercept + line.coefficients[0] * places, color=BLUE, label="line")
    axes.legend(loc="upper center")
    save(figure, "conditional_quantile_data")

    figure, axes = plt.subplots(figsize=(7, 4))
    errors = np.array(list(example["errors"].values()))
    axes.plot(example["radii"], errors[:, 0], "o-", color=BLUE, label="middle of the data")
    axes.plot(example["radii"], errors[:, 1], "s--", color=ORANGE, label="end of the data")
    axes.set(xscale="log", yscale="log", xlabel="radius", ylabel="typical error (minutes)")
    axes.set_xticks(example["radii"], [str(r) for r in example["radii"]])
    axes.set_yticks([0.1, 0.2, 0.5, 1], ["0.1", "0.2", "0.5", "1"])
    axes.minorticks_off()
    axes.legend()
    save(figure, "conditional_quantile_advanced")


def draw_cross_correlation(example: Example) -> None:
    """Show the matrix, a relation on a line, and one on a curve."""
    figure, axes = plt.subplots(figsize=(5, 3.6))
    correlations = example["correlations"]
    image = axes.imshow(correlations, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    for (row, column), value in np.ndenumerate(correlations):
        color = "white" if abs(value) > 0.6 else "black"
        axes.text(column, row, f"{value:.2f}", ha="center", va="center", color=color)
    axes.set_xticks([0, 1], ["thickness", "defects"])
    axes.set_yticks([0, 1, 2], example["names"])
    axes.grid(False)
    figure.colorbar(image, label="correlation")
    save(figure, "cross_correlation_matrix_advanced")

    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 3.8))
    settings = example["settings"]
    left.plot(settings[:, 0], example["thickness"], ".", color=BLUE)
    left.set(xlabel="temperature", ylabel="thickness", title="Correlation 0.91")
    right.plot(settings[:, 1], example["defects"], ".", color=ORANGE)
    right.set(xlabel="pressure", ylabel="defects", title="Correlation 0.01")
    save(figure, "cross_correlation_matrix_data")


def draw_lagged_correlation(example: Example) -> None:
    """Show two independent series and their correlations before and after preparation."""
    figure, axes = plt.subplots(figsize=(9, 3.4))
    for values, color, name in zip(
        example["sensors"].T, (BLUE, ORANGE), ("sensor 1", "sensor 2"), strict=True
    ):
        axes.plot(values, color=color, linewidth=0.9, label=name)
    axes.set(xlabel="time", ylabel="value")
    axes.legend(loc="lower right", bbox_to_anchor=(1, 1), ncols=2)
    save(figure, "lagged_correlation_matrix_data")

    figure, plots = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    results = (("Sensors", example["before"]), ("Residuals", example["after"]))
    for axes, (title, values) in zip(plots, results, strict=True):
        beyond = np.abs(values) > example["limit"]
        colors = np.where(beyond, ORANGE, BLUE)
        axes.bar(list(example["lags"]), values, 0.7, color=colors)
        for limit in (-example["limit"], example["limit"]):
            axes.axhline(limit, color=GRAY, linestyle="--")
        axes.set(xlabel="lag", title=title)
    plots[0].set_ylabel("correlation")
    save(figure, "lagged_correlation_matrix_advanced")


def draw_hotelling(example: Example) -> None:
    """Show the sample with all accepted targets, and the share of alarms."""
    figure, axes = plt.subplots(figsize=(7, 4.4))
    parts = example["parts"]
    count = len(parts)
    limit = 2 * (count - 1) / (count - 2) * example["f"].isf(0.05, 2, count - 2)
    angles = np.linspace(0, 2 * math.pi, 200)
    root = np.linalg.cholesky(covariance_matrix(parts)) * (limit / count) ** 0.5
    mean = parts.mean(axis=0)
    ellipse = mean[:, np.newaxis] + root @ [np.cos(angles), np.sin(angles)]
    axes.plot(*parts.T, "o", color=BLUE, alpha=0.6, label="parts")
    axes.plot(*mean, "+", color="black", markersize=12, label="mean")
    axes.plot(*ellipse, color=GRAY, label="p-value 5%")
    axes.plot(*example["target"], "X", color=ORANGE, markersize=10, label="target")
    axes.set(xlabel="length (mm)", ylabel="weight (kg)")
    axes.legend()
    save(figure, "hotelling_t_squared_data")

    figure, axes = plt.subplots(figsize=(7, 3.8))
    rates = np.array(list(example["rates"].values()))
    places = np.arange(len(rates))
    axes.bar(places - 0.2, rates[:, 0], 0.4, color=ORANGE, label="T-squared")
    axes.bar(places + 0.2, rates[:, 1], 0.4, color=BLUE, hatch="//", label="each quantity alone")
    axes.set_xticks(places, list(example["rates"]))
    axes.set(ylabel="share of samples with an alarm", ylim=(0, 1))
    axes.legend()
    save(figure, "hotelling_t_squared_advanced")


def draw_tables(tables: dict[str, np.ndarray], limit: float, name: str) -> None:
    """Show tables of the same shape with common colors."""
    figure, plots = plt.subplots(1, len(tables), figsize=(3.2 * len(tables) + 1, 4))
    for axes, (title, table) in zip(plots, tables.items(), strict=True):
        image = axes.imshow(
            table, cmap="RdBu_r", vmin=-limit, vmax=limit, aspect="auto", interpolation="none"
        )
        axes.set(title=title, xlabel="column")
        axes.grid(False)
        figure.colorbar(image, ax=axes)
    plots[0].set_ylabel("row")
    save(figure, name)


def draw_low_rank(example: Example) -> None:
    """Show the tables and both errors of the approximations."""
    tables = {"true values": example["signal"], "data": example["data"]}
    tables["approximation of rank 3"] = example["estimates"][3]
    draw_tables(tables, 3, "low_rank_approximation_data")

    figure, axes = plt.subplots(figsize=(6.4, 3.8))
    axes.plot(example["ranks"], example["to_data"], "o--", color=GRAY, label="to the data")
    axes.plot(example["ranks"], example["to_signal"], "o-", color=BLUE, label="to the signal")
    axes.set(xlabel="rank", ylabel="typical error", ylim=(0, None))
    axes.legend()
    save(figure, "low_rank_approximation_advanced")


def draw_threshold(example: Example) -> None:
    """Show two tables, and the singular values of three tables with the threshold."""
    tables = {name: example["tables"][name] for name in ("equal errors", "unequal errors")}
    draw_tables(tables, 20, "optimal_singular_value_threshold_data")

    figure, plots = plt.subplots(1, 3, figsize=(10, 3.6))
    for axes, (name, table) in zip(plots, example["tables"].items(), strict=True):
        sizes = example["singular_value_decomposition"](table).singular_values
        limit = example["optimal_singular_value_threshold"](table)
        kept = sizes >= limit
        order = np.arange(1, len(sizes) + 1)
        axes.plot(order[~kept], sizes[~kept], ".", color=BLUE)
        axes.plot(order[kept], sizes[kept], "o", color=ORANGE)
        axes.axhline(limit, color=GRAY, linestyle="--")
        axes.set(title=name, xlabel="number", ylim=(0, None))
    plots[0].set_ylabel("singular value")
    save(figure, "optimal_singular_value_threshold_advanced")


def draw_shrinkage(example: Example) -> None:
    """Show singular values of one table of each size, and the errors of all estimates."""
    figure, plots = plt.subplots(1, 2, figsize=(9, 3.8))
    decompose = example["singular_value_decomposition"]
    generator = np.random.default_rng(1)
    for axes, (case, (shape, strengths)) in zip(plots, example["cases"].items(), strict=True):
        _, data, _ = example["compare"](shape, strengths, generator)
        sizes = decompose(data).singular_values
        axes.plot(np.arange(1, len(sizes) + 1), sizes, "o", color=ORANGE, label="data")
        count = np.arange(1, len(strengths) + 1)
        axes.plot(count, strengths, "s", color=BLUE, label="signal")
        axes.set(title=case, xlabel="number", ylabel="singular value", ylim=(0, None))
        axes.xaxis.get_major_locator().set_params(integer=True)
        axes.legend()
    save(figure, "singular_value_shrinkage_data")

    figure, axes = plt.subplots(figsize=(7, 3.8))
    colors = ("#cccccc", LIGHT, ORANGE, BLUE)
    for index, (name, color) in enumerate(zip(example["names"], colors, strict=True)):
        heights = [errors[index] for errors in example["typical"].values()]
        bars = axes.bar(np.arange(2) + 0.2 * index - 0.3, heights, 0.2, color=color, label=name)
        axes.bar_label(bars, fmt="%.2f")
    axes.set_xticks([0, 1], [f"{case} values" for case in example["typical"]])
    axes.set(ylabel="typical error", ylim=(0, 1.35))
    axes.legend(loc="lower right", bbox_to_anchor=(1, 1), ncols=4)
    save(figure, "singular_value_shrinkage_advanced")


def draw_robust(example: Example) -> None:
    """Show both tables, and one sensor of each with its corrected values."""
    tables = {"scattered errors": example["table"], "broken sensor": example["broken"]}
    draw_tables(tables, 15, "robust_principal_component_analysis_data")

    figure, plots = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    cases = (("scattered errors", example["table"], example["result"]),
             ("broken sensor", example["broken"], example["second"]))  # fmt: skip
    for axes, (title, table, result) in zip(plots, cases, strict=True):
        axes.plot(table[:, 5], ".", color=ORANGE, label="data")
        axes.plot(example["true"][:, 5], color=GRAY, linewidth=3, alpha=0.5, label="truth")
        axes.plot(result.low_rank[:, 5], color=BLUE, linewidth=1, label="robust part")
        axes.set(title=title, xlabel="day")
    plots[0].set_ylabel("sensor 6")
    plots[1].legend(loc="center right", bbox_to_anchor=(1, 0.3))
    save(figure, "robust_principal_component_analysis_advanced")


def draw_nonnegative(example: Example) -> None:
    """Show some spectra, and the components of both series for three seeds."""
    figure, plots = plt.subplots(1, 2, figsize=(9, 3.6))
    for axes, (name, table) in zip(plots, example["tables"].items(), strict=True):
        axes.plot(table[:10].T, linewidth=1)
        axes.set(title=name, xlabel="wavelength", ylabel="absorbed light")
    save(figure, "nonnegative_matrix_factorization_data")

    figure, plots = plt.subplots(2, 3, figsize=(10, 5.4), sharex=True, sharey=True)
    for row, (name, runs) in zip(plots, example["found"].items(), strict=True):
        for number, (axes, spectrum) in enumerate(
            zip(row, example["spectra"], strict=True), start=1
        ):
            axes.plot(spectrum, color="black", linewidth=3, alpha=0.6, label="truth")
            for seed, (components, color) in enumerate(
                zip(runs, (BLUE, ORANGE, "#2a7f3f"), strict=True)
            ):
                best = components[:, (spectrum @ components).argmax()]
                axes.plot(best, color=color, linewidth=1.2, label=f"seed {seed}")
            axes.set_title(f"substance {number}, {name}", fontsize=10)
    plots[0, 0].legend(fontsize=8)
    for axes in plots[1]:
        axes.set_xlabel("wavelength")
    save(figure, "nonnegative_matrix_factorization_advanced")


def draw_isotonic(example: Example) -> None:
    """Show the patients with the fit, and the typical errors."""
    doses = example["doses"]
    figure, axes = plt.subplots(figsize=(7, 4))
    places = np.linspace(0, 10, 200)
    axes.plot(example["dose"], example["effect"], ".", color=GRAY, alpha=0.6, label="patients")
    axes.plot(places, 1 - np.exp(-places / 2), "--", color="black", label="true effect")
    axes.plot(doses, example["means"], "o", color=BLUE, label="means")
    axes.plot(doses, example["fitted"], "s", color=ORANGE, label="fitted", fillstyle="none")
    axes.set(xlabel="dose (mg)", ylabel="effect")
    axes.legend(loc="lower right")
    save(figure, "isotonic_regression_data")

    figure, axes = plt.subplots(figsize=(7, 3.6))
    order = np.arange(len(doses))
    for shift, color, name, values in zip(
        (-0.2, 0.2), (BLUE, ORANGE), ("means", "fitted"), example["errors"], strict=True
    ):
        axes.bar(order + shift, values, 0.4, color=color, label=name)
    axes.set_xticks(order, [str(dose) for dose in doses])
    axes.set(xlabel="dose (mg)", ylabel="typical error")
    axes.legend(loc="upper left")
    save(figure, "isotonic_regression_advanced")


def draw_convex(example: Example) -> None:
    """Show the costs with the fit, and the sizes found in repetitions."""
    size = example["size"]
    figure, axes = plt.subplots(figsize=(7, 4))
    axes.plot(size, example["cost"], "o", color=LIGHT, label="measured")
    axes.plot(size, example["true"], "--", color="black", label="true cost")
    axes.plot(size, example["fitted"], color=ORANGE, label="fit")
    axes.set(xlabel="batch size (hundreds of pieces)", ylabel="cost per piece")
    axes.legend()
    save(figure, "convex_regression_data")

    figure, plots = plt.subplots(2, 1, figsize=(7, 4.4), sharex=True, sharey=True)
    for axes, (name, color) in zip(plots, (("data", BLUE), ("fitted", ORANGE)), strict=True):
        axes.hist(example["found"][name], bins=np.arange(1.5, 7.6, 0.25), color=color)
        axes.axvline((4 / 0.3) ** 0.5, color="black", linestyle="--")
        axes.set(title=name, ylabel="repetitions")
    axes.set_xlabel("size with the smallest value (hundreds of pieces)")
    save(figure, "convex_regression_advanced")


def draw_selection(example: Example) -> None:
    """Show the flow with the chosen windows, and the errors of thresholds."""
    time = example["time"]
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(9, 5), sharex=True, height_ratios=(2.2, 1))
    top.plot(time, example["flow"], ".", color=GRAY, alpha=0.5, label="measured")
    top.plot(time, example["smooth"], color=ORANGE, label="estimate")
    top.plot(time, example["true"], "--", color="black", label="true")
    top.set_ylabel("flow")
    top.legend(loc="upper left")
    neighbors = example["neighbors"]
    bottom.step(time, neighbors[example["selected"]], where="mid", color=BLUE)
    bottom.set_yscale("log", base=2)
    bottom.set_yticks(neighbors, [str(k) for k in neighbors])
    bottom.set(xlabel="time", ylabel="neighbors")
    save(figure, "lepski_selection_data")

    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.plot(example["thresholds"], np.sqrt(example["adaptive"]), "o-", color=ORANGE)
    axes.axhline(
        np.sqrt(example["fixed"].min()), color=BLUE, linestyle="--", label="best fixed window"
    )
    axes.set(xlabel="threshold", ylabel="typical error", ylim=(0, None))
    axes.legend(loc="lower right")
    save(figure, "lepski_selection_advanced")


def draw_bandwidth(example: Example) -> None:
    """Show curves for two bandwidths, and both kinds of errors."""
    x, y, smooth = example["x"], example["y"], example["smooth"]
    bandwidths = example["bandwidths"]
    places = np.linspace(x[0], x[-1], 300)
    figure, axes = plt.subplots(figsize=(8, 4.2))
    axes.plot(x, y, "o", color=LIGHT, label="measured")
    axes.plot(places, np.sin(6 * places), "--", color="black", label="true curve")
    selected = example["result"].bandwidth
    axes.plot(places, smooth(x, y, places, selected), color=ORANGE, label="bandwidth 0.10")
    axes.plot(places, smooth(x, y, places, bandwidths[7]), color=GRAY, label="bandwidth 0.52")
    axes.set(xlabel="x", ylabel="y")
    axes.legend(loc="lower left")
    save(figure, "local_polynomial_bandwidth_data")

    figure, axes = plt.subplots(figsize=(7, 3.8))
    errors = example["result"].prediction_errors
    axes.plot(bandwidths, errors, "o-", color=ORANGE, label="prediction error")
    axes.plot(bandwidths, example["true_errors"], "s--", color=BLUE, label="true error")
    axes.axvline(selected, color=GRAY, linestyle=":")
    axes.set(xscale="log", xlabel="bandwidth", ylabel="error", ylim=(0, None))
    axes.set_xticks([0.05, 0.1, 0.2, 0.5, 1, 2], ["0.05", "0.1", "0.2", "0.5", "1", "2"])
    axes.minorticks_off()
    axes.legend()
    save(figure, "local_polynomial_bandwidth_advanced")


FIGURES: dict[str, Callable[[Example], None]] = {
    "arithmetic_mean": draw_mean,
    "quantile": draw_quantile,
    "interquartile_range": draw_interquartile_range,
    "median_absolute_deviation": draw_median_absolute_deviation,
    "trimmed_mean": draw_trimmed_mean,
    "rolling_median_absolute_deviation": draw_rolling_deviation,
    "zscore": draw_zscore,
    "covariance_matrix": draw_covariance,
    "correlation_matrix": draw_correlation,
    "singular_value_decomposition": draw_decomposition,
    "principal_component_analysis": draw_components,
    "cumulant": draw_cumulant,
    "expectile": draw_expectile,
    "skewness": draw_skewness,
    "kurtosis": draw_kurtosis,
    "higher_normalized_cumulants": draw_higher_cumulants,
    "moment_cumulant_conversion": draw_conversion,
    "kernel_density": draw_density,
    "energy_distance": draw_energy,
    "kolmogorov_smirnov_distance": draw_kolmogorov_smirnov,
    "cramer_distance": draw_cramer,
    "levy_distance": draw_levy,
    "cramer_von_mises_criterion": draw_cramer_von_mises,
    "anderson_darling_criterion": draw_anderson_darling,
    "empirical_characteristic_function": draw_characteristic_function,
    "kernel_mean_embedding": draw_embedding,
    "distance_correlation": draw_distance_correlation,
    "distance_correlation_matrix": draw_distance_correlation_matrix,
    "quantile_regression": draw_quantile_regression,
    "conditional_distribution": draw_conditional_distribution,
    "conditional_quantile": draw_conditional_quantile,
    "cross_correlation_matrix": draw_cross_correlation,
    "lagged_correlation_matrix": draw_lagged_correlation,
    "hotelling_t_squared": draw_hotelling,
    "low_rank_approximation": draw_low_rank,
    "optimal_singular_value_threshold": draw_threshold,
    "singular_value_shrinkage": draw_shrinkage,
    "robust_principal_component_analysis": draw_robust,
    "nonnegative_matrix_factorization": draw_nonnegative,
    "isotonic_regression": draw_isotonic,
    "convex_regression": draw_convex,
    "lepski_selection": draw_selection,
    "local_polynomial_bandwidth": draw_bandwidth,
}


if __name__ == "__main__":
    # Without arguments, draw the figures of all pages.
    for page in sys.argv[1:] or FIGURES:
        FIGURES[page](run_example(page))
