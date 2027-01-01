"""Generate the figures of the guide to vine copulas.

The figures use the functions and the data of the code in the guide, so both always agree. Run
from the repository root:

    uv run --extra pyvinecopulib --with matplotlib python docs/theory/guides/assets/vine_copulas.py
"""

import contextlib
import io
import re
from itertools import combinations, pairwise, permutations
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

from axilentra.probability import vine_copula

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
    text = (ASSETS.parent / "vine_copulas.md").read_text(encoding="utf-8")
    variables: Guide = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for code in re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL):
            exec(compile(code, "vine_copulas", "exec"), variables)
    return variables


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / f"vine_copulas_{name}.svg", metadata={"Date": None})
    plt.close(figure)


def make_square(axes: plt.Axes, xlabel: str, ylabel: str, title: str) -> None:
    """Show all positions from 0 to 1 in both directions."""
    axes.set(xlim=(0, 1), ylim=(0, 1), aspect="equal", xlabel=xlabel, ylabel=ylabel, title=title)


def draw_node(axes: plt.Axes, place: tuple[float, float], text: str, color: str = LIGHT) -> None:
    """Draw a box with text in a drawing of a tree."""
    box = {"boxstyle": "round,pad=0.5", "facecolor": color, "edgecolor": BLUE}
    axes.text(*place, text, ha="center", va="center", bbox=box, zorder=3)


def draw_days(guide: Guide) -> None:
    """Draw the five days."""
    figure, axes = plt.subplots(figsize=(6.4, 4.2))
    axes.scatter(guide["wind"], guide["waves"], s=50, color=BLUE)
    for number, place in enumerate(guide["days"], start=1):
        axes.annotate(f"day {number}", place, (7, -12), textcoords="offset points")
    axes.set(xlabel="wind in m/s", ylabel="waves in m", xlim=(0, 16), ylim=(0, 2.8))
    save(figure, "days")


def draw_positions(guide: Guide) -> None:
    """Draw how a value becomes a position, and 1000 values before and after."""
    figure, (stairs, before, after) = plt.subplots(1, 3, figsize=(12, 3.9))
    wind = np.sort(guide["wind"])
    stairs.step([0, *wind, 16], [0, *np.arange(1, 6), 5], where="post", color=BLUE)
    stairs.plot([9, 9, 0], [0, 4, 4], **LEVEL)
    stairs.set(xlim=(0, 16), ylim=(0, 5.4), xlabel="wind in m/s", ylabel="position", title="Wind")
    stairs.set_yticks(range(6), ["0", *(f"{k}/6" for k in range(1, 6))])
    waiting = guide["waiting"]
    before.hist(waiting, bins=10, range=(0, waiting.max()), color=LIGHT, edgecolor=BLUE)
    before.set(xlabel="waiting time in minutes", ylabel="number of values", title="Values")
    after.hist(1 - np.exp(-waiting / 2), bins=10, range=(0, 1), color=LIGHT, edgecolor=BLUE)
    after.axhline(100, **LEVEL)
    after.set(xlabel="position", ylabel="number of values", ylim=(0, 150), title="Positions")
    print("positions: longest waiting time", waiting.max())
    save(figure, "positions")


