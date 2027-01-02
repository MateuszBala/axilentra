"""Generate the figures of the pages on distributions with heavy tails.

The figures of the advanced examples are drawn from the variables of the code on their page, so
both always use the same data. Run from the repository root, with the extra ``scipy`` installed:

    uv run --with matplotlib python docs/theory/probability/assets/distributions.py
"""

import contextlib
import io
import math
import re
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from numpy.typing import NDArray
from scipy import stats

from axilentra.probability import (
    distribution_cumulative,
    distribution_density,
    generalized_error_distribution,
    generalized_hyperbolic_distribution,
    johnson_su_distribution,
    normal_inverse_gaussian_distribution,
    skewed_student_t_distribution,
    stable_distribution,
    student_t_distribution,
)
from axilentra.results import Distribution

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
LIGHT = "#9bbfdd"
PALE = "#dddddd"
LEVEL = {"color": "black", "linestyle": "--", "linewidth": 1}
# A white background keeps numbers readable where a line crosses them.
NUMBER = {
    "ha": "center",
    "fontsize": "small",
    "zorder": 4,
    "bbox": {"facecolor": "white", "edgecolor": "none", "pad": 0.8},
}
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


def create_normal(deviation: float = 1, mean: float = 0) -> Distribution:
    """Create a normal distribution."""
    return generalized_error_distribution(2, location=mean, scale=deviation * math.sqrt(2))


def create_t(degrees: float, deviation: float = 1) -> Distribution:
    """Create a t-distribution with a given standard deviation."""
    return student_t_distribution(degrees, scale=deviation * math.sqrt((degrees - 2) / degrees))


def draw_density(axes: plt.Axes, points: NDArray, curves: dict[str, tuple]) -> None:
    """Draw densities; each entry has a distribution, a color, and a line style."""
    for label, (distribution, color, style) in curves.items():
        density = distribution_density(distribution, points)
        axes.plot(points, density, style, color=color, label=label)
    axes.legend(fontsize="small")


def draw_two_tails(axes: plt.Axes, points: NDArray, curves: dict[str, tuple]) -> None:
    """Draw the probability of a value further from 0 than each point."""
    for label, (distribution, color, style) in curves.items():
        share = 2 * distribution_cumulative(distribution, -points)
        axes.plot(points, share, style, color=color, label=label)
    axes.set_yscale("log")
    axes.legend(fontsize="small")


def shade(axes: plt.Axes, distribution: Distribution, start: float, stop: float) -> None:
    """Shade the area under a density."""
    points = np.linspace(start, stop, 200)
    density = distribution_density(distribution, points)
    axes.fill_between(points, density, color=LIGHT, alpha=0.7, linewidth=0)


def draw_histogram(axes: plt.Axes, values: NDArray, edges: NDArray) -> None:
    """Draw a histogram whose bars have the height of a density."""
    counts, _ = np.histogram(values, edges)
    axes.bar(
        edges[:-1], counts / values.size / np.diff(edges), np.diff(edges), align="edge", color=PALE
    )


def draw_ratios(axes: plt.Axes, shares: dict[str, NDArray], wanted: NDArray) -> None:
    """Draw observed shares divided by the wanted ones, in one group for each wanted share."""
    highest = max((row / wanted).max() for row in shares.values())
    for number, (name, row) in enumerate(shares.items()):
        places = np.arange(len(wanted)) + 0.27 * (number - 1)
        ratios = row / wanted
        axes.bar(places, ratios, 0.25, color=(GRAY, ORANGE, BLUE)[number], label=name)
        for place, ratio in zip(places, ratios, strict=True):
            axes.text(place, ratio + 0.02 * highest, f"{ratio:.2f}", **NUMBER)
    axes.axhline(1, **LEVEL)
    axes.set_xticks(range(len(wanted)), [f"{share:.1%}" for share in wanted])
    axes.set(xlabel="wanted share", ylabel="observed share / wanted share")
    axes.set_ylim(0, 1.12 * highest)
    axes.grid(visible=False, axis="x")
    axes.legend(fontsize="small")


