"""Generate the figures of the guide to Bayesian sampling.

The figures use the functions and the draws of the code in the guide, so both always agree. Run
from the repository root, with a version of NumPy that PyMC accepts:

    uv run --isolated --no-default-groups --extra pymc --with matplotlib --with "numpy<2.6" \
        python docs/theory/guides/assets/bayesian_sampling.py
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
SAND = "#edb183"
PALE = "#e4e4e4"
CHAINS = (BLUE, ORANGE, "#3d8a5f", "#8a5aa3")
LEVEL = {"color": "black", "linestyle": "--", "linewidth": 1}
Guide = dict[str, Any]

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update(
    {"svg.hashsalt": "axilentra", "axes.grid": True, "axes.axisbelow": True, "grid.alpha": 0.3}
)


def run_guide() -> Guide:
    """Run the code of the guide and return its variables."""
    text = (ASSETS.parent / "bayesian_sampling.md").read_text(encoding="utf-8")
    variables: Guide = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for code in re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL):
            exec(compile(code, "bayesian_sampling", "exec"), variables)
    return variables


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / f"bayesian_sampling_{name}.svg", metadata={"Date": None})
    plt.close(figure)


def bell(x: np.ndarray, mean: float, variance: float) -> np.ndarray:
    """Calculate the density of a normal distribution."""
    return np.exp(-((x - mean) ** 2) / (2 * variance)) / np.sqrt(2 * np.pi * variance)


def draw_boxes(guide: Guide) -> None:
    """Draw how sure we are of each box after each seal."""
    figure, axes = plt.subplots(figsize=(6.6, 3.8))
    states = np.array([guide["start"], guide["after_one"], guide["after_two"]])
    for shift, color, name, values in (
        (-0.2, BLUE, "box A", states[:, 0]),
        (0.2, LIGHT, "box B", states[:, 1]),
    ):
        bars = axes.bar(np.arange(3) + shift, values, 0.36, color=color, label=name)
        axes.bar_label(bars, [f"{value:g}" for value in values.round(2)], padding=2)
    axes.set_xticks(range(3), ["at the beginning", "after one blue seal", "after two blue seals"])
    axes.set(ylim=(0, 1.05), ylabel="certainty")
    axes.grid(visible=False, axis="x")
    axes.legend(loc="upper left")
    save(figure, "boxes")


def draw_alarms() -> None:
    """Draw 1000 seals, colored by fault and alarm."""
    figure, axes = plt.subplots(figsize=(8.4, 3.9))
    colors = [ORANGE] * 9 + [GRAY] + [SAND] * 50 + [PALE] * 940
    for k, color in enumerate(colors):
        axes.add_patch(plt.Rectangle((k // 20, 19 - k % 20), 0.86, 0.86, color=color))
    for color, name in (
        (ORANGE, "faulty, alarm (9)"),
        (GRAY, "faulty, no alarm (1)"),
        (SAND, "good, alarm (about 50)"),
        (PALE, "good, no alarm (about 940)"),
    ):
        axes.plot([], [], "s", color=color, markersize=9, label=name)
    axes.set(xlim=(-0.3, 50.2), ylim=(-0.3, 20.2), aspect="equal")
    axes.axis("off")
    axes.legend(loc="upper center", bbox_to_anchor=(0.5, 0), ncols=2, frameon=False)
    save(figure, "alarms")


def draw_grid(guide: Guide) -> None:
    """Draw prior, likelihood, and posterior for five shares."""
    figure, sides = plt.subplots(1, 3, figsize=(11, 3.5))
    shares = guide["shares"]
    likelihood = shares**3 * (1 - shares)
    for axes, title, values, digits in (
        (sides[0], "prior", guide["flat"], 1),
        (sides[1], "likelihood", likelihood, 4),
        (sides[2], "posterior", guide["posterior"], 2),
    ):
        color = BLUE if title == "posterior" else LIGHT
        bars = axes.bar(shares, values, 0.13, color=color)
        axes.bar_label(bars, [f"{value:.{digits}f}" for value in values], padding=2)
        axes.set(title=title, xlabel="share p of seals that hold", xticks=shares)
        axes.set_ylim(0, 1.15 * values.max() if title != "prior" else 0.45)
        axes.grid(visible=False, axis="x")
    sides[2].set_ylim(0, 0.45)
    save(figure, "grid")


def draw_density(guide: Guide) -> None:
    """Draw the density of the share, and how a guess and a measurement combine."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4))
    share = np.linspace(0, 1, 401)
    density = 20 * share**3 * (1 - share)
    centers = np.arange(0.025, 1, 0.05)
    bars = guide["update"](np.ones(20) / 20, centers**3 * (1 - centers)) / 0.05
    left.bar(centers, bars, 0.046, color=PALE, label="20 bars")
    inside = (share >= 0.28) & (share <= 0.95)
    left.fill_between(share[inside], density[inside], color=LIGHT, alpha=0.6, label="95% interval")
    left.plot(share, density, color=BLUE, linewidth=2, label="density")
    left.set(xlabel="share p of seals that hold", ylabel="density", xlim=(0, 1), ylim=(0, 2.4))
    left.legend(loc="upper left")
    x = np.linspace(-2, 22, 481)
    for mean, variance, color, style, name in (
        (10, 16, GRAY, ":", "guess (prior)"),
        (12, 4, ORANGE, "--", "measurement (likelihood)"),
        (11.6, 3.2, BLUE, "-", "result (posterior)"),
    ):
        right.plot(x, bell(x, mean, variance), style, color=color, linewidth=2, label=name)
    right.set(xlabel="length in m", ylabel="density", xlim=(-2, 22), ylim=(0, 0.29))
    right.legend(loc="upper left")
    save(figure, "density")


