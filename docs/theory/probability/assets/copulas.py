"""Generate the figures of the pages on copulas.

The figures of the advanced examples are drawn from the variables of the code on their page, so
both always use the same data. Run from the repository root:

    uv run --with matplotlib python docs/theory/probability/assets/copulas.py
"""

import contextlib
import io
import re
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.probability import empirical_copula

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
LIGHT = "#9bbfdd"
PALE = "#dddddd"
LEVEL = {"color": "black", "linestyle": "--", "linewidth": 1}
LEAVES = np.array([[4.9, 9.9], [4.4, 8.5], [5.1, 9.6], [4.3, 8.8], [4.7, 9.1]])
Example = dict[str, Any]

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update(
    {"svg.hashsalt": "axilentra", "axes.grid": True, "axes.axisbelow": True, "grid.alpha": 0.3}
)


def run_example(page: str) -> Example:
    """Run the last example of a page and return its variables."""
    text = (ASSETS.parent / f"{page}.md").read_text(encoding="utf-8")
    code = re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)[-1]
    variables: Example = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code, page, "exec"), variables)
    return variables


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / f"{name}.svg", metadata={"Date": None})
    plt.close(figure)


def find_positions(values: np.ndarray) -> np.ndarray:
    """Return the positions of values without ties within their columns."""
    return (values.argsort(axis=0).argsort(axis=0) + 1) / (len(values) + 1)


def draw_definition() -> None:
    """Draw the same rows as values and as positions."""
    generator = np.random.default_rng(3)
    first, chance = generator.random((2, 300))
    second = ((chance ** (-2 / 3) - 1) / first**2 + 1) ** -0.5
    values = np.column_stack([-2 * np.log(1 - first), 20 * np.exp(1.2 * 3 * second)])
    positions = find_positions(values)
    both = np.all(positions <= 0.3, axis=1)
    print("definition: highlighted points", both.sum(), "ranges", values.min(0), values.max(0))

    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 4.4))
    for axes, table in ((left, values), (right, positions)):
        axes.scatter(*table[~both].T, s=12, color=LIGHT, label="other rows")
        axes.scatter(*table[both].T, s=16, color=ORANGE, label="both in the lowest 30%")
    right.fill_between([0, 0.3], 0, 0.3, color=ORANGE, alpha=0.15, linewidth=0)
    right.plot([0.3, 0.3, 0], [0, 0.3, 0.3], **LEVEL)
    left.set(xlabel="first variable, in its unit", ylabel="second variable, in its unit")
    left.set(ylim=(0, 850), title="Values")
    left.legend(loc="upper right")
    right.set(xlabel="position in the first variable", ylabel="position in the second variable")
    right.set(xlim=(0, 1), ylim=(0, 1), aspect="equal", title="Positions")
    save(figure, "empirical_copula_definition")


def draw_limits() -> None:
    """Draw the three reference cases, and repeated samples of independent variables."""
    generator = np.random.default_rng(5)
    count = 50
    grid = np.linspace(0, 1, 2001)
    diagonal = np.column_stack([grid, grid])
    order = np.arange(count)
    independent = np.column_stack([order, generator.permutation(count)])
    cases = (
        ("always the same order", np.column_stack([order, order]), grid, BLUE),
        ("independent", independent, grid**2, GRAY),
        ("opposite order", np.column_stack([order, -order]), np.maximum(2 * grid - 1, 0), ORANGE),
    )
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 4.2), sharey=True)
    for label, table, limit, color in cases:
        left.plot(grid, limit, color=color, linewidth=6, alpha=0.25)
        left.plot(grid, empirical_copula(table, diagonal), color=color, linewidth=1.3, label=label)
    left.set(title="Three reference cases, 50 rows", ylabel="share of rows low in both")
    left.legend(loc="upper left")
    middle = []
    for number in range(30):
        shares = empirical_copula(generator.random((count, 2)), diagonal)
        middle.append(shares[1000])
        label = "30 tables with 50 rows" if number == 0 else None
        right.plot(grid, shares, color="#999999", linewidth=0.7, label=label)
    print("limits: shares at 0.5 from", min(middle), "to", max(middle))
    right.plot(grid, grid**2, color=BLUE, linewidth=2, label="product")
    right.set(title="Independent variables: only chance")
    right.legend(loc="upper left")
    for axes in (left, right):
        axes.set(xlabel="position, the same in both variables", xlim=(0, 1), ylim=(0, 1))
    save(figure, "empirical_copula_limits")


