"""Generate the figures of the pages on the distances between discrete distributions.

The figures of the advanced examples are drawn from the variables of the code on their page, so
both always use the same data. Run from the repository root:

    uv run --with matplotlib python docs/theory/probability/assets/probability_distances.py
"""

import contextlib
import io
import math
import re
from pathlib import Path
from statistics import NormalDist
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.probability import minkowski_distance, total_variation_distance

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
LIGHT = "#9bbfdd"
LEVEL = {"color": "black", "linestyle": "--", "linewidth": 1}
Example = dict[str, Any]

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update(
    {"svg.hashsalt": "axilentra", "axes.grid": True, "axes.axisbelow": True, "grid.alpha": 0.3}
)


def run_examples(page: str) -> list[Example]:
    """Run the examples of a page and return the variables of each one."""
    text = (ASSETS.parent / f"{page}.md").read_text(encoding="utf-8")
    results = []
    for code in re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL):
        variables: Example = {}
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(code, page, "exec"), variables)
        results.append(variables)
    return results


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / f"{name}.svg", metadata={"Date": None})
    plt.close(figure)


def draw_bar_groups(
    axes: plt.Axes, names: list[str], groups: dict[str, Any], colors: tuple[str, ...]
) -> None:
    """Draw several bars next to each other for each name."""
    width = 0.8 / len(groups)
    for number, ((label, heights), color) in enumerate(zip(groups.items(), colors, strict=True)):
        shift = (number - (len(groups) - 1) / 2) * width
        axes.bar(np.arange(len(names)) + shift, heights, width * 0.92, color=color, label=label)
    axes.set_xticks(range(len(names)), names)
    axes.grid(visible=False, axis="x")


def draw_variation_definition() -> None:
    """Show the common part of two distributions and the level by chance."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    x = np.linspace(-3.5, 4.5, 401)
    first, second = (np.array([NormalDist(mean).pdf(v) for v in x]) for mean in (0, 1))
    left.fill_between(x, np.minimum(first, second), color=LIGHT, label="common part, 1 − V")
    left.plot(x, first, color=BLUE, label="mean 0")
    left.plot(x, second, "--", color=ORANGE, label="mean 1")
    left.set(xlabel="value", ylabel="density", title="Two normal distributions", ylim=(0, 0.56))
    left.legend(fontsize="small", loc="upper right")
    generator = np.random.default_rng(0)
    sizes = np.array([50, 100, 200, 500, 1000, 2000, 5000])
    for cells, color, style in ((100, GRAY, "^"), (20, ORANGE, "s"), (5, BLUE, "o")):
        shares = np.full(cells, 1 / cells)
        line = np.sqrt((cells - 1) / (math.pi * sizes))
        means = [
            np.mean(
                [
                    total_variation_distance(*generator.multinomial(size, shares, 2) / size)
                    for _ in range(400)
                ]
            )
            for size in sizes
        ]
        right.plot(sizes, line, color=color)
        right.plot(sizes, means, style, color=color, markersize=5, label=f"{cells} cells")
    right.set(xscale="log", xlabel="size of each sample", ylabel="mean distance", ylim=(0, 0.85))
    right.set_title("Samples without a real difference")
    right.legend(fontsize="small")
    save(figure, "total_variation_distance_definition")


def draw_variation_example(example: Example) -> None:
    """Show the shares of the ways of paying and their changes."""
    first, second = example["first_year"], example["second_year"]
    names = ["cash", "card", "phone"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.7))
    groups = {"first year": first, "second year": second}
    draw_bar_groups(left, names, groups, (LIGHT, BLUE))
    left.set(ylabel="share of the customers", title="Data")
    left.legend(fontsize="small")
    change = second - first
    right.bar(names, change, color=[BLUE if value > 0 else ORANGE for value in change])
    right.axhline(0, color="black", linewidth=1)
    right.set(ylabel="change of the share", title="Changes")
    right.grid(visible=False, axis="x")
    save(figure, "total_variation_distance_example")


def draw_variation_advanced(example: Example) -> None:
    """Show the tables of both machines, and the distance of each feature."""
    tables = {"First machine": example["first"], "Second machine": example["second"]}
    figure, places = plt.subplots(1, 2, figsize=(8.5, 3.7))
    for axes, (title, table) in zip(places, tables.items(), strict=True):
        shares = table / table.sum()
        axes.imshow(shares, cmap="Blues", vmin=0, vmax=0.6)
        for (row, column), share in np.ndenumerate(shares):
            axes.text(column, row, f"{share:.1%}", ha="center", va="center")
        axes.set_xticks([0, 1], ["light", "dark"])
        axes.set_yticks([0, 1], ["smooth", "rough"])
        axes.set(xlabel="color", ylabel="edge", title=title)
        axes.grid(visible=False)
    save(figure, "total_variation_distance_data")

    first, second, compare = example["first"], example["second"], example["compare"]
    pairs = [
        compare(first.sum(axis=1), second.sum(axis=1)),
        compare(first.sum(axis=0), second.sum(axis=0)),
        compare(first.ravel(), second.ravel()),
    ]
    distances, levels = np.transpose(pairs)
    figure, axes = plt.subplots(figsize=(6.5, 3.7))
    groups = {"distance": distances, "level by chance": levels}
    draw_bar_groups(axes, ["edge", "color", "both"], groups, (BLUE, LIGHT))
    axes.set(xlabel="compared features", ylabel="total variation distance")
    axes.legend(fontsize="small", loc="upper left")
    save(figure, "total_variation_distance_advanced")


def draw_bhattacharyya_definition() -> None:
    """Show three lists as points of a circle, and the distances against the angle."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4.1))
    angles = np.linspace(0, math.pi / 2, 201)
    left.plot(np.cos(angles), np.sin(angles), color=GRAY)
    for share, label, color in ((0.36, "p", BLUE), (0.5, "s", GRAY), (0.64, "q", ORANGE)):
        x, y = math.sqrt(share), math.sqrt(1 - share)
        left.plot([0, x], [0, y], color=color, linewidth=1)
        left.plot(x, y, "o", color=color)
        left.annotate(f"{label} = ({share:g}, {1 - share:g})", (x, y), (x + 0.03, y + 0.03))
    left.set(xlim=(0, 1.3), ylim=(0, 1.1), aspect="equal", title="Lists as points")
    left.set(xlabel="root of the first probability", ylabel="root of the second probability")
    degrees = np.degrees(angles[:-1])
    overlap = np.cos(angles[:-1])
    right.plot(degrees, -np.log(overlap), color=BLUE, label="Bhattacharyya distance")
    right.plot(degrees, 1 - overlap, "--", color=ORANGE, label="squared Hellinger distance")
    right.set(xlabel="angle (degrees)", ylabel="distance", ylim=(0, 3), title="Both distances")
    right.legend(fontsize="small")
    save(figure, "bhattacharyya_distance_definition")


