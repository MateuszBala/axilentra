"""Generate the figures of the arithmetic mean theory page.

Run from the repository root:

    uv run --with matplotlib python docs/theory/statistics/assets/arithmetic_mean.py
"""

from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from axilentra.statistics import mean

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


def draw_properties() -> None:
    """Show the least-squares property and the effect of one extreme value."""
    values = [1, 2, 6]
    center = mean(values)
    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 3.8))

    candidates = [index / 50 for index in range(351)]
    left.plot(candidates, [sum((x - c) ** 2 for x in values) for c in candidates], color=BLUE)
    left.plot([center], [sum((x - center) ** 2 for x in values)], "o", color=ORANGE)
    left.annotate("minimum at the mean, c = 3", (center, 14), (1.1, 46), color=ORANGE)
    left.set(xlabel="candidate center c", ylabel="S(c)", title="Sum of squared deviations")

    replaced = list(range(6, 31))
    right.plot(replaced, [mean([1, 2, x]) for x in replaced], color=BLUE, label="mean")
    right.plot(replaced, [median([1, 2, x]) for x in replaced], "--", color=ORANGE, label="median")
    right.set(xlabel="third value x", ylabel="center of 1, 2, x", title="Effect of one value")
    right.legend()
    save(figure, "arithmetic_mean_properties.svg")


def draw_example() -> None:
    """Show the readings of the worked example and their deviations."""
    readings = [100.02, 99.98, 100.05, 100.01, 99.97, 100.03, 100.00, 100.02]
    center = mean(readings)
    positions = range(1, len(readings) + 1)
    figure, axes = plt.subplots(figsize=(8, 3.8))
    axes.vlines(positions, center, readings, color=GRAY, linewidth=1)
    axes.plot(positions, readings, "o", color=BLUE, label="reading")
    axes.axhline(center, color=ORANGE, label="mean, 100.01 g")
    axes.axhline(100, color=GRAY, linestyle=":", label="reference mass, 100 g")
    axes.set(xlabel="reading number", ylabel="mass (g)", title="Readings and their mean")
    axes.ticklabel_format(axis="y", useOffset=False)
    axes.legend(loc="upper left", bbox_to_anchor=(1, 1))
    save(figure, "arithmetic_mean_example.svg")


if __name__ == "__main__":
    draw_properties()
    draw_example()
