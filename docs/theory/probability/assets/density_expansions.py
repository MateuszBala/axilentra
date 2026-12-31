"""Generate the figures of the pages on expansions of densities.

The figures of the advanced examples are drawn from the variables of the code on their page, so
both always use the same data. Run from the repository root:

    uv run --with matplotlib python docs/theory/probability/assets/density_expansions.py
"""

import contextlib
import io
import math
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.probability import (
    edgeworth_expansion,
    gauss_hermite_series,
    gram_charlier_expansion,
)
from axilentra.statistics import moment_cumulant_conversion

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
LIGHT = "#9bbfdd"
EXACT = {"color": "#bbbbbb", "linewidth": 5, "label": "exact"}
REPAIR = [4, 4, 8, 24]
Example = dict[str, Any]
Expansion = Callable[..., np.ndarray]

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


def bell(z: np.ndarray) -> np.ndarray:
    """Compute the standard normal density."""
    return np.exp(-np.square(z) / 2) / math.sqrt(2 * math.pi)


def waiting_density(count: int, x: np.ndarray) -> np.ndarray:
    """Compute the density of the sum of exponential times with the mean 1."""
    inside = np.maximum(x, 1e-300)
    logarithm = (count - 1) * np.log(inside) - inside - math.lgamma(count)
    return np.where(x > 0, np.exp(logarithm), 0)


def waiting_error(expansion: Expansion, count: int, orders: int) -> float:
    """Compute the largest error for a sum of exponential times, times the deviation."""
    root = math.sqrt(count)
    # With many cumulants, the largest error can lie far outside the bulk of the distribution.
    x = np.linspace(count - 15 * root, count + 20 * root, 7001)
    cumulants = [count * math.factorial(order - 1) for order in range(1, orders + 1)]
    return np.abs(expansion(x, cumulants) - waiting_density(count, x)).max() * root


def uniform_error(expansion: Expansion, orders: int) -> float:
    """Compute the largest error for four equally likely quantities, times the deviation."""
    x = np.linspace(-6, 10, 6401)
    pieces = [(-1) ** j * math.comb(4, j) * np.maximum(x - j, 0) ** 3 for j in range(5)]
    exact = np.where((x > 0) & (x < 4), sum(pieces) / 6, 0)
    numbers = np.arange(1, orders + 1)
    # Moments around the center avoid the loss of digits.
    central = np.where(numbers % 2 == 0, 0.5**numbers / (numbers + 1), 0)
    cumulants = 4 * moment_cumulant_conversion(central, "cumulants")
    cumulants[0] = 2
    return np.abs(expansion(x, cumulants) - exact).max() * math.sqrt(1 / 3)


def draw_edgeworth_definition() -> None:
    """Show the first corrections and the error for several numbers of cumulants."""
    z = np.linspace(-5, 5, 1001)
    third, fourth = z**3 - 3 * z, z**4 - 6 * z**2 + 3
    sixth = z**6 - 15 * z**4 + 45 * z**2 - 15
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    left.plot(z, bell(z) * third / 6, color=BLUE, label=r"skewness, $He_3 / 6$")
    left.plot(z, bell(z) * fourth / 24, "--", color=ORANGE, label=r"kurtosis, $He_4 / 24$")
    left.plot(z, bell(z) * sixth / 72, ":", color=GRAY, label=r"squared skewness, $He_6 / 72$")
    left.set(xlabel="z (standard deviations)", ylabel="change of the density", title="Corrections")
    left.set_ylim(-0.12, 0.13)
    left.legend(fontsize="small")
    orders = range(2, 20)
    for count, color, style in ((4, ORANGE, "o--"), (16, BLUE, "s-")):
        errors = [waiting_error(edgeworth_expansion, count, order) for order in orders]
        right.plot(orders, errors, style, color=color, markersize=4, label=f"{count} waiting times")
    right.set_yscale("log")
    right.set(xlabel="number of cumulants K", ylabel="largest error", title="Error of the result")
    right.set_xticks(range(2, 20, 2))
    right.legend()
    save(figure, "edgeworth_expansion_definition")


