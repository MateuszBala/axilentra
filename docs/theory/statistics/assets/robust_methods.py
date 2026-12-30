"""Generate the figures of the pages about robust and conditional methods.

Run from the repository root:

    uv run --with matplotlib python docs/theory/statistics/assets/robust_methods.py
"""

from pathlib import Path
from statistics import pstdev

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.statistics import (
    conditional_quantile,
    mean,
    median_absolute_deviation,
    quantile,
    rolling_median_absolute_deviation,
    trimmed_mean,
)

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
MINUTES = np.array([2, 3, 5, 6, 8, 9, 10, 12, 14, 95])
SECONDS = np.array([2, 4, 3, 30, 5, 6, 8])
FLOORS = np.array([1, 2, 2, 3, 3, 4, 6])
TIMES = np.array([5, 1, 4, 2, 8, 6, 9])

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update({"svg.hashsalt": "axilentra", "axes.grid": True, "grid.alpha": 0.3})


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / f"{name}.svg", metadata={"Date": None})
    plt.close(figure)


def draw_trimmed_values(axes: plt.Axes, values: np.ndarray) -> None:
    """Draw ordered values and mark the smallest and the largest one as removed."""
    axes.plot(values[1:-1], np.zeros(len(values) - 2), "o", color=BLUE, label="averaged")
    axes.plot(values[[0, -1]], [0, 0], "x", color=GRAY, markersize=9, label="removed")
    axes.set_yticks([])


def draw_trimmed_mean() -> None:
    """Show the removed values and the effect of one wrong value."""
    values = np.array([2, 3, 5, 6, 8, 9, 10, 12, 14, 17])
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 3.6))
    draw_trimmed_values(left, values)
    left.axvline(trimmed_mean(values, 0.1), color=ORANGE, label="trimmed mean")
    left.set(xlabel="value", title="Ten ordered values")
    left.legend(loc="upper center", ncols=3, fontsize=8)
    sizes = np.linspace(0, 100, 201)
    samples = np.column_stack((np.tile(values[:-1], (len(sizes), 1)), sizes))
    right.plot(sizes, samples.mean(axis=1), "--", color=GRAY, label="mean")
    right.plot(sizes, trimmed_mean(samples, 0.1, axis=1), color=ORANGE, label="trimmed mean, 0.1")
    right.plot(sizes, quantile(samples, 0.5, axis=1), ":", color=BLUE, label="median")
    right.set(xlabel="size of one value", ylabel="result", title="One value moves")
    right.legend()
    save(figure, "trimmed_mean_definition")

    figure, axes = plt.subplots(figsize=(8, 2.8))
    draw_trimmed_values(axes, MINUTES)
    lines = (
        ("trimmed mean", trimmed_mean(MINUTES, 0.1), ORANGE, "-"),
        ("mean", mean(MINUTES), GRAY, "--"),
        ("median", quantile(MINUTES, 0.5), BLUE, ":"),
    )
    for name, value, color, style in lines:
        axes.axvline(value, color=color, linestyle=style, label=name)
    axes.set(xlabel="service time (minutes)")
    axes.legend()
    save(figure, "trimmed_mean_example")