def draw_t_definition() -> None:
    """Show densities and tails of t-distributions with the standard deviation 1."""
    curves = {
        "3 degrees": (create_t(3), ORANGE, "-"),
        "5 degrees": (create_t(5), BLUE, "-"),
        "30 degrees": (create_t(30), LIGHT, "-"),
        "normal": (create_normal(), "black", "--"),
    }
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    draw_density(left, np.linspace(-4.5, 4.5, 401), curves)
    left.set(xlabel="value", ylabel="density", title="Density")
    draw_two_tails(right, np.linspace(0, 8, 321), curves)
    right.set(xlabel="distance x from the center", ylabel="probability beyond x")
    right.set(ylim=(1e-10, 2), title="Tails, logarithmic axis")
    save(figure, "student_t_distribution_definition")


def draw_symmetric_example(
    page: str, name: str, errors: Distribution, limit: float, height: float
) -> None:
    """Show the density and the tails of an error next to a normal distribution."""
    curves = {
        name: (errors, BLUE, "-"),
        "normal, same deviation": (create_normal(math.sqrt(8)), ORANGE, "--"),
    }
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    shade(left, errors, -14, -limit)
    shade(left, errors, limit, 14)
    draw_density(left, np.linspace(-14, 14, 561), curves)
    left.set(xlabel="error in mm", ylabel="density per mm", ylim=(0, height), title="Density")
    draw_two_tails(right, np.linspace(0, 14, 281), curves)
    for point in (limit, 12):
        for distribution, color, _ in curves.values():
            share = 2 * distribution_cumulative(distribution, -point)
            right.plot(point, share, "o", color=color, markersize=5)
    right.set(xlabel="limit in mm", ylabel="probability of a larger error", ylim=(1e-6, 2))
    right.set_title("Tails, logarithmic axis")
    save(figure, f"{page}_example")