def draw_cumulant_example(
    expansion: Expansion, points: list[float], label: str, unit: str, name: str
) -> None:
    """Show four cumulants, the density from an expansion, and the exact one."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8), width_ratios=(1, 1.7))
    left.bar_label(left.bar(range(1, 5), REPAIR, color=BLUE), fmt="%g")
    left.margins(y=0.15)
    left.set(xlabel="order", ylabel="cumulant", title="Data", xticks=range(1, 5))
    x = np.linspace(-4, 14, 901)
    right.plot(x, waiting_density(4, x), **EXACT)
    right.plot(x, expansion(x, REPAIR[:2]), ":", color=GRAY, label="normal")
    right.plot(x, expansion(x, REPAIR), "--", color=BLUE, label=label)
    right.plot(points, expansion(points, REPAIR), "o", color=ORANGE, label="calculated points")
    right.axhline(0, color="black", linewidth=0.8)
    right.set(xlabel=f"time ({unit})", ylabel=f"density (1/{unit[:-1]})", title="Densities")
    right.legend(fontsize="small")
    save(figure, name)


def draw_edgeworth_advanced(example: Example) -> None:
    """Show the steps, the cumulants, the densities, and the share of late batches."""
    time, curves, exact = example["time"], example["curves"], example["exact"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.7))
    x = np.linspace(0, 20, 401)
    left.plot(x, np.exp(-x / 3) / 3, color=BLUE, label="exponential, mean 3")
    left.plot(x, np.exp(-x / 5) / 5, "--", color=ORANGE, label="exponential, mean 5")
    left.plot([0, 0, 12, 12, 20], [0, 1 / 12, 1 / 12, 0, 0], ":", color=GRAY, label="transport")
    left.set(xlabel="time of one step (minutes)", ylabel="density (1/minute)", title="Steps")
    left.legend(fontsize="small")
    orders = example["orders"][2:8]
    normalized = example["cumulants"][2:8] / example["deviation"] ** orders
    right.bar_label(right.bar(orders, normalized, color=BLUE), fmt="%.2f")
    right.margins(y=0.12)
    right.set(xlabel="order", ylabel="normalized cumulant", title="Total of nine steps")
    save(figure, "edgeworth_expansion_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4.1))
    limits = np.linspace(60, 110, 101)
    styles = {2: (GRAY, ":", "normal"), 4: (ORANGE, "--", "4 cumulants")}
    styles[example["chosen"]] = (BLUE, "-", f"{example['chosen']} cumulants")
    left.plot(time, exact, **EXACT)
    right.plot(limits, [example["late"](exact, limit) for limit in limits], **EXACT)
    for count, (color, style, label) in styles.items():
        left.plot(time, curves[count], style, color=color, label=label)
        shares = [example["late"](curves[count], limit) for limit in limits]
        right.plot(limits, shares, style, color=color, label=label)
    left.set(xlim=(0, 100), xlabel="total time (minutes)", ylabel="density (1/minute)")
    left.set_title("Densities")
    left.legend(fontsize="small")
    right.set_yscale("log")
    right.set(xlabel="limit (minutes)", ylabel="share of later batches", title="Late batches")
    right.set_ylim(1e-6, 0.2)
    right.legend(fontsize="small")
    save(figure, "edgeworth_expansion_advanced")


def draw_gram_charlier_definition() -> None:
    """Show for which skewness and kurtosis the curve is never negative."""
    z = np.concatenate([np.geomspace(math.sqrt(3), 200, 2000), [np.inf]])
    with np.errstate(invalid="ignore"):
        divisor = z**6 - 3 * z**4 + 9 * z**2 + 9
        skewness = np.nan_to_num(24 * (z**3 - 3 * z) / divisor)
        kurtosis = np.nan_to_num(72 * (z**2 - 1) / divisor)
    figure, axes = plt.subplots(figsize=(6.4, 4.6))
    axes.fill_betweenx(kurtosis, -skewness, skewness, color=LIGHT, alpha=0.6)
    axes.plot(skewness, kurtosis, color=BLUE)
    axes.plot(-skewness, kurtosis, color=BLUE)
    axes.text(0, 2.4, "never negative", ha="center")
    line = np.linspace(0, 1.3, 100)
    axes.plot(line, 1.5 * line**2, "--", color=ORANGE, label="sums of waiting times")
    axes.plot(0, 0, "o", color="black", label="normal distribution")
    axes.set(xlabel="skewness", ylabel="excess kurtosis", xlim=(-1.3, 1.3), ylim=(-1, 5))
    axes.set_title("Allowed values for four cumulants")
    axes.legend(loc="lower left", fontsize="small")
    save(figure, "gram_charlier_expansion_definition")


def draw_gram_charlier_terms() -> None:
    """Compare the errors of both expansions for two sums."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    styles = (
        (edgeworth_expansion, ORANGE, "o--", "Edgeworth"),
        (gram_charlier_expansion, BLUE, "s-", "Gram–Charlier"),
    )
    for expansion, color, style, label in styles:
        orders = range(2, 21)
        errors = [waiting_error(expansion, 16, order) for order in orders]
        left.plot(orders, errors, style, color=color, markersize=4, label=label)
        # The odd cumulants of the symmetric sum are 0 and change nothing.
        orders = range(2, 27, 2)
        errors = [uniform_error(expansion, order) for order in orders]
        right.plot(orders, errors, style, color=color, markersize=4, label=label)
    left.set_title("Sum of 16 waiting times")
    right.set_title("Sum of 4 equally likely quantities")
    for axes in (left, right):
        axes.set_yscale("log")
        axes.set(xlabel="number of cumulants K", ylabel="largest error")
        axes.legend(fontsize="small")
    left.set_xticks(range(2, 21, 3))
    right.set_xticks(range(2, 27, 4))
    save(figure, "gram_charlier_expansion_terms")


