"""Generate the figures of the theory pages on SVD and principal components.

Run from the repository root:

    uv run --with matplotlib python docs/theory/statistics/assets/decomposition_methods.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from axilentra.statistics import principal_component_analysis, singular_value_decomposition

ASSETS = Path(__file__).resolve().parent
BLUE = "#1f5f99"
ORANGE = "#b8500b"
GRAY = "#555555"
MACHINE = np.array([[3, 0], [4, 5]])
READINGS = np.array([[48, 49], [49, 48], [50, 50], [51, 52], [52, 51]])

# Fixed identifiers and no date keep the files identical between runs.
plt.rcParams.update({"svg.hashsalt": "axilentra", "axes.grid": True, "grid.alpha": 0.3})


def save(figure: plt.Figure, name: str) -> None:
    """Write a figure next to this script."""
    figure.tight_layout()
    figure.savefig(ASSETS / name, metadata={"Date": None})
    plt.close(figure)


def draw_arrow(axes: plt.Axes, start: np.ndarray, step: np.ndarray, color: str, text: str) -> None:
    """Draw an arrow with a label at its tip."""
    style = {"arrowstyle": "->", "color": color, "linewidth": 2, "shrinkA": 0, "shrinkB": 0}
    axes.annotate("", start + step, start, arrowprops=style)
    offset = (8 if step[0] >= 0 else -8, 4 if step[1] >= 0 else -12)
    axes.annotate(text, start + step, xytext=offset, textcoords="offset points", color=color)


def directions(degrees: np.ndarray) -> np.ndarray:
    """Return the unit vectors with the given angles as columns."""
    angles = np.radians(degrees)
    return np.array([np.cos(angles), np.sin(angles)])


def draw_svd_definition() -> None:
    """Show the image of the unit circle and of the right vectors."""
    result = singular_value_decomposition(MACHINE)
    circle = directions(np.linspace(0, 360, 361))
    figure, (before, after) = plt.subplots(1, 2, figsize=(9, 4.6))
    before.plot(*circle, color=GRAY)
    after.plot(*(MACHINE @ circle), color=GRAY)
    origin = np.zeros(2)
    for i, color in enumerate((BLUE, ORANGE)):
        image = result.singular_values[i] * result.left_vectors[:, i]
        draw_arrow(before, origin, result.right_vectors[:, i], color, f"v{i + 1}")
        draw_arrow(after, origin, image, color, f"s{i + 1} u{i + 1}")
    before.set(xlabel="x1", ylabel="x2", title="Vectors x of length 1", xlim=(-1.4, 1.4))
    before.set(ylim=(-1.4, 1.4), aspect="equal")
    after.set(xlabel="y1", ylabel="y2", title="Their images y = A x", xlim=(-7.5, 7.5))
    after.set(ylim=(-7.5, 7.5), aspect="equal")
    save(figure, "singular_value_decomposition_definition.svg")


def draw_svd_example() -> None:
    """Show the speed of the tool for all directions of the motor speeds."""
    result = singular_value_decomposition(MACHINE)
    degrees = np.linspace(0, 180, 181)
    speeds = np.linalg.norm(MACHINE @ directions(degrees), axis=0)
    figure, (data, axes) = plt.subplots(1, 2, figsize=(10, 4), width_ratios=(1, 1.6))
    for column, color in enumerate((BLUE, ORANGE)):
        name = f"motor {column + 1}"
        draw_arrow(data, np.zeros(2), MACHINE[:, column].astype(float), color, name)
    data.set(xlabel="first direction (mm/s)", ylabel="second direction (mm/s)")
    data.set(title="Velocity from one motor", xlim=(-1, 6), ylim=(-1, 6), aspect="equal")
    axes.plot(degrees, speeds, color=GRAY)
    for angle, speed, color, name in zip(
        (45, 135), result.singular_values, (BLUE, ORANGE), ("s1", "s2"), strict=True
    ):
        axes.plot(angle, speed, "o", color=color, label=f"{name} = {speed:.2f} mm/s")
    axes.set(xlabel="angle of the motor speeds (degrees)", ylabel="speed of the tool (mm/s)")
    axes.set(title="Motor speeds of length 1", xticks=range(0, 181, 45), ylim=(0, 7.5))
    axes.legend(loc="lower left")
    save(figure, "singular_value_decomposition_example.svg")


def draw_pca_definition() -> None:
    """Show the variance of the readings along all directions."""
    result = principal_component_analysis(READINGS)
    degrees = np.linspace(0, 180, 181)
    variances = (READINGS @ directions(degrees)).var(axis=0, ddof=1)
    figure, axes = plt.subplots(figsize=(7, 3.8))
    axes.plot(degrees, variances, color=GRAY)
    for angle, variance, color, name in zip(
        (45, 135), result.variances, (BLUE, ORANGE), ("first", "second"), strict=True
    ):
        axes.plot(angle, variance, "o", color=color, label=f"{name} component, {variance:.1f}")
    axes.set(xlabel="angle of the direction (degrees)", ylabel="variance (°C²)")
    axes.set(title="Variance along a direction", xticks=range(0, 181, 45), ylim=(0, 5.2))
    axes.legend(loc="upper right")
    save(figure, "principal_component_analysis_definition.svg")


def draw_pca_example() -> None:
    """Show the readings with the components, and their scores."""
    result = principal_component_analysis(READINGS)
    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 4.4))
    left.plot(*READINGS.T, "o", color=GRAY)
    right.plot(*result.scores.T, "o", color=GRAY)
    for i, color in enumerate((BLUE, ORANGE)):
        length = np.sqrt(result.variances[i])
        draw_arrow(left, result.mean, length * result.components[:, i], color, f"v{i + 1}")
        draw_arrow(right, np.zeros(2), length * np.eye(2)[i], color, f"v{i + 1}")
    left.set(xlabel="thermometer A (°C)", ylabel="thermometer B (°C)", title="Readings")
    left.set(xlim=(47, 53), ylim=(47, 53), aspect="equal")
    right.set(xlabel="first component (°C)", ylabel="second component (°C)", title="Scores")
    right.set(xlim=(-3, 3), ylim=(-3, 3), aspect="equal")
    save(figure, "principal_component_analysis_example.svg")


if __name__ == "__main__":
    draw_svd_definition()
    draw_svd_example()
    draw_pca_definition()
    draw_pca_example()
