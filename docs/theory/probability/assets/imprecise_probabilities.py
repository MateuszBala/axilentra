"""Generate the figures of the pages on incomplete knowledge of probabilities.

The figures of the advanced examples are drawn from the variables of the code on their page, so
both always use the same data. Run from the repository root:

    uv run --with matplotlib python docs/theory/probability/assets/imprecise_probabilities.py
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

from axilentra.probability import dempster_shafer_combination, interval_probability_expectation

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
LIGHT = "#9bbfdd"
PALE = "#dddddd"
LEVEL = {"color": "black", "linestyle": "--", "linewidth": 1}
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


def draw_limits(
    axes: plt.Axes, names: list[str], limits: list[tuple[float, float]], colors: list[str]
) -> None:
    """Draw one horizontal bar from the lower to the upper limit for each name."""
    for row, ((low, high), color) in enumerate(zip(limits, colors, strict=True)):
        axes.barh(row, high - low, 0.5, left=low, color=color)
    axes.set_yticks(range(len(names)), names)
    axes.set_ylim(len(names) - 0.5, -0.5)
    axes.grid(visible=False, axis="y")


def draw_combination_definition() -> None:
    """Show the effect of a doubt on Zadeh's example, and of a repeated source."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    doctors = np.zeros((2, 8))
    doctors[[0, 1], [1, 4]] = 0.99
    doctors[:, 2] = 0.01
    doubts = np.geomspace(1e-5, 0.2, 161)
    rows = [(1 - doubt) * doctors + doubt * (np.arange(8) == 7) for doubt in doubts]
    beliefs = np.array([dempster_shafer_combination(masses).belief for masses in rows])
    left.plot(doubts, beliefs[:, 2], color=ORANGE, label="tumor")
    left.plot(doubts, beliefs[:, 1], color=BLUE, label="meningitis (or concussion)")
    left.set(xlabel="doubt about both doctors (logarithmic scale)", ylabel="belief", xscale="log")
    left.set_xticks([1e-5, 1e-4, 1e-3, 1e-2, 1e-1], ["0.001%", "0.01%", "0.1%", "1%", "10%"])
    left.set(title="Zadeh's example", ylim=(-0.03, 1.03))
    left.legend(fontsize="small")

    counts = range(1, 21)
    results = [dempster_shafer_combination([[0, 0.5, 0.2, 0.3]] * count) for count in counts]
    beliefs = [result.belief[1] for result in results]
    conflicts = [result.conflict for result in results]
    right.plot(counts, beliefs, "o-", color=BLUE, markersize=4, label="belief in the outcome 0")
    right.plot(counts, conflicts, "s--", color=ORANGE, markersize=4, label="conflict")
    right.legend(fontsize="small")
    right.set(xlabel="number of equal rows", title="The same source several times")
    right.set(xticks=[1, 5, 10, 15, 20], ylim=(-0.03, 1.03))
    save(figure, "dempster_shafer_combination_definition")


