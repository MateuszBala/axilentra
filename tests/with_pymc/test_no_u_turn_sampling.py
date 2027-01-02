"""Contract and reference tests of the no-U-turn sampler."""

import logging
import os
import signal
import subprocess
import sys
import threading
import warnings
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pymc as pm
import pytensor
import pytensor.tensor as pt
import pytest
from conftest import WRONG_MODELS, assert_same, build, measurement, undefined

from axilentra.errors import ConvergenceError, ConvergenceWarning
from axilentra.probability import no_u_turn_sampling
from axilentra.probability._pymc_tools import diagnose_chains, exact_arithmetic
from axilentra.results import MarkovChainSample


@pytest.fixture(scope="module")
def sample() -> MarkovChainSample:
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # a good model gives no warning
        return no_u_turn_sampling(measurement(), 1000)


def test_draws_agree_with_the_exact_distribution(sample: MarkovChainSample) -> None:
    # Arrange
    error = float(sample.standard_errors["x"])

    # Assert
    assert abs(sample.draws["x"].mean() - 58 / 5) < 5 * error
    assert error < 0.1
    assert sample.draws["x"].std() == pytest.approx((16 / 5) ** 0.5, rel=0.08)
    np.testing.assert_array_equal(sample.draws["double"], 2 * sample.draws["x"])


def test_form_of_the_result(sample: MarkovChainSample) -> None:
    # Arrange
    names = ["x", "table", "empty", "double", "constant", "large"]

    # Assert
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
    monkeypatch: pytest.MonkeyPatch,
    capfd: pytest.CaptureFixture[str],
    caplog: pytest.LogCaptureFixture,
) -> None:
    # Arrange: the value that the function changes, and not the one that it left earlier.
    monkeypatch.setattr(pytensor.config, "numba__fastmath", True)
    state = np.random.get_state()[1].copy()  # type: ignore[index, union-attr]

    # Act
    with np.errstate(all="raise"), caplog.at_level(logging.DEBUG, logger="pymc"):
        again = no_u_turn_sampling(measurement(), 1000)

    # Assert
    assert_same(sample, again)
    assert pytensor.config.numba__fastmath is True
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


