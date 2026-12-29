"""Shared test fixtures."""

from pathlib import Path

import pytest

from axilentra._registry import (
    BackendInfo,
    Capabilities,
    Complexity,
    MethodAlias,
    MethodInfo,
    OptionalDependency,
)

# Directory holding the test fixtures.
FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def capabilities() -> Capabilities:
    return Capabilities(
        min_dimensions=1,
        max_dimensions=1,
        dtypes=("float64",),
        parameters=("axis",),
        devices=("cpu",),
        streaming=False,
        domain="Real numbers.",
    )


@pytest.fixture
def complexity() -> Complexity:
    return Complexity(
        time="O(n)",
        auxiliary_space="O(1)",
        variables="n is the number of values.",
        assumptions="Arithmetic operations take constant time.",
    )


@pytest.fixture
def method_info(capabilities: Capabilities, complexity: Complexity) -> MethodInfo:
    """Describe a fictitious method; it does not refer to a real implementation."""
    return MethodInfo(
        id="statistics.mean",
        catalog_ids=("C0001", "E0001"),
        summary="Computes the arithmetic mean of input values.",
        default_backend="native",
        backends=(
            BackendInfo(
                name="native",
                implementation="axilentra.statistics._mean_native:mean",
                supports_vectorization=False,
                capabilities=capabilities,
                complexity=complexity,
            ),
            BackendInfo(
                name="external",
                implementation="axilentra.statistics._mean_external:mean",
                supports_vectorization=True,
                capabilities=capabilities,
                complexity=complexity,
                dependency=OptionalDependency("missing-package", "missing_package", "external"),
            ),
        ),
    )


@pytest.fixture
def method_alias() -> MethodAlias:
    return MethodAlias("statistics.old_mean", "statistics.mean", "0.2.0", "0.4.0")