def draw_cost() -> None:
    """Draw the time for a grid."""
    figure, axes = plt.subplots(figsize=(7, 4))
    unknown = np.arange(1, 11)
    axes.semilogy(unknown, 100.0**unknown / 1e6, "o-", color=BLUE)
    for seconds, name in ((1, "one second"), (86400, "one day"), (3.156e10, "1000 years")):
        axes.axhline(seconds, **LEVEL)
        axes.text(1, seconds * 1.7, name, color=GRAY)
    axes.set(xlabel="number of unknown numbers", ylabel="seconds", xticks=unknown)
    axes.set_yticks(10.0 ** np.arange(-3, 16, 3))
    save(figure, "cost")


def draw_averages() -> None:
    """Draw the average of the first draws."""
    figure, axes = plt.subplots(figsize=(7.4, 3.9))
    count = np.arange(1, 3001)
    average = np.cumsum(np.random.default_rng(12).beta(4, 2, count.size)) / count
    error = 2 * 0.178 / np.sqrt(count)
    axes.fill_between(count, 2 / 3 - error, 2 / 3 + error, color=LIGHT, alpha=0.5, linewidth=0)
    axes.axhline(2 / 3, **LEVEL)
    axes.plot(count, average, color=BLUE)
    axes.set(xlabel="number n of draws", ylabel="average of the first n draws")
    axes.set(xlim=(0, 3000), ylim=(0.56, 0.77))
    print("averages: range", average.min(), average.max())
    print("averages: inside", np.mean(abs(average - 2 / 3) < error))
    save(figure, "averages")


def draw_weather(guide: Guide) -> None:
    """Draw how the weather forgets its start, and 60 days of it."""
    figure, (left, right) = plt.subplots(
        1, 2, figsize=(11, 3.6), gridspec_kw={"width_ratios": [1, 1.3]}
    )
    for start, color, name in ((1, ORANGE, "sun today"), (0, BLUE, "rain today")):
        chances = [start]
        for _ in range(8):
            chances.append(0.9 * chances[-1] + 0.5 * (1 - chances[-1]))
        left.plot(chances, "o-", color=color, label=name)
    left.axhline(5 / 6, **LEVEL)
    left.set(xlabel="days from today", ylabel="chance of sun", ylim=(-0.03, 1.05))
    left.legend(loc="lower right")
    history = guide["weather"][:60]
    spells = np.sum(np.diff(history, axis=0) < 0, axis=0)
    typical = (history.sum(axis=0) == 50) & (spells == 5) & (history[0] == 1)
    days = history[:, np.flatnonzero(typical)[0]].astype(bool)
    place = np.arange(1, 61)
    right.bar(place[days], 1, 0.9, color=SAND, label="sun")
    right.bar(place[~days], 1, 0.9, color=BLUE, label="rain")
    right.set(xlabel="day", xlim=(0, 61), ylim=(0, 1), yticks=[])
    right.grid(visible=False)
    right.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncols=2, frameon=False)
    print("weather: days with rain", place[~days])
    save(figure, "weather")


