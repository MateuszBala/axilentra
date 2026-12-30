"""Generate the figures of the pages on covariance estimates.

Run from the repository root:

    uv run --with matplotlib python docs/theory/statistics/assets/covariance_estimates.py
"""

import contextlib
import io
import math
import random
import re
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.statistics import (
    correlation_matrix,
    covariance_matrix,
    graphical_lasso,
    ledoit_wolf_covariance,
    minimum_covariance_determinant,
)

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update({"svg.hashsalt": "axilentra", "axes.grid": True, "grid.alpha": 0.3})


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / name, metadata={"Date": None})
    plt.close(figure)


def normal(generator: random.Random, rows: int, columns: int) -> np.ndarray:
    """Draw independent standard normal values."""
    return np.array([[generator.gauss(0, 1) for _ in range(columns)] for _ in range(rows)])


def draw_ledoit_wolf_definition() -> None:
    """Compare the eigenvalues and errors of the sample and the estimate."""
    generator = random.Random(0)
    truth = np.linspace(0.5, 2, 30)
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
    table = normal(generator, 40, 30) * np.sqrt(truth)
    order = np.arange(1, 31)
    sample = np.linalg.eigvalsh(covariance_matrix(table, ddof=0))
    estimate = np.linalg.eigvalsh(ledoit_wolf_covariance(table).covariance)
    left.plot(order, sample, "s", color=ORANGE, markersize=4, label="sample")
    left.plot(order, estimate, "o", color=BLUE, markersize=4, label="Ledoit–Wolf")
    left.plot(order, truth, "-", color=GRAY, label="true")
    left.set(xlabel="number", ylabel="eigenvalue", title="Eigenvalues, 40 observations")
    left.legend()

    counts = [20, 40, 80, 160, 320, 640]
    errors = np.zeros((2, len(counts)))
    for column, count in enumerate(counts):
        for _ in range(20):
            table = normal(generator, count, 30) * np.sqrt(truth)
            matrices = covariance_matrix(table, ddof=0), ledoit_wolf_covariance(table).covariance
            for row, matrix in enumerate(matrices):
                errors[row, column] += np.linalg.norm(matrix - np.diag(truth)) / 20
    right.plot(counts, errors[0], "s--", color=ORANGE, label="sample")
    right.plot(counts, errors[1], "o-", color=BLUE, label="Ledoit–Wolf")
    right.set_xscale("log")
    right.set_xticks(counts, [str(count) for count in counts])
    right.minorticks_off()
    right.set(xlabel="number of observations", ylabel="error", title="Average error")
    right.set_ylim(bottom=0)
    right.legend()
    save(figure, "ledoit_wolf_definition.svg")


def draw_ledoit_wolf_example() -> None:
    """Show the variances of the two funds for every weight."""
    weight = ledoit_wolf_covariance([[2, 0], [-2, 0], [0, 1], [0, -1]]).shrinkage
    figure, (data, axes) = plt.subplots(1, 2, figsize=(10.5, 3.8))
    data.plot(range(1, 5), [2, -2, 0, 0], "o-", color=BLUE, label="fund A")
    data.plot(range(1, 5), [0, 0, 1, -1], "s-.", color=ORANGE, label="fund B")
    data.set(xlabel="month", ylabel="deviation from the mean (%)", title="Returns")
    data.set_xticks(range(1, 5))
    data.legend()
    for name, variance, style, color in (("A", 2, "-", BLUE), ("B", 0.5, "-.", ORANGE)):
        axes.plot([0, 1], [variance, 1.25], style, color=color, label=f"fund {name}")
        axes.plot(weight, weight * 1.25 + (1 - weight) * variance, "o", color=color)
    axes.axvline(weight, color=GRAY, linestyle="--", label=f"weight {weight:.3f}")
    axes.set(
        xlabel="weight of the simple matrix", ylabel="variance", title="Variances of the returns"
    )
    axes.legend(loc="center left")
    save(figure, "ledoit_wolf_example.svg")


