"""Generate the figures of the pages on covariance estimates.

Run from the repository root:

    uv run --with matplotlib python docs/theory/statistics/assets/covariance_estimates.py
"""

import math
import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.statistics import (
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
    figure, axes = plt.subplots(figsize=(7, 3.8))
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
    figure, plots = plt.subplots(1, 2, figsize=(10, 3.8))
    for axes, name, color in zip(plots, ("covariance", "precision"), (BLUE, ORANGE), strict=True):
        axes.plot(penalties, [getattr(result, name)[0, 1] for result in results], color=color)
        value = getattr(marked, name)[0, 1]
        axes.plot(0.25, value, "o", color=color)
        low = axes.get_ylim()[0]
        axes.plot([0, 0.25, 0.25], [value, value, low], "--", color=GRAY, linewidth=1)
        axes.set(xlabel="penalty", ylabel="element (1, 2)", title=f"{name.capitalize()} matrix")
        axes.set(xlim=(0, 0.7), ylim=(low, None))
    save(figure, "graphical_lasso_example.svg")


if __name__ == "__main__":
    draw_ledoit_wolf_definition()
    draw_ledoit_wolf_example()
    draw_mcd_definition()
    draw_mcd_example()
    draw_graphical_lasso_definition()
    draw_graphical_lasso_example()