def test_all_options_reach_pymc(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    sample, options = pm.sample, {}

    def spy(draws: int, **given: Any) -> Any:
        options.update(given, draws=draws)
        return sample(draws, **given)

    monkeypatch.setattr(pm, "sample", spy)

    # Act
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # so few draws give a warning
        no_u_turn_sampling(measurement(), 130, warmup=140, chains=2, target_accept=0.93)

    # Assert
    expected = {"draws": 130, "tune": 140, "chains": 2, "target_accept": 0.93, "cores": 1}
    assert {name: options[name] for name in expected} == expected
    assert options["nuts_sampler"] == "pymc"  # and not nutpie, if it is installed


def test_derived_values_that_are_not_finite_give_a_warning() -> None:
    # Act
    with pytest.warns(ConvergenceWarning) as caught:
        result = no_u_turn_sampling(build(undefined), 1000)

    # Assert
    count = int(np.isnan(result.draws["root"]).sum())
    assert 1000 < count < 3000
    assert len(caught) == 1
    message = str(caught[0].message)
    assert f"the derived value 'root' is infinite or NaN in {count} of 4000 draws" in message
    assert "the derived value 'inverse' is infinite or NaN in 4000 of 4000 draws" in message
    assert "so check its formula" in message
    assert message.endswith("The checks found no problem with the other values")
    assert np.isnan(result.convergence_ratios["root"])


@pytest.mark.parametrize("value", [np.nan, np.inf])
def test_an_unknown_variable_that_is_not_finite_is_an_error(
    value: float, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    draws = np.random.default_rng(0).standard_normal((4, 500))
    draws[2, 7] = value
    values = {"x": draws}
    monkeypatch.setattr(
        "axilentra.probability._no_u_turn_sampling_pymc.run_chains",
        lambda *_, **__: (values, np.zeros((4, 500), dtype=bool)),
    )

    # Act & Assert
    with pytest.raises(ConvergenceError, match="some draws are not finite"):
        no_u_turn_sampling(build(lambda: pm.Normal("x", 0, 1)), 500)


def test_an_unknown_variable_that_never_moves_is_an_error(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    monkeypatch.setattr(
        "axilentra.probability._no_u_turn_sampling_pymc.run_chains",
        lambda *_, **__: ({"x": np.ones((4, 500))}, np.zeros((4, 500), dtype=bool)),
    )

    # Act & Assert
    with pytest.raises(ConvergenceError, match="R-hat is inf for 'x'"):
        no_u_turn_sampling(build(lambda: pm.Normal("x", 0, 1)), 500)


def test_effective_size_includes_the_ends_of_the_distribution() -> None:
    # Arrange: independent signs and sizes, but the large sizes come in long blocks.
    rng = np.random.default_rng(0)
    large = np.repeat(rng.random((4, 20)) < 0.1, 100, axis=1)
    table = rng.standard_normal((4, 2000)) * np.where(large, 10, 1)

    # Act
    size = diagnose_chains(table)[1]

    # Assert: 20 blocks for each chain say little about the ends.
    assert size < 400


def test_effective_size_includes_the_center_of_the_distribution() -> None:
    # Arrange: the values at the ends are independent, but the others move very slowly.
    rng = np.random.default_rng(0)
    slow = np.sin(np.linspace(0, 6, 2000) + rng.uniform(0, 6, (4, 1)))
    table = np.where(rng.random((4, 2000)) < 0.2, rng.choice([-3, 3], (4, 2000)), slow)
    table += 0.01 * rng.standard_normal(table.shape)

    # Act & Assert
    assert diagnose_chains(table)[1] < 400


def test_ratio_shows_chains_with_different_widths() -> None:
    # Arrange: all chains have the same mean.
    table = np.random.default_rng(0).standard_normal((4, 1000)) * [[1], [1], [1], [3]]

    # Act & Assert
    assert diagnose_chains(table)[0] > 1.05


def test_the_seed_changes_the_draws() -> None:
    # Act
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # so few draws give a warning
        first, second = (
            no_u_turn_sampling(measurement(), 100, warmup=100, chains=2, seed=seed)
            for seed in (0, 1)
        )

    # Assert
    assert not np.isin(first.draws["x"], second.draws["x"]).any()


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
    # Act & Assert
    with pytest.raises(ValueError, match=message):
        no_u_turn_sampling(build(body), 100)


def test_something_else_than_a_model_is_rejected() -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="model must be a pymc.Model, not int"):
        no_u_turn_sampling(5, 100)  # type: ignore[arg-type]


def _funnel() -> None:
    v = pm.Normal("v", 0, 3)
    pm.Normal("x", 0, pt.exp(v / 2), shape=9)


def test_a_narrow_funnel_is_an_error() -> None:
    # Act & Assert
    with pytest.raises(ConvergenceError, match="diverged.* Use a target_accept closer to 1"):
        no_u_turn_sampling(build(_funnel), 500)


def test_the_error_contains_the_draws() -> None:
    # Arrange: two peaks far apart; each chain stays at one of them.
    model = build(lambda: pm.NormalMixture("x", [0.5, 0.5], [-20, 20], [1, 1], initval=0.0))

    # Act
    with pytest.raises(ConvergenceError, match="R-hat") as caught:
        no_u_turn_sampling(model, 200, chains=8)

    # Assert
    assert "Use more draws and warmup" in str(caught.value)
    assert "The attribute 'result' of this error" in str(caught.value)
    assert isinstance(caught.value.result, MarkovChainSample)
    assert caught.value.result.draws["x"].shape == (8, 200)


@pytest.mark.skipif(sys.platform == "win32", reason="the signal ends the process")
def test_ctrl_c_stops_all_chains(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: programs in the background of a script ignore Ctrl+C, so the handler is set here.
    sample = pm.sample
    steps = [0, 0, 0, 0]

    def sample_with_ctrl_c(draws: int, *, callback: Any, **options: Any) -> Any:
        def count(trace: object, draw: Any) -> None:
            steps[draw.chain] += 1
            if steps == [50, 0, 0, 0]:
                os.kill(os.getpid(), signal.SIGINT)
            callback(trace, draw)

        return sample(draws, callback=count, **options)

    monkeypatch.setattr(pm, "sample", sample_with_ctrl_c)
    handler = signal.signal(signal.SIGINT, signal.default_int_handler)

    # Act & Assert
    try:
        with pytest.raises(KeyboardInterrupt):
            no_u_turn_sampling(build(lambda: pm.Normal("x", 0, 1)), 200, warmup=200)
    finally:
        signal.signal(signal.SIGINT, handler)
    assert steps[0] < 60  # the first chain stops soon,
    assert steps[1] <= 1  # and the others do not run
    assert steps[2:] == [0, 0]


def test_an_error_names_missing_data_and_undefined_values_too() -> None:
    # Arrange
    def far_peaks() -> None:
        x = pm.NormalMixture("x", [0.5, 0.5], [-40, 40], [1, 1])
        pm.Deterministic("root", pt.sqrt(x))

    # Act & Assert
    with pytest.raises(ConvergenceError) as caught:
        no_u_turn_sampling(build(far_peaks), 200, warmup=200, chains=8)
    message = str(caught.value)

    # Assert
    assert "the chains disagree" in message
    assert "'root' is infinite or NaN in" in message
    assert "The model has no data, so check whether" in message


def _ordered() -> None:
    x = pm.Normal("x", 0, 1, shape=2)
    pm.Potential("order", pt.switch(x[0] < x[1], 0.0, -np.inf))


def test_a_model_that_is_impossible_only_at_the_start_is_sampled() -> None:
    # Act
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)  # the edge of the region
        result = no_u_turn_sampling(build(_ordered), 1000)
    first, second = np.moveaxis(result.draws["x"], -1, 0)

    # Assert
    assert (first < second).all()
    # The smaller one of two standard normal numbers has the mean -1 / sqrt(pi).
    assert first.mean() == pytest.approx(-1 / np.sqrt(np.pi), abs=0.1)


def test_an_incomplete_last_chain_is_an_interruption(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: after Ctrl+C in the last chain, PyMC returns the draws without an error.
    sample = pm.sample

    def sample_without_last_step(draws: int, *, callback: Any, **options: Any) -> Any:
        def count(trace: object, draw: Any) -> None:
            if draw.chain == 0 or draw.draw_idx < options["tune"] + draws - 1:
                callback(trace, draw)

        return sample(draws, callback=count, **options)

    monkeypatch.setattr(pm, "sample", sample_without_last_step)

    # Act & Assert
    with pytest.raises(KeyboardInterrupt):
        no_u_turn_sampling(build(lambda: pm.Normal("x", 0, 1)), 200, warmup=200, chains=2)


# The draws of this model really change if the setting `fastmath` of numba stays on.
_PROGRAM = """
import pymc as pm
from axilentra.errors import ConvergenceError
from axilentra.probability import no_u_turn_sampling
with pm.Model() as model:
    effects = pm.Normal("effects", pm.Normal("mean", 0, 20), pm.HalfCauchy("spread", 10), shape=8)
    errors = [15.0, 10, 16, 11, 9, 11, 10, 18]
    pm.Normal("y", effects, errors, observed=[28.0, 8, -3, 7, -1, 1, 18, 12])
try:
    result = no_u_turn_sampling(model, 500)
except ConvergenceError as error:
    result = error.result
print(result.draws["mean"].tobytes().hex()[-64:])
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


def test_overlapping_threads_do_not_leave_pytensor_in_a_slow_mode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange: PyTensor changes its mode for a moment. The first call waits until the second one has
    # changed the mode, too, and the second one restores it last.
    mode = pytensor.config.mode
    second_started, first_ended = threading.Event(), threading.Event()
    sample = pm.sample
    calls = []

    def sample_with_other_mode(*args: Any, **options: Any) -> Any:
        calls.append(threading.get_ident())
        first = len(calls) == 1
        with pytensor.config.change_flags(mode="FAST_COMPILE"):
            if first:
                second_started.wait(3)
            else:
                second_started.set()
                first_ended.wait(3)
        if first:
            first_ended.set()
        return sample(*args, **options)

    monkeypatch.setattr(pm, "sample", sample_with_other_mode)
    threads = [
        threading.Thread(target=no_u_turn_sampling, args=(measurement(), 500)) for _ in range(2)
    ]

    # Act
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    # Assert
    assert len(set(calls)) == 2
    assert pytensor.config.mode == mode


@pytest.mark.skipif(not hasattr(os, "fork"), reason="this system cannot copy a process")
@pytest.mark.filterwarnings("ignore:.*fork:DeprecationWarning")
def test_a_copied_process_does_not_wait_for_a_thread_that_it_does_not_have() -> None:
    # Arrange
    started, finish = threading.Event(), threading.Event()

    def hold() -> None:
        with exact_arithmetic():
            started.set()
            finish.wait(30)

    thread = threading.Thread(target=hold)
    thread.start()
    started.wait(30)

    # Act
    child = os.fork()
    if child == 0:
        signal.alarm(10)  # ends the new process if it waits forever
        with exact_arithmetic():
            os._exit(0)
    status = os.waitpid(child, 0)[1]
    finish.set()
    thread.join()

    # Assert
    assert status == 0