def ellipse(center: np.ndarray, covariance: np.ndarray, radius: float) -> np.ndarray:
    """Return points with the same distance from the center."""
    angles = np.linspace(0, 2 * np.pi, 200)
    circle = np.stack([np.cos(angles), np.sin(angles)])
    return center[:, np.newaxis] + radius * np.linalg.cholesky(covariance) @ circle


def draw_mcd_definition() -> None:
    """Compare ellipses and distances for data with outliers."""
    generator = random.Random(1)
    table = normal(generator, 100, 2)
    table[:, 1] = 0.8 * table[:, 0] + 0.6 * table[:, 1]
    table[70:] = [3.5, -2.5] + 0.4 * table[70:]
    # 97.5% of normal data in two dimensions lie within this distance.
    threshold = math.sqrt(-2 * math.log(0.025))
    robust = minimum_covariance_determinant(table)
    center, covariance = table.mean(axis=0), covariance_matrix(table)
    deviations = table - center
    usual = np.sqrt(np.sum(deviations @ np.linalg.inv(covariance) * deviations, axis=1))

    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4.2))
    left.plot(*table[:70].T, "o", color=GRAY, markersize=3.5, label="majority")
    left.plot(*table[70:].T, "x", color=GRAY, markersize=5, label="outliers")
    left.plot(*ellipse(center, covariance, threshold), "--", color=ORANGE, label="usual")
    left.plot(*ellipse(robust.location, robust.covariance, threshold), color=BLUE, label="MCD")
    left.set(xlabel="variable 1", ylabel="variable 2", title="97.5% ellipses", aspect="equal")
    left.legend(loc="lower left", fontsize="small")
    order = np.arange(1, 101)
    right.plot(order, usual, "s", color=ORANGE, markersize=3.5, label="usual")
    right.plot(order, robust.distances, "o", color=BLUE, markersize=3.5, label="MCD")
    right.axhline(threshold, color=GRAY, linestyle="--", label=f"threshold {threshold:.1f}")
    right.set(xlabel="observation", ylabel="distance", title="Outliers are 71 to 100")
    right.legend(loc="upper left")
    save(figure, "mcd_definition.svg")


def draw_mcd_example() -> None:
    """Compare centers and spreads of the five deliveries."""
    minutes = np.array([[10], [11], [12], [14], [50]])
    robust = minimum_covariance_determinant(minutes)
    rows = (
        ("mean", 1, minutes.mean(), minutes.std(), ORANGE),
        ("MCD", 0, robust.location[0], math.sqrt(robust.covariance[0, 0]), BLUE),
    )
    figure, axes = plt.subplots(figsize=(7, 3))
    for _, height, center, deviation, color in rows:
        axes.errorbar(center, height, xerr=2 * deviation, fmt="D", color=color, capsize=5)
        axes.plot(minutes[:, 0], np.full(5, height - 0.25), "o", color=GRAY)
    axes.set_yticks([1, 0], [row[0] for row in rows])
    axes.set(xlabel="minutes", title="Center and two standard deviations", ylim=(-0.6, 1.5))
    save(figure, "mcd_example.svg")


def draw_graphical_lasso_definition() -> None:
    """Compare precision matrices of a chain of variables."""
    truth = np.eye(8) - 0.45 * (np.eye(8, k=1) + np.eye(8, k=-1))
    factor = np.linalg.cholesky(np.linalg.inv(truth))
    table = normal(random.Random(3), 60, 8) @ factor.T
    matrices = {
        "true": truth,
        "inverse of the sample": np.linalg.inv(covariance_matrix(table, ddof=0)),
        "graphical lasso": graphical_lasso(table, 0.15).precision,
    }
    figure, plots = plt.subplots(1, 3, figsize=(10, 3.6))
    for axes, (title, matrix) in zip(plots, matrices.items(), strict=True):
        deviations = np.sqrt(np.outer(matrix.diagonal(), matrix.diagonal()))
        image = axes.imshow(np.abs(matrix) / deviations, cmap="Blues", vmin=0, vmax=0.6)
        axes.set(title=title, xlabel="variable")
        axes.set_xticks(range(8), range(1, 9))
        axes.set_yticks(range(8), range(1, 9))
        axes.grid(False)
    plots[0].set_ylabel("variable")
    figure.colorbar(image, ax=plots, label="magnitude (diagonal = 1)", extend="max")
    figure.savefig(ASSETS / "graphical_lasso_definition.svg", metadata={"Date": None})
    plt.close(figure)


