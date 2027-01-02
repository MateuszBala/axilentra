"""Generate the figures of the pages on models, intervals, and uncertain inputs.

The figures of the advanced examples are drawn from the variables of the code on their page, so
both always use the same data. Run from the repository root:

    uv run --with matplotlib python docs/theory/probability/assets/model_weights.py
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

from axilentra.probability import (
    akaike_weights,
    bates_granger_combination,
    bayesian_model_averaging,
    hellinger_distance,
    interval_intersection,
    inverse_error_weighting,
    polynomial_chaos_basis,
)

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
LIGHT = "#9bbfdd"
PALE = "#dddddd"
TRUTH = {"color": "#bbbbbb", "linewidth": 5, "label": "true curve"}
LEVEL = {"color": "black", "linestyle": "--", "linewidth": 1}
ERRORS = np.array([[1, 2], [-1, -1], [1, 1], [-1, -2]])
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


def draw_bar_groups(
    axes: plt.Axes, names: list[str], groups: dict[str, Any], colors: tuple[str, ...]
) -> None:
    """Draw several bars next to each other for each name."""
    width = 0.8 / len(groups)
    for number, ((label, heights), color) in enumerate(zip(groups.items(), colors, strict=False)):
        shift = (number - (len(groups) - 1) / 2) * width
        axes.bar(np.arange(len(names)) + shift, heights, width * 0.92, color=color, label=label)
    axes.set_xticks(range(len(names)), names)
    axes.grid(visible=False, axis="x")


def draw_hellinger_definition() -> None:
    """Show the distance of shifted distributions and its relation to the moved share."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    limits = np.linspace(-12, 18, 1501)
    first = np.diff([NormalDist().cdf(limit) for limit in limits])
    shifts = np.linspace(0, 6, 61)
    distances = [
        hellinger_distance(first, np.diff([NormalDist(shift).cdf(limit) for limit in limits]))
        for shift in shifts
    ]
    left.plot(shifts, distances, color=BLUE)
    left.set(xlabel="difference of the means (standard deviations)", ylabel="Hellinger distance")
    left.set_title("Two normal distributions")
    generator = np.random.default_rng(0)
    pairs = []
    for _ in range(1500):
        p, q = generator.dirichlet(np.full(generator.integers(2, 6), 0.5), 2)
        pairs.append((hellinger_distance(p, q), np.abs(p - q).sum() / 2))
    right.plot(*np.transpose(pairs), ".", color=LIGHT, markersize=3, label="random pairs")
    line = np.linspace(0, 1, 201)
    right.plot(line, line * np.sqrt(2 - line**2), "--", color=ORANGE, label="upper limit")
    right.plot(line, line**2, color=BLUE, label="lower limit")
    right.set(xlabel="Hellinger distance", ylabel="moved share", title="Both distances")
    right.legend(fontsize="small")
    save(figure, "hellinger_distance_definition")


def draw_hellinger_example() -> None:
    """Show the shares of the cups and the contribution of each size."""
    shares = {
        "last year": np.array([4, 4, 1]) / 9,
        "north": np.array([1, 4, 4]) / 9,
        "south": np.array([1.0, 0.0, 0.0]),
    }
    sizes = ["small", "medium", "large"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.7))
    draw_bar_groups(left, sizes, shares, (PALE, BLUE, ORANGE))
    left.set(ylabel="share of the cups", title="Data")
    left.legend(fontsize="small")
    old = np.sqrt(shares["last year"])
    parts = {name: (np.sqrt(shares[name]) - old) ** 2 / 2 for name in ("north", "south")}
    draw_bar_groups(right, sizes, parts, (BLUE, ORANGE))
    right.set(ylabel="part of the squared distance", title="Contributions")
    right.legend(fontsize="small")
    save(figure, "hellinger_distance_example")


