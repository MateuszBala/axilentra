"""Generate the figures of the page on quantile regression.

Run from the repository root:

    uv run --with matplotlib python docs/theory/statistics/assets/quantile_regression.py
"""

import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.statistics import quantile_regression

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


def draw_definition() -> None:
    """Show the loss and lines for data whose spread grows."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
    residuals = np.array([-2.0, 0.0, 2.0])
    for level, style, color in ((0.5, "-", BLUE), (0.9, "--", ORANGE)):
        loss = np.maximum(level * residuals, (level - 1) * residuals)
        left.plot(residuals, loss, style, color=color, label=f"level {level}")
    left.set(xlabel="residual", ylabel="loss", title="Loss of one observation")
    left.legend()

    generator = random.Random(0)
    x = np.array([generator.uniform(0, 10) for _ in range(200)])
    y = np.array([5 + value + generator.gauss(0, 0.3 + 0.3 * value) for value in x])
    right.plot(x, y, ".", color=GRAY, alpha=0.5, markersize=4)
    ends = np.array([0.0, 10.0])
    for level, style, color in ((0.9, "--", ORANGE), (0.5, "-", BLUE), (0.1, ":", BLUE)):
        fit = quantile_regression(x, y, level)
        line = fit.intercept + fit.coefficients[0] * ends
        right.plot(ends, line, style, color=color, linewidth=2, label=f"level {level}")
    right.set(xlabel="x", ylabel="y", title="Three quantiles of the same data")
    right.legend(loc="upper left")
    save(figure, "quantile_regression_definition.svg")


def draw_example() -> None:
    """Compare the median regression of the trips with least squares."""
    distance, duration = np.arange(1, 6), np.array([12, 14, 16, 18, 60])
    ends = np.array([0.5, 5.5])
    median = quantile_regression(distance, duration, 0.5)
    slope, intercept = np.polyfit(distance, duration, 1)
    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.plot(
        ends,
        median.intercept + median.coefficients[0] * ends,
        color=BLUE,
        label="median regression",
    )
    axes.plot(ends, intercept + slope * ends, "--", color=ORANGE, label="least squares")
    axes.plot(distance, duration, "o", color=GRAY, label="trips")
    axes.set(xlabel="distance (km)", ylabel="duration (minutes)", title="Duration of trips")
    axes.legend(loc="upper left")
    save(figure, "quantile_regression_example.svg")


if __name__ == "__main__":
    draw_definition()
    draw_example()
