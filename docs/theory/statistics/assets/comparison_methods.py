"""Generate the figures of the pages that compare distributions or describe a sample.

Run from the repository root:

    uv run --with matplotlib python docs/theory/statistics/assets/comparison_methods.py
"""

import math
from pathlib import Path
from statistics import NormalDist

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.array_tools import compare_distribution_functions
from axilentra.statistics import (
    cramer_distance,
    empirical_characteristic_function,
    kernel_mean_embedding,
    kolmogorov_smirnov_distance,
    levy_distance,
)

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
CARRIER_A, CARRIER_B = np.array([1.0, 2.0, 4.0]), np.array([2.0, 3.0])

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update({"svg.hashsalt": "axilentra", "axes.grid": True, "grid.alpha": 0.3})


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / f"{name}.svg", metadata={"Date": None})
    plt.close(figure)


def share(values: np.ndarray, places: np.ndarray) -> np.ndarray:
    """Evaluate the empirical distribution function."""
    return np.searchsorted(np.sort(values), places, side="right") / len(values)


def draw_steps(
    axes: plt.Axes, values: np.ndarray, grid: np.ndarray, color: str, style: str, label: str
) -> None:
    """Draw an empirical distribution function."""
    axes.plot(grid, share(values, grid), style, color=color, label=label)


def draw_carriers(axes: plt.Axes) -> np.ndarray:
    """Draw both carriers of the simple examples."""
    grid = np.linspace(0, 5, 1001)
    draw_steps(axes, CARRIER_A, grid, BLUE, "-", "carrier A")
    draw_steps(axes, CARRIER_B, grid, ORANGE, "--", "carrier B")
    axes.set(xlabel="days", ylabel="share of delivered parcels")
    return grid


def draw_kolmogorov_smirnov() -> None:
    """Mark the largest gaps of two pairs of distributions and of the example."""
    grid = np.linspace(-5, 5, 1001)
    first = np.array([NormalDist().cdf(x) for x in grid])
    figure, both = plt.subplots(1, 2, figsize=(9.5, 3.8), sharey=True)
    pairs = (("Shift by 1", NormalDist(1, 1)), ("Three times the spread", NormalDist(0, 3)))
    for axes, (title, other) in zip(both, pairs, strict=True):
        second = np.array([other.cdf(x) for x in grid])
        gap = np.abs(first - second).max()
        axes.plot(grid, first, color=BLUE, label="F")
        axes.plot(grid, second, "--", color=ORANGE, label="G")
        for side in (grid <= 0.25, grid > 0.25):
            place = np.flatnonzero(side)[np.abs(first - second)[side].argmax()]
            if abs(first[place] - second[place]) > gap - 1e-3:
                axes.vlines(grid[place], *sorted((first[place], second[place])), GRAY, lw=3)
        axes.set(xlabel="value", title=f"{title}: distance {gap:.2f}")
        axes.legend(loc="upper left")
    both[0].set_ylabel("share")
    save(figure, "kolmogorov_smirnov_distance_definition")

    figure, axes = plt.subplots(figsize=(7, 4))
    draw_carriers(axes)
    axes.vlines([1.5, 3.5], [0, 2 / 3], [1 / 3, 1], GRAY, lw=3, label="gap of 1/3")
    axes.legend(loc="upper left")
    save(figure, "kolmogorov_smirnov_distance_example")


def draw_cramer() -> None:
    """Compare the growth of two distances, and show the example."""
    normal = np.array([NormalDist().inv_cdf((k + 0.5) / 1000) for k in range(1000)])
    shifts = np.linspace(0, 10, 41)
    figure, axes = plt.subplots(figsize=(7, 4))
    axes.plot(shifts, [cramer_distance(normal, normal + s) for s in shifts], color=BLUE)
    largest = [kolmogorov_smirnov_distance(normal, normal + s) for s in shifts]
    axes.plot(shifts, largest, "--", color=ORANGE)
    axes.annotate("Cramér", (7.5, 2.15), color=BLUE)
    axes.annotate("Kolmogorov–Smirnov", (6.5, 1.1), color=ORANGE)
    axes.set(xlabel="shift in standard deviations", ylabel="distance")
    save(figure, "cramer_distance_definition")

    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 3.8))
    grid = draw_carriers(left)
    first, second = share(CARRIER_A, grid), share(CARRIER_B, grid)
    left.fill_between(grid, first, second, color=GRAY, alpha=0.25)
    left.legend(loc="upper left")
    right.bar([1.5, 2.5, 3.5], [1 / 9, 1 / 36, 1 / 9], 1, color=GRAY, alpha=0.4, edgecolor=GRAY)
    for place, text in ((1.5, "1/9"), (2.5, "1/36"), (3.5, "1/9")):
        right.annotate(text, (place, 0.005), ha="center")
    right.set(xlabel="days", ylabel="squared difference", xlim=(0, 5))
    save(figure, "cramer_distance_example")


