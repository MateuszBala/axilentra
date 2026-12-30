"""Generate the figures of the pages about relations between variables and means.

Run from the repository root:

    uv run --all-extras --with matplotlib python docs/theory/statistics/assets/dependence_methods.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import chi2, f

from axilentra.statistics import covariance_matrix, hotelling_t_squared, lagged_correlation_matrix

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
LIGHT = "#9bbfdd"

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update({"svg.hashsalt": "axilentra", "axes.grid": True, "grid.alpha": 0.3})


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / f"{name}.svg", metadata={"Date": None})
    plt.close(figure)


def draw_cross_correlation() -> None:
    """Show the calculated block and one plot for each element of a small matrix."""
    figure, axes = plt.subplots(figsize=(4.6, 4.2))
    cells = np.zeros((5, 5))
    cells[:2, 2:] = 1
    axes.pcolormesh(cells, cmap=matplotlib.colors.ListedColormap(["white", LIGHT]),
                    edgecolors=GRAY, linewidth=0.5)  # fmt: skip
    axes.axhline(2, color="black")
    axes.axvline(2, color="black")
    labels = (("$R_{xx}$", 1, 1), ("$C$", 3.5, 1), ("$C^T$", 1, 3.5), ("$R_{yy}$", 3.5, 3.5))
    for text, x, y in labels:
        axes.text(x, y, text, ha="center", va="center", fontsize=16)
    names = ["x1", "x2", "y1", "y2", "y3"]
    axes.set_xticks(np.arange(5) + 0.5, names)
    axes.set_yticks(np.arange(5) + 0.5, names)
    axes.invert_yaxis()
    axes.grid(False)
    save(figure, "cross_correlation_matrix_definition")

    choices = {"speed": [1, 2, 3, 4, 5], "load": [5, 2, 1, 4, 3]}
    results = {"wear": [5, 2, 1, 4, 3], "charge": [8, 6, 4, 2, 0]}
    values = [["−0.2", "−1"], ["1", "0.2"]]
    figure, plots = plt.subplots(2, 2, figsize=(7, 5.4))
    for row, (choice, x) in enumerate(choices.items()):
        for column, (result, y) in enumerate(results.items()):
            axes = plots[row, column]
            axes.plot(x, y, "o", color=ORANGE if row != column else BLUE)
            axes.set(xlabel=choice, ylabel=result, title=f"r = {values[row][column]}")
    save(figure, "cross_correlation_matrix_example")


def measure_false_alarms(factor: float, count: int) -> float:
    """Return the share of results of independent series beyond the common limits."""
    generator = np.random.default_rng(3)
    noise = generator.normal(size=(count + 200, 2 * 400))
    values = np.zeros_like(noise)
    for t in range(1, len(noise)):
        values[t] = factor * values[t - 1] + noise[t]
    results = lagged_correlation_matrix(values[200:], 3)
    pairs = np.arange(400)
    return float(np.mean(np.abs(results[2 * pairs, 2 * pairs + 1]) > 1.96 / count**0.5))


def draw_lagged_correlation() -> None:
    """Show the pairs of a lag, false alarms, and the products of the example."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 3.6))
    times = np.arange(1, 9)
    left.plot(times[2:], np.ones(6), "s", color=ORANGE, markersize=14)
    left.plot(times[:6], np.zeros(6), "s", color=BLUE, markersize=14)
    left.plot(times[:2], np.ones(2), "s", color=ORANGE, markersize=14, fillstyle="none")
    left.plot(times[6:], np.zeros(2), "s", color=BLUE, markersize=14, fillstyle="none")
    for t in times[:6]:
        left.plot([t, t + 2], [0, 1], color=GRAY, zorder=0)
    left.set_yticks([0, 1], ["variable j\n(earlier)", "variable i\n(later)"])
    left.set(xlabel="time", title="Pairs for the lag 2", ylim=(-0.5, 1.5))
    sizes = [100, 300, 1000, 3000]
    for factor, color, style in ((0.9, ORANGE, "o-"), (0.0, BLUE, "s--")):
        shares = [measure_false_alarms(factor, size) for size in sizes]
        right.plot(sizes, shares, style, color=color, label=f"φ = {factor:g}")
    right.set(xscale="log", ylim=(0, 0.7), xlabel="number of times n", ylabel="share beyond")
    right.set(title="Independent series")
    right.legend()
    save(figure, "lagged_correlation_matrix_definition")

    hours, temperature, power = np.arange(1, 6), np.arange(1, 6), np.array([5, 2, 1, 4, 3])
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(6.5, 4.8), sharex=True)
    top.plot(hours, temperature, "o-", color=BLUE, label="temperature (level)")
    top.plot(hours, power, "s--", color=ORANGE, label="power (kW)")
    top.legend()
    bottom.bar(hours[1:], (power - 3)[1:] * (temperature - 3)[:-1], 0.5, color=GRAY)
    bottom.axhline(0, color="black", linewidth=0.8)
    bottom.set(xlabel="hour of the power value", ylabel="product", xticks=hours)
    save(figure, "lagged_correlation_matrix_example")


