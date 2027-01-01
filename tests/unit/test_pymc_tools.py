"""Tests of the shared parts of the backends with PyMC that do not need PyMC."""

import logging
import pickle
import subprocess
import sys
import threading
from types import SimpleNamespace

import numpy as np
import pytest

from axilentra.errors import AxilentraError, ConvergenceError, ConvergenceWarning
from axilentra.probability._pymc_tools import (
    find_hint,
    hide_log,
    judge_chains,
    warn_of_convergence,
)


def _never(name: str) -> bool:
    return False


def _always(name: str) -> bool:
    return True


def test_good_chains_give_no_reason() -> None:
    # Arrange: exactly at the limits of the warnings.
    ratios, sizes = {"x": np.array([1.0, 1.01])}, {"x": np.array([400.0, 900])}

    # Act & Assert
    assert judge_chains(ratios, sizes, 0, _never) == (False, [])


def test_every_problem_gives_a_reason() -> None:
    # Arrange
    ratios = {"x": np.array(1.0), "y": np.array([1.0, 1.011])}
    sizes = {"x": np.array(399.0), "y": np.array([800.0, 900])}

    # Act
    failed, reasons = judge_chains(ratios, sizes, 3, _never)

    # Assert
    assert not failed
    assert reasons == [
        "the chains disagree: R-hat is 1.011 for 'y'",
        "the draws are worth only 399 independent ones for 'x'",
        "3 draw(s) diverged, so a part of the distribution may be missing",
    ]


@pytest.mark.parametrize(("ratio", "expected"), [(1.1, False), (1.11, True)])
def test_a_large_ratio_is_a_failure(ratio: float, expected: bool) -> None:
    # Act & Assert
    assert judge_chains({"x": np.array(ratio)}, {"x": np.array(900.0)}, 0, _never)[0] is expected


def test_nan_is_a_failure_unless_the_value_can_be_constant() -> None:
    # Arrange: the second element never changes.
    ratios, sizes = {"x": np.array([1.0, np.nan])}, {"x": np.array([900.0, np.nan])}

    # Act & Assert
    assert judge_chains(ratios, sizes, 0, _never)[0]
    assert judge_chains(ratios, sizes, 0, _always) == (False, [])


def test_a_variable_without_elements_is_ignored() -> None:
    # Act & Assert
    assert judge_chains({"x": np.empty(0)}, {"x": np.empty(0)}, 0, _never) == (False, [])


@pytest.mark.parametrize(
    ("observed", "potentials", "expected"), [([], [], True), ([1], [], False), ([], [1], False)]
)
def test_only_a_model_without_data_gets_the_hint(
    observed: list[int], potentials: list[int], expected: bool
) -> None:
    # Arrange
    model = SimpleNamespace(observed_RVs=observed, potentials=potentials)

    # Act & Assert
    assert ("no data" in find_hint(model)) is expected


def test_one_warning_contains_all_reasons() -> None:
    # Act
    with pytest.warns(ConvergenceWarning) as caught:
        warn_of_convergence(["first", "second"], "Advice")

    # Assert
    assert [str(warning.message) for warning in caught] == ["first; second. Advice"]
    assert caught[0].filename == __file__


def test_no_reason_gives_no_warning(recwarn: pytest.WarningsRecorder) -> None:
    # Act
    warn_of_convergence([], "Advice")

    # Assert
    assert not recwarn


def test_log_is_hidden_only_for_the_current_thread_and_within_the_block(
    caplog: pytest.LogCaptureFixture,
) -> None:
    # Arrange
    logger = logging.getLogger("example.package")

    # Act
    with caplog.at_level("INFO"), hide_log("example.package"):
        logger.info("hidden")
        thread = threading.Thread(target=logger.info, args=("other thread",))
        thread.start()
        thread.join()
    logger.warning("after")

    # Assert
    assert [record.message for record in caplog.records] == ["other thread", "after"]


def test_convergence_error_keeps_the_result_between_processes() -> None:
    # Arrange
    error = ConvergenceError("text", result={"a": 1})

    # Act
    copy = pickle.loads(pickle.dumps(error))

    # Assert
    assert isinstance(copy, AxilentraError)
    assert (str(copy), copy.result) == ("text", {"a": 1})
    assert ConvergenceError("text").result is None


def test_import_does_not_load_pymc() -> None:
    # Arrange: the modules of the backends, too.
    code = (
        "import sys, axilentra.probability as p; "
        "import axilentra.probability._no_u_turn_sampling_pymc, "
        "axilentra.probability._hierarchical_normal_model_pymc, "
        "axilentra.probability._gaussian_variational_inference_pymc; "
        "print(sorted({'pymc', 'pytensor', 'arviz_stats'} & set(sys.modules)))"
    )

    # Act
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)

    # Assert
    assert done.stdout == "[]\n"