def draw_levy() -> None:
    """Show the allowed band, the effect of the unit, and the shifts of the example."""
    x, y = np.array([0.2, 0.9, 1.1, 1.9, 2.6]), np.array([0.5, 0.8, 1.6, 2.2])
    distance = levy_distance(x, y)
    grid = np.linspace(-0.5, 3.5, 2001)
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 4))
    low, high = share(y, grid - distance) - distance, share(y, grid + distance) + distance
    left.fill_between(grid, low, high, color=ORANGE, alpha=0.2)
    draw_steps(left, x, grid, BLUE, "-", "F")
    draw_steps(left, y, grid, ORANGE, "--", "G")
    left.set(xlabel="value", ylabel="share", title=f"Band for h = {distance:.2f}")
    left.legend(loc="upper left")
    factors = np.logspace(-3, 2, 60)
    right.plot(factors, [levy_distance(c * x, c * y) for c in factors], color=BLUE, label="Lévy")
    largest = kolmogorov_smirnov_distance(x, y)
    right.axhline(largest, color=GRAY, ls="--", label="Kolmogorov–Smirnov")
    right.set(xscale="log", xlabel="factor of all values", ylabel="distance", title="Units")
    right.legend(loc="lower right")
    save(figure, "levy_distance_definition")

    figure, axes = plt.subplots(figsize=(7, 4))
    grid = np.linspace(0, 0.5, 1001)
    draw_steps(axes, np.array([0.1, 0.2, 0.4]), grid, BLUE, "-", "first type")
    draw_steps(axes, np.array([0.2, 0.3]), grid, ORANGE, "--", "second type")
    for start, end, height in ((0.1, 0.2, 0.25), (0.2, 0.3, 0.58), (0.3, 0.4, 0.85)):
        arrow = {"arrowstyle": "<->", "color": GRAY, "lw": 2}
        axes.annotate("", (end, height), (start, height), arrowprops=arrow)
    axes.set(xlabel="reaction time (seconds)", ylabel="share of the pumps")
    axes.legend(loc="upper left")
    save(figure, "levy_distance_example")


def draw_cramer_von_mises() -> None:
    """Compare both widths, and show the example."""
    x, y = np.array([1.0, 2.0, 4.0, 5.0, 16.0]), np.array([1.5, 3.0, 3.5, 6.0, 7.0])
    places, _, differences, _ = compare_distribution_functions(x, y)
    squares = (differences / 25) ** 2
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 3.8), sharey=True)
    style = {"color": BLUE, "alpha": 0.4, "edgecolor": BLUE}
    left.bar(places[:-1], squares[:-1], np.diff(places), align="edge", **style)
    left.set(xlabel="value", ylabel="squared difference", title="Width in the unit of the data")
    right.bar(range(1, 11), squares, 1, **style)
    right.set(xlabel="rank of the observation", title="Same width for each observation")
    save(figure, "cramer_von_mises_criterion_definition")

    figure, axes = plt.subplots(figsize=(7, 3.8))
    heights = [1 / 9, 1 / 36, 1 / 36, 1 / 9, 0]
    axes.bar(range(5), heights, 1, **style)
    for place, text in enumerate(("1/9", "1/36", "1/36", "1/9", "0")):
        axes.annotate(text, (place, 0.004), ha="center")
    axes.set_xticks(range(5), ["1 (A)", "2 (A)", "2 (B)", "3 (B)", "4 (A)"])
    axes.set(xlabel="observation in days (carrier)", ylabel="squared difference")
    save(figure, "cramer_von_mises_criterion_example")


def draw_anderson_darling() -> None:
    """Show the weight, and the terms of the example."""
    shares = np.linspace(0.01, 0.99, 197)
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 3.8))
    left.plot(shares, 1 / (shares * (1 - shares)), color=BLUE)
    left.set(xlabel="share H of both samples", ylabel="weight", ylim=(0, 60))
    right.plot(shares, shares * (1 - shares), "--", color=ORANGE, label="without the weight")
    right.plot(shares, np.ones_like(shares), color=BLUE, label="with the weight")
    right.set(xlabel="share H of both samples", ylabel="mean by chance × nm/N", ylim=(0, 1.2))
    right.legend(loc="center right")
    save(figure, "anderson_darling_criterion_definition")

    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.bar(["1", "2", "3"], [1 / 6, 1 / 18, 1 / 6], 0.6, color=BLUE)
    for place, text in enumerate(("1/6", "1/18", "1/6")):
        axes.annotate(text, (place, 0.01), ha="center", color="white")
    axes.set(xlabel="days", ylabel="contribution to the criterion")
    save(figure, "anderson_darling_criterion_example")


