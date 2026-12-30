"""Generate the figures of the pages on Gaussian mixtures and independent components.

Run from the repository root:

    uv run --all-extras --with matplotlib python docs/theory/statistics/assets/latent_structure.py
"""

import contextlib
import io
import math
import random
import re
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse

from axilentra.statistics import (
    correlation_matrix,
    gaussian_mixture,
    independent_component_analysis,
)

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


def run_example(page: str) -> dict[str, Any]:
    """Run the advanced example of a page and return its variables."""
    text = (ASSETS.parent / f"{page}.md").read_text(encoding="utf-8")
    code = re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)[-1]
    variables: dict[str, Any] = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code, page, "exec"), variables)
    return variables


def normal_density(x: np.ndarray, mean: float, variance: float) -> np.ndarray:
    """Return the density of a normal distribution."""
    return np.exp(-((x - mean) ** 2) / (2 * variance)) / np.sqrt(2 * math.pi * variance)


def climb(values: np.ndarray, means: np.ndarray, steps: int) -> list[float]:
    """Return the log-likelihood after each step of the algorithm for one variable."""
    weights = np.full(len(means), 1 / len(means))
    variances = np.full(len(means), values.var())
    history = []
    for _ in range(steps):
        parts = weights * normal_density(values[:, np.newaxis], means, variances)
        totals = parts.sum(axis=1, keepdims=True)
        history.append(float(np.log(totals).sum()))
        shares = parts / totals
        counts = shares.sum(axis=0)
        weights = counts / len(values)
        means = shares.T @ values / counts
        variances = (shares * (values[:, np.newaxis] - means) ** 2).sum(axis=0) / counts + 1e-3
    return history