def draw_hellinger_advanced(example: Example) -> None:
    """Show the shares of the parcels, and the distances by chance."""
    figure, places = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    results = example["results"]
    for axes, (name, (new, _, _)) in zip(places, results.items(), strict=True):
        axes.bar(range(1, 11), new / new.sum(), color=BLUE)
        axes.axhline(0.1, **LEVEL)
        axes.set(xlabel="cell, from light to heavy", xticks=range(1, 11))
        axes.set_title(f"{name.capitalize()}, {new.sum()} parcels")
    places[0].set_ylabel("share of the parcels")
    save(figure, "hellinger_distance_data")

    figure, places = plt.subplots(1, 2, figsize=(10, 3.6), sharex=True)
    for axes, (name, (_, found, chance)) in zip(places, results.items(), strict=True):
        axes.hist(chance, np.arange(0, 0.14, 0.004), color=LIGHT, label="by chance")
        axes.axvline(found, color=ORANGE, linewidth=2.5, label="found")
        axes.set(xlabel="Hellinger distance", title=name.capitalize())
    places[0].set_ylabel("simulated pairs")
    places[0].legend(fontsize="small")
    save(figure, "hellinger_distance_advanced")


def draw_akaike_definition() -> None:
    """Show the weights of two models, and of one model with many rivals."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    differences = np.linspace(0, 12, 121)
    weights = np.array([akaike_weights([0, difference]) for difference in differences])
    left.plot(differences, weights[:, 0], color=BLUE, label="better model")
    left.plot(differences, weights[:, 1], "--", color=ORANGE, label="worse model")
    left.set(xlabel="difference of the criterion", ylabel="weight", title="Two models")
    left.legend(fontsize="small")
    rivals = range(1, 11)
    for worse, color, style in ((10, GRAY, "^:"), (5, ORANGE, "s--"), (2, BLUE, "o-")):
        values = [akaike_weights([0] + [worse] * number)[0] for number in rivals]
        right.plot(rivals, values, style, color=color, markersize=4, label=f"worse by {worse}")
    right.set(xlabel="number of other models", ylabel="weight of the best model", ylim=(0, 1.05))
    right.set_title("One model against many")
    right.set_xticks(range(1, 11))
    right.legend(fontsize="small", loc="lower left")
    save(figure, "akaike_weights_definition")


def draw_akaike_example() -> None:
    """Show the criteria of five models and their weights."""
    criteria = np.array([204, 202, 206, 206, 214])
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.6))
    models = range(1, 6)
    left.bar_label(left.bar(models, criteria - criteria.min(), color=ORANGE))
    left.set(xlabel="model", ylabel="AIC minus lowest AIC", title="Data")
    right.bar_label(right.bar(models, akaike_weights(criteria), color=BLUE), fmt="{:.1%}")
    right.set(xlabel="model", ylabel="weight", title="Akaike weights")
    for axes in (left, right):
        axes.margins(y=0.12)
        axes.grid(visible=False, axis="x")
    save(figure, "akaike_weights_example")


def draw_akaike_advanced(example: Example) -> None:
    """Show the readings with fitted curves, and the weights of the degrees."""
    x, y = example["x"], example["y"]
    figure, axes = plt.subplots(figsize=(8, 4))
    line = np.linspace(-1, 1, 201)
    axes.plot(line, example["true_curve"](line), **TRUTH)
    for degree, color, style in ((1, GRAY, ":"), (2, BLUE, "-"), (5, ORANGE, "--")):
        curve = np.polyval(np.polyfit(x, y, degree), line)
        axes.plot(line, curve, style, color=color, label=f"degree {degree}")
    axes.plot(x, y, "o", color="black", markersize=4, label="readings")
    axes.set(xlabel="setting", ylabel="reading", title="Data and fitted curves")
    axes.legend(fontsize="small")
    save(figure, "akaike_weights_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.7))
    groups = {"AICc": example["weights"], "fit alone": akaike_weights(example["fit"])}
    draw_bar_groups(left, [str(degree) for degree in range(6)], groups, (BLUE, ORANGE))
    left.set(xlabel="degree", ylabel="weight", title="One sample")
    left.legend(fontsize="small")
    right.hist(example["repeated"][:, 2], np.linspace(0, 1, 26), color=BLUE)
    right.axvline(
        example["weights"][2], color=ORANGE, linewidth=2.5, label="the sample on the left"
    )
    right.set(xlabel="weight of the degree 2", ylabel="samples", title="1000 new samples")
    right.legend(fontsize="small")
    save(figure, "akaike_weights_advanced")


def draw_averaging_definition() -> None:
    """Show the effect of the prior width, and both parts of the variance."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    widths = np.geomspace(0.01, 1000, 201)
    # 20 measurements with the mean 0.5 and the standard deviation 1.
    ratio = 20 * widths**2
    evidences = -np.log1p(ratio) / 2 + 2.5 * ratio / (1 + ratio)
    weights = [
        bayesian_model_averaging([0, evidence], [0, 0], [1, 1]).weights[1] for evidence in evidences
    ]
    left.plot(widths, weights, color=BLUE)
    left.set_xscale("log")
    left.set(xlabel="prior width", ylabel="weight of model 2", ylim=(0, 1))
    left.set_title("Same data, different assumptions")
    distances = np.linspace(0, 5, 101)
    means = np.column_stack([np.zeros(101), distances])
    total = bayesian_model_averaging([0, 0], means, np.ones((101, 2))).variance
    right.fill_between(distances, 0, 1, color=LIGHT, label="within the models")
    right.fill_between(distances, 1, total, color=ORANGE, alpha=0.6, label="between the models")
    right.plot(distances, total, color="black", label="variance of the combination")
    right.set(xlabel="distance of the two means", ylabel="variance", title="Two parts")
    right.legend(fontsize="small", loc="upper left")
    save(figure, "bayesian_model_averaging_definition")