def draw_characteristic_function() -> None:
    """Show the noise of two samples, and the arrows of the example."""
    generator = np.random.default_rng(3)
    points = np.linspace(0, 8, 401)
    figure, axes = plt.subplots(figsize=(7.5, 4))
    for count, color in ((30, ORANGE), (3000, BLUE)):
        sample = generator.normal(size=count)
        sizes = abs(empirical_characteristic_function(sample, points))
        axes.plot(points, sizes, color=color, label=f"{count} values")
        axes.axhline(1 / math.sqrt(count), color=color, ls="--", lw=1)
    axes.plot(points, np.exp(-(points**2) / 2), color=GRAY, label="normal distribution")
    axes.set(xlabel="t", ylabel="magnitude")
    axes.legend()
    save(figure, "empirical_characteristic_function_definition")

    figure, axes = plt.subplots(figsize=(5, 5))
    angles = np.linspace(0, 2 * np.pi, 201)
    axes.plot(np.cos(angles), np.sin(angles), color=GRAY, lw=1)
    for x, y, color in ((1, 0, GRAY), (0, 1, GRAY), (-1, 0, GRAY), (0, 1 / 3, BLUE)):
        width = 3 if color == BLUE else 1.5
        arrow = {"arrowstyle": "->", "color": color, "lw": width, "shrinkA": 0, "shrinkB": 0}
        axes.annotate("", (x, y), (0, 0), arrowprops=arrow, zorder=3 if color == BLUE else 2)
    for place, text in (((1.05, 0.05), "0 h"), ((0.05, 1.05), "1 h"), ((-1.3, 0.05), "2 h")):
        axes.annotate(text, place)
    axes.annotate("mean", (0.06, 0.17), color=BLUE)
    axes.set(xlabel="real part", ylabel="imaginary part", aspect="equal")
    axes.set(xlim=(-1.4, 1.4), ylim=(-1.2, 1.3))
    save(figure, "empirical_characteristic_function_example")


def draw_embedding() -> None:
    """Show the kernels, the mean of three kernels, and the example."""
    grid = np.linspace(-4, 7, 1101)
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 3.8))
    near = grid[grid <= 4]
    left.plot(near, kernel_mean_embedding([0], near, 1), color=BLUE, label="Gaussian")
    laplacian = kernel_mean_embedding([0], near, 1, kernel="laplacian")
    left.plot(near, laplacian, "--", color=ORANGE, label="Laplacian")
    left.set(xlabel="difference", ylabel="similarity", title="Kernels")
    left.legend(loc="upper right", fontsize="small")
    for number, value in enumerate((0, 1, 3)):
        label = "observations" if number == 0 else None
        right.plot(grid, kernel_mean_embedding([value], grid, 1), color=GRAY, lw=1, label=label)
    right.plot(grid, kernel_mean_embedding([0, 1, 3], grid, 1), color=BLUE, lw=2.5, label="mean")
    right.set(xlabel="value", ylabel="similarity", title="Embedding", ylim=(0, 1.35))
    right.legend(loc="upper right", fontsize="small")
    save(figure, "kernel_mean_embedding_definition")

    figure, axes = plt.subplots(figsize=(7, 4))
    grid = np.linspace(-2, 5, 701)
    widths = {"gaussian": 1 / math.sqrt(2 * math.log(2)), "laplacian": 1 / math.log(2)}
    for (kernel, width), color, style in zip(
        widths.items(), (BLUE, ORANGE), ("-", "--"), strict=True
    ):
        curve = kernel_mean_embedding([0, 1, 3], grid, width, kernel=kernel)
        axes.plot(grid, curve, style, color=color, label=kernel.capitalize())
        axes.plot(1, kernel_mean_embedding([0, 1, 3], [1], width, kernel=kernel), "o", color=color)
    axes.plot([0, 1, 3], [0, 0, 0], "^", color=GRAY, markersize=9, label="customers")
    axes.set(xlabel="location (km)", ylabel="mean similarity")
    axes.legend()
    save(figure, "kernel_mean_embedding_example")


if __name__ == "__main__":
    draw_kolmogorov_smirnov()
    draw_cramer()
    draw_levy()
    draw_cramer_von_mises()
    draw_anderson_darling()
    draw_characteristic_function()
    draw_embedding()