def draw_t_advanced(example: Example) -> None:
    """Show the past returns, and the observed shares for the three limits."""
    past = 100 * example["past"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    left.plot(past, color=BLUE, linewidth=0.5)
    left.set(xlabel="day", ylabel="return in percent", title="Past returns")
    draw_histogram(right, past, np.arange(-18, 18.5, 0.5))
    deviation = past.std()
    curves = {
        "t, right scale": (create_t(4, deviation), BLUE, "-"),
        "normal": (create_normal(deviation), ORANGE, "--"),
    }
    draw_density(right, np.linspace(-18, 18, 361), curves)
    right.set(yscale="log", ylim=(1e-4, 0.5), title="Histogram, logarithmic axis")
    right.set(xlabel="return in percent", ylabel="density")
    save(figure, "student_t_distribution_data")

    figure, axes = plt.subplots(figsize=(8, 3.9))
    draw_ratios(axes, example["shares"], example["probabilities"])
    save(figure, "student_t_distribution_advanced")


def draw_skewed_definition() -> None:
    """Show three skews, and the construction from two halves."""
    points = np.linspace(-4, 4, 641)
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    curves = {
        f"skew {skew:g}": (skewed_student_t_distribution(5, skew), color, style)
        for skew, color, style in ((-0.5, ORANGE, "-"), (0, GRAY, "--"), (0.5, BLUE, "-"))
    }
    draw_density(left, points, curves)
    left.set(xlabel="standardized value", ylabel="density", title="Mean 0, standard deviation 1")

    symmetric = create_t(5)
    for part, width, color in ((points <= 0, 0.5, LIGHT), (points >= 0, 1.5, BLUE)):
        density = distribution_density(symmetric, points[part] / width)
        right.fill_between(points[part], density, color=color, alpha=0.4, linewidth=0)
        right.plot(points[part], density, color=BLUE)
    right.plot(points, distribution_density(symmetric, points), "--", color=GRAY)
    right.text(-0.36, 0.045, "0.25", ha="center")
    right.text(0.85, 0.045, "0.75", ha="center")
    right.annotate(
        "symmetric",
        (-1.2, 0.17),
        (-3.4, 0.3),
        color=GRAY,
        arrowprops={"arrowstyle": "-", "color": GRAY},
    )
    right.set(xlabel="distance from the peak", ylabel="density", title="Two halves, skew 0.5")
    save(figure, "skewed_student_t_distribution_definition")


def draw_skewed_example() -> None:
    """Show the duration of deliveries."""
    spread = math.sqrt(200)
    duration = skewed_student_t_distribution(4, 0.75, location=60, scale=spread)
    mirrored = skewed_student_t_distribution(4, -0.75, location=-60, scale=spread)
    symmetric = student_t_distribution(4, location=-60, scale=10)
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    shade(left, duration, 0, 48)
    shade(left, duration, 69, 140)
    points = np.linspace(0, 140, 561)
    left.plot(points, distribution_density(duration, points), color=BLUE)
    left.axvline(60, **LEVEL)
    left.text(61.5, 0.0445, "mean 60")
    left.annotate("12.5%", (45, 0.012), (17, 0.02), arrowprops={"arrowstyle": "-"})
    left.annotate("18.2%", (75, 0.006), (90, 0.015), arrowprops={"arrowstyle": "-"})
    left.set(xlabel="duration in minutes", ylabel="density per minute", title="Density")
    left.set_ylim(0, 0.05)
    points = np.linspace(60, 200, 281)
    right.plot(points, distribution_cumulative(mirrored, -points), color=BLUE, label="skewed")
    right.plot(
        points, distribution_cumulative(symmetric, -points), "--", color=ORANGE, label="equal sides"
    )
    right.set(yscale="log", xlabel="limit in minutes", ylabel="probability of a longer duration")
    right.set_title("Right tail, logarithmic axis")
    right.legend(fontsize="small")
    save(figure, "skewed_student_t_distribution_example")


def draw_skewed_advanced(example: Example) -> None:
    """Show the simulated days, and the shares beyond the limits."""
    days, mean, deviation = (example[name] for name in ("days", "mean", "deviation"))
    skewed, equal = (
        skewed_student_t_distribution(5, skew, location=mean, scale=deviation)
        for skew in (example["skew"], 0)
    )
    figure, axes = plt.subplots(figsize=(8, 4))
    draw_histogram(axes, days, np.arange(-10, 8.1, 0.25))
    curves = {
        "skewed": (skewed, BLUE, "-"),
        "equal sides": (equal, ORANGE, "--"),
        "normal": (create_normal(deviation, mean), GRAY, ":"),
    }
    draw_density(axes, np.linspace(-10, 8, 361), curves)
    axes.set(yscale="log", ylim=(1e-5, 1), xlabel="daily return in percent", ylabel="density")
    save(figure, "skewed_student_t_distribution_data")

    figure, axes = plt.subplots(figsize=(8, 3.7))
    for number, (name, (low, high)) in enumerate(example["limits"].items()):
        shares = [100 * np.mean(days < low), 100 * np.mean(days > high)]
        places = np.arange(2) + 0.27 * (number - 1)
        axes.bar(places, shares, 0.25, color=(GRAY, ORANGE, BLUE)[number], label=name)
        for place, share in zip(places, shares, strict=True):
            axes.text(place, share + 0.05, f"{share:.2f}%", **NUMBER)
    axes.axhline(1, **LEVEL)
    axes.set_xticks(range(2), ["owner: price falls", "seller: price rises"])
    axes.set(ylabel="days beyond the limit in percent", ylim=(0, 2.7))
    axes.grid(visible=False, axis="x")
    axes.legend(fontsize="small")
    save(figure, "skewed_student_t_distribution_advanced")


def create_error(shape: float) -> Distribution:
    """Create a generalized error distribution with the standard deviation 1."""
    scale = math.sqrt(math.gamma(1 / shape) / math.gamma(3 / shape))
    return generalized_error_distribution(shape, scale=scale)


def draw_error_definition() -> None:
    """Show densities and tails of generalized error distributions."""
    curves = {
        "shape 1 (Laplace)": (create_error(1), ORANGE, "-"),
        "shape 2 (normal)": (create_error(2), "black", "-"),
        "shape 8": (create_error(8), BLUE, "-"),
    }
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    draw_density(left, np.linspace(-4, 4, 801), curves)
    left.set(xlabel="value", ylabel="density", title="Density")
    student = {"Student's t, 4 degrees": (create_t(4), GRAY, "--")}
    draw_two_tails(right, np.linspace(0, 8, 641), curves | student)
    right.set(xlabel="distance x from the center", ylabel="probability beyond x")
    right.set(ylim=(1e-5, 2), title="Tails, logarithmic axis")
    save(figure, "generalized_error_distribution_definition")


def draw_error_advanced(example: Example) -> None:
    """Show the errors, the fit for each shape, and the limits."""
    errors = example["errors"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    left.plot(errors, color=BLUE, linewidth=0.5)
    left.set(xlabel="number of the error", ylabel="error", title="Errors")
    draw_histogram(right, errors, np.arange(-5, 5.1, 0.25))
    curves = {
        "shape 1.3": (example["fits"][1.3][0], BLUE, "-"),
        "normal": (example["fits"][2.0][0], ORANGE, "--"),
    }
    draw_density(right, np.linspace(-5, 5, 401), curves)
    right.set(xlabel="error", ylabel="density", title="Histogram")
    save(figure, "generalized_error_distribution_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    shapes = example["shapes"]
    left.plot(shapes, list(example["differences"].values()), "o-", color=BLUE, markersize=4)
    left.axhline(-1.92, **LEVEL)
    left.text(2.4, -1.4, "-1.92", ha="right", va="bottom")
    left.set(xlabel="shape", ylabel="log-likelihood minus the largest", title="Fit")
    left.set_ylim(-90, 5)
    limits = [
        example["distribution_quantile"](example["fits"][shape][0], 0.001) for shape in shapes
    ]
    colors = [BLUE if example["differences"][shape] > -1.92 else LIGHT for shape in shapes]
    right.scatter(shapes, limits, color=colors, zorder=3)
    truth = example["distribution_quantile"](example["truth"], 0.001)
    right.axhline(truth, **LEVEL)
    right.text(2.4, truth - 0.06, "true limit", ha="right", va="top")
    right.set(xlabel="shape", ylabel="0.1% limit", title="Limit for 1 of 1,000 cases")
    save(figure, "generalized_error_distribution_advanced")


def draw_johnson_definition() -> None:
    """Show the sign of the skew, and the transformation."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    curves = {
        f"skew {skew:g}": (johnson_su_distribution(skew, 1.5), color, style)
        for skew, color, style in ((-1, BLUE, "-"), (0, GRAY, "--"), (1, ORANGE, "-"))
    }
    draw_density(left, np.linspace(-5, 5, 401), curves)
    left.set(xlabel="value", ylabel="density", title="A positive skew: long left tail")
    scores = np.linspace(-3, 3, 241)
    for tail, color in ((1, ORANGE), (2, BLUE), (5, GRAY)):
        right.plot(scores, np.sinh(scores / tail), color=color, label=f"tail {tail}")
    right.set(xlabel="normal score", ylabel="value", title="From scores to values")
    right.legend(fontsize="small")
    save(figure, "johnson_su_distribution_definition")


def draw_johnson_example() -> None:
    """Show the delay of a signal, and the same areas for its scores."""
    shift = math.log(2)
    delay = johnson_su_distribution(-shift, 1, location=10, scale=4)
    wrong = johnson_su_distribution(shift, 1, location=10, scale=4)
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    points = np.linspace(-15, 45, 601)
    shade(left, delay, -15, 10)
    shade(left, delay, 17.5, 45)
    left.plot(points, distribution_density(delay, points), color=BLUE, label="delay")
    left.plot(
        points, distribution_density(wrong, points), ":", color=ORANGE, label="wrong sign of skew"
    )
    left.axvline(13, **LEVEL)
    left.text(13.8, 0.108, "median 13")
    left.annotate("24.4%", (8, 0.02), (-13, 0.045), arrowprops={"arrowstyle": "-"})
    left.annotate("24.4%", (20, 0.012), (27, 0.035), arrowprops={"arrowstyle": "-"})
    left.set(xlabel="delay in ms", ylabel="density per ms", title="Delay", ylim=(0, 0.118))
    left.legend(fontsize="small", loc="center right")
    normal = create_normal()
    points = np.linspace(-4, 4, 401)
    shade(right, normal, -4, -shift)
    shade(right, normal, shift, 4)
    right.plot(points, distribution_density(normal, points), color=BLUE)
    right.axvline(0, **LEVEL)
    right.text(-1.25, 0.06, "24.4%", ha="center")
    right.text(1.25, 0.06, "24.4%", ha="center")
    right.set(xlabel="score", ylabel="density", title="Scores", ylim=(0, 0.43))
    save(figure, "johnson_su_distribution_example")


def draw_johnson_advanced(example: Example) -> None:
    """Show the simulated values, their scores, and the false alarms."""
    values, limits = example["values"], example["limits"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    draw_histogram(left, values, np.arange(-5, 50.1, 0.5))
    for (name, pair), color, style in zip(limits.items(), (ORANGE, BLUE), ("-", "--"), strict=True):
        left.axvline(pair[0], color=color, linestyle=style, label=name)
        left.axvline(pair[1], color=color, linestyle=style)
    # The wide axis keeps the legend away from the lines.
    left.set(xlabel="difference in kelvins", ylabel="density", title="Differences", xlim=(-6, 72))
    left.legend(fontsize="small")
    draw_histogram(right, example["scores"], np.arange(-4.5, 4.6, 0.25))
    normal = {"standard normal": (create_normal(), BLUE, "-")}
    draw_density(right, np.linspace(-4.5, 4.5, 361), normal)
    right.set(xlabel="score", ylabel="density", title="Scores")
    save(figure, "johnson_su_distribution_data")

    figure, axes = plt.subplots(figsize=(8, 3.7))
    for number, (name, (low, high)) in enumerate(limits.items()):
        alarms = [100_000 * np.mean(values < low), 100_000 * np.mean(values > high)]
        places = np.arange(2) + 0.36 * (number - 0.5)
        axes.bar(places, alarms, 0.34, color=(ORANGE, BLUE)[number], label=name)
        for place, count in zip(places, alarms, strict=True):
            axes.text(place, count * 1.1, f"{count:.0f}", **NUMBER)
    axes.axhline(135, **LEVEL)
    axes.set_xticks(range(2), ["below the lower limit", "above the upper limit"])
    axes.set(yscale="log", ylim=(10, 4000), ylabel="false alarms per 100,000")
    axes.grid(visible=False, axis="x")
    axes.legend(fontsize="small", loc="upper left")
    save(figure, "johnson_su_distribution_advanced")


def draw_hyperbolic_definition(hyperbolic: Distribution) -> None:
    """Show the effect of the skew, and the kinds of tails."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    curves = {
        f"skew {skew}": (generalized_hyperbolic_distribution(1, 5, skew), color, style)
        for skew, color, style in ((-3, ORANGE, "-"), (0, GRAY, "--"), (3, BLUE, "-"))
    }
    draw_density(left, np.linspace(-4.5, 4.5, 401), curves)
    left.set(xlabel="value", ylabel="density", title="Order 1, tail 5")
    curves = {
        "Student's t, 10 degrees": (create_t(10), ORANGE, "-"),
        "hyperbolic": (hyperbolic, BLUE, "-"),
        "normal": (create_normal(), "black", "--"),
    }
    draw_density(right, np.linspace(-8, 8, 401), curves)
    right.set(yscale="log", ylim=(1e-8, 2), xlabel="value", ylabel="density")
    right.set_title("Standard deviation 1, logarithmic axis")
    save(figure, "generalized_hyperbolic_distribution_definition")


def draw_hyperbolic_example() -> None:
    """Show three different points of the density, and a forgotten conversion."""
    change = generalized_hyperbolic_distribution(1, 5, 3, location=2, scale=4)
    wrong = generalized_hyperbolic_distribution(1, 1.25, 0.75, location=2, scale=4)
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    points = np.linspace(-6, 20, 521)
    left.plot(points, distribution_density(change, points), color=BLUE)
    for place, position, text, side in (
        (2, 2.6, "location 2", "right"),
        (5, 5, "peak 5", "center"),
        (6.18, 7.1, "mean 6.2", "left"),
    ):
        left.axvline(place, ymax=0.91, **LEVEL)
        left.text(position, 0.158, text, ha=side)
    left.set(xlabel="change in euros", ylabel="density per euro", ylim=(0, 0.168))
    left.set_title("Density")
    curves = {"converted": (change, BLUE, "-"), "not converted": (wrong, ORANGE, "--")}
    draw_density(right, np.linspace(-15, 45, 601), curves)
    right.set(xlabel="change in euros", ylabel="density per euro", title="Forgotten conversion")
    save(figure, "generalized_hyperbolic_distribution_example")


def draw_hyperbolic_advanced(example: Example) -> None:
    """Show a sample with three candidates, and which of them the data choose."""
    curves = {
        f"order {order:g}": (member, color, style)
        for (order, member), color, style in zip(
            example["members"].items(), (ORANGE, "black", BLUE), ("-", "--", "-"), strict=True
        )
    }
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    draw_histogram(left, example["values"][0], np.arange(-7, 7.1, 0.25))
    draw_density(left, np.linspace(-7, 7, 401), curves)
    left.set(yscale="log", ylim=(1e-4, 1), xlabel="value", ylabel="density", title="One sample")
    draw_density(right, np.linspace(0, 10, 401), curves)
    right.set(yscale="log", ylim=(1e-9, 1), xlabel="value", ylabel="density", title="Right tail")
    save(figure, "generalized_hyperbolic_distribution_data")

    fits, winners = example["fits"], example["winners"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.7))
    shares = [np.mean(winners == order) for order in fits]
    left.bar(range(3), shares, 0.6, color=[LIGHT, BLUE, LIGHT])
    for place, share in enumerate(shares):
        left.text(place, share + 0.01, f"{share:.0%}", ha="center")
    left.axhline(1 / 3, **LEVEL)
    left.set_xticks(range(3), ["order -3", "order -0.5 (true)", "order 1"])
    left.set(ylabel="share of the samples", ylim=(0, 0.52), title="Chosen order")
    left.grid(visible=False, axis="x")
    right.hist(fits[-0.5] - fits[1], np.arange(-1, 1.1, 0.1), color=BLUE)
    for border in (-1.92, 1.92):
        right.axvline(border, **LEVEL)
    right.set(xlabel="log-likelihood of -0.5 minus that of 1", ylabel="number of samples")
    right.set(xlim=(-2.3, 2.3), title="How clear is the choice?")
    save(figure, "generalized_hyperbolic_distribution_advanced")


def create_standard_sum(count: int) -> Distribution:
    """Create the distribution of a sum with the mean 0 and the standard deviation 1."""
    tail, skew = 0.5 * count, -0.25 * count
    root = math.sqrt(tail**2 - skew**2)
    scale = root**1.5 / tail
    return normal_inverse_gaussian_distribution(
        tail, skew, location=-scale * skew / root, scale=scale
    )


def draw_inverse_definition() -> None:
    """Show the effect of the tail, and of adding values."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    curves = {
        f"tail {tail:g}": (
            normal_inverse_gaussian_distribution(tail, 0, scale=math.sqrt(tail)),
            color,
            "-",
        )
        for tail, color in ((0.5, ORANGE), (3, BLUE), (100, GRAY))
    }
    points = np.linspace(-4, 4, 641)
    draw_density(left, points, curves)
    left.set(xlabel="value", ylabel="density", title="Standard deviation 1, no skew")
    curves = {
        name: (create_standard_sum(count), color, "-")
        for name, count, color in (
            ("1 value", 1, ORANGE),
            ("sum of 5", 5, BLUE),
            ("sum of 21", 21, GRAY),
        )
    }
    draw_density(right, points, curves | {"normal": (create_normal(), "black", "--")})
    right.set(xlabel="standardized value", ylabel="density", title="Sums with a skew")
    save(figure, "normal_inverse_gaussian_distribution_definition")


def draw_inverse_example() -> None:
    """Show the result of one and of two weeks."""
    one = normal_inverse_gaussian_distribution(5, 3, location=-3, scale=4)
    two = normal_inverse_gaussian_distribution(10, 6, location=-6, scale=8)
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    points = np.linspace(-9, 14, 461)
    shade(left, one, -9, 0)
    left.plot(points, distribution_density(one, points), color=BLUE)
    for place, text, side in ((-3, "location -3", "right"), (0, "mean 0", "left")):
        left.axvline(place, **LEVEL)
        left.text(place + (0.3 if side == "left" else -0.3), 0.195, text, ha=side)
    left.text(-1.45, 0.06, "55.6%", ha="center")
    left.set(xlabel="result in thousands", ylabel="density", title="One week", ylim=(0, 0.21))
    curves = {"one week": (one, BLUE, "-"), "two weeks": (two, ORANGE, "--")}
    draw_density(right, points, curves)
    right.set(xlabel="result in thousands", ylabel="density", title="Sum of two weeks")
    save(figure, "normal_inverse_gaussian_distribution_example")


def draw_inverse_advanced(example: Example) -> None:
    """Show single days and months, and the shares below the limits."""
    names = ("mu", "beta", "variances", "noise", "months", "mean", "deviation")
    mu, beta, variances, noise, months, mean, deviation = (example[name] for name in names)
    single = mu + beta * variances[:, 0] + np.sqrt(variances[:, 0]) * noise[:, 0]
    figure, places = plt.subplots(1, 2, figsize=(10, 3.9))
    for axes, values, member, count, border, width in (
        (places[0], single, example["day"], 1, 0.13, 0.005),
        (places[1], months, example["month"], 21, 0.38, 0.02),
    ):
        edges = np.arange(-border, border + width, width)
        draw_histogram(axes, values, edges)
        points = np.linspace(-border, border, 401)
        curves = {
            "normal inverse Gaussian": (member, BLUE, "-"),
            "normal": (create_normal(math.sqrt(count) * deviation, count * mean), ORANGE, "--"),
        }
        draw_density(axes, points, curves)
        peak = distribution_density(member, points).max()
        axes.set(yscale="log", ylim=(peak * 1e-5, peak * 8), ylabel="density")
        axes.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, 0))
    places[0].set(xlabel="daily return", title="Single days")
    places[1].set(xlabel="monthly return", title="Sums of 21 days")
    save(figure, "normal_inverse_gaussian_distribution_data")

    shares = example["shares"]
    ordered = {name: shares[name] for name in ("normal", "root of 21", "exact sum")}
    figure, axes = plt.subplots(figsize=(8, 3.9))
    draw_ratios(axes, ordered, example["probabilities"])
    save(figure, "normal_inverse_gaussian_distribution_advanced")


def draw_stable_definition() -> None:
    """Compare three stabilities near the center and in the tails."""
    curves = {
        "stability 2 (normal)": (stable_distribution(2, 0), GRAY, "--"),
        "stability 1.5": (stable_distribution(1.5, 0), BLUE, "-"),
        "stability 1": (stable_distribution(1, 0), ORANGE, "-."),
    }
    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 3.8))
    draw_density(left, np.linspace(-6, 6, 301), curves)
    left.set(xlabel="x", ylabel="density", title="The center looks similar")
    draw_two_tails(right, np.geomspace(1, 500, 200), curves)
    right.set(
        xscale="log",
        ylim=(1e-5, 1),
        xlabel="distance x from the center",
        ylabel="probability beyond x",
        title="The tails are very different",
    )
    save(figure, "stable_distribution_definition")


def draw_stable_backends() -> None:
    """Show two ranges of points in which SciPy returns wrong probabilities."""
    distribution = stable_distribution(1.5, 0)
    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 3.8))
    for axes, points in (
        (left, np.linspace(-0.02, 0.02, 801)),
        (right, -np.geomspace(10, 1e4, 300)),
    ):
        scipy = stats.levy_stable.cdf(points, 1.5, 0)
        places = np.abs(points) if axes is right else points
        axes.plot(places, np.where(scipy > 0, scipy, np.nan), color=ORANGE, lw=4, label="SciPy")
        own = distribution_cumulative(distribution, points)
        axes.plot(places, own, color=BLUE, label='backend "numpy"')
        axes.legend(fontsize="small")
    left.set(xlabel="x", ylabel="probability up to x", title="Close to the center")
    right.set(xscale="log", yscale="log", xlabel="x", ylabel="probability up to \N{MINUS SIGN}x")
    right.set_title("Far in the left tail")
    save(figure, "stable_distribution_backends")


def draw_stable_example() -> None:
    """Show the share below the mean, and the scale of averages."""
    distribution = stable_distribution(1.5, 1, location=10, scale=2)
    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 3.8))
    points = np.linspace(0, 30, 301)
    left.plot(points, distribution_density(distribution, points), color=BLUE)
    shade(left, distribution, 0, 10)
    left.axvline(10, **LEVEL)
    left.text(7.7, 0.05, "2/3", **NUMBER)
    left.text(10.4, 0.13, "mean 10", fontsize="small")
    left.set(xlabel="cost of one year in millions", ylabel="density", title="One year")
    years = np.arange(1, 33)
    right.plot(years, 2 * years ** (1 / 1.5 - 1), color=BLUE, label="stability 1.5")
    right.plot(years, 2 / np.sqrt(years), "--", color=GRAY, label="finite variance")
    right.axhline(1, **LEVEL)
    right.plot([8], [1], "o", color=BLUE)
    right.plot([4], [1], "s", color=GRAY)
    right.text(8, 1.1, "8 years", **NUMBER)
    right.text(4, 0.82, "4 years", **NUMBER)
    right.set(xlabel="number of years", ylabel="scale", ylim=(0, 2.1), title="Average of years")
    right.legend(fontsize="small")
    save(figure, "stable_distribution_example")


def draw_stable_advanced(example: Example) -> None:
    """Draw the claims, and compare the totals of a year with two models."""
    past, years = example["past"], example["years"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 3.8))
    order = np.arange(1, past.size + 1)
    left.plot(order, past, color=BLUE, linewidth=0.8)
    left.set(xlabel="number of the claim", ylabel="claim in thousands", title="Past claims")
    others = example["others"]
    for number, claims in enumerate((*others, past)):
        mean = np.cumsum(claims) / order
        deviation = np.sqrt(np.maximum(np.cumsum(claims**2) / order - mean**2, 0))
        own = number == len(others)
        label = {0: "five others", len(others): "this company"}.get(number)
        right.plot(order[9:], deviation[9:], color=ORANGE if own else GRAY, lw=1 + own, label=label)
    right.legend(fontsize="small")
    right.set(
        xlabel="number of claims used",
        ylabel="standard deviation in thousands",
        title="The same risk, six companies",
    )
    save(figure, "stable_distribution_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 3.8))
    draw_histogram(left, years, np.arange(2200, 5001, 50))
    points = np.linspace(2200, 5000, 281)
    normal = create_normal(example["normal"].stdev, example["normal"].mean)
    stable = {"stable": (example["total"], BLUE, "-"), "normal": (normal, GRAY, "--")}
    draw_density(left, points, stable)
    left.set(
        xlabel="total of a year in thousands", ylabel="density", title="50,000 simulated years"
    )
    points = np.geomspace(3000, 60_000, 300)
    ordered = np.sort(years)
    shares = 1 - np.searchsorted(ordered, points, side="right") / years.size
    # Fewer than ten years say little about a probability.
    shares[shares < 10 / years.size] = np.nan
    right.plot(points, shares, color=ORANGE, linewidth=4, label="simulated")
    right.plot(
        points, distribution_cumulative(example["mirrored"], -points), color=BLUE, label="stable"
    )
    right.plot(
        points,
        [1 - example["normal"].cdf(point) for point in points],
        "--",
        color=GRAY,
        label="normal",
    )
    right.set(
        xscale="log",
        yscale="log",
        ylim=(1e-4, 1),
        xlabel="reserve in thousands",
        ylabel="probability that it is too small",
        title="Which reserve is enough?",
    )
    right.set_xticks(
        [3000, 5000, 10_000, 20_000, 50_000], ["3,000", "5,000", "10,000", "20,000", "50,000"]
    )
    right.minorticks_off()
    right.legend(fontsize="small")
    save(figure, "stable_distribution_advanced")


if __name__ == "__main__":
    draw_t_definition()
    draw_symmetric_example(
        "student_t_distribution", "t-distribution", student_t_distribution(4, scale=2), 3, 0.2
    )
    draw_t_advanced(run_example("student_t_distribution"))
    draw_skewed_definition()
    draw_skewed_example()
    draw_skewed_advanced(run_example("skewed_student_t_distribution"))
    draw_error_definition()
    draw_symmetric_example(
        "generalized_error_distribution",
        "Laplace",
        generalized_error_distribution(1, scale=2),
        4,
        0.27,
    )
    draw_error_advanced(run_example("generalized_error_distribution"))
    draw_johnson_definition()
    draw_johnson_example()
    draw_johnson_advanced(run_example("johnson_su_distribution"))
    orders = run_example("generalized_hyperbolic_distribution")
    draw_hyperbolic_definition(orders["members"][1])
    draw_hyperbolic_example()
    draw_hyperbolic_advanced(orders)
    draw_inverse_definition()
    draw_inverse_example()
    draw_inverse_advanced(run_example("normal_inverse_gaussian_distribution"))
    draw_stable_definition()
    draw_stable_backends()
    draw_stable_example()
    draw_stable_advanced(run_example("stable_distribution"))
