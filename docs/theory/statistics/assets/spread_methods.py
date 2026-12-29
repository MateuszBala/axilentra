"""Generate the figures of the theory pages on quantiles, spread and z-scores.

Run from the repository root:

    uv run --with matplotlib python docs/theory/statistics/assets/spread_methods.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.statistics import (
    interquartile_range,
    mean,
    median_absolute_deviation,
    quantile,
    zscore,
)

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


def draw_quantile_definition() -> None:
    """Show the quantile function as interpolation between ordered values."""
    values = [1, 2, 4, 8, 9]
    levels = np.linspace(0, 1, 101)
    result = quantile(values, 0.6)
    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.plot(levels, quantile(values, levels), color=BLUE, label="Q(p)")
    axes.plot(np.linspace(0, 1, 5), values, "o", color=BLUE, label="ordered values")
    axes.plot([0.6, 0.6, 0], [0, result, result], "--", color=ORANGE, label="p = 0.6")
    axes.set(xlabel="probability p", ylabel="Q(p)", title="Quantiles of 1, 2, 4, 8, 9")
    axes.set(xlim=(-0.02, 1.02), ylim=(0, 9.5))
    axes.legend(loc="upper left")
    save(figure, "quantile_definition.svg")


def draw_quantile_example() -> None:
    """Show the ordered response times with their median, mean and 90% quantile."""
    times = sorted([12, 15, 11, 14, 90, 13, 16, 18])
    typical, slow = quantile(times, [0.5, 0.9])
    figure, axes = plt.subplots(figsize=(8, 3.8))
    axes.plot(range(1, 9), times, "o", color=BLUE, label="response")
    axes.axhline(typical, color=ORANGE, label="median, 14.5 ms")
    axes.axhline(mean(times), color=GRAY, linestyle=":", label="mean, 23.6 ms")
    axes.axhline(slow, color=ORANGE, linestyle="--", label="quantile at 0.9, 39.6 ms")
    axes.set(xlabel="position k in the order", ylabel="time (ms)", title="Response times")
    axes.legend(loc="upper left")
    save(figure, "quantile_example.svg")


def draw_range_resistance() -> None:
    """Compare two measures of spread when one value grows."""
    replaced = np.arange(8, 41)
    samples = np.array([[*range(1, 8), x] for x in replaced], dtype=float)
    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.plot(replaced, samples.std(axis=1), "--", color=ORANGE, label="standard deviation")
    axes.plot(replaced, interquartile_range(samples, axis=1), color=BLUE, label="IQR")
    axes.set(xlabel="largest value x", ylabel="spread", title="Spread of 1 to 7 and x")
    axes.set_ylim(bottom=0)
    axes.legend()
    save(figure, "interquartile_range_resistance.svg")


def draw_range_example() -> None:
    """Show the travel times with the middle half and the inner fences."""
    times = [31, 28, 35, 30, 33, 29, 32, 34, 75]
    first, third = quantile(times, [0.25, 0.75])
    spread = interquartile_range(times)
    figure, axes = plt.subplots(figsize=(8, 2.6))
    axes.axvspan(first, third, color=BLUE, alpha=0.2, label="middle half, 30 to 34 min")
    axes.axvline(first - 1.5 * spread, color=ORANGE, linestyle="--", label="fences, 24 and 40 min")
    axes.axvline(third + 1.5 * spread, color=ORANGE, linestyle="--")
    axes.plot(times, [0] * len(times), "o", color=BLUE, label="trip")
    axes.set(xlabel="travel time (min)", yticks=[], title="Travel times and their fences")
    axes.legend(loc="upper center")
    save(figure, "interquartile_range_example.svg")


def draw_deviation_resistance() -> None:
    """Compare two measures of spread when more and more values are wrong."""
    counts = range(8)
    samples = np.tile(np.arange(11.0), (len(counts), 1))
    for count in counts:
        samples[count, 11 - count :] = 1000
    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.plot(counts, samples.std(axis=1), "o--", color=ORANGE, label="standard deviation")
    axes.plot(counts, median_absolute_deviation(samples, axis=1), "o-", color=BLUE, label="MAD")
    axes.set_yscale("symlog", linthresh=10)
    axes.set(
        xlabel="number of values replaced by 1000",
        ylabel="spread (logarithmic above 10)",
        title="Spread of eleven values with errors",
    )
    axes.legend(loc="center right")
    save(figure, "median_absolute_deviation_resistance.svg")


def draw_deviation_example() -> None:
    """Show the voltage readings and the band of ordinary modified z-scores."""
    readings = [10.1, 9.9, 10.0, 10.2, 9.8, 10.0, 15.0]
    center = quantile(readings, 0.5)
    margin = 3.5 * median_absolute_deviation(readings) / 0.6745
    figure, axes = plt.subplots(figsize=(8, 3.8))
    axes.axhspan(
        center - margin, center + margin, color=BLUE, alpha=0.2, label="modified z-score up to 3.5"
    )
    axes.axhline(center, color=ORANGE, label="median, 10.0 V")
    axes.plot(range(1, 8), readings, "o", color=BLUE, label="reading")
    axes.set(xlabel="reading number", ylabel="voltage (V)", title="Readings of a constant voltage")
    axes.legend(loc="upper left")
    save(figure, "median_absolute_deviation_example.svg")


def draw_zscore_bound() -> None:
    """Show that the z-score of one of ten values stays below 3."""
    largest = np.arange(10, 201)
    samples = np.array([[*range(1, 10), x] for x in largest])
    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.plot(largest, zscore(samples, axis=1)[:, -1], color=BLUE, label="z-score of x")
    axes.axhline(3, color=ORANGE, linestyle="--", label="limit, 3")
    axes.set(xlabel="largest value x", ylabel="z-score", title="Largest of ten values")
    axes.set_ylim(0, 3.4)
    axes.legend(loc="lower right")
    save(figure, "zscore_bound.svg")


def draw_zscore_example() -> None:
    """Show the exam results before and after standardization."""
    points = np.array([[50, 60], [60, 62], [70, 64], [90, 66], [80, 68]])
    figure, both = plt.subplots(1, 2, figsize=(9, 3.8))
    for axes, table, label in zip(
        both, (points, zscore(points, axis=0)), ("points", "z-scores"), strict=True
    ):
        for column in (0, 1):
            axes.plot([column] * 4, table[:4, column], "o", color=BLUE)
            axes.plot([column], table[4:, column], "D", color=ORANGE)
            axes.annotate("E", (column, table[4, column]), (column + 0.08, table[4, column]))
        axes.set(xticks=[0, 1], xticklabels=["mathematics", "physics"], xlim=(-0.5, 1.5))
        axes.set(xlabel="exam", ylabel=label, title=f"Results as {label}")
    save(figure, "zscore_example.svg")


if __name__ == "__main__":
    draw_quantile_definition()
    draw_quantile_example()
    draw_range_resistance()
    draw_range_example()
    draw_deviation_resistance()
    draw_deviation_example()
    draw_zscore_bound()
    draw_zscore_example()