def draw_graphical_lasso_example() -> None:
    """Show both matrices of the kiosk for different penalties."""
    days = [[1, 1], [-1, -1], [1, 0], [-1, 0]]
    penalties = np.linspace(0.001, 0.7, 100)
    results = [graphical_lasso(days, float(penalty)) for penalty in penalties]
    marked = graphical_lasso(days, 0.25)
    figure, (data, *plots) = plt.subplots(1, 3, figsize=(12.5, 3.8))
    for number, day in enumerate(days, start=1):
        data.plot(*day, "o", color=GRAY)
        data.annotate(f"day {number}", day, (6, 6), textcoords="offset points")
    data.set(xlabel="temperature (10 °C)", ylabel="sales (100 ice creams)", title="Four days")
    data.set(xlim=(-1.5, 1.6), ylim=(-1.4, 1.5))
    for axes, name, color in zip(plots, ("covariance", "precision"), (BLUE, ORANGE), strict=True):
        axes.plot(penalties, [getattr(result, name)[0, 1] for result in results], color=color)
        value = getattr(marked, name)[0, 1]
        axes.plot(0.25, value, "o", color=color)
        low = axes.get_ylim()[0]
        axes.plot([0, 0.25, 0.25], [value, value, low], "--", color=GRAY, linewidth=1)
        axes.set(xlabel="penalty", ylabel="element (1, 2)", title=f"{name.capitalize()} matrix")
        axes.set(xlim=(0, 0.7), ylim=(low, None))
    save(figure, "graphical_lasso_example.svg")


def run_advanced_example(page: str) -> dict[str, Any]:
    """Run the last example of a page and return its variables."""
    text = (ASSETS.parent / page).read_text(encoding="utf-8")
    code = re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)[-1]
    variables: dict[str, Any] = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code, page, "exec"), variables)
    return variables


def draw_ledoit_wolf_advanced() -> None:
    """Compare predicted and later risks and the shares of the portfolios."""
    example = run_advanced_example("ledoit_wolf_covariance.md")
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
    names = ["usual", "Ledoit-Wolf"]
    later = {
        name: (example["later"] @ shares).std()
        for name, (shares, _) in example["portfolios"].items()
    }
    place = np.arange(2)
    predicted = left.bar(
        place - 0.2, [example["portfolios"][n][1] for n in names], 0.4, color="#9bbfdd"
    )
    reached = left.bar(place + 0.2, [later[n] for n in names], 0.4, color=BLUE)
    predicted.set_label("predicted")
    reached.set_label("later")
    left.bar_label(predicted, fmt="%.1f")
    left.bar_label(reached, fmt="%.1f")
    left.axhline(later["equal shares"], color=GRAY, linestyle="--", label="equal shares, later")
    left.set_xticks(place, ["usual matrix", "Ledoit–Wolf"])
    left.set(ylabel="risk (% per month)", title="Risk of the portfolios", ylim=(0, 7))
    left.legend(loc="upper right", fontsize="small")
    order = np.arange(1, 31)
    for name, marker, color in (("usual", "s", ORANGE), ("Ledoit-Wolf", "o", BLUE)):
        shares = np.sort(example["portfolios"][name][0])
        right.plot(order, shares, marker, color=color, markersize=4, label=name)
    right.axhline(1 / 30, color=GRAY, linestyle="--", label="equal shares")
    right.set(xlabel="stock, sorted by share", ylabel="share", title="Shares of the 30 stocks")
    right.legend()
    save(figure, "ledoit_wolf_advanced.svg")