def draw_pairs(guide: Guide) -> None:
    """Draw all pairs of days, and a relation with the correlation 0."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.5, 4.2))
    days = guide["days"]
    for i, j in combinations(range(5), 2):
        rising = np.prod(days[i] - days[j]) > 0
        color, width = (LIGHT, 1.3) if rising else (ORANGE, 3)
        left.plot(*days[[i, j]].T, color=color, linewidth=width)
    left.plot([], [], color=LIGHT, label="concordant (9)")
    left.plot([], [], color=ORANGE, linewidth=3, label="discordant (1)")
    left.scatter(*days.T, s=45, color=BLUE, zorder=3)
    for number, place in enumerate(days, start=1):
        left.annotate(f"{number}", place, (7, -12), textcoords="offset points")
    left.set(xlabel="wind in m/s", ylabel="waves in m", title="Ten pairs of days")
    left.set(xlim=(2, 15.5), ylim=(0.2, 2.8))
    left.legend(loc="upper left")
    x = np.arange(-2, 3)
    curve = np.linspace(-2, 2, 101)
    right.plot(curve, curve**2, color=LIGHT)
    right.scatter(x, x**2, s=45, color=BLUE, zorder=3)
    right.axhline(2, label="best straight line", **LEVEL)
    right.set(xlabel="x", ylabel="y = x²", title="Correlation 0")
    right.legend(loc="upper center")
    save(figure, "pairs")


def draw_density(guide: Guide) -> None:
    """Draw the probability of a rectangle, and the density of a copula."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4.6))
    left.fill_between([0, 0.25], 0, 0.5, color=BLUE, alpha=0.3, linewidth=0)
    left.fill_between([0, 0.5], 0, 0.25, color=BLUE, alpha=0.3, linewidth=0)
    left.fill_between([0.25, 0.5], 0.25, 0.5, color=ORANGE, alpha=0.6, linewidth=0)
    left.plot([0.5, 0.5, 0], [0, 0.5, 0.5], **LEVEL)
    left.text(0.375, 0.375, "8/105", ha="center", va="center")
    left.annotate("taken away\ntwice", (0.125, 0.125), (0.62, 0.1), arrowprops={"arrowstyle": "->"})
    make_square(left, "u", "v", "Probability of the orange square")
    left.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0", "1/4", "1/2", "3/4", "1"])
    left.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0", "1/4", "1/2", "3/4", "1"])
    grid = np.linspace(0.005, 0.995, 200)
    density = guide["density"](*np.meshgrid(grid, grid))
    levels = [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 400]
    colors = plt.get_cmap("Blues")(np.linspace(0, 0.85, len(levels) - 1))
    right.contourf(grid, grid, density, levels=levels, colors=colors)
    lines = right.contour(grid, grid, density, levels=levels[1:-1], colors=GRAY, linewidths=0.8)
    places = [(0.12, 0.88), (0.16, 0.66), (0.2, 0.5), (0.3, 0.45), (0.62, 0.85), (0.78, 0.9)]
    right.clabel(lines, levels=levels[1:7], manual=places, fontsize=8)
    for place, text in ((0.5, "32/27"), (0.25, "512/343")):
        right.plot(place, place, "o", color=ORANGE)
        right.annotate(
            text,
            (place, place),
            (9, -4),
            textcoords="offset points",
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.8, "pad": 1.5},
        )
    make_square(right, "u", "v", "Density, Clayton copula with parameter 1")
    save(figure, "density")


def simulate_families(guide: Guide, count: int) -> dict[str, np.ndarray]:
    """Return pairs of positions from six copulas with tau = 1/2."""
    generator = np.random.default_rng(12)
    rho = np.sin(np.pi / 4)
    normal = generator.multivariate_normal([0, 0], [[1, rho], [rho, 1]], size=count)
    size = np.sqrt(4 / generator.chisquare(4, size=(count, 1)))
    v, p = generator.random((2, count))
    clayton = np.column_stack([guide["inverse_h_clayton"](p, v, 2.0), v])
    # Gumbel copula with the parameter 2: two exponential times with a common random speed.
    speed = 1 / (2 * generator.normal(size=(count, 1)) ** 2)
    gumbel = np.exp(-np.sqrt(generator.exponential(size=(count, 2)) / speed))
    theta = 5.736
    top = 1 - np.exp(-theta)
    frank = -np.log1p(-top / ((1 / p - 1) * np.exp(-theta * v) + 1)) / theta
    return {
        "Normal": stats.norm.cdf(normal),
        "t with 4 degrees of freedom": stats.t(4).cdf(normal * size),
        "Clayton": clayton,
        "Gumbel": gumbel,
        "Frank": np.column_stack([frank, v]),
        "Clayton, rotated by 180 degrees": 1 - clayton,
    }


def draw_families(guide: Guide) -> None:
    """Draw samples of six copulas with the same tau."""
    figure, axes = plt.subplots(2, 3, figsize=(10.5, 7.2))
    for place, (name, table) in zip(axes.flat, simulate_families(guide, 1000).items(), strict=True):
        place.scatter(*table.T, s=5, color=BLUE, alpha=0.6, linewidth=0)
        make_square(place, "u", "v", name)
        tau = stats.kendalltau(*simulate_families(guide, 20000)[name].T).statistic
        print("families:", name, "tau of 20000 pairs", round(tau, 3))
    save(figure, "families")