def draw_gram_charlier_advanced(example: Example) -> None:
    """Show the deviations of the bags and the curves from their cumulants."""
    lines, z = example["lines"], example["z"]
    bins = np.arange(-8, 8.01, 0.25)
    scores = {name: (grams - grams.mean()) / grams.std() for name, grams in lines.items()}
    figure, places = plt.subplots(1, 4, figsize=(11, 3.2), sharey=True)
    for axes, (name, values) in zip(places, scores.items(), strict=True):
        axes.hist(values, bins, color=BLUE)
        axes.axvline(2.5, color=ORANGE, linestyle="--")
        axes.set(xlabel="standard deviations", title=name.capitalize(), xlim=(-6, 8))
    places[0].set_ylabel("bags")
    save(figure, "gram_charlier_expansion_data")

    figure, places = plt.subplots(2, 2, figsize=(10, 6.4))
    for axes, (name, values) in zip(places.flat, scores.items(), strict=True):
        axes.hist(values, bins, density=True, color=LIGHT, alpha=0.7, label="measured")
        four, six = example["curves"][name, 4], example["curves"][name, 6]
        axes.plot(z, four, color=BLUE, label="4 cumulants")
        axes.plot(z, six, "--", color=ORANGE, label="6 cumulants")
        axes.fill_between(z, six, 0, where=six < 0, color=ORANGE, alpha=0.4)
        axes.axhline(0, color="black", linewidth=0.8)
        axes.set(xlabel="standard deviations", ylabel="density", title=name.capitalize())
        axes.set_xlim(-6, 6)
    places[0, 0].legend(fontsize="small")
    save(figure, "gram_charlier_expansion_advanced")


def draw_gauss_hermite_definition() -> None:
    """Show the first Hermite functions and the error for samples of several sizes."""
    z = np.linspace(-5, 5, 1001)
    waves = [math.pi**-0.25 * np.exp(-(z**2) / 2)]
    waves.append(math.sqrt(2) * z * waves[0])
    for degree in (2, 3):
        factor = math.sqrt((degree - 1) / degree)
        waves.append(math.sqrt(2 / degree) * z * waves[-1] - factor * waves[-2])
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    colors, styles = (BLUE, ORANGE, GRAY, LIGHT), ("-", "--", ":", "-.")
    for degree, (wave, color, style) in enumerate(zip(waves, colors, styles, strict=True)):
        left.plot(z, wave, style, color=color, label=f"degree {degree}")
    left.set(xlabel="z (standard deviations)", ylabel="value", title="Hermite functions")
    left.set_ylim(-0.75, 1.15)
    left.legend(fontsize="small", ncols=2)
    generator = np.random.default_rng(0)
    points = np.linspace(-26, 34, 1201)
    degrees = [0, 1, 2, 3, 4, 6, 8, 10, 12, 16, 20, 25, 30, 35, 40]
    for size, repeats, color, style in (
        (100, 50, GRAY, "^:"),
        (1000, 50, ORANGE, "o--"),
        (100_000, 5, BLUE, "s-"),
    ):
        errors = np.zeros(len(degrees))
        for _ in range(repeats):
            sample = generator.gamma(4, 1, size)
            curves = [gauss_hermite_series(sample, points, degree) for degree in degrees]
            errors += np.abs(curves - waiting_density(4, points)).max(axis=1) * 2 / repeats
        right.plot(degrees, errors, style, color=color, markersize=4, label=f"{size:,} values")
        print(size, dict(zip(degrees, errors.round(3).tolist(), strict=True)))
    right.set_yscale("log")
    right.set(xlabel="degree", ylabel="mean largest error", title="Error for samples")
    right.legend(fontsize="small", loc="center right", bbox_to_anchor=(1, 0.36))
    save(figure, "gauss_hermite_series_definition")