def draw_mixture_definition() -> None:
    """Show a mixture as a sum, and the algorithm from several starts."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4))
    grid = np.linspace(-4, 12, 400)
    parts = [0.7 * normal_density(grid, 1, 1), 0.3 * normal_density(grid, 5.5, 4)]
    for part, color, name in zip(parts, (BLUE, ORANGE), ("weight 0.7", "weight 0.3"), strict=True):
        left.plot(grid, part, "--", color=color, label=name)
    left.plot(grid, sum(parts), color=GRAY, linewidth=2, label="sum")
    left.set(xlabel="value", ylabel="density", title="A mixture of two groups")
    left.legend()
    generator = random.Random(5)
    values = np.array([generator.gauss(5 * (i % 5), 0.8) for i in range(300)])
    for number in range(8):
        means = np.array(generator.sample(values.tolist(), 5))
        right.plot(climb(values, means, 60), color=BLUE if number % 2 else ORANGE, alpha=0.8)
    right.set(xlabel="step", ylabel="log-likelihood", title="Eight random starts")
    save(figure, "gaussian_mixture_definition")


def draw_mixture_example() -> None:
    """Show the durations with the densities for one and two groups."""
    durations = np.array([1, 2, 3, 2, 21, 22, 23])
    grid = np.linspace(-15, 40, 800)
    figure, axes = plt.subplots(figsize=(8, 3.8))
    for components, style, color in ((1, "--", ORANGE), (2, "-", BLUE)):
        result = gaussian_mixture(durations[:, np.newaxis], components)
        density = sum(
            weight * normal_density(grid, mean, variance)
            for weight, mean, variance in zip(
                result.weights, result.means[:, 0], result.variances[:, 0], strict=True
            )
        )
        name = "one group" if components == 1 else "two groups"
        axes.plot(grid, density, style, color=color, label=name)
    axes.plot(durations, np.full(7, -0.012), "|", color=GRAY, markersize=14, label="runs")
    axes.set(xlabel="duration above 30 minutes (min)", ylabel="density", title="Seven runs")
    axes.legend()
    save(figure, "gaussian_mixture_example")


def draw_mixture_advanced() -> None:
    """Show the states of the machine and the components for both tables."""
    example = run_example("gaussian_mixture")
    labels, tables = example["labels"], (example["raw"], example["prepared"])
    names = ("temperature", "excess temperature")
    units = ("temperature (°C)", "excess temperature (°C)")

    figure, plots = plt.subplots(1, 2, figsize=(11, 4.2))
    for axes, table, unit in zip(plots, tables, units, strict=True):
        for state, (name, color, marker) in enumerate(
            zip(example["states"], (GRAY, BLUE, ORANGE), "s.x", strict=True)
        ):
            rows = table[labels == state]
            axes.plot(rows[:, 0], rows[:, 1], marker, color=color, markersize=4, label=name)
        axes.set(xlabel="power (kW)", ylabel=unit)
    plots[0].legend()
    save(figure, "gaussian_mixture_data")

    figure, (left, *plots) = plt.subplots(1, 3, figsize=(13, 4.2))
    for name, color, style in zip(names, (ORANGE, BLUE), ("s--", "o-"), strict=True):
        left.plot(example["numbers"], example["criteria"][name], style, color=color, label=name)
    left.set(xlabel="components", ylabel="BIC", title="Number of components")
    left.legend()
    for axes, table, name, unit in zip(plots, tables, names, units, strict=True):
        axes.plot(table[:, 0], table[:, 1], ".", color=LIGHT, markersize=3)
        model = example["models"][name]
        for center, variances in zip(model.means, model.variances, strict=True):
            width, height = 4 * np.sqrt(variances)
            axes.add_patch(
                Ellipse(center, width, height, fill=False, edgecolor=ORANGE, linewidth=2)
            )
            axes.plot(*center, "+", color=ORANGE, markersize=10)
        axes.set(xlabel="power (kW)", ylabel=unit, title=f"Three components: {name}")
    save(figure, "gaussian_mixture_advanced")


def draw_component_definition() -> None:
    """Show sources, mixtures, whitened mixtures, and estimated sources."""
    generator = random.Random(3)
    sources = np.array([[generator.uniform(-1, 1) for _ in range(2)] for _ in range(1200)])
    mixtures = sources @ np.array([[2.0, 1.0], [0.8, 1.6]]).T
    result = independent_component_analysis(mixtures)
    centered = mixtures - mixtures.mean(axis=0)
    values, directions = np.linalg.eigh(centered.T @ centered / len(centered))
    whitened = centered @ directions / np.sqrt(values)
    figure, plots = plt.subplots(1, 4, figsize=(13, 3.6))
    titles = ("Sources", "Mixtures", "Whitened", "Estimated sources")
    for axes, points, title in zip(
        plots, (sources, mixtures, whitened, result.sources), titles, strict=True
    ):
        axes.plot(points[:, 0], points[:, 1], ".", color=BLUE, markersize=3, rasterized=True)
        axes.set(title=title, aspect="equal", xlabel="first", ylabel="second")
    save(figure, "independent_component_analysis_definition")


def draw_component_example() -> None:
    """Follow the four observations through the calculation."""
    levels = np.array([[3, 3], [1, -1], [-1, 1], [-3, -3]])
    root = math.sqrt(2)
    whitened = np.array([[root, 0], [0, root], [0, -root], [-root, 0]])
    sources = np.array([[1, 1], [1, -1], [-1, 1], [-1, -1]])
    figure, plots = plt.subplots(1, 3, figsize=(11.5, 3.9))
    titles = ("Recorded levels", "Whitened", "Sources")
    labels = (("microphone 1", "microphone 2"), ("first", "second"), ("machine 1", "machine 2"))
    for axes, points, title, (x, y) in zip(
        plots, (levels, whitened, sources), titles, labels, strict=True
    ):
        axes.plot(points[:, 0], points[:, 1], "o", color=BLUE)
        for number, point in enumerate(points, start=1):
            axes.annotate(str(number), point, (6, 5), textcoords="offset points")
        limit = 1.35 * np.abs(points).max()
        axes.set(xlabel=x, ylabel=y, title=title, aspect="equal")
        axes.set(xlim=(-limit, limit), ylim=(-limit, limit))
    for effect, style in (((2, 1), "-"), ((1, 2), "--")):
        arrow = {"arrowstyle": "->", "color": ORANGE, "linewidth": 2, "linestyle": style}
        plots[0].annotate("", effect, (0, 0), arrowprops=arrow)
    save(figure, "independent_component_analysis_example")


def draw_component_advanced() -> None:
    """Show the sensors, and both kinds of components next to the true sources."""
    example = run_example("independent_component_analysis")
    shown = slice(0, 600)
    time, sources = example["time"][shown], example["sources"]
    figure, axes = plt.subplots(figsize=(10, 5))
    for number, values in enumerate(example["sensors"][shown].T):
        axes.plot(time, values - 9 * number, color=BLUE, linewidth=0.9)
    axes.set_yticks(-9 * np.arange(6), [f"sensor {number}" for number in range(1, 7)])
    axes.set(xlabel="time (s)", title="Recorded vibration")
    save(figure, "independent_component_analysis_data")

    figure, plots = plt.subplots(3, 2, figsize=(12, 6), sharex=True)
    columns = (
        ("principal component", example["reduced"], ORANGE),
        ("independent component", example["separated"].sources, BLUE),
    )
    for column, (title, estimates, color) in enumerate(columns):
        for row, name in enumerate(example["names"]):
            axes = plots[row, column]
            if column == 0:
                values = estimates[:, row] / estimates[:, row].std()
                label = f"{title} {row + 1}"
            else:
                pairs = np.column_stack([sources[:, row], estimates])
                relations = correlation_matrix(pairs)[0, 1:]
                best = np.abs(relations).argmax()
                values = estimates[:, best] * np.sign(relations[best])
                label = name
            axes.plot(time, values[shown], color=color, linewidth=1.2)
            if column == 1:
                axes.plot(time, sources[shown, row], ":", color="black", linewidth=1.2)
            axes.set_title(label)
    for axes in plots[-1]:
        axes.set_xlabel("time (s)")
    save(figure, "independent_component_analysis_advanced")


if __name__ == "__main__":
    draw_mixture_definition()
    draw_mixture_example()
    draw_mixture_advanced()
    draw_component_definition()
    draw_component_example()
    draw_component_advanced()