def draw_condition(guide: Guide) -> None:
    """Draw a narrow strip of the waves, and the function h for three positions of the waves."""
    h = guide["h_clayton"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.8, 4.6))
    v, p = np.random.default_rng(39).random((2, 1500))
    u = guide["inverse_h_clayton"](p, v, 1)
    strip = np.abs(v - 0.25) < 0.02
    left.axhspan(0.23, 0.27, color=ORANGE, alpha=0.2, linewidth=0)
    left.scatter(u[~strip], v[~strip], s=5, color=LIGHT)
    left.scatter(u[strip], v[strip], s=12, color=ORANGE)
    left.axvline(0.5, **LEVEL)
    make_square(left, "position of the wind, u", "position of the waves, v", "1500 days")
    print("condition: points in the strip", strip.sum(), "left share", (u[strip] <= 0.5).mean())
    grid = np.linspace(0.001, 1, 400)
    for waves, name, color in ((0.25, "1/4", ORANGE), (0.5, "1/2", GRAY), (0.75, "3/4", BLUE)):
        right.plot(grid, h(grid, waves, 1), color=color, label=f"waves at {name}")
        right.plot(0.5, h(0.5, waves, 1), "o", color=color)
        place = (0.5, h(0.5, waves, 1))
        shift = (8, -14) if waves == 0.75 else (-32, 4)
        right.annotate(f"{place[1]:.2f}", place, shift, textcoords="offset points")
    right.axvline(0.5, **LEVEL)
    make_square(right, "u", "h(u, v)", "Probability of a wind position up to u")
    right.legend(loc="lower right")
    save(figure, "condition")


def draw_rest(guide: Guide) -> None:
    """Draw the wind before and after the influence of the waves is removed."""
    figure, axes = plt.subplots(1, 2, figsize=(9.8, 4.6))
    waves = guide["v"]
    sides = (
        (guide["u"], "u: position of the wind among all days", "Before", lambda v: 0.5),
        (
            guide["rest"],
            "h(u, v): position of the wind among similar days",
            "After",
            lambda v: guide["h_clayton"](0.5, v, 1),
        ),
    )
    for place, (values, xlabel, title, find) in zip(axes, sides, strict=True):
        place.scatter(values, waves, s=6, color=LIGHT)
        for v, text in ((0.25, "low waves"), (0.75, "high waves")):
            place.plot(find(v), v, "o", color=ORANGE, markersize=9)
            place.annotate(
                f"{text}: {find(v):.2f}",
                (find(v), v),
                (0, 10),
                textcoords="offset points",
                ha="center",
                bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85, "pad": 1},
            )
        make_square(place, xlabel, "position of the waves, v", title)
    save(figure, "rest")


def draw_blocks() -> None:
    """Draw how three pairs form one model."""
    figure, axes = plt.subplots(figsize=(9, 4))
    axes.axis("off")
    axes.set(xlim=(-0.6, 4.6), ylim=(-0.5, 1.5))
    for left, name in ((0, "$c_{01}$"), (2, "$c_{12}$")):
        axes.plot([left, left + 2], [1.2, 1.2], color=BLUE, linewidth=2)
        axes.text(left + 1, 1.27, name, ha="center", fontsize=13)
    for x, text in ((0, "0: wind"), (2, "1: waves"), (4, "2: delay")):
        draw_node(axes, (x, 1.2), text)
    axes.plot([1, 3], [0, 0], color=ORANGE, linewidth=2)
    axes.text(2, 0.07, "$c_{02|1}$", ha="center", fontsize=13)
    draw_node(axes, (1, 0), "wind without the waves\n$h(u_0, u_1)$", "#f4dcc8")
    draw_node(axes, (3, 0), "delay without the waves\n$h(u_2, u_1)$", "#f4dcc8")
    for x in (1, 3):
        arrow = {"arrowstyle": "->", "color": GRAY, "linewidth": 1.5}
        axes.annotate("", (x, 0.27), (x, 1.15), arrowprops=arrow)
    axes.text(1.08, 0.7, "function h", color=GRAY)
    axes.text(3.08, 0.7, "function h", color=GRAY)
    save(figure, "blocks")