def draw_averaging_example() -> None:
    """Show two predictions and their mixture."""
    result = bayesian_model_averaging([math.log(3), 0], [0, 4], [1, 3])
    x = np.linspace(-5, 11, 801)
    models = ((0, 1, BLUE, "--"), (4, math.sqrt(3), ORANGE, "-."))
    figure, axes = plt.subplots(figsize=(7.5, 4))
    mixture = np.zeros_like(x)
    for number, (mean, deviation, color, style) in enumerate(models):
        density = np.array([NormalDist(mean, deviation).pdf(value) for value in x])
        part = result.weights[number] * density
        mixture += part
        axes.plot(x, part, style, color=color, label=f"model {number + 1}, times its weight")
    axes.plot(x, mixture, color="black", linewidth=2, label="combination")
    spread = math.sqrt(result.variance)
    label = "mean ± standard deviation"
    axes.errorbar(result.mean, 0.02, xerr=spread, fmt="o", color=GRAY, capsize=4, label=label)
    axes.set(xlabel="difference from the usual temperature (°C)", ylabel="density (1/°C)")
    axes.set_title("Forecast for tomorrow")
    axes.legend(fontsize="small")
    save(figure, "bayesian_model_averaging_example")


def draw_averaging_advanced(example: Example) -> None:
    """Show the single predictions, and the bands of the best model and the average."""
    places, means, result = example["places"], example["means"], example["result"]
    truth = example["true_curve"](places)
    figure, axes = plt.subplots(figsize=(8, 4.2))
    axes.axvspan(1, 1.5, color=PALE, alpha=0.6)
    axes.plot(places, truth, **TRUTH)
    styles = ((2, BLUE, "-"), (3, GRAY, ":"), (4, ORANGE, "--"), (5, "black", "-."))
    for degree, color, style in styles:
        axes.plot(places, means[:, degree], style, color=color, label=f"degree {degree}")
    axes.plot(example["x"], example["y"], "o", color="black", markersize=4, label="readings")
    axes.set(xlabel="setting", ylabel="reading", title="Data and single models")
    axes.legend(fontsize="small", loc="lower left")
    save(figure, "bayesian_model_averaging_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    best = example["best"]
    predictions = (
        (left, means[:, best], example["variances"][:, best], ORANGE, f"Best model, degree {best}"),
        (right, result.mean, result.variance, BLUE, "Average of all models"),
    )
    for axes, center, variance, color, title in predictions:
        width = 2 * np.sqrt(variance)
        axes.plot(places, truth, **TRUTH)
        axes.plot(example["x"], example["y"], "o", color="black", markersize=3)
        axes.plot(places, center, color=color, label="prediction")
        axes.fill_between(places, center - width, center + width, color=color, alpha=0.25)
        axes.set(xlabel="setting", title=title)
        axes.legend(fontsize="small", loc="lower left")
    left.set_ylabel("reading")
    save(figure, "bayesian_model_averaging_advanced")


def draw_inverse_definition() -> None:
    """Show the weights of two models, and the error for related errors."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    ratios = np.linspace(1, 6, 101)
    weights = np.array([inverse_error_weighting([[1, ratio]]) for ratio in ratios])
    left.plot(ratios, weights[:, 0], color=BLUE, label="better model")
    left.plot(ratios, weights[:, 1], "--", color=ORANGE, label="worse model")
    left.set(xlabel="typical error of the worse model / better model", ylabel="weight")
    left.set_title("Weights")
    left.legend(fontsize="small")
    correlations = np.linspace(-0.9, 0.95, 186)
    simple, equal, optimal = [], [], []
    for correlation in correlations:
        # Two rows of errors with exactly the mean squares 1 and 4 and this correlation.
        products = np.array([[1, 2 * correlation], [2 * correlation, 4]])
        table = np.vstack([np.linalg.cholesky(products).T * math.sqrt(3), np.zeros(2)])
        for values, chosen in (
            (simple, inverse_error_weighting(table)),
            (equal, np.array([0.5, 0.5])),
            (optimal, bates_granger_combination(table)),
        ):
            values.append(chosen @ products @ chosen)
    right.plot(correlations, equal, ":", color=GRAY, label="equal weights")
    right.plot(correlations, simple, color=BLUE, label="inverse errors")
    right.plot(correlations, optimal, "-.", color=ORANGE, label="best possible weights")
    right.axhline(1, **LEVEL, label="better model alone")
    right.set(xlabel="correlation of the errors", ylabel="mean square error")
    right.set_title("Combination of two models")
    right.legend(fontsize="small")
    save(figure, "inverse_error_weighting_definition")


def draw_four_days(weights: np.ndarray, rows: dict[str, Any], label: str, name: str) -> None:
    """Show the errors on four days, and the mean square error of several weights."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.7))
    groups = {"model 1": ERRORS[:, 0], "model 2": ERRORS[:, 1], label: ERRORS @ weights}
    draw_bar_groups(left, ["day 1", "day 2", "day 3", "day 4"], groups, (LIGHT, PALE, ORANGE))
    left.axhline(0, color="black", linewidth=0.8)
    left.set(ylabel="error (°C)", title="Data")
    left.legend(fontsize="small", loc="upper right")
    left.set_ylim(-2.2, 3)
    sizes = [np.mean((ERRORS @ values) ** 2) for values in rows.values()]
    right.bar_label(right.barh(list(rows), sizes, color=BLUE), fmt="%.4g", padding=3)
    right.invert_yaxis()
    right.margins(x=0.12)
    right.grid(visible=False, axis="y")
    right.set(xlabel="mean square error (°C²)", title="The same four days")
    save(figure, name)


def draw_inverse_advanced(example: Example) -> None:
    """Show the errors of three services, and the weights and their results."""
    past, new = example["past"], example["new"]
    services, colors = ["A", "B", "C"], (BLUE, ORANGE, GRAY)
    figure, places = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
    for axes, service, errors, color in zip(places, services, past.T, colors, strict=True):
        axes.plot(range(1, 61), errors, "o", color=color, markersize=4)
        axes.axhline(errors.mean(), color=color, label="mean error")
        axes.axhline(0, **LEVEL)
        axes.set(xlabel="day", title=f"Service {service}")
        axes.legend(fontsize="small", loc="lower right")
    places[0].set_ylabel("error (°C)")
    save(figure, "inverse_error_weighting_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9), width_ratios=(1, 1.4))
    simple = inverse_error_weighting(past)
    spread = inverse_error_weighting(example["centered"])
    draw_bar_groups(left, services, {"past errors": simple, "spread": spread}, (BLUE, ORANGE))
    left.set(xlabel="service", ylabel="weight", title="Weights")
    left.legend(fontsize="small")
    rows = {f"service {service}": new[:, number] for number, service in enumerate(services)}
    rows["equal weights"] = new.mean(axis=1)
    rows["past errors"] = new @ simple
    rows["spread, not corrected"] = new @ spread
    rows["spread, corrected"] = example["corrected"] @ spread
    sizes = [np.sqrt(np.mean(errors**2)) for errors in rows.values()]
    bars = right.barh(list(rows), sizes, color=[PALE] * 4 + [BLUE] + [ORANGE] * 2)
    right.bar_label(bars, fmt="%.2f", padding=3)
    right.invert_yaxis()
    right.margins(x=0.1)
    right.grid(visible=False, axis="y")
    right.set(xlabel="root mean square error (°C)", title="New days")
    save(figure, "inverse_error_weighting_advanced")


def draw_granger_definition() -> None:
    """Show the best weights for related errors, and the price of estimated weights."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    correlations = np.linspace(-0.9, 0.9, 181)
    weights = np.array([(4 - 2 * r) / (5 - 4 * r) for r in correlations])
    left.plot(correlations, weights, color=BLUE, label="better model")
    left.plot(correlations, 1 - weights, "--", color=ORANGE, label="worse model")
    left.axhline(0, color="black", linewidth=0.8)
    left.set(xlabel="correlation of the errors", ylabel="weight", title="Best weights")
    left.legend(fontsize="small")
    for models, color, style in ((3, GRAY, ":"), (5, BLUE, "-"), (10, ORANGE, "--")):
        observations = np.linspace(models + 0.2, 12 * models, 500)
        cost = (observations - 1) / (observations - models)
        right.plot(observations / models, cost, style, color=color, label=f"{models} models")
    for multiple in (3, 10):
        right.axvline(multiple, **LEVEL)
    right.set(xlabel="observations per model", ylabel="average cost", ylim=(1, 5))
    right.set_title("Price of estimated weights")
    right.legend(fontsize="small")
    save(figure, "bates_granger_combination_definition")


def draw_granger_advanced(example: Example) -> None:
    """Show one history, and the errors for histories of several lengths."""
    figure, axes = plt.subplots(figsize=(9, 3.9))
    errors = np.random.default_rng(3).normal(size=(30, 5)) @ example["factor"].T
    styles = ((BLUE, "-"), (ORANGE, "--"), (GRAY, ":"), (LIGHT, "-"), ("black", "-."))
    for values, size, (color, style) in zip(errors.T, example["spread"], styles, strict=True):
        axes.plot(range(1, 31), values, style, color=color, label=f"{size:g}")
    axes.axhline(0, color="black", linewidth=0.8)
    axes.set(xlabel="day", ylabel="error", title="One history of 30 days")
    axes.legend(title="standard deviation", fontsize="small", ncols=5, loc="upper center")
    axes.set_ylim(-6, 8.5)
    save(figure, "bates_granger_combination_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
    results = example["results"]
    counts = list(results)
    past, new, simple = np.transpose([np.median(rows, axis=0) for rows in results.values()])
    left.plot(counts, new, "o-", color=BLUE, label="new days")
    left.plot(counts, past, "s--", color=ORANGE, label="past days")
    left.plot(counts, simple, "^:", color=GRAY, label="inverse errors, new days")
    left.axhline(1, **LEVEL, label="best model")
    left.set(ylabel="median mean square error", title="Past and new errors")
    left.legend(fontsize="small")
    worse = [np.mean(rows[:, 1] > 1) for rows in results.values()]
    right.plot(counts, worse, "o-", color=BLUE)
    for multiple in (2, 3, 10):
        right.axvline(5 * multiple, **LEVEL)
        right.text(5 * multiple * 1.04, 0.9, f"{multiple}K")
    right.set(ylabel="share of histories", title="Worse than the best model", ylim=(-0.03, 1))
    for axes in (left, right):
        axes.set_xscale("log")
        axes.set_xticks(counts, [str(count) for count in counts])
        axes.minorticks_off()
        axes.set_xlabel("days in the history")
    save(figure, "bates_granger_combination_advanced")


def draw_intersection_definition() -> None:
    """Show three pairs of intervals, and how sure their intersection is."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    pairs = {"overlapping": (0, 2, 1, 3), "touching": (0, 1, 1, 3), "separate": (0, 1, 1.6, 3)}
    bar: dict[str, Any] = {"color": "black", "linewidth": 6, "markersize": 6}
    for row, (first, end, second, stop) in enumerate(pairs.values()):
        left.plot([first, end], [row - 0.12] * 2, "|-", color=BLUE, markersize=12)
        left.plot([second, stop], [row + 0.12] * 2, "|-", color=ORANGE, markersize=12)
        common = interval_intersection([first, second], [end, stop])
        ends = [common.lower, common.upper]
        left.plot(ends, [row + 0.34] * 2, "|-", solid_capstyle="butt", **bar)
        if math.isnan(common.lower):
            left.text(1.3, row + 0.34, "empty", ha="center", va="center")
    left.set_yticks(range(3), list(pairs))
    left.invert_yaxis()
    left.set(xlabel="value", title="Intersections (thick bars)", ylim=(2.7, -0.5))
    counts = np.arange(1, 11)
    right.plot(counts, (1 - 0.05 / counts) ** counts, "^-", color=GRAY, label="widened")
    right.plot(counts, 0.95**counts, "o-", color=BLUE, label="95% each, independent")
    right.plot(counts, 1 - 0.05 * counts, "s--", color=ORANGE, label="95% each, guaranteed")
    right.set(xlabel="number of intervals", ylabel="contains the true value", ylim=(0.45, 1))
    right.yaxis.set_major_formatter("{x:.0%}")
    right.set_title("How sure is the intersection?")
    right.set_xticks(counts)
    right.legend(fontsize="small", loc="lower left")
    save(figure, "interval_intersection_definition")


def draw_intersection_example() -> None:
    """Show the statements of four witnesses."""
    lower, upper = [1, 2, 0, 5], [5, 6, 4, 7]
    common = interval_intersection(lower[:3], upper[:3])
    figure, axes = plt.subplots(figsize=(7.5, 3.2))
    axes.axvspan(common.lower, common.upper, color=LIGHT, alpha=0.6)
    for row, (start, stop) in enumerate(zip(lower, upper, strict=True)):
        color = ORANGE if row == 3 else BLUE
        axes.hlines(row, start, stop, color=color, linewidth=3)
        axes.plot([start, stop], [row, row], "|", color=color, markersize=14)
    axes.set_yticks(range(4), ["first", "second", "third", "fourth"])
    axes.invert_yaxis()
    axes.set(xlabel="minutes after noon", ylabel="witness", title="When did the car pass?")
    axes.margins(y=0.15)
    save(figure, "interval_intersection_example")


def draw_intersection_advanced(example: Example) -> None:
    """Show the first alloys, and how often the results are right."""
    measured, common = example["measured"][:, :24], example["common"]
    half = NormalDist().inv_cdf(0.975)
    figure, axes = plt.subplots(figsize=(10, 4))
    for shift, results, color in zip((-0.25, 0, 0.25), measured, (BLUE, ORANGE, GRAY), strict=True):
        places = np.arange(1, 25) + shift
        axes.vlines(places, results - half, results + half, color=color, linewidth=1.2)
    axes.vlines(
        range(1, 25), common.lower[:24], common.upper[:24], color=LIGHT, linewidth=11, zorder=0
    )
    axes.axhline(0, **LEVEL)
    axes.set(xlabel="alloy", ylabel="content minus true content (standard errors)")
    axes.set(title="Three laboratories", xticks=range(1, 25))
    axes.grid(visible=False, axis="x")
    save(figure, "interval_intersection_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8), width_ratios=(1.4, 1))
    width, covered = example["width"], example["covered"]
    classes = ((0, 0.5), (0.5, 1), (1, 2), (2, 3), (3, 4))
    shares = [covered[(width >= low) & (width < high)].mean() for low, high in classes]
    names = [f"{low}–{high}" for low, high in classes]
    left.bar_label(left.bar(names, shares, color=BLUE), fmt="{:.0%}")
    left.set(xlabel="width of the intersection (standard errors)", ylabel="contains the truth")
    left.set_title("Intersection of the reported intervals")
    wide = NormalDist().inv_cdf(1 - 0.05 / 6)
    measured = example["measured"]
    widened = interval_intersection(measured - wide, measured + wide)
    values = [
        covered.mean(),
        np.mean((widened.lower <= 0) & (widened.upper >= 0)),
        example["covered_by_mean"],
    ]
    bars = right.bar(["reported", "widened", "mean"], values, color=[BLUE, LIGHT, ORANGE])
    right.bar_label(bars, fmt="{:.0%}")
    right.set_title("Three ways")
    for axes in (left, right):
        axes.axhline(0.95, **LEVEL)
        axes.set_ylim(0, 1.12)
        axes.yaxis.set_major_formatter("{x:.0%}")
        axes.grid(visible=False, axis="x")
    save(figure, "interval_intersection_advanced")


def draw_chaos_definition() -> None:
    """Show the first polynomials of both families."""
    figure, places = plt.subplots(1, 2, figsize=(10, 3.9))
    families = (("hermite", 3, "standard normal"), ("legendre", 1, "uniform from −1 to 1"))
    styles = ((BLUE, "-"), (ORANGE, "--"), (GRAY, ":"), ("black", "-."))
    for axes, (family, end, distribution) in zip(places, families, strict=True):
        x = np.linspace(-end, end, 401)
        height = np.exp(-(x**2) / 2) if family == "hermite" else np.ones_like(x)
        axes.fill_between(x, 0, 1.5 * height, color=PALE)
        values = polynomial_chaos_basis(x, 3, polynomials=family).values
        for degree, (color, style) in enumerate(styles):
            axes.plot(x, values[:, degree], style, color=color, label=f"degree {degree}")
        axes.axhline(0, color="black", linewidth=0.8)
        axes.set(xlabel="x", ylim=(-4, 6) if family == "hermite" else (-3, 4.2))
        axes.set_title(f"{family.capitalize()}, {distribution}")
        axes.legend(fontsize="small", ncols=2, loc="upper center")
    places[0].set_ylabel("value")
    save(figure, "polynomial_chaos_basis_definition")


def draw_chaos_example() -> None:
    """Show the loss with its six points, and the parts of its variance."""
    points = np.array([[0, 0], [1, 0], [0, 1], [-1, 0], [0, -1], [1, 1]])
    basis = polynomial_chaos_basis(points, 2)
    coefficients = np.linalg.solve(basis.values, points.sum(axis=1) ** 2)
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4), width_ratios=(1, 1.2))
    line = np.linspace(-2, 2, 101)
    loss = np.add.outer(line, line) ** 2
    image = left.contourf(line, line, loss, levels=[0, 0.5, 1, 2, 4, 8, 16], cmap="Blues")
    figure.colorbar(image, ax=left, label="loss")
    left.plot(*points.T, "o", color=ORANGE, markeredgecolor="white", markersize=9)
    left.set(xlabel="deviation of part 1", ylabel="deviation of part 2", title="Data")
    left.set_aspect("equal")
    names = [str(tuple(degrees)) for degrees in basis.degrees[1:].tolist()]
    right.bar_label(right.bar(names, coefficients[1:] ** 2, color=BLUE), fmt="{:.0f}")
    right.margins(y=0.12)
    right.grid(visible=False, axis="x")
    right.set(xlabel="degrees in both parts", ylabel="squared coefficient")
    right.set_title("Parts of the variance")
    save(figure, "polynomial_chaos_basis_example")


def draw_chaos_advanced(example: Example) -> None:
    """Show the runs, the errors, and the shares of the settings."""
    points = np.pi * example["test"][:300]
    values = example["model"](points)
    figure, places = plt.subplots(1, 3, figsize=(10, 3.5), sharey=True)
    for number, axes in enumerate(places):
        axes.plot(points[:, number], values, ".", color=BLUE, markersize=5)
        axes.set_xlabel(f"setting {number + 1}")
        axes.set_xticks([-np.pi, 0, np.pi], ["−π", "0", "π"])
    places[0].set_ylabel("result")
    save(figure, "polynomial_chaos_basis_data")

    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9))
    runs, degrees = example["runs"], (4, 6, 8, 10)
    old, new = np.transpose([runs[300, degree][3:] for degree in degrees])
    left.plot(degrees, new, "o-", color=BLUE, label="new points")
    left.plot(degrees, old, "s--", color=ORANGE, label="used points")
    left.set_yscale("log")
    left.set(xlabel="degree", ylabel="mean square error", title="300 runs", xticks=degrees)
    left.legend(fontsize="small")
    shares = {f"degree {degree}": runs[300, degree][2] for degree in degrees}
    shares["exact"] = example["exact"]
    draw_bar_groups(
        right, ["setting 1", "setting 2", "setting 3"], shares, (PALE, LIGHT, BLUE, ORANGE, "black")
    )
    right.set(ylabel="total share of the variance", title="Which setting matters")
    right.legend(fontsize="small")
    save(figure, "polynomial_chaos_basis_advanced")


