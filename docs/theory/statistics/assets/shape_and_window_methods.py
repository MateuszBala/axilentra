"""Generate the figures of the pages about curves with known shape and windows.

Run from the repository root:

    uv run --all-extras --with matplotlib python \\
        docs/theory/statistics/assets/shape_and_window_methods.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.statistics import convex_regression, isotonic_regression, lepski_selection

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
LIGHT = "#9bbfdd"

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update({"svg.hashsalt": "axilentra", "axes.grid": True, "grid.alpha": 0.3})


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.savefig(ASSETS / f"{name}.svg", metadata={"Date": None})
    plt.close(figure)


def draw_isotonic() -> None:
    """Show fits with the right and the wrong direction, and the example."""
    generator = np.random.default_rng(1)
    x = np.sort(generator.random(40))
    figure, plots = plt.subplots(1, 2, figsize=(9, 3.6), layout="constrained")
    cases = (("Right direction", np.sqrt(x)), ("Wrong direction", 1 - x))
    for axes, (title, true) in zip(plots, cases, strict=True):
        y = true + generator.normal(0, 0.15, size=40)
        axes.plot(x, y, "o", color=LIGHT, label="data")
        axes.plot(x, true, "--", color="black", label="true curve")
        axes.step(x, isotonic_regression(x, y), where="post", color=ORANGE, label="fit")
        axes.set(title=title, xlabel="x", ylabel="y")
    plots[0].legend()
    save(figure, "isotonic_regression_definition")

    spoons, growth = np.array([3, 1, 2, 1, 4]), np.array([5, 1, 2, 6, 3])
    figure, axes = plt.subplots(figsize=(5, 3.6), layout="constrained")
    axes.plot(spoons, growth, "o", color=BLUE, label="plants")
    axes.plot(spoons, isotonic_regression(spoons, growth), "s", color=ORANGE, label="fitted")
    axes.set(xlabel="spoons", ylabel="growth (cm)", xticks=[1, 2, 3, 4], ylim=(0, 7))
    axes.legend(loc="upper right")
    save(figure, "isotonic_regression_example")


def draw_convex() -> None:
    """Show fits with the right and the wrong shape, and the example."""
    generator = np.random.default_rng(2)
    x = np.sort(generator.random(40))
    figure, plots = plt.subplots(1, 2, figsize=(9, 3.6), layout="constrained")
    cases = (("Right shape", 4 * (x - 0.4) ** 2), ("Wrong shape", 1 - 4 * (x - 0.5) ** 2))
    for axes, (title, true) in zip(plots, cases, strict=True):
        y = true + generator.normal(0, 0.12, size=40)
        axes.plot(x, y, "o", color=LIGHT, label="data")
        axes.plot(x, true, "--", color="black", label="true curve")
        axes.plot(x, convex_regression(x, y), color=ORANGE, label="convex fit")
        axes.set(title=title, xlabel="x", ylabel="y")
    axes.plot(x, convex_regression(x, y, convex=False), color=BLUE, label="concave fit")
    axes.legend(loc="lower center")
    save(figure, "convex_regression_definition")

    speed, loss = [0, 1, 3, 4], [0, 3, 0, 2]
    figure, axes = plt.subplots(figsize=(5, 3.6), layout="constrained")
    axes.plot(speed, loss, "o", color=BLUE, label="measured")
    axes.plot(speed, convex_regression(speed, loss), "s-", color=ORANGE, label="fitted")
    axes.set(xlabel="speed", ylabel="lost energy", xticks=range(5), ylim=(-0.3, 3.9))
    axes.legend(loc="upper right")
    save(figure, "convex_regression_example")


def draw_intervals(axes: plt.Axes, estimates: np.ndarray, errors: np.ndarray, band: int) -> None:
    """Draw one interval per window and the common part of the first ones."""
    chosen = lepski_selection(estimates, errors, 1)
    for position, (center, error) in enumerate(zip(estimates, errors, strict=True)):
        color = ORANGE if position == chosen else BLUE
        axes.errorbar(position, center, error, fmt="o", color=color, capsize=5)
    low = np.max((estimates - errors)[:band])
    high = np.min((estimates + errors)[:band])
    axes.axhspan(low, high, color=GRAY, alpha=0.3)
    axes.set_xticks(range(len(estimates)))


def draw_selection() -> None:
    """Show intervals near a jump, and the example."""
    # Averages over windows that reach a jump of size 2 beyond three neighbors.
    neighbors = np.array([1, 2, 3, 4, 6, 9, 13, 18])
    noise = np.random.default_rng(6).normal(0, 0.5, size=60)
    values = noise + 2 * (np.arange(60) > 33)
    estimates = np.array([values[30 - k : 31 + k].mean() for k in neighbors])
    errors = 1.5 * 0.5 / np.sqrt(2 * neighbors + 1)
    figure, axes = plt.subplots(figsize=(7, 3.8), layout="constrained")
    draw_intervals(axes, estimates, errors, int(lepski_selection(estimates, errors, 1)) + 1)
    axes.set_xticks(range(len(neighbors)), [str(k) for k in neighbors])
    axes.set(xlabel="neighbors on each side", ylabel="estimate and its interval")
    save(figure, "lepski_selection_definition")

    figure, plots = plt.subplots(1, 2, figsize=(8, 3.6), sharey=True, layout="constrained")
    for axes, last in zip(plots, (3, 9), strict=True):
        draw_intervals(axes, np.array([0, 5, last]), np.array([4, 2, 1]), 2)
        axes.set_xticks(range(3), ["1 s", "4 s", "16 s"])
        axes.set(title=f"last estimate {last}", xlabel="window")
    plots[0].set_ylabel("degrees above normal")
    save(figure, "lepski_selection_example")


def fit_line(x: np.ndarray, y: np.ndarray, place: float, bandwidth: float) -> np.ndarray:
    """Return the slope of the local line and its value at a place."""
    weights = np.maximum(1 - ((x - place) / bandwidth) ** 2, 0)
    return np.polyfit(x - place, y, 1, w=np.sqrt(weights))


def draw_bandwidth() -> None:
    """Show one prediction, curves for three bandwidths, and the example."""
    generator = np.random.default_rng(4)
    x = np.linspace(0, 1, 30)
    y = np.sin(6 * x) + generator.normal(0, 0.2, size=30)
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9), layout="constrained")
    others = np.arange(30) != 9
    weights = np.maximum(1 - ((x - x[9]) / 0.15) ** 2, 0)[others]
    left.scatter(x[others], y[others], c=weights, cmap="Blues", vmin=-0.4, edgecolors=GRAY)
    slope, value = fit_line(x[others], y[others], x[9], 0.15)
    around = np.array([-0.15, 0.15])
    left.plot(x[9] + around, value + slope * around, color=BLUE, label="line through neighbors")
    left.plot([x[9]] * 2, [y[9], value], color=ORANGE, label="prediction error")
    left.plot(x[9], y[9], "o", color=ORANGE)
    left.set(xlabel="x", ylabel="y")
    left.legend(loc="lower left")
    right.plot(x, y, "o", color=LIGHT)
    places = np.linspace(0, 1, 201)
    for bandwidth, color, style in ((0.05, GRAY, ":"), (0.15, ORANGE, "-"), (1, BLUE, "--")):
        curve = [fit_line(x, y, place, bandwidth)[1] for place in places]
        right.plot(places, curve, style, color=color, label=f"bandwidth {bandwidth}")
    right.set(xlabel="x")
    right.legend(loc="lower left")
    save(figure, "local_polynomial_bandwidth_definition")

    figure, axes = plt.subplots(figsize=(5, 3.6), layout="constrained")
    axes.plot([0, 1, 2], [0, 1, 0], "o", color=BLUE, label="measured")
    axes.plot([0, 1, 2], [1, 0, 1], "^", color=GRAY, label="predicted, bandwidth 1.5")
    axes.plot([0, 1, 2], [8 / 13, 0, 8 / 13], "s", color=ORANGE, label="predicted, bandwidth 3")
    axes.set(xlabel="place", ylabel="value", xticks=[0, 1, 2], ylim=(-0.15, 1.7))
    axes.legend(loc="upper center")
    save(figure, "local_polynomial_bandwidth_example")


if __name__ == "__main__":
    draw_isotonic()
    draw_convex()
    draw_selection()
    draw_bandwidth()
