"""Generate the figures of the theory pages on covariance and correlation.

Run from the repository root:

    uv run --with matplotlib python docs/theory/statistics/assets/covariance_methods.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

from axilentra.statistics import correlation_matrix, mean

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update({"svg.hashsalt": "axilentra", "axes.grid": True, "grid.alpha": 0.3})


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / name, metadata={"Date": None})
    plt.close(figure)


def draw_covariance_definition() -> None:
    """Show the products of the deviations as signed areas."""
    points = np.array([[1, 2], [3, 6], [4, 1], [7, 5], [10, 6]], dtype=float)
    center = mean(points, axis=0, backend="numpy")
    figure, axes = plt.subplots(figsize=(7, 4.2))
    for point in points:
        width, height = point - center
        color, sign = (BLUE, "+") if width * height > 0 else (ORANGE, "−")
        axes.add_patch(Rectangle(center, width, height, color=color, alpha=0.2))
        axes.plot(*point, "o", color=color)
        axes.annotate(sign, point, xytext=(6, 4), textcoords="offset points", fontsize=14)
    axes.axvline(center[0], color=GRAY, linestyle="--", label="means")
    axes.axhline(center[1], color=GRAY, linestyle="--")
    axes.set(xlabel="variable j", ylabel="variable k", title="Products of deviations")
    axes.set(xlim=(0, 11), ylim=(0, 7))
    axes.legend(loc="lower right")
    save(figure, "covariance_definition.svg")


def draw_covariance_example() -> None:
    """Show the sales of both products and their total."""
    days = range(1, 6)
    sales = np.array([[2, 9], [4, 8], [6, 7], [8, 3], [10, 3]])
    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.plot(days, sales.sum(axis=1), "s-", color=GRAY, label="total")
    axes.plot(days, sales[:, 0], "o-", color=BLUE, label="umbrellas")
    axes.plot(days, sales[:, 1], "D--", color=ORANGE, label="ice cream")
    axes.set(xlabel="day", ylabel="boxes sold", title="Sales per day")
    axes.set(xticks=list(days), ylim=(0, 17))
    axes.legend(loc="upper center", ncols=3)
    save(figure, "covariance_example.svg")


def draw_correlation_definition() -> None:
    """Show four data sets with their correlations."""
    generator = np.random.default_rng(3)
    x = np.linspace(-2, 2, 41)
    noise = generator.normal(size=(2, 41))
    panels = {
        "rising line": x,
        "falling tendency": -x + 0.9 * noise[0],
        "no tendency": noise[1],
        "parabola": x**2,
    }
    figure, grid = plt.subplots(1, 4, figsize=(11, 3.2))
    for axes, (title, y) in zip(grid, panels.items(), strict=True):
        r = correlation_matrix(np.column_stack([x, y]))[0, 1]
        axes.plot(x, y, "o", color=BLUE, markersize=3)
        axes.set(
            xlabel="x", ylabel="y", title=f"{title}\nr = {abs(r) if abs(r) < 0.005 else r:.2f}"
        )
    save(figure, "correlation_definition.svg")


def draw_correlation_example() -> None:
    """Show power and vibration against the load."""
    table = np.array([[1, 2, 4], [2, 1, 1], [3, 4, 0], [4, 3, 1], [5, 5, 4]])
    correlation = np.abs(correlation_matrix(table)[0])
    figure, both = plt.subplots(1, 2, figsize=(9, 3.6))
    labels = ("power (kW)", "vibration (mm/s)")
    for column, (axes, label) in enumerate(zip(both, labels, strict=True), start=1):
        axes.plot(table[:, 0], table[:, column], "o", color=(BLUE, ORANGE)[column - 1])
        axes.set(xlabel="load (t)", ylabel=label, xticks=range(1, 6))
        axes.set_title(f"Load and {label.split()[0]}: r = {correlation[column]:.1f}")
    save(figure, "correlation_example.svg")


if __name__ == "__main__":
    draw_covariance_definition()
    draw_covariance_example()
    draw_correlation_definition()
    draw_correlation_example()