if __name__ == "__main__":
    draw_hellinger_definition()
    draw_hellinger_example()
    draw_hellinger_advanced(run_example("hellinger_distance"))
    draw_akaike_definition()
    draw_akaike_example()
    draw_akaike_advanced(run_example("akaike_weights"))
    draw_averaging_definition()
    draw_averaging_example()
    draw_averaging_advanced(run_example("bayesian_model_averaging"))
    draw_inverse_definition()
    inverse = inverse_error_weighting(ERRORS)
    granger = bates_granger_combination(ERRORS)
    models = {"model 1": np.array([1, 0]), "model 2": np.array([0, 1])}
    draw_four_days(
        inverse,
        {**models, "inverse errors": inverse},
        "inverse errors",
        "inverse_error_weighting_example",
    )
    draw_inverse_advanced(run_example("inverse_error_weighting"))
    draw_granger_definition()
    draw_four_days(
        granger,
        {
            "model 1": models["model 1"],
            "equal weights": np.array([0.5, 0.5]),
            "inverse errors": inverse,
            "Bates–Granger": granger,
        },
        "Bates–Granger",
        "bates_granger_combination_example",
    )
    draw_granger_advanced(run_example("bates_granger_combination"))
    draw_intersection_definition()
    draw_intersection_example()
    draw_intersection_advanced(run_example("interval_intersection"))
    draw_chaos_definition()
    draw_chaos_example()
    draw_chaos_advanced(run_example("polynomial_chaos_basis"))
