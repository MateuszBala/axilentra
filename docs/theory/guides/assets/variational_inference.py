"""Generate the figures of the guide to variational inference.

The figures use the functions and the data of the code in the guide, so both always agree. Run
from the repository root, with a version of NumPy that PyMC accepts:

    uv run --isolated --no-default-groups --extra pymc --with matplotlib --with "numpy<2.6" \
        python docs/theory/guides/assets/variational_inference.py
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
from scipy import stats

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
LIGHT = "#9bbfdd"
LEVEL = {"color": "black", "linestyle": "--", "linewidth": 1}
Guide = dict[str, Any]

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update(
    {"svg.hashsalt": "axilentra", "axes.grid": True, "axes.axisbelow": True, "grid.alpha": 0.3}
)


def run_guide() -> Guide:
    """Run the code of the guide and return its variables."""
    text = (ASSETS.parent / "variational_inference.md").read_text(encoding="utf-8")
    variables: Guide = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for code in re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL):
            exec(compile(code, "variational_inference", "exec"), variables)
    return variables


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / f"variational_inference_{name}.svg", metadata={"Date": None})
    plt.close(figure)


def draw_idea(guide: Guide) -> None:
    """Draw three candidates for one target, and a target that no candidate fits."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(8.5, 3.6))
    grid = np.linspace(-8, 8, 400)
    left.fill_between(grid, stats.norm.pdf(grid, 0, 2), color=LIGHT, label="target")
    for mean, width, style in ((0, 1, ":"), (2.5, 1.7, "--"), (0.2, 1.8, "-")):
        density = stats.norm.pdf(grid, mean, width)
        left.plot(grid, density, style, color=ORANGE, label=f"mean {mean}, width {width}")
    left.set(xlabel="unknown number", ylabel="density", ylim=(0, 0.55))
    left.legend(fontsize=8, loc="upper left")
    grid = np.linspace(0, 1.3, 400)
    bell = guide["share"].mean(), guide["share"].std()
    right.plot(grid, guide["share"].pdf(grid), color=BLUE, label="exact")
    right.plot(grid, stats.norm.pdf(grid, *bell), "--", color=ORANGE, label="bell curve")
    wrong = np.linspace(1, 1.3, 100)
    right.fill_between(wrong, stats.norm.pdf(wrong, *bell), color=ORANGE, alpha=0.4)
    right.annotate("impossible", (1.05, 0.15), (0.98, 0.95), arrowprops={"arrowstyle": "->"})
    right.set(xlabel="share of good seals", ylabel="density", ylim=(0, None))
    right.legend(loc="upper left")
    save(figure, "idea")


