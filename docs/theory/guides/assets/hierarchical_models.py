"""Generate the figures of the guide to hierarchical models.

The figures use the functions and the data of the code in the guide, so both always agree. Run
from the repository root, with a version of NumPy that PyMC accepts:

    uv run --isolated --no-default-groups --extra pymc --with matplotlib --with "numpy<2.6" \
        python docs/theory/guides/assets/hierarchical_models.py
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

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
LIGHT = "#9bbfdd"
PALE = "#dddddd"
LEVEL = {"color": "black", "linestyle": "--", "linewidth": 1}
Guide = dict[str, Any]

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update(
    {"svg.hashsalt": "axilentra", "axes.grid": True, "axes.axisbelow": True, "grid.alpha": 0.3}
)


def run_guide() -> Guide:
    """Run the code of the guide and return its variables."""
    text = (ASSETS.parent / "hierarchical_models.md").read_text(encoding="utf-8")
    variables: Guide = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for code in re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL):
            exec(compile(code, "hierarchical_models", "exec"), variables)
    return variables


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / f"hierarchical_models_{name}.svg", metadata={"Date": None})
    plt.close(figure)


def draw_labs(guide: Guide) -> None:
    """Draw the three estimates with their intervals."""
    figure, axes = plt.subplots(figsize=(7, 2.9))
    estimates, errors = guide["estimates"], guide["errors"]
    axes.axvspan(30 - 19.6, 10 + 9.8, color=PALE, label="part of all three bars")
    axes.errorbar(estimates, [3, 2, 1], xerr=1.96 * errors, fmt="o", color=BLUE, capsize=4)
    axes.set(xlabel="additional harvest, kg per 100 m²", ylim=(0.5, 3.5))
    axes.set_yticks([3, 2, 1], ["laboratory 1", "laboratory 2", "laboratory 3"])
    axes.legend(loc="upper right")
    save(figure, "labs")


def draw_extremes(guide: Guide) -> None:
    """Draw separate estimates and one common mean."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(8.5, 3.8), sharey=True)
    estimates, errors, places = guide["estimates"], guide["errors"], [1, 2, 3]
    style = {"fmt": "o", "color": BLUE, "capsize": 4}
    left.errorbar(places, estimates, yerr=1.96 * errors, **style)
    common, error = guide["estimates"] @ errors**-2.0 / np.sum(errors**-2.0), 1 / 0.3
    right.errorbar(places, np.full(3, common), yerr=1.96 * error, **style)
    right.plot(places, estimates, "x", color=GRAY, label="estimates")
    right.legend()
    for axes, title in ((left, "Everyone alone"), (right, "All together")):
        axes.set(xlabel="laboratory", title=title, xlim=(0.5, 3.5))
        axes.set_xticks(places)
    left.set_ylabel("additional harvest, kg")
    save(figure, "extremes")


def draw_arrows(axes: plt.Axes, before: np.ndarray, after: np.ndarray, names: list[str]) -> None:
    """Draw an arrow from each estimate to its improved value, the first group on top."""
    rows = np.arange(len(before), 0, -1)
    arrow = {"arrowstyle": "-|>", "color": BLUE, "linewidth": 1.5}
    for row, start, end in zip(rows, before, after, strict=True):
        if abs(end - start) > np.ptp(before) / 25:  # shorter arrows would hide behind the points
            axes.annotate("", (end, row), (start, row), arrowprops=arrow)
    axes.plot(before, rows, "o", color=GRAY, label="estimate")
    axes.plot(after, rows, "o", color=BLUE, label="improved")
    axes.set_yticks(rows, names)
    axes.set_ylim(0.4, len(before) + 0.6)


def draw_pull(guide: Guide) -> None:
    """Draw how the three estimates move to a known mean."""
    estimates, errors = guide["estimates"], guide["errors"]
    share = errors**2 / (errors**2 + 25)
    figure, axes = plt.subplots(figsize=(7, 2.9))
    after = (1 - share) * estimates + share * 18
    draw_arrows(axes, estimates, after, [f"laboratory {number}" for number in (1, 2, 3)])
    axes.axvline(18, label="mean, 18 kg", **LEVEL)
    axes.set(xlabel="additional harvest, kg")
    axes.legend(loc="lower left")
    save(figure, "pull")