def draw_rolling_deviation() -> None:
    """Show the distances in one window and the mean result of short windows."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 3.8))
    series = np.array([3.0, 4.5, 4.0, 2.5, 5.5, 9.0, 5.0, 4.0, 6.0, 5.0])
    times, window = np.arange(len(series)), slice(2, 7)
    center = quantile(series[window], 0.5)
    left.axvspan(1.5, 6.5, color=GRAY, alpha=0.15, label="window")
    left.hlines(center, 1.5, 6.5, color=ORANGE, label="its median")
    left.vlines(times[window], center, series[window], color=ORANGE, linestyle=":")
    left.plot(times, series, "o-", color=BLUE, linewidth=0.8)
    deviation = median_absolute_deviation(series[window])
    left.set(xlabel="time", ylabel="value", title=f"Median distance: {deviation}")
    left.legend()
    generator = np.random.default_rng(1)
    lengths = [3, 5, 7, 11, 15, 21, 31, 51, 101]
    means = [
        1.4826 * np.mean(median_absolute_deviation(generator.normal(size=(20_000, w)), axis=1))
        for w in lengths
    ]
    right.plot(lengths, means, "o-", color=BLUE)
    right.axhline(1, color=GRAY, linestyle="--")
    right.set(xscale="log", xlabel="window w", ylabel="mean of 1.4826 D", title="Normal data")
    right.set_xticks(lengths, [str(w) for w in lengths])
    right.minorticks_off()
    save(figure, "rolling_median_absolute_deviation_definition")

    figure, axes = plt.subplots(figsize=(7, 3.8))
    starts = np.arange(5)
    spreads = [pstdev(SECONDS[k : k + 3].tolist()) for k in starts]
    deviations = rolling_median_absolute_deviation(SECONDS, 3)
    axes.bar(starts - 0.2, deviations, 0.4, color=ORANGE, label="rolling MAD")
    axes.bar(starts + 0.2, spreads, 0.4, color=BLUE, hatch="//", label="standard deviation")
    axes.set_xticks(starts, [", ".join(map(str, SECONDS[k : k + 3])) for k in starts])
    axes.set(xlabel="values of the window", ylabel="seconds")
    axes.legend()
    save(figure, "rolling_median_absolute_deviation_example")


def make_cloud() -> tuple[np.ndarray, np.ndarray]:
    """Create points whose spread grows with x."""
    generator = np.random.default_rng(4)
    x = generator.random(1500)
    return x, 2 + 3 * x + (0.2 + 1.5 * x) * generator.normal(size=len(x))


def draw_steps(axes: plt.Axes, values: np.ndarray, color: str, style: str, label: str) -> None:
    """Draw an empirical distribution function."""
    axes.step(np.sort(values), np.arange(1, len(values) + 1) / len(values), where="post",
              color=color, linestyle=style, label=label)  # fmt: skip


def draw_band(axes: plt.Axes) -> None:
    """Draw the deliveries of the simple examples and the neighborhood."""
    near = np.abs(FLOORS - 2.5) <= 1
    axes.axvspan(1.5, 3.5, color=GRAY, alpha=0.15, label="neighborhood")
    axes.plot(FLOORS[near], TIMES[near], "o", color=ORANGE)
    axes.plot(FLOORS[~near], TIMES[~near], "o", color=BLUE)
    axes.set(xlabel="floors", ylabel="minutes", ylim=(0, 10))


def draw_conditional_distribution() -> None:
    """Show a neighborhood and the distribution of its values."""
    x, y = make_cloud()
    near = np.abs(x - 0.7) <= 0.1
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 3.8))
    left.axvspan(0.6, 0.8, color=GRAY, alpha=0.15)
    left.plot(x[~near], y[~near], ".", color=BLUE, markersize=3)
    left.plot(x[near], y[near], ".", color=ORANGE, markersize=3)
    left.set(xlabel="x", ylabel="y", title="Neighborhood of 0.7")
    draw_steps(right, y[near], ORANGE, "-", "neighborhood")
    draw_steps(right, y, BLUE, "--", "all data")
    right.set(xlabel="t", ylabel="share with y ≤ t", title="Distribution of y")
    right.legend()
    save(figure, "conditional_distribution_definition")

    figure, axes = plt.subplots(figsize=(6, 3.8))
    draw_band(axes)
    axes.axhline(4, color=GRAY, linestyle="--", label="4 minutes")
    axes.legend(loc="lower right")
    save(figure, "conditional_distribution_example")


def draw_conditional_quantile() -> None:
    """Show quantiles along the data and the interpolation between observations."""
    x, y = make_cloud()
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 3.8))
    left.plot(x, y, ".", color=BLUE, markersize=2, alpha=0.5)
    points = np.linspace(0, 1, 101)
    levels = [0.1, 0.5, 0.9]
    curves = conditional_quantile(x, y, points, levels, radius=0.05)
    for level, curve, style in zip(levels, curves, (":", "-", "--"), strict=True):
        left.plot(points, curve, style, color=ORANGE, label=f"{level:.0%}")
    left.set(xlabel="x", ylabel="y", title="Quantiles along the data")
    left.legend()
    values = np.array([1, 2, 4, 8])
    right.step([0, *values, 9], [0, 0.25, 0.5, 0.75, 1, 1], where="post", color=BLUE)
    right.plot([1.9], [0.3], "D", color=ORANGE)
    right.annotate("p = 0.3: 1.9", (1.9, 0.3), (10, -3), textcoords="offset points")
    right.set(xlabel="y", ylabel="share", title="Four neighbors")
    save(figure, "conditional_quantile_definition")

    figure, axes = plt.subplots(figsize=(6, 3.8))
    draw_band(axes)
    axes.hlines(3, 1.5, 3.5, color=GRAY, label="median")
    axes.hlines(1.9, 1.5, 3.5, color=GRAY, linestyle=":", label="p = 0.3")
    axes.legend(loc="lower right")
    save(figure, "conditional_quantile_example")


if __name__ == "__main__":
    draw_trimmed_mean()
    draw_rolling_deviation()
    draw_conditional_distribution()
    draw_conditional_quantile()