def draw_distance(guide: Guide) -> None:
    """Draw the divergence of the weather and of normal distributions."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(8.5, 3.6))
    q, p, places = np.array(guide["guess"]), np.array(guide["weather"]), np.arange(3)
    left.bar(places - 0.2, q, 0.4, color=ORANGE, label="approximation q")
    left.bar(places + 0.2, p, 0.4, color=LIGHT, label="target p")
    for place, part, height in zip(places, q * np.log(q / p), np.maximum(q, p), strict=True):
        left.text(place, height + 0.02, f"{part:+.3f}".replace("-", "\N{MINUS SIGN}"), ha="center")
    left.set_xticks(places, ["sunny", "cloudy", "rainy"])
    left.set(ylabel="probability", ylim=(0, 1))
    left.legend()
    widths = np.linspace(0.2, 3, 300)
    right.plot(widths, guide["kl_normal"](0, widths, 0, 1), color=BLUE, label="KL(q || p)")
    right.plot(widths, guide["kl_normal"](0, 1, 0, widths), "--", color=GRAY, label="KL(p || q)")
    right.set(xlabel="width of q (the target has 1)", ylabel="divergence", ylim=(0, 3.2))
    right.legend()
    save(figure, "distance")


def draw_bound(guide: Guide) -> None:
    """Draw the lower bound of the pipe against the mean and the width."""
    figure, panels = plt.subplots(1, 2, figsize=(8.5, 3.6), sharey=True)
    means, widths = np.linspace(7, 16, 300), np.linspace(0.5, 5, 300)
    best = np.sqrt(3.2)
    panels[0].plot(means, guide["lower_bound"](means, best), color=BLUE)
    panels[1].plot(widths, guide["lower_bound"](11.6, widths), color=BLUE)
    for axes, place, label in zip(
        panels, (11.6, best), ("mean m, meters", "width w, meters"), strict=True
    ):
        axes.axhline(guide["evidence"], label="exact ln Z", **LEVEL)
        axes.plot(place, guide["evidence"], "o", color=ORANGE, label="best approximation")
        axes.set(xlabel=label, ylim=(-4.6, -2.2))
    panels[0].set_ylabel("lower bound")
    panels[0].legend(loc="lower center")
    save(figure, "bound")


def draw_ellipse(axes: plt.Axes, rho: float, width: float = 1, **style: Any) -> None:
    """Draw the line that encloses 95% of two related normal numbers."""
    angle = np.linspace(0, 2 * np.pi, 400)
    circle = np.sqrt(stats.chi2.ppf(0.95, 2)) * width * np.array([np.cos(angle), np.sin(angle)])
    axes.plot(circle[0], rho * circle[0] + np.sqrt(1 - rho**2) * circle[1], **style)


def draw_correlation() -> None:
    """Draw the best approximation of two related numbers, and its width."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(8.5, 3.9))
    draw_ellipse(left, 0.8, color=BLUE, linewidth=2, label="target")
    draw_ellipse(left, 0, 0.6, color=ORANGE, linewidth=2, label="approximation")
    left.set(xlabel="first number", ylabel="second number", aspect="equal")
    left.set(xlim=(-3.2, 3.2), ylim=(-3.2, 3.2))
    left.legend(loc="upper left", fontsize=8)
    rho, marked = np.linspace(0, 1, 500), np.array([0.3, 0.6, 0.8, 0.95])
    right.plot(rho, np.sqrt(1 - rho**2), color=ORANGE)
    right.plot(marked, np.sqrt(1 - marked**2), "o", color=ORANGE)
    right.axhline(1, label="true width", **LEVEL)
    right.set(xlabel="correlation", ylabel="width of the approximation", ylim=(0, 1.1))
    right.legend(loc="lower left")
    save(figure, "correlation")


def draw_climb(guide: Guide) -> None:
    """Draw three climbs with different steps."""
    figure, axes = plt.subplots(figsize=(7, 3.6))
    for step, style, color in ((0.1, ":", GRAY), (1, "-", BLUE), (6, "--", ORANGE)):
        means = [0.0]
        for _ in range(20):
            means.append(means[-1] + step * guide["slope_of_pipe"](means[-1]))
        axes.plot(means, style, marker=".", color=color, label=f"step {step}")
        print(f"climb: step {step} ends at {means[-1]:.2f}")
    axes.axhline(11.6, label="top, 11.6 m", **LEVEL)
    axes.set(xlabel="number of the step", ylabel="mean m, meters", xlim=(0, 20))
    axes.set_xticks(range(0, 21, 5))
    axes.legend(ncols=2)
    save(figure, "climb")


def draw_noise(guide: Guide) -> None:
    """Draw the search with a fixed and with a shrinking rate."""
    figure, panels = plt.subplots(1, 2, figsize=(8.5, 3.6), sharey=True)
    generator, place = np.random.default_rng(0), np.zeros(2)
    a, b, fixed = np.zeros(2), np.zeros(2), []
    for t in range(1, 2001):  # the search of the guide, but with a constant rate
        z = generator.standard_normal(10)
        width = np.exp(place[1])
        g = guide["slope_of_pipe"](place[0] + width * z)
        slopes = np.array([g.mean(), np.mean(g * width * z) + 1])
        a, b = 0.9 * a + 0.1 * slopes, 0.999 * b + 0.001 * slopes**2
        place = place + 0.3 * (a / (1 - 0.9**t)) / np.sqrt(b / (1 - 0.999**t))
        fixed.append(place[0])
    shrinking = guide["approximate"](guide["slope_of_pipe"], 1, 2000, 0.3)[2]
    for axes, path, title in (
        (panels[0], fixed, "Fixed rate 0.3"),
        (panels[1], shrinking, "Shrinking rate, from 0.3 to 0.001"),
    ):
        axes.plot(range(1, 2001), path, color=BLUE, linewidth=0.8)
        axes.axhline(11.6, **LEVEL)
        axes.set(xlabel="number of the step", title=title, ylim=(8, 14))
        print(f"noise: {title}: last 500 steps vary by {np.std(path[-500:]):.3f}")
    panels[0].set_ylabel("mean m, meters")
    save(figure, "noise")