def draw_combination_example() -> None:
    """Show the products of the masses as areas, and the result."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9), width_ratios=(1, 1.3))
    tiles = [
        (0, 0.4, 0.5, 0.6, GRAY, "conflict\n0.3"),
        (0.5, 0.4, 0.5, 0.6, BLUE, "warehouse\n0.3"),
        (0, 0, 0.5, 0.4, ORANGE, "van\n0.2"),
        (0.5, 0, 0.5, 0.4, PALE, "unknown\n0.2"),
    ]
    for x, y, width, height, color, text in tiles:
        left.add_patch(plt.Rectangle((x, y), width, height, facecolor=color, edgecolor="white"))
        ink = "black" if color == PALE else "white"
        left.text(x + width / 2, y + height / 2, text, color=ink, ha="center", va="center")
    left.set(xlim=(0, 1), ylim=(0, 1), title="Products of the masses")
    left.set_xticks([0.25, 0.75], ["van: 0.5", "nothing: 0.5"])
    left.set_yticks([0.7, 0.2], ["warehouse:\n0.6", "nothing:\n0.4"])
    left.tick_params(length=0)
    left.set(xlabel="driver", ylabel="clerk")
    left.grid(visible=False)

    result = dempster_shafer_combination([[0, 0.6, 0, 0.4], [0, 0, 0.5, 0.5]])
    limits = [(result.belief[column], result.plausibility[column]) for column in (1, 2)]
    draw_limits(right, ["warehouse", "van"], limits, [BLUE, ORANGE])
    for row, (low, high) in enumerate(limits):
        right.text(low - 0.015, row, f"{low:.3f}", ha="right", va="center")
        right.text(high + 0.015, row, f"{high:.3f}", ha="left", va="center")
    right.set(xlim=(0, 1), xlabel="from belief to plausibility", title="Result")
    save(figure, "dempster_shafer_combination_example")


def draw_combination_advanced(example: Example) -> None:
    """Show the masses of the sources and the limits in the four cases."""
    causes = example["causes"]
    colors = {1: BLUE, 3: LIGHT, 5: "#e3a87f", 8: ORANGE, 15: PALE}
    figure, axes = plt.subplots(figsize=(10, 2.9))
    names = ["vibration", "temperature", "operator"]
    for row, name in enumerate(names):
        start = 0.0
        for column, mass in enumerate(example[name]):
            if mass == 0:
                continue
            members = [cause for number, cause in enumerate(causes) if column >> number & 1]
            text = "all" if column == 15 else " or\n".join(members)
            axes.barh(row, mass, 0.7, left=start, color=colors[column], edgecolor="white")
            ink = "white" if column in (1, 8) else "black"
            axes.text(start + mass / 2, row, text, color=ink, ha="center", va="center")
            start += mass
    axes.set_yticks(range(3), names)
    axes.set(xlim=(0, 1), ylim=(2.5, -0.5), xlabel="mass")
    axes.grid(visible=False, axis="y")
    save(figure, "dempster_shafer_combination_data")

    figure, places = plt.subplots(2, 2, figsize=(10, 5.2), sharex=True, sharey=True)
    for axes, (name, result) in zip(places.flat, example["results"].items(), strict=True):
        limits = [
            (result.belief[2**cause], result.plausibility[2**cause]) for cause in range(len(causes))
        ]
        draw_limits(axes, causes, limits, [BLUE, LIGHT, LIGHT, ORANGE])
        axes.set(xlim=(0, 1), title=f"{name.capitalize()}: conflict {result.conflict:.3f}")
    for axes in places[1]:
        axes.set_xlabel("from belief to plausibility")
    save(figure, "dempster_shafer_combination_advanced")


def draw_expectation_definition() -> None:
    """Show the set of distributions, and the limits for wider intervals."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4.2))
    corners = [(0.1, 0.3), (0.1, 0.5), (0.2, 0.5), (0.4, 0.3), (0.4, 0.2), (0.2, 0.2)]
    left.add_patch(plt.Polygon(corners, facecolor=LIGHT, edgecolor=BLUE, alpha=0.7))
    line = np.array([0.0, 0.6])
    for level in (2, 5, 8, 11):
        left.plot(line, line + (level - 5) / 15, color=GRAY, linestyle="--", linewidth=0.9)
        place = min(0.5, 0.55 - (level - 5) / 15)
        left.text(place, place + (level - 5) / 15 + 0.012, str(level), color=GRAY, ha="right")
    left.plot(0.4, 0.2, "o", color=ORANGE)
    left.plot(0.1, 0.5, "o", color=ORANGE)
    left.annotate("smallest: 2", (0.4, 0.2), (0.37, 0.13), color=ORANGE)
    left.annotate("largest: 11", (0.1, 0.5), (0.01, 0.57), color=ORANGE)
    left.set(xlim=(0, 0.6), ylim=(0.1, 0.6), title="All distributions that agree")
    left.set(xlabel="probability of the value -10", ylabel="probability of the value 20")

    values, center = np.array([-10, 5, 20]), np.array([0.3, 0.4, 0.3])
    widths = np.linspace(0, 0.3, 31)
    results = [
        interval_probability_expectation(values, np.maximum(center - width, 0), center + width)
        for width in widths
    ]
    low, high = [result.lower for result in results], [result.upper for result in results]
    right.fill_between(widths, low, high, color=LIGHT, alpha=0.5)
    right.plot(widths, low, color=BLUE, label="limits of the expected value")
    right.plot(widths, high, color=BLUE)
    separate = np.abs(values).sum() * widths
    right.plot(widths, 5 - separate, "--", color=ORANGE, label="wrong: every end separately")
    right.plot(widths, 5 + separate, "--", color=ORANGE)
    right.set(xlabel="half width of each interval", ylabel="expected value")
    right.set_title("Wider intervals")
    right.legend(fontsize="small", loc="upper left")
    save(figure, "interval_probability_expectation_definition")