def draw_mean(guide: Guide) -> None:
    """Draw the best mean for each spread."""
    spreads = np.linspace(0, 30, 200)
    center, variance = np.transpose([guide["find_mean"](spread) for spread in spreads])
    width = np.sqrt(variance)
    figure, axes = plt.subplots(figsize=(7, 3.6))
    axes.fill_between(
        spreads, center - width, center + width, color=LIGHT, alpha=0.5, label="± 1 std. deviation"
    )
    axes.plot(spreads, center, color=BLUE, label="best mean")
    axes.plot([0, 5, 10], [guide["find_mean"](spread)[0] for spread in (0, 5, 10)], "o", color=BLUE)
    print("mean: band at 0 and 30", (center - width)[[0, -1]], (center + width)[[0, -1]])
    axes.set(xlabel="spread between regions, kg", ylabel="mean of all regions, kg")
    axes.legend(loc="upper left")
    save(figure, "mean")


def draw_three_spreads(guide: Guide) -> None:
    """Draw the probabilities of three spreads and the estimates that belong to them."""
    spreads = np.array([0, 5, 10])
    likelihood, center, _ = guide["judge_spreads"](guide["estimates"], guide["errors"], spreads)
    probability, share = likelihood / likelihood.sum(), 25 / (25 + spreads**2)
    effect = (1 - share) * 10 + share * center
    figure, (left, right) = plt.subplots(1, 2, figsize=(8.5, 3.5))
    bars = left.bar(spreads, probability, width=2.5, color=LIGHT, edgecolor=BLUE)
    left.bar_label(bars, fmt="%.3f", padding=2)
    left.set(ylabel="probability", ylim=(0, 0.45))
    right.plot(spreads, effect, "o", color=BLUE, markersize=8)
    for spread, value in zip(spreads, effect, strict=True):
        right.annotate(f"{value:.2f}", (spread, value), (8, -13), textcoords="offset points")
    right.axhline(probability @ effect, label=f"average, {probability @ effect:.2f}", **LEVEL)
    right.set(ylabel="effect in region 1, kg", ylim=(11, 18))
    right.legend()
    for axes in (left, right):
        axes.set(xlabel="spread, kg", xlim=(-2.5, 12.5))
        axes.set_xticks(spreads)
    save(figure, "three_spreads")


def draw_prior() -> None:
    """Draw the half-Cauchy distribution and two parts of its area."""
    scale, grid = 7.906, np.linspace(0, 50, 501)

    def density(x: np.ndarray) -> np.ndarray:
        return 2 / (np.pi * scale * (1 + (x / scale) ** 2))

    figure, axes = plt.subplots(figsize=(7, 3.6))
    first, second = np.linspace(0, scale, 100), np.linspace(scale, 3 * scale, 100)
    axes.fill_between(first, density(first), color=LIGHT)
    axes.fill_between(second, density(second), color=PALE)
    axes.plot(grid, density(grid), color=BLUE)
    axes.text(3.6, 0.025, "50%", ha="center")
    axes.text(13, 0.007, "30%", ha="center")
    axes.text(31, 0.012, "20% of the area is right of 3A", ha="center")
    axes.set_xticks([0, scale, 3 * scale, 50], ["0", "A = 7.9", "3A = 23.7", "50"])
    axes.set(xlabel="spread, kg", ylabel="density, 1/kg", xlim=(0, 50), ylim=(0, None))
    save(figure, "prior")


def draw_schools(guide: Guide) -> None:
    """Draw how the estimates of the eight schools move."""
    figure, axes = plt.subplots(figsize=(7, 4))
    schools = guide["schools"]
    names = [f"school {name}" for name in "ABCDEFGH"]
    draw_arrows(axes, guide["school_estimates"], schools.effects.mean(axis=0), names)
    axes.axvline(schools.mean.mean(), label="mean of all schools", **LEVEL)
    axes.set(xlabel="effect of the course, points")
    axes.legend(loc="lower right")
    save(figure, "schools")