def draw_ellipse(axes: plt.Axes, table: np.ndarray, size: float, **options: object) -> None:
    """Draw all targets with the same value of the statistic."""
    angles = np.linspace(0, 2 * np.pi, 200)
    root = np.linalg.cholesky(covariance_matrix(table)) * (size / len(table)) ** 0.5
    x, y = table.mean(axis=0)[:, np.newaxis] + root @ [np.cos(angles), np.sin(angles)]
    axes.plot(x, y, **options)


def draw_hotelling() -> None:
    """Show equal statistics, their distribution, and the targets of the example."""
    generator = np.random.default_rng(5)
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 4))
    table = generator.multivariate_normal([0, 0], [[1, 0.8], [0.8, 1]], size=60)
    left.plot(*table.T, ".", color=BLUE, alpha=0.6)
    for size, style in ((60, "-"), (180, "--")):
        draw_ellipse(left, table, size, color=GRAY, linestyle=style, label=f"T² = {size}")
    center = table.mean(axis=0)
    for shift, marker in (((0.8, 0.8), "D"), ((-0.8, 0.8), "X")):
        target = center + shift
        result = hotelling_t_squared(table, target)
        left.plot(*target, marker, color=ORANGE, markersize=9, label=f"T² = {result:.0f}")
    left.set(xlabel="variable 1", ylabel="variable 2", title="Two targets", aspect="equal")
    left.legend(fontsize=8)
    results = [hotelling_t_squared(generator.normal(size=(15, 3)), [0] * 3) for _ in range(20_000)]
    right.hist(results, np.linspace(0, 30, 61), density=True, color=LIGHT)
    limits = (("F", 3 * 14 / 12 * f.isf(0.05, 3, 12), "-"), ("χ²", chi2.isf(0.05, 3), "--"))
    for name, limit, style in limits:
        right.axvline(limit, color=ORANGE, linestyle=style, label=f"limit from {name}: {limit:.1f}")
    right.set(xlabel="T²", ylabel="density", title="No difference, n = 15, p = 3")
    right.legend()
    save(figure, "hotelling_t_squared_definition")

    figure, axes = plt.subplots(figsize=(5.2, 4.6))
    parts = np.array([[1.0, 1.0], [2.0, 3.0], [3.0, 2.0]])
    axes.plot(*parts.T, "o", color=BLUE, label="parts")
    axes.plot(2, 2, "+", color="black", markersize=12, label="mean")
    draw_ellipse(axes, parts, 4, color=GRAY, label="T² = 4")
    axes.plot(1, 1, "D", color=ORANGE, fillstyle="none", markersize=11, label="target, T² = 4")
    axes.plot(1, 3, "X", color=ORANGE, markersize=9, label="target, T² = 12")
    axes.set(xlabel="length (mm)", ylabel="weight (g)", aspect="equal", ylim=(0.6, 4.6))
    axes.legend(fontsize=8, loc="upper right", ncols=2)
    save(figure, "hotelling_t_squared_example")


if __name__ == "__main__":
    draw_cross_correlation()
    draw_lagged_correlation()
    draw_hotelling()