def draw_expectation_example() -> None:
    """Show the two distributions of the simple example."""
    lower, upper = np.array([0.1, 0.3, 0.2]), np.array([0.4, 0.6, 0.5])
    cases = {
        "Smallest expected value: 2": np.array([0.4, 0.4, 0.2]),
        "Largest expected value: 11": np.array([0.1, 0.4, 0.5]),
    }
    figure, places = plt.subplots(1, 2, figsize=(10, 3.7), sharey=True)
    for axes, (title, chosen) in zip(places, cases.items(), strict=True):
        axes.bar(range(3), lower, 0.5, color=BLUE, label="lower end")
        axes.bar(
            range(3), chosen - lower, 0.5, bottom=lower, color=LIGHT, label="share of the rest"
        )
        axes.errorbar(
            np.arange(3) + 0.35,
            (lower + upper) / 2,
            (upper - lower) / 2,
            fmt="none",
            ecolor=ORANGE,
            capsize=4,
            label="given interval",
        )
        axes.set_xticks(range(3), ["loss 10", "profit 5", "profit 20"])
        axes.set_title(title)
        axes.grid(visible=False, axis="x")
    places[0].set_ylabel("probability")
    places[0].legend(fontsize="small", loc="upper left")
    places[0].set_ylim(0, 0.85)
    save(figure, "interval_probability_expectation_example")


def draw_expectation_advanced(example: Example) -> None:
    """Show the demand, the profits, and the comparison of the orders."""
    demand, lower, upper = (example[name] for name in ("demand", "lower", "upper"))
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    left.bar(demand, upper - lower, 22, bottom=lower, color=BLUE)
    left.set(xlabel="demand", ylabel="probability", xticks=demand, title="Given intervals")
    left.set_ylim(0, 0.45)
    left.grid(visible=False, axis="x")
    for order, color, style in zip(
        (50, 100, 150, 200), (GRAY, BLUE, ORANGE, "black"), ("-", "-", "--", ":"), strict=True
    ):
        # The profit is a straight line between the possible demands and the order.
        right.plot(demand, example["profit"](order), style, color=color, label=f"order {order}")
    right.axhline(0, color=GRAY, linewidth=0.8)
    right.set(xlabel="demand", ylabel="profit", xticks=demand, title="Profit")
    right.legend(fontsize="small")
    save(figure, "interval_probability_expectation_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.7))
    alone, advantage = example["alone"], example["advantage"]
    limits = [(result.lower, result.upper) for result in alone.values()]
    colors = [BLUE if order == 100 else LIGHT for order in alone]
    draw_limits(left, [f"order {order}" for order in alone], limits, colors)
    left.set(xlabel="expected profit", title="Each order alone", xlim=(-620, 400))
    limits = [(result.lower, result.upper) for result in advantage.values()]
    colors = [ORANGE if low < 0 < high else BLUE for low, high in limits]
    draw_limits(right, [f"100 minus {order}" for order in advantage], limits, colors)
    right.axvline(0, **LEVEL)
    right.set(xlabel="difference of the expected profits", title="Advantage of the order 100")
    right.set_xlim(-60, 800)
    save(figure, "interval_probability_expectation_advanced")


if __name__ == "__main__":
    draw_combination_definition()
    draw_combination_example()
    draw_combination_advanced(run_example("dempster_shafer_combination"))
    draw_expectation_definition()
    draw_expectation_example()
    draw_expectation_advanced(run_example("interval_probability_expectation"))
