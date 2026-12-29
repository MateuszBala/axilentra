"""Reproducible reference data for the arithmetic mean.

The expected means are computed exactly with rational numbers, independently of
the backends under test. Run ``uv run python tests/fixtures/mean_reference.py``
from the repository root to write ``mean_reference.json`` again.

Random values come from ``random.Random(seed).random()``. Python guarantees the
sequence of this method across versions; NumPy generators have no such
guarantee.
"""

import json
import random
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from struct import pack

SEED = 20261229
REFERENCE_FILE = Path(__file__).with_suffix(".json")


@dataclass(frozen=True)
class Reference:
    """Exact facts about one dataset, stored as portable text."""

    count: int
    sha256: str
    mean: str
    mean_magnitude: str


def _uniform(count: int, scale: float) -> list[float]:
    generator = random.Random(SEED)
    return [scale * (generator.random() - 0.25) for _ in range(count)]


def _mixed_magnitudes() -> list[float]:
    generator = random.Random(SEED)
    return [(generator.random() - 0.5) * 10.0 ** (index % 31 - 15) for index in range(1000)]


def _cancelling() -> list[float]:
    values = _uniform(500, 1e12)
    return [*values, 1.0, *(-value for value in values)]


DATASETS: dict[str, Callable[[], list[float]]] = {
    "single": lambda: [0.1],
    "small": lambda: [0.1, 0.2, 0.3],
    "constant": lambda: [0.1] * 1000,
    "uniform": lambda: _uniform(10_000, 1.0),
    "large_scale": lambda: _uniform(1000, 1e300),
    "subnormal": lambda: _uniform(1000, 1e-310),
    "mixed_magnitudes": _mixed_magnitudes,
    "cancelling": _cancelling,
}


def build_reference(values: list[float]) -> Reference:
    """Compute the exact mean and mean magnitude, correctly rounded."""
    exact = [Fraction(value) for value in values]
    count = len(values)
    return Reference(
        count=count,
        sha256=sha256(pack(f"<{count}d", *values)).hexdigest(),
        mean=float(sum(exact) / count).hex(),
        mean_magnitude=float(sum(map(abs, exact)) / count).hex(),
    )


def load_references() -> dict[str, Reference]:
    """Read the stored references."""
    content = json.loads(REFERENCE_FILE.read_text(encoding="utf-8"))
    return {name: Reference(**fields) for name, fields in content.items()}


if __name__ == "__main__":
    references = {name: vars(build_reference(build())) for name, build in DATASETS.items()}
    REFERENCE_FILE.write_text(json.dumps(references, indent=2) + "\n", encoding="utf-8")