def draw_gauss_hermite_example() -> None:
    """Show the series of the degrees 0 and 2 for four parcels."""
    minutes = [4, 4, 6, 6]
    x = np.linspace(1, 9, 801)
    figure, axes = plt.subplots(figsize=(7, 3.9))
    for degree, color, style in ((0, ORANGE, "--"), (2, BLUE, "-")):
        axes.plot(
            x,
            gauss_hermite_series(minutes, x, degree),
            style,
            color=color,
            label=f"degree {degree}",
        )
        axes.plot([5, 6], gauss_hermite_series(minutes, [5, 6], degree), "o", color=color)
    axes.plot([3.95, 4.05, 5.95, 6.05], [0] * 4, "|", color="black", markersize=16, label="parcels")
    axes.axhline(0, color="black", linewidth=0.8)
    axes.set(xlabel="packing time (minutes)", ylabel="density (1/minute)", title="Packing time")
    axes.legend(fontsize="small")
    save(figure, "gauss_hermite_series_example")


def draw_gauss_hermite_advanced(example: Example) -> None:
    """Show the waiting times, the scores, and several series."""
    minutes, grid, best = example["minutes"], example["grid"], example["best"]
    figure, axes = plt.subplots(figsize=(8, 3.7))
    axes.hist(minutes, np.arange(30, 111, 3), color=BLUE)
    axes.plot(minutes, np.full(len(minutes), -2.0), "|", color=GRAY, alpha=0.5)
    axes.set(xlabel="waiting time (minutes)", ylabel="eruptions", title="Data")
    save(figure, "gauss_hermite_series_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4), width_ratios=(1, 1.5))
    scores = example["scores"]
    left.plot(example["degrees"], scores, "o-", color=BLUE, markersize=4)
    left.plot(best, scores[best], "D", color=ORANGE, markersize=9, label=f"lowest: {best}")
    left.set(xlabel="degree", ylabel="score", title="Score with left-out data")
    left.legend()
    right.plot(grid, example["exact"], **EXACT)
    for degree, color, style in ((4, GRAY, ":"), (best, BLUE, "-"), (40, ORANGE, "--")):
        curve = example["curves"][degree]
        right.plot(grid, curve, style, color=color, linewidth=1.5, label=f"degree {degree}")
    right.axhline(0, color="black", linewidth=0.8)
    right.set(xlim=(25, 110), xlabel="waiting time (minutes)", ylabel="density (1/minute)")
    right.set_title("Series")
    right.legend(fontsize="small", loc="upper left")
    save(figure, "gauss_hermite_series_advanced")


if __name__ == "__main__":
    draw_edgeworth_definition()
    draw_cumulant_example(
        edgeworth_expansion, [4, 6], "Edgeworth", "minutes", "edgeworth_expansion_example"
    )
    draw_edgeworth_advanced(run_example("edgeworth_expansion"))
    draw_gram_charlier_definition()
    draw_gram_charlier_terms()
    draw_cumulant_example(
        gram_charlier_expansion,
        [4, 6, -2],
        "Gram–Charlier",
        "hours",
        "gram_charlier_expansion_example",
    )
    draw_gram_charlier_advanced(run_example("gram_charlier_expansion"))
    draw_gauss_hermite_definition()
    draw_gauss_hermite_example()
    draw_gauss_hermite_advanced(run_example("gauss_hermite_series"))