def draw_steps(guide: Guide) -> None:
    """Draw three walks with different step sizes."""
    figure, sides = plt.subplots(3, 1, figsize=(9, 5.6), sharex=True)
    names = ("step 0.02: too small", "step 0.3: good", "step 5: too large")
    for axes, name, places in zip(sides, names, guide["walks"].values(), strict=True):
        axes.plot(places[:600], color=BLUE, linewidth=1)
        axes.set(ylim=(0, 1), xlim=(0, 600), ylabel="share p")
        axes.set_title(name, fontsize=10, loc="left")
    sides[-1].set_xlabel("number of the draw")
    save(figure, "steps")


def draw_leapfrog(guide: Guide) -> None:
    """Draw a ball in a valley, and the paths of three step sizes."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10.5, 4.4))
    place = np.linspace(-1.9, 1.9, 201)
    left.plot(place, place**2 / 2, color=GRAY, linewidth=2)
    end = np.sqrt(1.25)
    left.plot([-end, end], [0.625, 0.625], **LEVEL)
    left.text(0, 0.66, "total energy 0.625", ha="center")
    left.plot(1, 0.56, "o", color=ORANGE, markersize=15)
    left.annotate("", (1.5, 0.95), (1.07, 0.63), arrowprops={"arrowstyle": "->", "color": ORANGE})
    left.text(1.02, 0.98, "push", color=ORANGE)
    left.set(xlabel="place q", ylabel="energy U(q) = q²/2", ylim=(-0.05, 1.6), title="The valley")
    circle = np.linspace(0, 2 * np.pi, 200)
    right.plot(np.cos(circle), np.sin(circle), color=PALE, linewidth=5, label="exact path")
    for step, color, mark in ((0.5, BLUE, "o"), (1.9, "#3d8a5f", "s"), (2.1, ORANGE, "^")):
        path = [(1.0, 0.0)]
        for _ in range(10):
            path.append(guide["leapfrog"](*path[-1], step, lambda q: q))
        right.plot(
            *np.array(path).T,
            mark + "-",
            color=color,
            markersize=5,
            linewidth=0.8,
            label=f"step {step}",
        )
    right.set(xlim=(-3.4, 3.4), ylim=(-2.4, 2.4), xlabel="place q", ylabel="speed p")
    right.set(aspect="equal", title="Ten steps")
    right.legend(loc="lower left", fontsize=9)
    save(figure, "leapfrog")


def draw_turn(guide: Guide) -> None:
    """Draw the path of a ball until its U-turn."""
    figure, axes = plt.subplots(figsize=(6.2, 5.2))
    for radius in (0.4, 0.8, 1.2, 1.6):
        axes.add_patch(plt.Circle((0, 0), radius, fill=False, color=PALE, linewidth=1.2))
    start = np.array([1.0, 0.0])
    path = [(start, np.array([0.0, 1.0]))]
    for _ in range(7):
        path.append(guide["leapfrog"](*path[-1], 0.5, lambda q: q))
    places = np.array([place for place, _ in path])
    axes.plot(*places.T, "o-", color=BLUE)
    for k, place in enumerate(places):
        name = "start" if k == 0 else f"{k}"
        axes.text(*(place * (1.13 if k else 1.2)), name, ha="center", va="center")
    for k, color in ((3, BLUE), (7, ORANGE)):
        place, speed = path[k]
        arrow = {"arrowstyle": "->", "linewidth": 2, "color": color}
        axes.annotate("", place + 0.55 * speed, place, arrowprops=arrow)
        axes.annotate("", place, start, arrowprops={**arrow, "linestyle": "--", "linewidth": 1.2})
    axes.plot([], [], color=GRAY, linewidth=2, label="speed")
    axes.plot([], [], "--", color=GRAY, linewidth=1.2, label="arrow from the start")
    axes.plot(0, 0, "+", color=GRAY)
    axes.set(xlim=(-1.6, 1.6), ylim=(-1.3, 1.45), aspect="equal")
    axes.set(xlabel="first unknown number", ylabel="second unknown number")
    axes.legend(loc="lower right")
    save(figure, "turn")


def draw_chains(guide: Guide) -> None:
    """Draw chains that agree, that disagree, and that are all wrong."""
    figure, sides = plt.subplots(1, 3, figsize=(12, 3.7))
    for axes, name, title in zip(
        sides,
        ("agreeing", "crawling", "fooled"),
        ("The chains agree", "They disagree", "They agree, and all are wrong"),
        strict=True,
    ):
        for color, chain in zip(CHAINS, guide[name], strict=True):
            axes.plot(chain[:300] if name == "agreeing" else chain, color=color, linewidth=0.8)
        axes.set(title=title, xlabel="number of the draw")
        print("chains:", name, guide["chain_ratio"](guide[name]), guide[name].mean(axis=1))
    sides[0].set(ylabel="share p", ylim=(0, 1))
    sides[1].set(ylabel="share p", ylim=(0, 1))
    sides[2].axhline(5, **LEVEL)
    sides[2].text(500, 5.4, "second peak", ha="center")
    sides[2].set(ylabel="x", ylim=(-10, 8))
    save(figure, "chains")


def draw_funnel(guide: Guide) -> None:
    """Draw the funnel in both forms."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10.5, 4.8), sharey=True)
    funnel, divergent = guide["funnel"], guide["divergent"]
    left.plot(funnel[:, 1], funnel[:, 0], ".", color=LIGHT, markersize=3, label="draws")
    left.plot(
        *funnel[divergent][:, ::-1].T, "x", color=ORANGE, markersize=4, label="divergent steps"
    )
    left.axhline(-4, **LEVEL)
    left.set(xlim=(-16, 16), xlabel="x", ylabel="v", ylim=(-11, 11), title="Old form: x and v")
    better = guide["better"]
    right.plot(better[:, 1], better[:, 0], ".", color=LIGHT, markersize=3)
    right.axhline(-4, **LEVEL)
    right.set(xlim=(-5, 5), xlabel="z", title="New form: z and v")
    left.legend(loc="lower right")
    print("funnel: divergences", divergent.sum(), "lowest v", funnel[:, 0].min())
    print("funnel: v at divergences", np.quantile(funnel[divergent][:, 0], [0, 0.5, 1]))
    save(figure, "funnel")


