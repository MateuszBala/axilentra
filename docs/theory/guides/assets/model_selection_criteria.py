"""Generate the figures of the guide to AIC and BIC.

The figures use the variables and functions of the code in the guide, so both always show the same
data. Run from the repository root:

    uv run --extra pyvinecopulib --with matplotlib \
        python docs/theory/guides/assets/model_selection_criteria.py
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
Guide = dict[str, Any]

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update(
    {"svg.hashsalt": "axilentra", "axes.grid": True, "axes.axisbelow": True, "grid.alpha": 0.3}
)


def run_guide() -> Guide:
    """Run the code of chapters 1 to 7 of the guide and return its variables."""
    text = (ASSETS.parent / "model_selection_criteria.md").read_text(encoding="utf-8")
    text = text.split("\n## 8. ")[0]
    variables: Guide = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for code in re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL):
            exec(compile(code, "guide", "exec"), variables)
    return variables


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / f"model_selection_{name}.svg", metadata={"Date": None})
    plt.close(figure)


def draw_curves(guide: Guide) -> None:
    """Draw three curves for the plants, and the error of all degrees."""
    water, growth, curves = guide["water"], guide["growth"], guide["curves"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 4.2))
    grid = np.linspace(0, 1, 300)
    left.plot(water, growth, "o", color="black", markersize=4, label="20 plants")
    for degree, color, style in ((1, GRAY, "--"), (2, BLUE, "-"), (7, ORANGE, "-")):
        left.plot(grid, curves[degree](grid), style, color=color, label=f"degree {degree}")
    left.set(xlabel="water, liters per week", ylabel="growth, cm", ylim=(1.2, 3.5))
    left.legend(loc="lower center", ncols=2)
    for x, y, color, label in (
        (water, growth, ORANGE, "same plants"),
        (guide["new_water"], guide["new_growth"], BLUE, "new plants"),
    ):
        errors = [guide["typical_error"](curve, x, y) for curve in curves.values()]
        right.plot(list(curves), errors, "o-", color=color, label=label)
    right.set(xlabel="degree of the curve", ylabel="typical error, cm", ylim=(0.2, 0.45))
    right.legend()
    save(figure, "curves")


def draw_likelihood(guide: Guide) -> None:
    """Draw the log-likelihood of the coin and mark both models."""
    grid = np.linspace(0.4, 0.8, 300)
    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.plot(grid, guide["coin_log_likelihood"](60, 100, grid), color=BLUE)
    for p, name, color in ((0.5, "A: fair coin", GRAY), (0.6, "B: fitted", ORANGE)):
        height = guide["coin_log_likelihood"](60, 100, p)
        axes.plot(p, height, "o", color=color, markersize=8)
        place = (10, -16) if p < 0.6 else (-20, 10)
        axes.annotate(f"{name}, {height:.1f}", (p, height), place, textcoords="offset points")
    axes.set(xlabel="probability of heads, p", ylabel="log-likelihood", ylim=(-78, -65))
    save(figure, "likelihood")


def draw_range(guide: Guide) -> None:
    """Draw how the range of well-fitting p gets narrower with more tosses."""
    grid = np.linspace(0.4, 0.8, 4_001)
    figure, axes = plt.subplots(figsize=(7, 3.8))
    for tosses, color, style in ((100, GRAY, "--"), (400, BLUE, "-"), (1_600, ORANGE, "-")):
        best = guide["coin_log_likelihood"](0.6 * tosses, tosses, 0.6)
        compared = np.exp(guide["coin_log_likelihood"](0.6 * tosses, tosses, grid) - best)
        good = grid[compared >= 0.5]
        print("range:", tosses, good[[0, -1]].round(4), (good[-1] - good[0]).round(4))
        axes.plot(grid, compared, style, color=color, label=f"{tosses:,} tosses")
        axes.plot(good[[0, -1]], [0.5, 0.5], "|-", color=color, linewidth=2, markersize=9)
    axes.set(xlabel="probability of heads, p", ylabel="likelihood / best likelihood")
    axes.legend()
    save(figure, "range")


def draw_plants(guide: Guide) -> None:
    """Draw both criteria for the curves of the plants."""
    degrees, values = list(guide["curves"]), []
    for degree, curve in guide["curves"].items():
        square = guide["typical_error"](curve, guide["water"], guide["growth"]) ** 2
        log_likelihood = -20 / 2 * (np.log(2 * np.pi * square) + 1)
        values.append(
            (guide["aic"](log_likelihood, degree + 2), guide["bic"](log_likelihood, degree + 2, 20))
        )
    figure, axes = plt.subplots(figsize=(7, 3.8))
    for column, color, name in zip(
        np.transpose(values), (ORANGE, BLUE), ("AIC", "BIC"), strict=True
    ):
        axes.plot(degrees, column, "o-", color=color, label=name)
        axes.plot(2, column[2], "o", color=color, markersize=13, markerfacecolor="none")
    axes.set(xlabel="degree of the curve", ylabel="value (lower is better)")
    axes.legend(loc="lower right")
    save(figure, "plants")


def draw_choice(guide: Guide) -> None:
    """Draw how often each criterion chooses the fitted coin."""
    counts = np.unique(np.geomspace(20, 10_000, 60).astype(int))
    figure, panels = plt.subplots(1, 2, figsize=(9.5, 4))
    for axes, p in zip(panels, (0.5, 0.55), strict=True):
        shares = np.array([[often for often, _ in guide["judge"](p, n)] for n in counts])
        for column, color, name in zip(shares.T, (ORANGE, BLUE), ("AIC", "BIC"), strict=True):
            axes.plot(counts, 100 * column, color=color, label=name)
        print(
            "choice:", p, shares.min(0).round(3), shares.max(0).round(3), shares[[0, -1]].round(3)
        )
        axes.set(xscale="log", xlabel="number of tosses", ylabel="model B chosen, %")
        axes.set_xticks([20, 100, 1_000, 10_000], ["20", "100", "1,000", "10,000"])
        axes.set_ylim(0, None)
        axes.legend()
    panels[0].set_title("Fair coin: B is a mistake")
    panels[1].set_title("Coin with p = 0.55: B is correct")
    save(figure, "choice")


if __name__ == "__main__":
    guide = run_guide()
    draw_curves(guide)
    draw_likelihood(guide)
    draw_range(guide)
    draw_plants(guide)
    draw_choice(guide)