def draw_few_groups(guide: Guide) -> None:
    """Draw the posterior of the spread for two priors, and three or eight schools."""
    figure, panels = plt.subplots(1, 2, figsize=(9, 3.8))
    data = guide["school_estimates"], guide["school_errors"]
    for axes, count in zip(panels, (3, 8), strict=True):
        for scale, color, name in (
            (np.inf, ORANGE, "flat prior"),
            (25, BLUE, "half-Cauchy, A = 25"),
        ):
            grid, chance = guide["find_spread"](*(column[:count] for column in data), scale)
            shown = grid < 80
            axes.plot(grid[shown], (chance / np.gradient(grid))[shown], color=color, label=name)
        axes.set(xlabel="spread, points", title=f"{count} schools", xlim=(0, 80), ylim=(0, None))
        axes.legend()
    panels[0].set_ylabel("posterior density, 1/point")
    save(figure, "few_groups")


def draw_forms(guide: Guide) -> None:
    """Draw the same draws in the centered and in the non-centered form."""
    schools = guide["schools"]
    figure, panels = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
    distance = schools.effects[:, 0] - schools.mean
    for axes, values, title, label in (
        (panels[0], distance, "Centered", "effect in school A minus mean, points"),
        (panels[1], distance / schools.spread, "Non-centered", "z of school A"),
    ):
        axes.plot(
            values, schools.spread, ".", color=BLUE, markersize=2, alpha=0.35, rasterized=True
        )
        axes.set(xlabel=label, title=title, yscale="log", ylim=(0.1, 50))
        axes.set_yticks([0.1, 1, 10], ["0.1", "1", "10"])
    panels[0].set(ylabel="spread, points", xlim=(-30, 30))
    panels[1].set_xlim(-5, 5)
    save(figure, "forms")


def draw_check(guide: Guide) -> None:
    """Draw the draws of the spread and its exact density."""
    grid, chance = guide["find_spread"](guide["estimates"], guide["errors"], 7.906)
    spread, shown = guide["labs"].spread, grid < 40
    figure, axes = plt.subplots(figsize=(7, 3.6))
    edges = np.linspace(0, 40, 41)
    height = np.histogram(spread, edges)[0] / len(spread)
    axes.stairs(height, edges, fill=True, facecolor=LIGHT, edgecolor=BLUE, label="draws")
    density = (chance / np.gradient(grid))[shown]
    axes.plot(grid[shown], density, color=ORANGE, linewidth=2, label="exact")
    axes.set(xlabel="spread between regions, kg", ylabel="density, 1/kg", xlim=(0, 40))
    axes.legend()
    save(figure, "check")


def draw_trials(guide: Guide) -> None:
    """Draw the estimates and the improved effects of the 22 trials."""
    trials, rows = guide["trials"], np.arange(22, 0, -1)
    low, high = np.quantile(trials.effects, [0.025, 0.975], axis=0)
    middle = trials.effects.mean(axis=0)
    print("trials: improved effects from", middle.min(), "to", middle.max())
    figure, axes = plt.subplots(figsize=(7.5, 7))
    estimate = {"fmt": "o", "color": GRAY, "ecolor": "#bbbbbb", "markersize": 4}
    improved = {"fmt": "o", "color": BLUE, "markersize": 4, "linewidth": 2}
    errors = 1.96 * guide["trial_errors"]
    axes.errorbar(guide["log_ratios"], rows + 0.15, xerr=errors, label="estimate", **estimate)
    bars = [middle - low, high - middle]
    axes.errorbar(middle, rows - 0.2, xerr=bars, label="improved", **improved)
    axes.axvline(0, color="black", linewidth=1)
    axes.axvline(trials.mean.mean(), label="mean", **LEVEL)
    axes.set_yticks(rows, [str(number) for number in range(1, 23)])
    axes.set(xlabel="logarithm of the odds ratio (below 0: the drug helps)", ylabel="trial")
    axes.legend(loc="lower right")
    save(figure, "trials")


if __name__ == "__main__":
    guide = run_guide()
    draw_labs(guide)
    draw_extremes(guide)
    draw_pull(guide)
    draw_mean(guide)
    draw_three_spreads(guide)
    draw_prior()
    draw_schools(guide)
    draw_few_groups(guide)
    draw_forms(guide)
    draw_check(guide)
    draw_trials(guide)