def draw_removed(guide: Guide) -> None:
    """Draw wind and delay before and after the influence of the waves is removed."""
    h = guide["h_clayton"]
    generator = np.random.default_rng(6)  # the same days as in chapter 7
    waves = generator.random(1000)
    wind, delay = (guide["inverse_h_clayton"](generator.random(1000), waves, 2) for _ in range(2))
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.8, 4.6))
    left.scatter(wind, delay, s=6, color=BLUE)
    make_square(left, "position of the wind", "position of the delay", "All days")
    right.scatter(h(wind, waves, 2), h(delay, waves, 2), s=6, color=BLUE)
    make_square(right, "wind without the waves", "delay without the waves", "The two rests")
    save(figure, "removed")


def draw_trees() -> None:
    """Draw the three trees of a chain with four variables."""
    figure, axes = plt.subplots(figsize=(9, 4.4))
    axes.axis("off")
    axes.set(xlim=(-1.1, 6.6), ylim=(-0.4, 2.5))
    trees = (
        (2, (0, 2, 4, 6), ("0: wind", "1: waves", "2: delay", "3: complaints"), ("01", "12", "23")),
        (1, (1, 3, 5), ("01", "12", "23"), ("02 | 1", "13 | 2")),
        (0, (2, 4), ("02 | 1", "13 | 2"), ("03 | 12",)),
    )
    for number, (y, places, nodes, edges) in enumerate(trees, start=1):
        axes.text(-1, y, f"Tree {number}", va="center", fontweight="bold")
        axes.plot(places, [y] * len(places), color=BLUE, linewidth=2)
        for (left, right), edge in zip(pairwise(places), edges, strict=True):
            axes.text((left + right) / 2, y + 0.1, edge, ha="center", color=ORANGE)
        for x, text in zip(places, nodes, strict=True):
            draw_node(axes, (x, y), text)
    save(figure, "trees")


def draw_star() -> None:
    """Draw the three trees of a star with four variables."""
    figure, axes = plt.subplots(1, 3, figsize=(11, 3.7))
    trees = (
        ("0: sun", ("1: panels", "2: visitors", "3: lemonade"), ("01", "02", "03")),
        ("01", ("02", "03"), ("12 | 0", "13 | 0")),
        ("12 | 0", ("13 | 0",), ("23 | 01",)),
    )
    corners = {3: ((0, 1), (-1, -0.8), (1, -0.8)), 2: ((-1, -0.8), (1, -0.8)), 1: ((0, -0.8),)}
    for number, (place, (center, leaves, edges)) in enumerate(
        zip(axes, trees, strict=True), start=1
    ):
        place.axis("off")
        place.set(xlim=(-1.6, 1.6), ylim=(-1.2, 1.35), title=f"Tree {number}")
        for (x, y), leaf, edge in zip(corners[len(leaves)], leaves, edges, strict=True):
            place.plot([0, x], [0, y], color=BLUE, linewidth=2)
            side = -1 if x < 0 else 1
            align = "right" if x < 0 else "left"
            place.text(x / 2 + 0.1 * side, y / 2, edge, ha=align, va="bottom", color=ORANGE)
            draw_node(place, (x, y), leaf)
        draw_node(place, (0, 0), center, LIGHT if number == 3 else "#f4dcc8")
    save(figure, "star")


def draw_assumption(_: Guide) -> None:
    """Draw the rests in three groups of days for the example of chapter 9."""
    generator = np.random.default_rng(8)  # the same days as in chapter 9
    waves = generator.random(3000)
    strength = 0.9 * (2 * waves - 1)
    wind, noise = generator.normal(size=(2, 3000))
    delay = strength * wind + np.sqrt(1 - strength**2) * noise
    part = np.minimum((3 * waves).astype(int), 2)
    figure, axes = plt.subplots(1, 3, figsize=(10.5, 3.9), sharex=True, sharey=True)
    for k, (place, name) in enumerate(zip(axes, ("low", "middle", "high"), strict=True)):
        x, y = wind[part == k], delay[part == k]
        place.scatter(x, y, s=5, color=BLUE, alpha=0.6, linewidth=0)
        tau = stats.kendalltau(x, y).statistic
        place.set(xlabel="rest of the wind", title=f"{name} waves, tau {tau:.2f}")
        place.set(xlim=(-3.7, 3.7), ylim=(-3.7, 3.7), aspect="equal")
    axes[0].set_ylabel("rest of the delay")
    save(figure, "assumption")


