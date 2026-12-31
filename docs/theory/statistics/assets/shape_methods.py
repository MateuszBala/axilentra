"""Generate the figures of the pages on skewness, kurtosis and higher cumulants.

Run from the repository root:

    uv run --with matplotlib python docs/theory/statistics/assets/shape_methods.py
"""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.statistics import (
    heptosis,
    hexosis,
    kurtosis,
    mean,
    moment_cumulant_conversion,
    octosis,
    pentosis,
    skewness,
)

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
MINUTES = np.array([2, 3, 3, 4, 8])
ERRORS = np.array([-2, 0, 0, 0, 0, 0, 0, 2])
FAILURES = np.array([0, 0, 0, 4])
MOMENTS = np.array([2, 6, 22, 94])

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update({"svg.hashsalt": "axilentra", "axes.grid": True, "grid.alpha": 0.3})


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / name, metadata={"Date": None})
    plt.close(figure)


def draw_skewness_definition() -> None:
    """Show a gamma density, its mirror image, and the normal density."""
    grid = np.linspace(-4, 4, 801)
    root = math.sqrt(2)
    total = np.maximum(root * grid + 2, 0)
    right = root * total * np.exp(-total)
    normal = np.exp(-(grid**2) / 2) / math.sqrt(2 * math.pi)
    curves = [(right[::-1], -root), (normal, 0.0), (right, root)]
    figure, places = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
    for axes, (curve, value) in zip(places, curves, strict=True):
        axes.fill_between(grid, curve, color=BLUE, alpha=0.3)
        axes.plot(grid, curve, color=BLUE)
        axes.axvline(0, color=ORANGE, linestyle="--")
        axes.set(xlabel="value", title=f"skewness {value:.2f}".replace("-", "−"))
    places[0].set_ylabel("density")
    save(figure, "skewness_definition.svg")


def draw_terms(values: np.ndarray, power: int, name: str, unit: str, item: str) -> None:
    """Show the data and the powers of their deviations."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.4))
    places = np.arange(1, len(values) + 1)
    left.plot(values, places, "o", color=BLUE)
    left.axvline(mean(values), color=ORANGE, linestyle="--", label="mean")
    left.set(xlabel=unit, ylabel=item, yticks=places, title="Data")
    left.legend()
    bars = right.bar(places, (values - mean(values)) ** power, color=BLUE)
    right.bar_label(bars)
    right.margins(y=0.15)
    right.set(xlabel=item, ylabel=f"deviation to the power {power}", title="Terms of the moment")
    save(figure, name)


def draw_kurtosis_definition() -> None:
    """Compare three densities with the same variance."""
    grid = np.linspace(-6, 6, 1201)
    root = math.sqrt(3)
    curves = {
        "uniform, −1.2": np.where(np.abs(grid) <= root, 1 / (2 * root), np.nan),
        "normal, 0": np.exp(-(grid**2) / 2) / math.sqrt(2 * math.pi),
        "Laplace, 3": np.exp(-math.sqrt(2) * np.abs(grid)) / math.sqrt(2),
    }
    figure, both = plt.subplots(1, 2, figsize=(10, 3.8))
    for axes in both:
        for (name, curve), color, style in zip(
            curves.items(), (GRAY, BLUE, ORANGE), (":", "-", "--"), strict=True
        ):
            axes.plot(grid, curve, color=color, linestyle=style, label=name)
        axes.set(xlabel="standard deviations from the mean", ylabel="density")
    both[0].set_title("Linear scale")
    both[1].set_title("Logarithmic scale")
    both[1].set_yscale("log")
    both[1].set_ylim(1e-6, 1)
    both[0].legend(title="excess kurtosis", fontsize="small")
    save(figure, "kurtosis_definition.svg")


def draw_higher_definition() -> None:
    """Show which values determine the moments of a normal distribution."""
    grid = np.linspace(0, 6, 601)
    figure, axes = plt.subplots(figsize=(7, 3.6))
    for order, color, style in ((4, GRAY, ":"), (6, ORANGE, "--"), (8, BLUE, "-")):
        curve = grid**order * np.exp(-(grid**2) / 2)
        axes.plot(grid, curve / curve.max(), color=color, linestyle=style, label=f"order {order}")
    axes.set(xlabel="standardized value |z|", ylabel="contribution", title="Which values matter")
    axes.legend()
    save(figure, "higher_normalized_cumulants_definition.svg")


def draw_higher_example() -> None:
    """Show the failures and their normalized cumulants."""
    methods = (skewness, kurtosis, pentosis, hexosis, heptosis, octosis)
    results = [method(FAILURES) for method in methods]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.6))
    left.bar([0, 4], [0.75, 0.25], width=0.8, color=BLUE)
    left.set(xlabel="failures per week", ylabel="share", title="Data", xticks=range(5))
    bars = right.bar(range(3, 9), results, color=BLUE)
    right.bar_label(bars, fmt="%.3g")
    right.set_yscale("symlog", linthresh=1)
    right.set(xlabel="order", ylabel="normalized cumulant", title="Results", ylim=(-60, 3000))
    save(figure, "higher_normalized_cumulants_example.svg")


def draw_conversion_definition() -> None:
    """Draw the five ways to divide three objects into groups."""
    points = np.array([[0, 0], [1, 0], [0.5, 0.85]])
    ways = [
        ([(0, 1, 2)], "κ₃"),
        ([(0, 1), (2,)], "κ₂ κ₁"),
        ([(0, 2), (1,)], "κ₂ κ₁"),
        ([(1, 2), (0,)], "κ₂ κ₁"),
        ([(0,), (1,), (2,)], "κ₁ κ₁ κ₁"),
    ]
    figure, places = plt.subplots(1, 5, figsize=(10, 2.4))
    for axes, (groups, label) in zip(places, ways, strict=True):
        for group, color in zip(groups, (BLUE, ORANGE, GRAY), strict=False):
            chosen = points[[*group, group[0]]]
            axes.plot(chosen[:, 0], chosen[:, 1], "-", color=color, linewidth=14, alpha=0.3)
            axes.plot(chosen[:, 0], chosen[:, 1], "o", color=color, markersize=10)
        axes.set(xlim=(-0.4, 1.4), ylim=(-0.4, 1.25), aspect="equal", title=label)
        axes.axis("off")
    save(figure, "moment_cumulant_conversion_definition.svg")


def draw_conversion_example() -> None:
    """Show the moments and the cumulants of the calls."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 3.4))
    orders = range(1, 5)
    results = moment_cumulant_conversion(MOMENTS, "cumulants")
    for axes, values, title in ((left, MOMENTS, "Moments"), (right, results, "Cumulants")):
        axes.bar_label(axes.bar(orders, values, color=BLUE), fmt="%g")
        axes.margins(y=0.15)
        axes.set(xlabel="order", title=title, xticks=orders)
    save(figure, "moment_cumulant_conversion_example.svg")


if __name__ == "__main__":
    draw_skewness_definition()
    draw_terms(MINUTES, 3, "skewness_example.svg", "waiting time (minutes)", "call")
    draw_kurtosis_definition()
    draw_terms(ERRORS, 4, "kurtosis_example.svg", "error (grams)", "test")
    draw_higher_definition()
    draw_higher_example()
    draw_conversion_definition()
    draw_conversion_example()