def draw_example() -> None:
    """Draw the positions of the five leaves and the whole empirical copula."""
    positions = find_positions(LEAVES)
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 4.6))
    left.fill_between([0, 0.5], 0, 0.5, color=ORANGE, alpha=0.15, linewidth=0)
    left.plot([0.5, 0.5, 0], [0, 0.5, 0.5], **LEVEL)
    for number, (width, length) in enumerate(positions, start=1):
        color = ORANGE if max(width, length) <= 0.5 else BLUE
        left.plot(width, length, "o", color=color, markersize=8, zorder=3)
        left.annotate(f"leaf {number}", (width, length), (8, 6), textcoords="offset points")
    left.set_title("Positions of the leaves")

    edges = np.arange(7) / 6
    starts = edges[:-1]
    corners = np.array([[width, length] for length in starts for width in starts])
    shares = empirical_copula(LEAVES, corners + 1e-9).reshape(6, 6)
    right.pcolormesh(edges, edges, shares, cmap="Blues", vmin=0, vmax=1.4, edgecolor="white")
    for row, length in enumerate(starts):
        for column, width in enumerate(starts):
            right.text(
                width + 1 / 12,
                length + 1 / 12,
                f"{shares[row, column]:.1f}",
                ha="center",
                va="center",
            )
    right.plot(0.5, 0.5, "o", color=ORANGE, markersize=8)
    right.grid(False)
    right.set_title("Share of the leaves up to each point")
    for axes in (left, right):
        axes.set(xlabel="position of the width", ylabel="position of the length")
        axes.set(xlim=(0, 1), ylim=(0, 1), aspect="equal")
        axes.set_xticks(edges, ["0", "1/6", "2/6", "3/6", "4/6", "5/6", "1"])
        axes.set_yticks(edges, ["0", "1/6", "2/6", "3/6", "4/6", "5/6", "1"])
    save(figure, "empirical_copula_example")


def draw_data(example: Example) -> None:
    """Draw the energy of the wind farms against each other."""
    days = example["days"]
    limits = np.quantile(days, 0.1, axis=0)
    figure, panels = plt.subplots(1, 2, figsize=(9.5, 4.2), sharex=True)
    for axes, column, name in zip(panels, (1, 2), ("South", "East"), strict=True):
        both = np.all(find_positions(days[:, [0, column]]) <= 0.1, axis=1)
        print("data:", name, both.sum(), days[:, column].max())
        axes.scatter(*days[~both][:, [0, column]].T, s=8, color=LIGHT)
        axes.scatter(*days[both][:, [0, column]].T, s=12, color=ORANGE, label="both weak")
        axes.axvline(limits[0], **LEVEL)
        axes.axhline(limits[column], **LEVEL)
        axes.set(
            xlabel="North, MWh per day", ylabel=f"{name}, MWh per day", title=f"North and {name}"
        )
        axes.legend(loc="upper left")
    save(figure, "empirical_copula_data")


def draw_advanced(example: Example) -> None:
    """Draw the days on which both wind farms are weak."""
    positions = example["positions"]
    figure, axes = plt.subplots(figsize=(7.5, 4.6))
    grid = np.geomspace(0.008, 0.62, 200)
    clayton = (2 * grid**-2.0 - 1) ** -0.5
    mirrored = 2 * grid - 1 + (2 * (1 - grid) ** -2.0 - 1) ** -0.5
    for name, truth, color, size in (("South", clayton, ORANGE, 10), ("East", mirrored, BLUE, 6)):
        found, (low, high) = example["results"][name], example["ranges"][name]
        seen = found > 0
        axes.plot(grid, 1000 * truth, color=color, linewidth=1.3)
        axes.vlines(positions, np.maximum(low, 0.05), high, color=color, linewidth=size, alpha=0.3)
        label = f"North and {name}"
        axes.plot(positions[seen], found[seen], "o", color=color, markersize=size, label=label)
    axes.plot(grid, 1000 * grid**2, color=GRAY, linestyle=":", label="independent farms")
    axes.set(xscale="log", yscale="log", xlim=(0.008, 0.62), ylim=(0.05, 700))
    axes.set_xticks(positions, ["lowest 50%", "lowest 10%", "lowest 5%", "lowest 1%"])
    axes.set_xticks([], minor=True)
    axes.set_yticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    axes.set(xlabel="days that count as weak", ylabel="days with both weak, of 1,000")
    axes.legend(loc="upper left")
    save(figure, "empirical_copula_advanced")


if __name__ == "__main__":
    draw_definition()
    draw_limits()
    draw_example()
    example = run_example("empirical_copula")
    draw_data(example)
    draw_advanced(example)