def draw_likelihood(guide: Guide) -> None:
    """Draw the log-likelihood of the five days for each parameter."""
    figure, axes = plt.subplots(figsize=(7, 4))
    thetas, likelihoods, best = guide["thetas"], guide["likelihoods"], guide["best"]
    axes.plot(thetas, likelihoods, color=BLUE)
    axes.plot(thetas[best], likelihoods[best], "o", color=ORANGE)
    axes.annotate(
        f"best: {thetas[best]:.1f}",
        (thetas[best], likelihoods[best]),
        (0, 9),
        textcoords="offset points",
        ha="center",
        color=ORANGE,
    )
    one = np.log(guide["density_clayton"](*guide["positions"].T, 1)).sum()
    axes.plot(1, one, "o", color=GRAY)
    axes.annotate("parameter 1", (1, one), (9, -5), textcoords="offset points", color=GRAY)
    axes.axhline(0, **LEVEL)
    axes.text(20, 0.15, "independent variables", ha="right")
    axes.set(xlabel="parameter θ", ylabel="log-likelihood", xlim=(0, 20.5), ylim=(-0.4, 6.8))
    save(figure, "likelihood")


def draw_structures() -> None:
    """Draw the first tree of a chain and of a star."""
    figure, (left, right) = plt.subplots(
        1, 2, figsize=(10.5, 3.4), gridspec_kw={"width_ratios": [1.35, 1]}
    )
    for axes, title in ((left, "Chain: a river"), (right, "Star: the sun")):
        axes.axis("off")
        axes.set_title(title)
    left.set(xlim=(-0.5, 3.5), ylim=(-1, 1))
    left.plot([0, 3], [0, 0], color=BLUE, linewidth=2)
    for k in range(4):
        draw_node(left, (k, 0), f"{k}: town")
    right.set(xlim=(-1.5, 1.5), ylim=(-1.1, 1.2))
    leaves = ((0, 0.95, "1: panels"), (-1.1, -0.75, "2: visitors"), (1.1, -0.75, "3: lemonade"))
    for x, y, name in leaves:
        right.plot([0, x], [0, y], color=BLUE, linewidth=2)
        draw_node(right, (x, y), name)
    draw_node(right, (0, 0), "0: sun", "#f4dcc8")
    save(figure, "structures")


def draw_choice(guide: Guide) -> None:
    """Draw the BIC of all chains and stars for both tables of chapter 12."""
    figure, rows = plt.subplots(2, 1, figsize=(9.5, 4.6), sharex=True)
    for axes, (name, table) in zip(rows, guide["tables"].items(), strict=True):
        for height, (structure, color) in enumerate((("star", ORANGE), ("chain", BLUE))):
            # A reversed chain and a star with its last two columns exchanged are the same model.
            orders = [
                order
                for order in permutations(range(4))
                if (order[2] < order[3] if structure == "star" else order[0] < order[3])
            ]
            scores = {
                order: guide["find_bic"](
                    vine_copula(table, np.empty((0, 4)), order, structure=structure), len(table)
                )
                for order in orders
            }
            best = min(scores, key=scores.__getitem__)
            values = list(scores.values())
            print("choice:", name, structure, len(orders), best, min(values), max(values))
            axes.scatter(values, [height] * len(values), color=color, alpha=0.6, s=45)
            axes.annotate(
                str(list(best)),
                (scores[best], height),
                (0, 9),
                textcoords="offset points",
                ha="center",
                color=color,
            )
        axes.set(ylim=(-0.5, 1.7), title=f"{name}, 400 days")
        axes.set_yticks([0, 1], ["12 stars", "12 chains"])
    rows[1].set_xlabel("BIC (smaller is better)")
    save(figure, "choice")