def draw_ratios() -> None:
    """Draw draws from the approximation, with the size of their ratio."""
    figure, panels = plt.subplots(1, 2, figsize=(8.5, 4.2), sharey=True)
    noise = np.random.default_rng(0).standard_normal((2000, 2))
    for axes, rho in zip(panels, (0.3, 0.8), strict=True):
        width = np.sqrt(1 - rho**2)
        points = width * noise
        target = stats.multivariate_normal([0, 0], [[1, rho], [rho, 1]])
        ratio = target.logpdf(points) - stats.norm.logpdf(points, 0, width).sum(axis=1)
        size = np.exp(ratio) / np.exp(ratio).mean()
        axes.scatter(*points.T, s=3 * size, color=ORANGE, alpha=0.5, linewidth=0)
        draw_ellipse(axes, rho, color=BLUE, linewidth=1.5)
        axes.set(xlabel="first number", title=f"correlation {rho}", aspect="equal")
        axes.set(xlim=(-3.2, 3.2), ylim=(-3.2, 3.2))
    panels[0].set_ylabel("second number")
    save(figure, "ratios")


def draw_skewed() -> None:
    """Draw the waiting time and its approximation in both units."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(8.5, 3.6))
    times, logarithms = np.linspace(0.001, 6, 1000), np.linspace(-6, 3, 400)
    fitted = stats.norm.pdf(np.log(times), -0.5, 1) / times
    left.plot(times, np.exp(-times), color=BLUE, label="exact")
    left.plot(times, fitted, "--", color=ORANGE, label="approximation")
    print(f"skewed: highest density {fitted.max():.2f} at {times[fitted.argmax()]:.2f}")
    crossings = times[1:][np.diff(fitted > np.exp(-times))]
    print("skewed: the curves cross at", crossings.round(2))
    left.set(xlabel="waiting time", ylabel="density", ylim=(0, None))
    right.plot(logarithms, np.exp(logarithms - np.exp(logarithms)), color=BLUE)
    right.plot(logarithms, stats.norm.pdf(logarithms, -0.5, 1), "--", color=ORANGE)
    right.set(xlabel="logarithm of the waiting time", ylim=(0, None))
    left.legend()
    save(figure, "skewed")


def draw_comparison(guide: Guide) -> None:
    """Draw the intervals of both methods for the seals and the schools."""
    fast, sample, rough, exact = (guide[name] for name in ("fast", "sample", "rough", "exact"))
    rows = {"level": "level", "steepness": "steepness", "chance": "chance at\n4 bar"}
    seals = [(label, sample.draws[name], fast.draws[name]) for name, label in rows.items()]
    schools = [
        ("mean", exact.mean, rough.draws["mean"]),
        ("spread", exact.spread, rough.draws["spread"]),
        ("effect in\nschool A", exact.effects[:, 0], rough.draws["effects"][:, 0]),
    ]
    figure, panels = plt.subplots(1, 2, figsize=(8.5, 3.3))
    for axes, table in zip(panels, (seals, schools), strict=True):
        for row, (_, sampled, approximated) in zip((3, 2, 1), table, strict=True):
            for values, shift, color, label in (
                (sampled, 0.12, BLUE, "sampling"),
                (approximated, -0.12, ORANGE, "approximation"),
            ):
                ends = np.quantile(values, [0.025, 0.975])
                name = label if row == 3 else None
                axes.plot(ends, [row + shift] * 2, color=color, linewidth=3, label=name)
                axes.plot(np.mean(values), row + shift, "o", color=color)
        axes.set_yticks((3, 2, 1), [label for label, *_ in table])
        axes.set_ylim(0.5, 3.5)
    panels[0].set(title="Seals", xlabel="value")
    panels[1].set(title="Eight schools", xlabel="points")
    panels[0].legend(loc="lower right", fontsize=8)
    save(figure, "comparison")


if __name__ == "__main__":
    guide = run_guide()
    draw_idea(guide)
    draw_distance(guide)
    draw_bound(guide)
    draw_correlation()
    draw_climb(guide)
    draw_noise(guide)
    draw_ratios()
    draw_skewed()
    draw_comparison(guide)
