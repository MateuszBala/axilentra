"""Generate the figures of the pages on cumulants, expectiles and densities.

Run from the repository root:

    uv run --with matplotlib python docs/theory/statistics/assets/distribution_methods.py
"""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.statistics import cumulant, expectile, kernel_density, mean, quantile

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
DEMAND = np.array([2, 4, 6, 8, 10])

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update({"svg.hashsalt": "axilentra", "axes.grid": True, "grid.alpha": 0.3})


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / name, metadata={"Date": None})
    plt.close(figure)


def draw_cumulant_definition() -> None:
    """Show three samples with mean 0 and variance 1."""
    root = np.sqrt(3)
    samples = {
        "two equal values": [-1, 1],
        "long right tail": [-1 / root] * 3 + [root],
        "rare large values": [-2] + [0] * 6 + [2],
    }
    figure, grid = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
    for axes, (title, values) in zip(grid, samples.items(), strict=True):
        places, counts = np.unique(values, return_counts=True)
        axes.bar(places, counts / len(values), width=0.25, color=BLUE)
        third, fourth = cumulant(values, 3), cumulant(values, 4)
        third, fourth = (0.0 if abs(x) < 1e-12 else x for x in (third, fourth))
        axes.set_title(f"{title}\nκ₃ = {third:.2f}, κ₄ = {fourth:.2f}")
        axes.set(xlabel="value", xlim=(-2.5, 2.5))
    grid[0].set_ylabel("share")
    save(figure, "cumulant_definition.svg")


def draw_cumulant_corrections() -> None:
    """Approximate the density of a sum of eight exponential quantities."""
    count = 8
    z = np.linspace(-3, 4, 561)
    total = count + np.sqrt(count) * z
    exact = np.sqrt(count) * total ** (count - 1) * np.exp(-total) / math.factorial(count - 1)
    exact[total < 0] = 0
    third, fourth = 2 / np.sqrt(count), 6 / count
    normal = np.exp(-(z**2) / 2) / np.sqrt(2 * np.pi)
    first = normal * (1 + third / 6 * (z**3 - 3 * z))
    second = first + normal * (
        fourth / 24 * (z**4 - 6 * z**2 + 3) + third**2 / 72 * (z**6 - 15 * z**4 + 45 * z**2 - 15)
    )
    figure, axes = plt.subplots(figsize=(7, 4))
    axes.plot(z, exact, color=GRAY, linewidth=5, alpha=0.4, label="exact")
    axes.plot(z, normal, ":", color=GRAY, label="normal")
    axes.plot(z, first, "--", color=ORANGE, label="first correction, λ₃")
    axes.plot(z, second, color=BLUE, label="second correction, λ₄ and λ₃²")
    axes.set(
        xlabel="standardized sum z", ylabel="density", title="Corrections to the normal density"
    )
    axes.legend()
    save(figure, "cumulant_corrections.svg")


def draw_cumulant_example() -> None:
    """Show the failures of one machine and of five."""
    one = np.array([0.75, 0.25])
    five = one
    for _ in range(4):
        five = np.convolve(five, one)
    figure, both = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    for axes, shares, title in zip(
        both, (one, five), ("one machine", "five machines"), strict=True
    ):
        axes.bar(4 * np.arange(len(shares)), shares, width=2, color=BLUE)
        axes.set(xlabel="failures per week", title=title, xticks=range(0, 21, 4), xlim=(-2, 22))
    both[0].set_ylabel("probability")
    save(figure, "cumulant_example.svg")


def draw_expectile_definition() -> None:
    """Compare expectiles and quantiles for all levels."""
    levels = np.linspace(0.001, 0.999, 200)
    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.plot(levels, [expectile(DEMAND, x) for x in levels], color=BLUE, label="expectile")
    axes.plot(levels, quantile(DEMAND, levels), "--", color=ORANGE, label="quantile")
    axes.set(xlabel="level", ylabel="result", title="Expectiles and quantiles of 2, 4, 6, 8, 10")
    axes.legend()
    save(figure, "expectile_definition.svg")


def draw_expectile_example() -> None:
    """Show the total cost for each prepared amount of heat."""

    def cost(amount: np.ndarray) -> np.ndarray:
        errors = DEMAND[:, None] - amount
        return (np.where(errors > 0, 0.75, 0.25) * errors**2).sum(axis=0)

    amounts = np.linspace(2, 10, 161)
    best, middle = expectile(DEMAND, 0.75), mean(DEMAND)
    figure, (data, axes) = plt.subplots(1, 2, figsize=(10, 3.8))
    data.plot(range(1, 6), DEMAND, "o", color=GRAY, label="demand")
    data.axhline(best, color=BLUE, label="expectile")
    data.axhline(middle, color=ORANGE, linestyle="--", label="mean")
    data.set(xlabel="day", ylabel="heat (MWh)", title="Demand of five days", xticks=range(1, 6))
    data.legend(loc="upper left")
    axes.plot(amounts, cost(amounts), color=GRAY)
    for place, color, name in ((best, BLUE, "expectile"), (middle, ORANGE, "mean")):
        axes.plot(
            place, cost(np.array([place])), "o", color=color, label=f"{name}, {place:.2f} MWh"
        )
    axes.set(xlabel="prepared heat (MWh)", ylabel="total cost", title="Cost of five days")
    axes.set_ylim(bottom=0)
    axes.legend(loc="upper right")
    save(figure, "expectile_example.svg")


def draw_density_definition() -> None:
    """Show the kernels and their sum."""
    values = np.array([1.0, 2.0, 4.0])
    width = 0.5 * values.std(ddof=1)
    line = np.linspace(-2, 7, 361)
    kernels = np.exp(-(((line[:, None] - values) / width) ** 2) / 2) / np.sqrt(2 * np.pi) / width
    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.plot(line, kernels / 3, "--", color=ORANGE, label=["kernels", None, None])
    density = kernel_density(values, line, bandwidth_factor=0.5)
    axes.plot(line, density, color=BLUE, label="estimate")
    axes.plot(values, [0, 0, 0], "|", color=GRAY, markersize=18, label="observations")
    axes.set(xlabel="value", ylabel="density", title="Average of three kernels")
    axes.legend()
    save(figure, "kernel_density_definition.svg")


def draw_density_example() -> None:
    """Compare two bandwidths for the arrival times."""
    arrivals = [8, 8, 14, 14]
    hours = np.linspace(0, 22, 441)
    narrow = kernel_density(arrivals, hours, bandwidth_factor=1 / np.sqrt(12))
    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.plot(hours, kernel_density(arrivals, hours), "--", color=ORANGE, label="Scott's rule")
    axes.plot(hours, narrow, color=BLUE, label="kernels of one hour")
    axes.plot(arrivals, [0] * 4, "|", color=GRAY, markersize=18, label="deliveries")
    axes.set(xlabel="time (hours)", ylabel="density (1/hour)", title="Arrival times")
    axes.legend(loc="upper left")
    save(figure, "kernel_density_example.svg")


if __name__ == "__main__":
    draw_cumulant_definition()
    draw_cumulant_corrections()
    draw_cumulant_example()
    draw_expectile_definition()
    draw_expectile_example()
    draw_density_definition()
    draw_density_example()