def draw_corner(guide: Guide) -> None:
    """Draw how often all three variables are above a threshold."""
    ferry = guide["ferry"]
    positions = guide["find_positions"](ferry)
    thresholds = np.linspace(0.8, 0.97, 18)
    share = np.array([(positions > t).all(axis=1).mean() for t in thresholds])
    error = np.sqrt(share * (1 - share) / len(ferry))
    middles = (np.arange(30) + 0.5) / 30
    unit = np.stack(np.meshgrid(middles, middles, middles), axis=-1).reshape(-1, 3)
    cubes = np.concatenate([t + (1 - t) * unit for t in thresholds])
    shape = (len(thresholds), len(unit))
    volume = (1 - thresholds) ** 3
    vine = vine_copula(ferry, cubes, [0, 1, 2]).density.reshape(shape)
    normal = guide["normal_copula_density"](ferry, cubes).reshape(shape)
    lines = {
        "vine copula": (np.nansum(vine, axis=1) / len(unit) * volume, BLUE),
        "normal copula": (normal.mean(axis=1) * volume, ORANGE),
    }
    figure, axes = plt.subplots(figsize=(7.4, 4.3))
    band = {"color": PALE, "linewidth": 0, "label": "data, two standard errors"}
    axes.fill_between(
        thresholds, 100 * np.maximum(share - 2 * error, 0), 100 * (share + 2 * error), **band
    )
    axes.plot(thresholds, 100 * share, color="black", linewidth=1, label="data")
    for name, (values, color) in lines.items():
        axes.plot(thresholds, 100 * values, color=color, linewidth=2, label=name)
        outside = np.abs(values - share) > 2 * error
        print("corner:", name, "outside the band at", thresholds[outside].round(2))
    print("corner: data from", share[0], "to", share[-1])
    axes.set(xlabel="threshold", ylabel="days with all three above it, %")
    axes.set(xlim=(0.8, 0.97), ylim=(0, None))
    axes.legend()
    save(figure, "corner")


def draw_risk(guide: Guide) -> None:
    """Draw the density of the delay for two forecasts."""
    h, density = guide["h_clayton"], guide["density_clayton"]
    delays = guide["delays"]
    figure, sides = plt.subplots(1, 2, figsize=(10, 4.3))
    for axes, known in zip(sides, (0.95, 0.5), strict=True):
        line = np.column_stack([np.full((2000, 2), known), delays])
        low = 1 - known  # the true copulas are rotated by 180 degrees
        wind_rest = stats.norm.ppf(h(low, low, 2.0))
        delay_rest = stats.norm.ppf(h(1 - delays, low, 1.5))
        rests = np.column_stack([np.full(2000, wind_rest), delay_rest])
        both = stats.multivariate_normal([0, 0], [[1, 0.3], [0.3, 1]]).pdf(rests)
        relation = both / stats.norm.pdf(rests).prod(axis=1)
        truth = density(1 - delays, low, 1.5) * relation
        curves = (
            ("truth", truth, {"color": "black", "linestyle": "--", "linewidth": 1.3}),
            (
                "vine copula",
                vine_copula(guide["ferry"], line, [0, 1, 2]).density,
                {"color": BLUE, "linewidth": 2},
            ),
            (
                "normal copula",
                guide["normal_copula_density"](guide["ferry"], line),
                {"color": ORANGE, "linewidth": 2},
            ),
        )
        axes.axvspan(0.95, 1, color=PALE, linewidth=0)
        for name, values, style in curves:
            curve = values / np.nanmean(values)  # the area of each curve is 1
            axes.plot(delays, curve, label=name, **style)
            print("risk:", known, name, round(float(guide["find_risk"](values)), 3))
        axes.set(xlabel="position of the delay", xlim=(0, 1), ylim=(0, None))
        axes.set_title(f"wind and waves at {known}")
    sides[0].set_ylabel("density of the delay")
    sides[0].legend(loc="upper left")
    save(figure, "risk")


def main() -> None:
    """Generate all figures."""
    guide = run_guide()
    for draw in (
        draw_days,
        draw_positions,
        draw_pairs,
        draw_density,
        draw_families,
        draw_condition,
        draw_rest,
        draw_removed,
        draw_assumption,
        draw_likelihood,
        draw_choice,
        draw_corner,
        draw_risk,
    ):
        draw(guide)
    for draw_without_data in (draw_blocks, draw_trees, draw_star, draw_structures):
        draw_without_data()


if __name__ == "__main__":
    main()
