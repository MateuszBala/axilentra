"""Generate the figures of the pages on copulas.

The figures of the advanced examples are drawn from the variables of the code on their page, so
both always use the same data. Run from the repository root:

    uv run --extra pyvinecopulib --with matplotlib python docs/theory/probability/assets/copulas.py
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
import pyvinecopulib as pv

from axilentra.probability import empirical_copula, vine_copula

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


def run_example(page: str, number: int = -1) -> Example:
    """Run one example of a page, by default the last one, and return its variables."""
    text = (ASSETS.parent / f"{page}.md").read_text(encoding="utf-8")
    code = re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)[number]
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


def draw_structure() -> None:
    """Draw the pairs of a chain and of a star, tree by tree."""
    places = {
        "chain": np.array([[0, 0], [1, 0], [2, 0], [3, 0]]),
        "star": np.array([[1.5, 0], [1.5, 1.1], [0.3, -0.7], [2.7, -0.7]]),
    }
    pairs = {
        "chain": [
            [(0, 1, ""), (1, 2, ""), (2, 3, "")],
            [(0, 2, "given 1"), (1, 3, "given 2")],
            [(0, 3, "given 1, 2")],
        ],
        "star": [
            [(0, 1, ""), (0, 2, ""), (0, 3, "")],
            [(1, 2, "given 0"), (1, 3, "given 0")],
            [(2, 3, "given 0, 1")],
        ],
    }
    figure, panels = plt.subplots(2, 3, figsize=(9.5, 4.8))
    for row, (name, points) in zip(panels, places.items(), strict=True):
        for tree, (axes, lines) in enumerate(zip(row, pairs[name], strict=True), start=1):
            for first, second, label in lines:
                start, end = points[first], points[second]
                # In a chain, arcs pass above or below the columns between the ends.
                side = (1 if first == 0 else -1) if name == "chain" and tree > 1 else 0
                steps = np.linspace(0, 1, 50)[:, None]
                curve = start + steps * (end - start)
                curve[:, 1] += side * 0.9 * np.sin(np.pi * steps[:, 0])
                axes.plot(*curve.T, color=BLUE if tree == 1 else ORANGE, linewidth=2, zorder=1)
                middle = curve[25] + (0, side * 0.12)
                if name == "star" and label:
                    middle = curve[25] + ((-0.45, 0.12) if second == 2 else (0.45, 0.12))
                    middle = curve[25] - (0, 0.32) if tree == 3 else middle
                axes.text(
                    *middle, label, ha="center", va="top" if side < 0 else "bottom", fontsize=9
                )
            used = {column for first, second, _ in lines for column in (first, second)}
            for column, place in enumerate(points):
                color = "white" if column in used else PALE
                axes.plot(*place, "o", color=color, markeredgecolor="black", markersize=20)
                axes.text(*place, str(column), ha="center", va="center")
            axes.set(xlim=(-0.5, 3.5), ylim=(-1.35, 1.45), title=f"{name}, tree {tree}")
            axes.axis("off")
    save(figure, "vine_copula_structure")


def draw_families() -> None:
    """Draw points of six families with the same strength."""
    families = (
        ("normal", pv.BicopFamily.gaussian, [[0.7071]]),
        ("Student t, 3 degrees of freedom", pv.BicopFamily.student, [[0.7071], [3]]),
        ("Clayton", pv.BicopFamily.clayton, [[2]]),
        ("Gumbel", pv.BicopFamily.gumbel, [[2]]),
        ("Frank", pv.BicopFamily.frank, [[5.7363]]),
        ("Joe", pv.BicopFamily.joe, [[2.8562]]),
    )
    figure, panels = plt.subplots(2, 3, figsize=(9.5, 6.6), sharex=True, sharey=True)
    for axes, (name, family, parameters) in zip(panels.flat, families, strict=True):
        copula = pv.Bicop(family=family, parameters=np.array(parameters, dtype=float))
        print("families:", name, "tau", round(copula.tau, 3))
        axes.scatter(*copula.sample(1000, seeds=[1, 2, 3]).T, s=5, color=BLUE)
        axes.set(title=name, xlim=(0, 1), ylim=(0, 1), aspect="equal")
    figure.supxlabel("position in the first variable")
    figure.supylabel("position in the second variable")
    save(figure, "vine_copula_families")


def draw_given() -> None:
    """Draw two variables before and after removing the influence of a third one."""
    middle, first, third = np.random.default_rng(4).random((3, 600))
    draw = run_example("vine_copula")["draw"]
    values = draw(first, middle, 2), draw(third, middle, 2)
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 4.7))
    left.scatter(*values, s=8, color=BLUE)
    right.scatter(first, third, s=8, color=ORANGE)
    left.set(title="Positions", xlabel="variable 1", ylabel="variable 3")
    right.set(title="Given the variable 2", xlabel="variable 1, given 2")
    right.set_ylabel("variable 3, given 2")
    for axes in (left, right):
        axes.set(xlim=(0, 1), ylim=(0, 1), aspect="equal")
    save(figure, "vine_copula_given")


def draw_river(example: Example) -> None:
    """Draw the exact and the estimated density along two lines."""
    density, conditional = example["density"], example["h"]
    grid = np.linspace(0.02, 0.98, 97)
    half = np.full_like(grid, 0.5)
    lines = (
        ("All three gauges at the same position", (grid, grid, grid), "position of all gauges"),
        ("First and third gauge in the middle", (half, grid, half), "position of the second gauge"),
    )
    figure, panels = plt.subplots(1, 2, figsize=(9.5, 4.2))
    for axes, (title, (a, b, c), label) in zip(panels, lines, strict=True):
        exact = density(a, b) * density(b, c) * density(conditional(a, b), conditional(c, b))
        points = np.column_stack([a, b, c])
        estimated = vine_copula(example["levels"], points, [0, 1, 2]).density
        print("river:", title, exact[[0, 3, 48, 96]].round(2), "max", exact.max().round(2))
        axes.plot(grid, exact, color=BLUE, linewidth=4, alpha=0.5, label="exact")
        axes.plot(grid, estimated, color=ORANGE, linestyle="--", label="estimated")
        axes.axhline(1, color=GRAY, linestyle=":", label="unrelated gauges")
        axes.set(title=title, xlabel=label, ylabel="density", xlim=(0, 1))
        axes.legend()
    panels[0].set_yscale("log")
    panels[1].set_ylim(0, None)
    save(figure, "vine_copula_example")


def draw_ferry_data(example: Example) -> None:
    """Draw the days of the ferry, and mark the longest delays."""
    days = example["days"]
    limits = np.quantile(days, 0.95, axis=0)
    long = days[:, 2] > limits[2]
    storm = np.all(days[:, :2] > limits[:2], axis=1)
    print(
        "ferry: storms", storm.sum(), "with long delay", (storm & long).sum(), limits, days.max(0)
    )
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 4.2))
    for axes, column in ((left, 0), (right, 1)):
        axes.scatter(days[~long, column], days[~long, 2], s=8, color=LIGHT)
        axes.scatter(days[long, column], days[long, 2], s=14, color=ORANGE, label="longest 5%")
        axes.axvline(limits[column], **LEVEL)
        axes.axhline(limits[2], **LEVEL)
        axes.set_ylabel("delay, minutes")
        axes.legend(loc="upper left")
    left.set(xlabel="wind, meters per second", title="Wind and delay")
    right.set(xlabel="wave height, meters", title="Wave and delay")
    save(figure, "vine_copula_data")


def draw_ferry_result(example: Example) -> None:
    """Draw the density of the delay in a storm and on an ordinary day."""
    grid = example["grid"]
    figure, panels = plt.subplots(1, 2, figsize=(9.5, 4.2))
    edges = np.linspace(0, 1, 2001)
    for axes, position in zip(panels, (0.95, 0.5), strict=True):
        conditional, low = example["h"], 1 - position
        wind = example["norm"].ppf(conditional(low, low, 2))
        delay = example["norm"].ppf(conditional(1 - edges[1:-1], low, 1.5))
        chances = 1 - example["norm"].cdf((delay - 0.3 * wind) / np.sqrt(1 - 0.3**2))
        truth = np.diff(np.concatenate([[0], chances, [1]])) * 2000
        vine, normal = example["curves"][position]
        axes.plot(grid, truth, color=PALE, linewidth=6, label="truth")
        axes.plot(grid, vine / np.nanmean(vine), color=BLUE, label="vine copula")
        axes.plot(grid, normal / normal.mean(), color=ORANGE, linestyle="--", label="normal model")
        axes.axvline(0.95, **LEVEL)
        axes.set(xlabel="position of the delay", ylabel="density", xlim=(0, 1))
        axes.set_ylim(0, 1.15 * truth[20:-20].max())
        axes.legend(loc="upper left" if position > 0.9 else "lower center")
        print("ferry result:", position, truth[[1000, 1900, 1999]].round(2), np.isnan(vine).sum())
    panels[0].set_title("Strong wind and high waves (position 0.95)")
    panels[1].set_title("An ordinary day (position 0.5)")
    save(figure, "vine_copula_advanced")


if __name__ == "__main__":
    draw_definition()
    draw_limits()
    draw_example()
    example = run_example("empirical_copula")
    draw_data(example)
    draw_advanced(example)
    draw_structure()
    draw_families()
    draw_given()
    draw_river(run_example("vine_copula", -2))
    ferry = run_example("vine_copula")
    draw_ferry_data(ferry)
    draw_ferry_result(ferry)
