"""Generate the figures of the pages on energy distance and distance correlation.

Run from the repository root:

    uv run --with matplotlib python docs/theory/statistics/assets/distance_methods.py
"""

from pathlib import Path
from statistics import NormalDist

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.statistics import (
    correlation_matrix,
    distance_correlation,
    distance_correlation_matrix,
    energy_distance,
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


def draw_heat_map(axes: plt.Axes, matrix: np.ndarray, labels: list[str], limit: float) -> None:
    """Show a matrix with its numbers."""
    axes.imshow(matrix, cmap="RdBu_r", vmin=-limit, vmax=limit)
    axes.set_xticks(range(len(matrix)), labels)
    axes.set_yticks(range(len(matrix)), labels)
    axes.grid(visible=False)
    for (row, column), value in np.ndenumerate(matrix):
        text = f"{round(value, 2) + 0.0:.2f}"  # Adding 0 removes the sign of -0.
        color = "white" if abs(value) > 0.7 * limit else "black"
        axes.text(column, row, text, ha="center", va="center", color=color)


def draw_energy_definition() -> None:
    """Shift or stretch a normal distribution."""
    normal = np.array([NormalDist().inv_cdf((k + 0.5) / 1000) for k in range(1000)])
    shifts, factors = np.linspace(0, 3, 31), np.linspace(1, 4, 31)
    grid = np.linspace(-7, 7, 561)

    def density(mean: float, deviation: float) -> list[float]:
        return [NormalDist(mean, deviation).pdf(x) for x in grid]

    figure, ((top_left, top_right), (left, right)) = plt.subplots(
        2, 2, figsize=(9, 6.6), sharey="row"
    )
    for axes, mean, deviation, color, title in (
        (top_left, 2, 1, BLUE, "Shift"),
        (top_right, 0, 3, ORANGE, "Same mean, larger spread"),
    ):
        axes.plot(grid, density(0, 1), color=GRAY, label="mean 0, deviation 1")
        label = f"mean {mean}, deviation {deviation}"
        axes.plot(grid, density(mean, deviation), "--", color=color, label=label)
        axes.set(xlabel="value", title=title, ylim=(0, 0.56))
        axes.legend(loc="upper left")
    top_left.set_ylabel("density")

    left.plot(shifts, [energy_distance(normal, normal + x) for x in shifts], color=BLUE)
    left.set(xlabel="mean of the second distribution", ylabel="energy distance")
    right.plot(factors, [energy_distance(normal, normal * x) for x in factors], color=ORANGE)
    right.set(xlabel="standard deviation of the second distribution")
    right.tick_params(labelleft=True)
    for axes, place, other, color in (
        (left, 2, normal + 2, BLUE),
        (right, 3, normal * 3, ORANGE),
    ):
        distance = energy_distance(normal, other)
        # Lead from the point to both axes, without changing their limits.
        low, bottom = axes.get_xlim()[0], axes.get_ylim()[0]
        axes.plot([low, place, place], [distance, distance, bottom], "--", color=GRAY, lw=1)
        axes.set(xlim=(low, None), ylim=(bottom, None))
        axes.plot(place, distance, "o", color=color, label=f"pair above: D = {distance:.2f}")
        axes.legend(loc="upper left")
    save(figure, "energy_distance_definition.svg")


def draw_energy_example() -> None:
    """Show the distribution functions of the waiting times."""
    grid = np.linspace(0, 10, 1001)

    def share(values: list[int]) -> np.ndarray:
        return np.mean([grid >= value for value in values], axis=0)

    figure, both = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    for axes, name, values in zip(both, "BC", ([1, 9], [6, 8]), strict=True):
        distance = energy_distance([4, 6], values)
        first, second = share([4, 6]), share(values)
        axes.plot(grid, first, color=BLUE, label="desk A")
        axes.plot(grid, second, "--", color=ORANGE, label=f"desk {name}")
        axes.fill_between(grid, first, second, color=GRAY, alpha=0.25, label="difference")
        axes.set(xlabel="waiting time (minutes)", title=f"A and {name}: D = {distance:.3f}")
        axes.legend(loc="upper left")
    both[0].set_ylabel("share of patients")
    save(figure, "energy_distance_example.svg")


def draw_correlation_definition() -> None:
    """Compare both correlations for four relations."""
    generator = np.random.default_rng(4)
    x, noise = np.linspace(-1, 1, 200), generator.normal(size=200)
    angle = np.pi * x
    relations = {
        "line": (x, x + 0.15 * noise),
        "parabola": (x, x**2 + 0.05 * noise),
        "circle": (np.cos(angle), np.sin(angle)),
        "independent": (x, noise),
    }
    figure, grid = plt.subplots(1, 4, figsize=(12, 3.4))
    for axes, (title, (a, b)) in zip(grid, relations.items(), strict=True):
        linear = correlation_matrix(np.column_stack([a, b]))[0, 1]
        linear = round(linear, 2) + 0.0  # Adding 0 removes the sign of -0.
        axes.plot(a, b, ".", color=BLUE, markersize=4)
        axes.set_title(f"{title}\nr = {linear:.2f}, R = {distance_correlation(a, b):.2f}")
        axes.set_xlabel("x")
    grid[0].set_ylabel("y")
    save(figure, "distance_correlation_definition.svg")


def draw_correlation_example() -> None:
    """Show the centered distances of the example."""
    figure, (data, *both) = plt.subplots(1, 3, figsize=(10.5, 3.6))
    data.plot([-1, 0, 1], [1, 0, 1], "o", color=BLUE)
    for number, place in enumerate(((-1, 1), (0, 0), (1, 1)), start=1):
        data.annotate(str(number), place, (7, -4), textcoords="offset points")
    data.set(xlabel="deviation (°C)", ylabel="corrections", title="Observations")
    data.set(xlim=(-1.4, 1.4), ylim=(-0.3, 1.3), xticks=(-1, 0, 1), yticks=(0, 1))
    for axes, name, values in zip(both, "AB", ([-1, 0, 1], [1, 0, 1]), strict=True):
        distances = np.abs(np.subtract.outer(values, values)).astype(float)
        means = distances.mean(axis=0)
        centered = distances - means - means[:, None] + means.mean()
        draw_heat_map(axes, centered, ["1", "2", "3"], 1.2)
        axes.set(title=f"Matrix {name}", xlabel="observation")
    both[0].set_ylabel("observation")
    save(figure, "distance_correlation_example.svg")


def draw_matrix_definition() -> None:
    """Show the results for independent variables."""
    generator = np.random.default_rng(4)
    counts = np.array([10, 30, 100, 300, 1000, 3000])
    pairs = np.triu_indices(10, 1)
    results = [
        distance_correlation_matrix(generator.normal(size=(count, 10)))[pairs] for count in counts
    ]
    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.loglog(counts, [x.max() for x in results], "s--", color=ORANGE, label="largest of 45")
    axes.loglog(counts, [x.mean() for x in results], "o-", color=BLUE, label="average")
    axes.set(xlabel="observations", ylabel="distance correlation", title="Independent variables")
    axes.legend()
    save(figure, "distance_correlation_matrix_definition.svg")


def draw_matrix_example() -> None:
    """Compare both matrices of the example."""
    table = [[-1, 1, 10], [0, 0, 12], [1, 1, 14]]
    labels = ["temp.", "corr.", "press."]
    figure, (data, *both) = plt.subplots(1, 3, figsize=(11.5, 3.8))
    deviation, corrections, pressure = np.array(table).T
    data.plot(deviation, corrections, "o", color=BLUE, label="corrections")
    data.set(xlabel="deviation of the temperature (°C)", ylabel="corrections", xticks=(-1, 0, 1))
    data.set(title="Observations", ylim=(-0.3, 1.8), yticks=(0, 1))
    other = data.twinx()
    other.plot(deviation, pressure, "x", color=ORANGE, label="pressure")
    other.set(ylabel="pressure (kPa)", ylim=(9, 16.5), yticks=(10, 12, 14))
    other.grid(visible=False)
    marks = [axes.get_lines()[0] for axes in (data, other)]
    data.legend(handles=marks, loc="upper center", ncols=2, fontsize="small")
    draw_heat_map(both[0], correlation_matrix(table), labels, 1)
    both[0].set_title("Correlation")
    draw_heat_map(both[1], distance_correlation_matrix(table), labels, 1)
    both[1].set_title("Distance correlation")
    save(figure, "distance_correlation_matrix_example.svg")


if __name__ == "__main__":
    draw_energy_definition()
    draw_energy_example()
    draw_correlation_definition()
    draw_correlation_example()
    draw_matrix_definition()
    draw_matrix_example()