def draw_bhattacharyya_example(example: Example) -> None:
    """Show the shares of three years, and the direct way next to two steps."""
    figure, places = plt.subplots(1, 3, figsize=(10, 3.6))
    places[0].bar(["first", "second", "third"], example["years"][:, 0], color=LIGHT)
    places[0].set(xlabel="year", ylabel="share paid by phone", title="Data")
    for axes, (name, ways) in zip(places[1:], example["ways"].items(), strict=True):
        axes.bar(["direct", "two steps"], ways, color=[BLUE, ORANGE])
        axes.set(ylabel="distance", title=name)
    for axes in places:
        axes.grid(visible=False, axis="x")
    save(figure, "bhattacharyya_distance_example")


def draw_bhattacharyya_advanced(example: Example) -> None:
    """Show the numbers of fitting parts, and the error with its limits."""
    figure, places = plt.subplots(1, 2, figsize=(10, 3.7))
    for axes, count in zip(places, (5, example["enough"]), strict=True):
        for share, color, label in ((0.5, ORANGE, "second machine"), (0.8, BLUE, "first machine")):
            heights = example["fitting_parts"](count, share)
            axes.bar(range(count + 1), heights, color=color, alpha=0.6, label=label)
        axes.set(xlabel="number of fitting parts", title=f"{count} inspected parts")
    places[0].set_ylabel("probability")
    places[0].legend(fontsize="small")
    save(figure, "bhattacharyya_distance_data")

    figure, axes = plt.subplots(figsize=(7, 4))
    counts = example["counts"]
    axes.plot(counts, example["upper"], "--", color=ORANGE, label="upper limit")
    axes.plot(counts, example["exact"], color=BLUE, linewidth=2, label="exact error")
    axes.plot(counts, example["lower"], ":", color=GRAY, label="lower limit")
    axes.axhline(0.05, **LEVEL)
    for number, name in ((example["enough"], "exact"), (example["plan"], "upper")):
        axes.plot(number, example[name][number - 1], "o", color="black", markersize=5)
        axes.annotate(f"{number} parts", (number, 0.05), (number + 0.5, 0.062))
    axes.set(yscale="log", xlabel="inspected parts", ylabel="probability of an error")
    axes.legend(fontsize="small", loc="lower left")
    save(figure, "bhattacharyya_distance_advanced")


