"""Generate the figures of the pages about matrices of low rank.

Run from the repository root:

    uv run --all-extras --with matplotlib python docs/theory/statistics/assets/low_rank_methods.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.statistics import (
    low_rank_approximation,
    nonnegative_matrix_factorization,
    optimal_singular_value_threshold,
    robust_principal_component_analysis,
    singular_value_decomposition,
    singular_value_shrinkage,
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
    figure.savefig(ASSETS / f"{name}.svg", metadata={"Date": None})
    plt.close(figure)


def draw_grids(tables: dict[str, np.ndarray], limit: float, name: str) -> None:
    """Show tables of the same shape with common colors."""
    size = (2.6 * len(tables) + 0.8, 2.6)
    figure, plots = plt.subplots(1, len(tables), figsize=size, layout="constrained")
    for axes, (title, table) in zip(plots, tables.items(), strict=True):
        image = axes.imshow(
            table, cmap="RdBu_r", vmin=-limit, vmax=limit, aspect="auto", interpolation="none"
        )
        axes.set(title=title, xlabel="column")
        axes.grid(False)
    plots[0].set_ylabel("row")
    figure.colorbar(image, ax=plots, label="value")
    save(figure, name)


def make_smooth_table() -> np.ndarray:
    """Return a table of 20 rows and 30 columns with two smooth patterns."""
    rows, columns = np.linspace(0, 1, 20), np.linspace(0, 1, 30)
    first = 2 * np.outer(np.sin(np.pi * rows), np.cos(2 * np.pi * columns))
    return first + np.outer(np.cos(np.pi * rows), np.sin(3 * np.pi * columns))


def draw_low_rank() -> None:
    """Show approximations of several ranks and the example with two shops."""
    data = make_smooth_table() + np.random.default_rng(1).normal(0, 0.4, size=(20, 30))
    tables = {"data": data}
    tables |= {f"rank {rank}": low_rank_approximation(data, rank) for rank in (1, 2, 5)}
    draw_grids(tables, 2.5, "low_rank_approximation_definition")

    figure, axes = plt.subplots(figsize=(4.6, 4.2), layout="constrained")
    axes.plot([0, 2.5], [0, 2.5], color=BLUE, label="common pattern")
    for x, y, name in ((2, 1, "shop 1"), (1, 2, "shop 2")):
        axes.plot([x, 1.5], [y, 1.5], "--", color=GRAY)
        axes.plot(x, y, "o", color=ORANGE)
        axes.annotate(name, (x, y), xytext=(6, 6), textcoords="offset points")
    axes.plot(1.5, 1.5, "s", color=BLUE, label="approximation of both")
    axes.set(xlabel="tea", ylabel="coffee", xlim=(0, 2.6), ylim=(0, 2.6), aspect="equal")
    axes.legend(loc="lower right")
    save(figure, "low_rank_approximation_example")


def draw_threshold() -> None:
    """Show the singular values of noise with the theory, and the example."""
    size = 1000
    noise = np.random.default_rng(1).normal(size=(size, size))
    values = singular_value_decomposition(noise).singular_values / size**0.5
    figure, axes = plt.subplots(figsize=(7, 3.8), layout="constrained")
    axes.hist(values, bins=40, density=True, color=LIGHT, label="noise")
    x = np.linspace(0, 2, 400)
    axes.plot(x, np.sqrt(4 - x**2) / np.pi, color=BLUE, label="theory")
    lines = (
        ("median 0.81", float(np.median(values)), GRAY, ":"),
        ("largest value of noise 2", 2, GRAY, "--"),
        ("threshold 2.31", 4 / 3**0.5, ORANGE, "-"),
    )
    for name, position, color, style in lines:
        axes.axvline(position, color=color, linestyle=style, label=name)
    axes.set(xlabel=r"singular value / ($\sqrt{N}\sigma$)", ylabel="density", xlim=(0, 3.9))
    axes.legend(loc="upper right")
    save(figure, "optimal_singular_value_threshold_definition")

    figure, axes = plt.subplots(figsize=(4.6, 3.6), layout="constrained")
    axes.bar([1, 2, 3], [10, 1, 1], color=[ORANGE, LIGHT, LIGHT])
    limit = optimal_singular_value_threshold(np.diag([10, 1, 1]))
    axes.axhline(limit, color=GRAY, linestyle="--")
    axes.text(3.4, limit + 0.2, f"threshold {limit:.2f}", ha="right")
    axes.set(xlabel="number of the singular value", ylabel="singular value", xticks=[1, 2, 3])
    save(figure, "optimal_singular_value_threshold_example")


def draw_shrinkage() -> None:
    """Show the weights of singular values, and the example."""
    figure, axes = plt.subplots(figsize=(5.4, 4.4), layout="constrained")
    y = np.linspace(0, 5, 1001)
    weights = np.sqrt(np.maximum(y**2 - 4, 0))
    limit = 4 / 3**0.5
    axes.plot(y, y, ":", color=GRAY, label="no change")
    axes.plot(y, np.where(y >= limit, y, 0), "--", color=ORANGE, label="threshold")
    axes.plot(y, weights, color=BLUE, label="shrinkage")
    axes.set(xlabel="singular value $y$ of the data", ylabel="weight in the result")
    axes.legend(loc="upper left")
    save(figure, "singular_value_shrinkage_definition")

    before = np.array([5, 3, 1, 0])
    result = singular_value_shrinkage(np.diag(before), noise_level=1)
    figure, axes = plt.subplots(figsize=(5.4, 3.6), layout="constrained")
    position = np.arange(1, 5)
    axes.bar(position - 0.2, before, 0.4, color=LIGHT, label="data")
    axes.bar(position + 0.2, np.diag(result), 0.4, color=BLUE, label="result")
    axes.axhline(4, color=GRAY, linestyle="--", label="limit")
    axes.set(xlabel="number of the singular value", ylabel="singular value", xticks=position)
    axes.legend()
    save(figure, "singular_value_shrinkage_example")


def draw_robust() -> None:
    """Show both parts of a simulated table, and the example with four scales."""
    generator = np.random.default_rng(2)
    errors = np.zeros((20, 30))
    places = generator.choice(errors.size, 25, replace=False)
    errors.flat[places] = generator.choice([-6, 6], size=25)
    result = robust_principal_component_analysis(make_smooth_table() + errors)
    tables = {
        "data": make_smooth_table() + errors,
        "low rank": result.low_rank,
        "sparse": result.sparse,
    }
    draw_grids(tables, 5, "robust_principal_component_analysis_definition")

    readings = np.ones((4, 4))
    readings[0, 0] = 11
    bars = {
        "data": (readings, LIGHT),
        "ordinary, rank 1": (low_rank_approximation(readings, 1), ORANGE),
        "robust": (robust_principal_component_analysis(readings).low_rank, BLUE),
    }
    figure, axes = plt.subplots(figsize=(6, 3.6), layout="constrained")
    for shift, (name, (table, color)) in zip((-0.27, 0, 0.27), bars.items(), strict=True):
        axes.bar(np.arange(1, 5) + shift, table[0], 0.27, color=color, label=name)
    axes.set(xlabel="part", ylabel="weight on the first scale (kg)", xticks=[1, 2, 3, 4])
    axes.legend()
    save(figure, "robust_principal_component_analysis_example")


def draw_nonnegative() -> None:
    """Show unique and not unique components, and the example with three drinks."""
    generator = np.random.default_rng(3)
    figure, plots = plt.subplots(1, 2, figsize=(8.6, 4.2), layout="constrained")
    cases = (("unique", (15, 70), None), ("not unique", (33, 55), (5, 85)))
    for axes, (title, limits, wider) in zip(plots, cases, strict=True):
        angles = np.radians(np.append(generator.uniform(*limits, size=20), limits))
        lengths = generator.uniform(0.4, 0.95, size=22)
        axes.plot(lengths * np.cos(angles), lengths * np.sin(angles), "o", color=ORANGE)
        inner = limits if wider is None else (22, 68)
        for pair, style in ((inner, "-"), (wider, "--")):
            for angle in np.radians(pair or ()):
                x, y = np.cos(angle), np.sin(angle)
                properties = {"arrowstyle": "->", "color": BLUE, "linestyle": style, "lw": 1.8}
                axes.annotate("", (x, y), xytext=(0, 0), arrowprops=properties)
        axes.set(title=title, xlabel="variable 1", ylabel="variable 2", aspect="equal",
                 xlim=(0, 1.05), ylim=(0, 1.05))  # fmt: skip
    save(figure, "nonnegative_matrix_factorization_definition")

    result = nonnegative_matrix_factorization([[3, 4, 0], [0, 0, 2], [6, 8, 1]], 2)
    figure, axes = plt.subplots(figsize=(5, 3.6), layout="constrained")
    names = ["drink 1", "drink 2", "drink 3"]
    first, second = result.scores.T
    axes.bar(names, first, color=BLUE, label="component 1 (sugar and juice)")
    axes.bar(names, second, bottom=first, color=ORANGE, label="component 2 (salt)")
    axes.set(ylabel="amount", ylim=(0, 14))
    axes.legend(loc="upper left")
    save(figure, "nonnegative_matrix_factorization_example")


if __name__ == "__main__":
    draw_low_rank()
    draw_threshold()
    draw_shrinkage()
    draw_robust()
    draw_nonnegative()
