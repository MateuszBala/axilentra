"""Contract tests for experimental public errors and results."""

from dataclasses import FrozenInstanceError

import pytest

from axilentra.errors import AxilentraError, BackendUnavailableError, ConvergenceError
from axilentra.results import OptimizationResult


def test_backend_error_preserves_cause_and_can_be_caught_as_axilentra_error() -> None:
    # Arrange
    cause = ModuleNotFoundError("missing backend dependency")

    # Act & Assert
    with pytest.raises(AxilentraError, match="backend unavailable") as captured:
        raise BackendUnavailableError("backend unavailable") from cause

    # Assert
    assert isinstance(captured.value, BackendUnavailableError)
    assert captured.value.__cause__ is cause


def test_optimization_result_contains_successful_solution() -> None:
    # Arrange
    solution = (1.0, 2.0)

    # Act
    result = OptimizationResult(value=solution, iterations=0, message="Converged")

    # Assert
    assert result.value == solution
    assert result.iterations == 0
    assert result.message == "Converged"
    assert result.success is True


def test_optimization_result_cannot_be_changed_after_creation() -> None:
    # Arrange
    result = OptimizationResult(value=1.0, iterations=2, message="Converged")

    # Act & Assert
    with pytest.raises(FrozenInstanceError):
        result.iterations = 3  # type: ignore[misc]


def test_optimization_result_preserves_mutable_solution() -> None:
    # Arrange
    solution = [1.0]
    result = OptimizationResult(value=solution, iterations=1, message="Converged")

    # Act
    solution.append(2.0)

    # Assert
    assert result.value is solution
    assert result.value == [1.0, 2.0]


def test_optimization_result_cannot_represent_non_convergence() -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="success"):
        OptimizationResult(  # type: ignore[call-arg]
            value=1.0, iterations=10, message="Not converged", success=False
        )


@pytest.mark.parametrize(
    ("iterations", "message", "error"),
    [
        (-1, "Converged", ValueError),
        (True, "Converged", TypeError),
        (1.5, "Converged", TypeError),
        (1, "", ValueError),
        (1, "  ", ValueError),
        (1, None, TypeError),
    ],
)
def test_optimization_result_rejects_invalid_metadata(
    iterations: object, message: object, error: type[Exception]
) -> None:
    # Act & Assert
    with pytest.raises(error):
        OptimizationResult(value=1.0, iterations=iterations, message=message)  # type: ignore[arg-type]


def test_convergence_error_can_be_caught_as_axilentra_or_runtime_error() -> None:
    # Act & Assert
    for expected in (AxilentraError, RuntimeError):
        with pytest.raises(expected, match="no solution"):
            raise ConvergenceError("no solution")
