"""Contract and reference tests of the no-U-turn sampler."""

import logging
import os
import signal
import subprocess
import sys
import threading
import time
import warnings
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pymc as pm
import pytensor
import pytensor.tensor as pt
import pytest
from conftest import WRONG_MODELS, assert_same, build, measurement

from axilentra.errors import ConvergenceError, ConvergenceWarning
from axilentra.probability import no_u_turn_sampling
from axilentra.probability._pymc_tools import diagnose_chains
from axilentra.results import MarkovChainSample


@pytest.fixture(scope="module")
def sample() -> MarkovChainSample:
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # a good model gives no warning
        return no_u_turn_sampling(measurement(), 1000)


def test_draws_agree_with_the_exact_distribution(sample: MarkovChainSample) -> None:
    error = float(sample.standard_errors["x"])
    assert abs(sample.draws["x"].mean() - 58 / 5) < 5 * error
    assert error < 0.1
    assert sample.draws["x"].std() == pytest.approx((16 / 5) ** 0.5, rel=0.08)
    np.testing.assert_array_equal(sample.draws["double"], 2 * sample.draws["x"])


def test_form_of_the_result(sample: MarkovChainSample) -> None:
    names = ["x", "table", "empty", "double", "constant", "large"]
    for field in ("draws", "convergence_ratios", "effective_sizes", "standard_errors"):
        assert list(getattr(sample, field)) == names
    assert sample.draws["table"].shape == (4, 1000, 2, 3)
    assert sample.draws["empty"].shape == (4, 1000, 0)
    assert sample.draws["large"].dtype == bool
    assert sample.convergence_ratios["table"].shape == (2, 3)
    assert (sample.divergences.shape, sample.divergences.dtype) == ((4, 1000), bool)
    assert np.isnan(sample.convergence_ratios["constant"])
    assert all(type(table) is np.ndarray for table in sample.draws.values())


def test_same_seed_repeats_the_result_without_lasting_effects(
    sample: MarkovChainSample,
    capfd: pytest.CaptureFixture[str],
    caplog: pytest.LogCaptureFixture,
) -> None:
    # Arrange
    setting = pytensor.config.numba__fastmath
    state = np.random.get_state()[1].copy()  # type: ignore[index, union-attr]

    # Act
    with np.errstate(all="raise"), caplog.at_level(logging.DEBUG, logger="pymc"):
        again = no_u_turn_sampling(measurement(), 1000)

    # Assert
    assert_same(sample, again)
    assert pytensor.config.numba__fastmath is setting
    np.testing.assert_array_equal(np.random.get_state()[1], state)  # type: ignore[index]
    assert capfd.readouterr() == ("", "")
    assert not caplog.records


def test_too_few_draws_give_one_warning_at_the_line_of_the_caller(
    sample: MarkovChainSample,
) -> None:
    # Act: the seed is larger than PyMC accepts.
    with pytest.warns(ConvergenceWarning, match="worth only") as caught:
        other = no_u_turn_sampling(measurement(), 100, warmup=200, chains=2, seed=2**70)

    # Assert
    assert len(caught) == 1
    assert caught[0].filename == __file__
    assert other.draws["x"].shape == (2, 100)
    assert not np.array_equal(other.draws["x"][0], sample.draws["x"][0, :100])


def test_diagnostics_of_independent_and_separate_chains() -> None:
    # Arrange
    table = np.random.default_rng(0).standard_normal((4, 1000))

    # Act
    ratio, size, error = diagnose_chains(table)
    separate = diagnose_chains(table + 3 * np.arange(4)[:, np.newaxis])[0]

    # Assert
    assert ratio < 1.01
    assert 3000 < size < 5000
    assert error == pytest.approx(1 / 4000**0.5, rel=0.1)
    assert separate > 1.5


@pytest.mark.parametrize(("body", "message"), WRONG_MODELS)
def test_a_wrong_model_is_rejected(body: Callable[[], object], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        no_u_turn_sampling(build(body), 100)


def test_something_else_than_a_model_is_rejected() -> None:
    with pytest.raises(TypeError, match="model must be a pymc.Model, not int"):
        no_u_turn_sampling(5, 100)  # type: ignore[arg-type]


def _funnel() -> None:
    v = pm.Normal("v", 0, 3)
    pm.Normal("x", 0, pt.exp(v / 2), shape=9)


def test_a_narrow_funnel_is_an_error() -> None:
    with pytest.raises(ConvergenceError, match="diverged"):
        no_u_turn_sampling(build(_funnel), 500)


def test_the_error_contains_the_draws() -> None:
    # Arrange: two peaks far apart; each chain stays at one of them.
    model = build(lambda: pm.NormalMixture("x", [0.5, 0.5], [-20, 20], [1, 1], initval=0.0))

    # Act
    with pytest.raises(ConvergenceError, match="R-hat") as caught:
        no_u_turn_sampling(model, 200, chains=8)

    # Assert
    assert isinstance(caught.value.result, MarkovChainSample)
    assert caught.value.result.draws["x"].shape == (8, 200)


@pytest.mark.skipif(sys.platform == "win32", reason="the signal ends the process")
def test_ctrl_c_stops_all_chains() -> None:
    # Arrange
    model = build(lambda: pm.Normal("x", 0, np.geomspace(0.01, 100, 50), shape=50))
    timer = threading.Timer(4, os.kill, (os.getpid(), signal.SIGINT))
    timer.start()
    start = time.perf_counter()

    # Act & Assert
    with pytest.raises(KeyboardInterrupt):
        no_u_turn_sampling(model, 50_000, warmup=2000)
    assert time.perf_counter() - start < 15


_PROGRAM = """
import pymc as pm
from axilentra.probability import no_u_turn_sampling
with pm.Model() as model:
    x = pm.Normal("x", 0, 1)
    pm.StudentT("y", nu=4, mu=x, sigma=pm.HalfNormal("s", 1), observed=[1.0, 2.5, -1.0])
print(no_u_turn_sampling(model, 500, target_accept=0.95).draws["s"].tobytes().hex()[-64:])
"""


@pytest.mark.slow
@pytest.mark.filterwarnings("ignore")
def test_new_and_stored_machine_code_give_the_same_draws(tmp_path: Path) -> None:
    # Arrange
    places = {"NUMBA_CACHE_DIR": str(tmp_path), "PYTENSOR_FLAGS": f"base_compiledir={tmp_path}"}

    # Act: the second program finds the machine code of the first one.
    outputs = [
        subprocess.run(
            [sys.executable, "-W", "ignore", "-c", _PROGRAM],
            env=os.environ | places,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        for _ in range(2)
    ]

    # Assert
    assert len(outputs[0]) == 65
    assert outputs[0] == outputs[1]


@pytest.mark.slow
@pytest.mark.filterwarnings("ignore")  # so few draws give a warning
def test_two_threads_do_not_change_the_results() -> None:
    # Arrange
    setting = pytensor.config.numba__fastmath
    results = {}

    def work(seed: int) -> None:
        results[seed] = no_u_turn_sampling(measurement(), 300, seed=seed)

    threads = [threading.Thread(target=work, args=(seed,)) for seed in (0, 1)]

    # Act
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    # Assert
    assert pytensor.config.numba__fastmath is setting
    for seed in (0, 1):
        assert_same(results[seed], no_u_turn_sampling(measurement(), 300, seed=seed))