def draw_minkowski_definition() -> None:
    """Show the distance of two shops against the power, and the effect of splitting cells."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    last_year = [0.30, 0.30, 0.20, 0.15, 0.05, 0]
    powers = np.linspace(1, 10, 181)
    for shares, color, style, label in (
        ([0.40, 0.20, 0.20, 0.15, 0.05, 0], BLUE, "-", "first shop: one large move"),
        ([0.36, 0.24, 0.26, 0.09, 0.05, 0], ORANGE, "--", "second shop: smaller moves"),
    ):
        distances = [minkowski_distance(last_year, shares, power) for power in powers]
        left.plot(powers, distances, style, color=color, label=label)
    left.set(xlabel="power", ylabel="distance", title="Choice of the power", ylim=(0, 0.26))
    left.legend(fontsize="small")

    parts = np.arange(1, 101)
    first, second = np.array([0.5, 0.5]), np.array([0.25, 0.75])
    for power, color, style, label in (
        (1, GRAY, "-", "power 1"),
        (2, BLUE, "-", "power 2"),
        (math.inf, ORANGE, "-", "infinite power"),
    ):
        split = [
            minkowski_distance(np.repeat(first / c, c), np.repeat(second / c, c), power)
            for c in parts
        ]
        right.plot(parts, np.divide(split, split[0]), style, color=color, label=label)
    wide = [
        minkowski_distance(
            np.repeat(first / c, c), np.repeat(second / c, c), 2, widths=np.full(2 * c, 1 / c)
        )
        for c in parts
    ]
    right.plot(
        parts, np.divide(wide, wide[0]), ":", color="black", linewidth=3, label="with widths"
    )
    right.set(xscale="log", yscale="log", xlabel="parts of each cell", ylabel="relative distance")
    right.set_title("The same distributions in finer cells")
    right.legend(fontsize="small", loc="lower left")
    save(figure, "minkowski_distance_definition")


def draw_minkowski_example(example: Example) -> None:
    """Show the densities of the weights in both offices."""
    figure, places = plt.subplots(1, 2, figsize=(10, 3.7))
    for axes, (office, limits) in zip(places, example["limits"].items(), strict=True):
        widths = np.diff(limits)
        axes.stairs(example["may"] / widths, limits, fill=True, color=LIGHT, label="May")
        axes.stairs(
            example["june"] / widths, limits, baseline=None, color=BLUE, linewidth=2, label="June"
        )
        axes.set(xlabel="weight (kg)", title=office.capitalize())
        axes.legend(fontsize="small")
    places[0].set_ylabel("density (1/kg)")
    save(figure, "minkowski_distance_example")


def draw_minkowski_advanced(example: Example) -> None:
    """Show the service times in two kinds of cells, and the distance for all widths."""
    figure, places = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    x = np.linspace(0, 8, 201)
    samples = (("before", 2, ORANGE), ("after", 1, BLUE))
    for axes, width in zip(places, (0.5, 0.05), strict=True):
        limits = np.linspace(0, 8, round(8 / width) + 1)
        for name, mean, color in samples:
            heights = example["sample_shares"](example[name], limits) / width
            axes.stairs(heights, limits, fill=True, color=color, alpha=0.45, label=name)
            axes.plot(x, np.exp(-x / mean) / mean, color=color, linewidth=1)
        axes.set(xlabel="service time (minutes)", title=f"Cells of {width:g} minutes")
    places[0].set_ylabel("density (1/minute)")
    places[0].legend(fontsize="small")
    save(figure, "minkowski_distance_data")

    figure, axes = plt.subplots(figsize=(7, 4.2))
    columns = (
        ("samples, without widths", ORANGE, "s--"),
        ("samples, with widths", BLUE, "o-"),
        ("true probabilities, with widths", GRAY, "^-"),
        ("root of the part of chance", LIGHT, "d-"),
    )
    for distances, (label, color, style) in zip(example["distances"].T, columns, strict=True):
        axes.plot(example["cells"], distances, style, color=color, markersize=5, label=label)
    axes.axhline(1 / math.sqrt(12), **LEVEL)
    axes.set(xscale="log", xlabel="width of the cells (minutes)", ylabel="distance", ylim=(0, 0.48))
    axes.set_xticks([2, 1, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01])
    axes.xaxis.set_major_formatter("{x:g}")
    axes.minorticks_off()
    axes.invert_xaxis()
    axes.legend(fontsize="small", loc="upper left", ncols=2)
    save(figure, "minkowski_distance_advanced")


if __name__ == "__main__":
    _, simple, advanced = run_examples("total_variation_distance")
    draw_variation_definition()
    draw_variation_example(simple)
    draw_variation_advanced(advanced)
    _, simple, advanced = run_examples("bhattacharyya_distance")
    draw_bhattacharyya_definition()
    draw_bhattacharyya_example(simple)
    draw_bhattacharyya_advanced(advanced)
    _, simple, advanced = run_examples("minkowski_distance")
    draw_minkowski_definition()
    draw_minkowski_example(simple)
    draw_minkowski_advanced(advanced)