def draw_pipe(guide: Guide) -> None:
    """Draw the draws of the length and the exact density."""
    figure, axes = plt.subplots(figsize=(6.8, 3.9))
    draws = guide["length_draws"]
    axes.hist(draws, bins=40, density=True, color=LIGHT, label="4000 draws")
    x = np.linspace(4, 19, 301)
    axes.plot(x, bell(x, 11.6, 3.2), color=BLUE, linewidth=2, label="exact density")
    axes.set(xlabel="length in m", ylabel="density", xlim=(4, 19))
    axes.legend(loc="upper left")
    print("pipe:", draws.min(), draws.max(), draws.mean(), draws.std())
    save(figure, "pipe")


def draw_seals(guide: Guide) -> None:
    """Draw curves from the prior, and the posterior with the data."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    bars = np.linspace(1, 8, 281)
    chance = guide["failure_chance"]
    for level, steepness in zip(
        guide["prior_level"][:40], guide["prior_steepness"][:40], strict=True
    ):
        left.plot(bars, chance(level, steepness, bars), color=BLUE, alpha=0.5, linewidth=0.9)
    curves = chance(guide["level_draws"][:, None], guide["steepness_draws"][:, None], bars)
    low, high = np.quantile(curves, [0.025, 0.975], axis=0)
    right.fill_between(bars, low, high, color=LIGHT, alpha=0.6, label="95% band", linewidth=0)
    right.plot(bars, curves.mean(axis=0), color=BLUE, linewidth=2, label="mean")
    right.plot(guide["pressure"], guide["failures"] / 10, "o", color=ORANGE, label="data")
    right.plot([1, 4.7, 4.7], [0.5, 0.5, 0], **LEVEL)
    for axes, title in ((left, "Prior"), (right, "Posterior")):
        axes.set(title=title, xlabel="pressure in bar", xlim=(1, 8), ylim=(-0.02, 1.02))
    left.set_ylabel("chance of a failure")
    right.legend(loc="upper left")
    save(figure, "seals")


def main() -> None:
    """Generate all figures."""
    guide = run_guide()
    for draw in (
        draw_boxes,
        draw_grid,
        draw_density,
        draw_weather,
        draw_steps,
        draw_leapfrog,
        draw_turn,
        draw_chains,
        draw_funnel,
        draw_pipe,
        draw_seals,
    ):
        draw(guide)
    for draw_without_data in (draw_alarms, draw_cost, draw_averages):
        draw_without_data()


if __name__ == "__main__":
    main()