def draw_mcd_advanced() -> None:
    """Show the faulty hours of the pump and the robust distances."""
    example = run_advanced_example("minimum_covariance_determinant.md")
    raw, distances = example["raw"], example["robust"].distances
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
    groups = (("correct", slice(0, 255), "o", BLUE), ("faulty", slice(255, 300), "x", ORANGE))
    for name, rows, marker, color in groups:
        left.plot(raw[rows, 1], raw[rows, 2], marker, color=color, markersize=4, label=name)
        hours = np.arange(300)[rows] + 1
        right.plot(hours, distances[rows], marker, color=color, markersize=4, label=name)
    threshold = example["threshold"]
    right.axhline(threshold, color=GRAY, linestyle="--", label=f"threshold {threshold}")
    left.set(xlabel="pressure (bar)", ylabel="flow (l/min)", title="Two of four variables")
    right.set(xlabel="hour", ylabel="robust distance", title="Distances from the center")
    left.legend()
    right.legend(loc="upper left")
    save(figure, "mcd_advanced.svg")


def draw_graphical_lasso_advanced() -> None:
    """Show the choice of the penalty and the estimated network."""
    example = run_advanced_example("graphical_lasso.md")
    penalties, scores = example["penalties"], example["scores"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4.4))
    left.plot(penalties, scores, "o-", color=BLUE)
    left.plot(example["best"], max(scores), "D", color=ORANGE, label="best penalty")
    standardized = example["zscore"](example["table"], axis=0)
    for penalty, score in zip(penalties, scores, strict=True):
        precision = graphical_lasso(standardized, penalty).precision
        count = sum(precision[pair] != 0 for pair in example["pairs"])
        left.annotate(str(count), (penalty, score), (4, 7), textcoords="offset points")
    left.set_xscale("log")
    left.set_xticks(penalties, [str(penalty) for penalty in penalties], fontsize="small")
    left.minorticks_off()
    left.margins(y=0.12)
    left.set(xlabel="penalty", ylabel="score", title="Score of new data")
    left.legend(loc="lower left")

    places = [(3, 3), (2, 2), (1, 1), (0, 0.1), (2.7, 1.3), (2.3, -0.5), (5, 2), (5, 1)]
    places += [(4.2, 0.1), (5.8, -0.5)]
    for j, k in example["pairs"]:
        strength = abs(example["partial"][j, k])
        if strength == 0:
            continue
        ends = np.array([places[j], places[k]]).T
        if strength > 0.1:
            right.plot(*ends, color=BLUE, linewidth=8 * strength, zorder=2)
        else:
            right.plot(*ends, ":", color=GRAY, linewidth=1, zorder=1)
    for number, (x, y) in enumerate(places, start=1):
        right.plot(x, y, "o", color="white", markeredgecolor=BLUE, markersize=20, zorder=3)
        right.annotate(str(number), (x, y), ha="center", va="center", zorder=4)
    right.set(title="Remaining relations", xlim=(-0.6, 6.4), ylim=(-0.9, 3.4))
    right.axis("off")
    save(figure, "graphical_lasso_advanced.svg")


def draw_correlations(figure: plt.Figure, axes: plt.Axes, table: np.ndarray, name: str) -> None:
    """Draw the correlation matrix of a table."""
    count = table.shape[1]
    edges = (0.5, count + 0.5, count + 0.5, 0.5)
    image = axes.imshow(correlation_matrix(table), cmap="RdBu_r", vmin=-1, vmax=1, extent=edges)
    axes.grid(False)
    axes.set(xlabel=name, ylabel=name, title="Correlations")
    figure.colorbar(image, ax=axes, label="correlation")


def draw_ledoit_wolf_data() -> None:
    """Show the returns of the stocks and their correlations."""
    known = run_advanced_example("ledoit_wolf_covariance.md")["known"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4), width_ratios=(1.4, 1))
    months = np.arange(1, 49)
    left.plot(months, known, color=GRAY, alpha=0.3, linewidth=0.8)
    left.plot([], [], color=GRAY, alpha=0.6, label="single stocks")
    left.plot(months, known.mean(axis=1), color=BLUE, linewidth=2, label="mean of the stocks")
    left.set(xlabel="month", ylabel="return (%)", title="Returns of 30 stocks in 48 months")
    left.legend(loc="upper right", fontsize="small")
    draw_correlations(figure, right, known, "stock")
    save(figure, "ledoit_wolf_data.svg")


def draw_mcd_data() -> None:
    """Show the four variables of the pump over time and their histograms."""
    raw = run_advanced_example("minimum_covariance_determinant.md")["raw"]
    names = ("temperature (°C)", "pressure (bar)", "flow (l/min)", "vibration (mm/s)")
    figure, plots = plt.subplots(4, 2, figsize=(10, 8), sharey="row", width_ratios=(4, 1))
    hours = np.arange(1, 301)
    for (left, right), name, values in zip(plots, names, raw.T, strict=True):
        left.plot(hours[:255], values[:255], "o", color=BLUE, markersize=3, label="correct")
        left.plot(hours[255:], values[255:], "x", color=ORANGE, markersize=4, label="faulty")
        left.set_ylabel(name)
        bins = np.linspace(values.min(), values.max(), 25)
        groups = [values[:255], values[255:]]
        right.hist(groups, bins, orientation="horizontal", stacked=True, color=[BLUE, ORANGE])
    plots[0, 0].legend(loc="lower right", bbox_to_anchor=(1, 1), ncols=2, fontsize="small")
    plots[0, 0].set_title("Measurements")
    plots[0, 1].set_title("Histogram")
    plots[3, 0].set_xlabel("hour")
    plots[3, 1].set_xlabel("hours")
    save(figure, "mcd_data.svg")


def draw_graphical_lasso_data() -> None:
    """Show the temperatures of the sensors and their correlations."""
    example = run_advanced_example("graphical_lasso.md")
    table = example["table"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4.2), width_ratios=(1.4, 1))
    generator = random.Random(0)
    for unit, sensors, color in (("°C", range(5), BLUE), ("°F", range(5, 10), ORANGE)):
        for sensor in sensors:
            # A random shift to the side keeps equal values apart.
            place = [sensor + 1 + generator.uniform(-0.25, 0.25) for _ in range(len(table))]
            left.plot(place, table[:, sensor], ".", color=color, markersize=2.5)
        left.plot([], [], "o", color=color, markersize=4, label=f"reported in {unit}")
    left.set_xticks(range(1, 11))
    left.set(xlabel="sensor", ylabel="reported value", title="300 measurements per sensor")
    left.legend(loc="upper left")
    draw_correlations(figure, right, table, "sensor")
    right.set_xticks(range(1, 11))
    right.set_yticks(range(1, 11))
    for j, k in example["connected"]:
        for x, y in ((j, k), (k, j)):
            right.add_patch(plt.Rectangle((x + 0.5, y + 0.5), 1, 1, fill=False, linewidth=1.8))
    save(figure, "graphical_lasso_data.svg")


if __name__ == "__main__":
    draw_ledoit_wolf_definition()
    draw_ledoit_wolf_example()
    draw_mcd_definition()
    draw_mcd_example()
    draw_graphical_lasso_definition()
    draw_graphical_lasso_example()
    draw_ledoit_wolf_advanced()
    draw_mcd_advanced()
    draw_graphical_lasso_advanced()
    draw_ledoit_wolf_data()
    draw_mcd_data()
    draw_graphical_lasso_data()
