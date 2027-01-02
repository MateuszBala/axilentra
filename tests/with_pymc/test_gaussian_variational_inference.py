"""Contract and reference tests of the Gaussian variational inference."""

import logging
import re
import warnings
from collections.abc import Callable
from typing import Any

import numpy as np
import pymc as pm
import pytensor.tensor as pt
import pytest
from conftest import WRONG_MODELS, assert_same, build, measurement, undefined

from axilentra.errors import ConvergenceError, ConvergenceWarning
from axilentra.probability import _gaussian_variational_inference_pymc as backend
from axilentra.probability import gaussian_variational_inference
from axilentra.results import GaussianVariationalInference


@pytest.fixture(scope="module")
def approximation() -> GaussianVariationalInference:
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # the approximation is exact here
        return gaussian_variational_inference(measurement())


def test_a_normal_distribution_is_found_exactly(
    approximation: GaussianVariationalInference,
) -> None:
    # Assert
    assert approximation.means["x"] == pytest.approx(58 / 5, abs=0.05 * 1.79)
    assert approximation.standard_deviations["x"] == pytest.approx((16 / 5) ** 0.5, rel=0.05)
    # The bound reaches the logarithm of the evidence, log N(12; 10, 20).
    evidence = -0.5 * np.log(2 * np.pi * 20) - 4 / 40
    assert approximation.lower_bounds[-2000:].mean() == pytest.approx(evidence, abs=0.05)
    assert approximation.correction < 0.05
    assert 0.99 < approximation.relative_effective_size <= 1


def test_form_of_the_result(approximation: GaussianVariationalInference) -> None:
    # Arrange
    names = ["x", "table", "empty", "double", "constant", "large"]

    # Assert
    for field in ("means", "standard_deviations", "draws"):
        assert list(getattr(approximation, field)) == names
    assert approximation.draws["table"].shape == (4000, 2, 3)
    assert approximation.means["table"].shape == (2, 3)
    assert approximation.lower_bounds.shape == (20_000,)
    assert approximation.standard_deviations["constant"] == 0
    np.testing.assert_allclose(approximation.draws["double"], 2 * approximation.draws["x"])


def test_same_seed_repeats_the_result_without_output(
    approximation: GaussianVariationalInference,
    capfd: pytest.CaptureFixture[str],
    caplog: pytest.LogCaptureFixture,
) -> None:
    # Act
    with np.errstate(all="raise"), caplog.at_level(logging.DEBUG, logger="pymc"):
        again = gaussian_variational_inference(measurement())

    # Assert
    assert_same(approximation, again)
    assert not caplog.records
    assert capfd.readouterr() == ("", "")


def test_related_variables_give_too_small_deviations_and_a_warning() -> None:
    # Arrange: with the correlation 0.8, the deviation is sqrt(1 - 0.8^2) = 0.6 instead of 1.
    cov = [[1, 0.8], [0.8, 1]]
    model = build(lambda: pm.MvNormal("x", np.zeros(2), cov=cov))

    # Act
    with pytest.warns(ConvergenceWarning, match="a regression, subtract the mean") as caught:
        result = gaussian_variational_inference(model)

    # Assert
    assert len(caught) == 1
    assert caught[0].filename == __file__
    np.testing.assert_allclose(result.standard_deviations["x"], 0.6, rtol=0.05)
    # For two normal variables, the shape of the weights is the correlation.
    assert result.pareto_shape == pytest.approx(0.8, abs=0.2)


def test_only_a_sum_within_the_model_is_judged() -> None:
    # Arrange
    cov = np.full((20, 20), 0.1) + 0.9 * np.eye(20)

    def body(with_sum: bool) -> None:
        x = pm.MvNormal("x", np.zeros(20), cov=cov)
        if with_sum:
            pm.Deterministic("total", pm.math.sum(x))

    # Act & Assert: the documented limit of the function.
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        quiet = gaussian_variational_inference(build(lambda: body(False)))
    assert quiet.draws["x"].sum(axis=1).std() < 0.7 * cov.sum() ** 0.5
    with pytest.warns(ConvergenceWarning, match="'total'"):
        gaussian_variational_inference(build(lambda: body(True)))


def test_derived_values_that_are_not_finite_are_named() -> None:
    # Act
    with pytest.warns(ConvergenceWarning) as caught:
        result = gaussian_variational_inference(build(undefined))

    # Assert: the variable x itself is approximated exactly.
    message = str(caught[0].message)
    assert len(caught) == 1
    assert re.search(
        r"'root' is infinite or NaN in 2[45]\d\d\d of 50000 internal draws, so check", message
    )
    assert (
        "the derived value 'inverse' is infinite or NaN in 50000 of 50000 internal draws" in message
    )
    assert message.endswith("The checks found no problem with the other values")
    assert "density" not in message
    assert result.correction < 0.05


def test_too_large_values_are_named() -> None:
    # Arrange
    def body() -> None:
        pm.Deterministic("huge", 1e200 * pm.Normal("x", 0, 1))

    # Act & Assert
    with pytest.warns(ConvergenceWarning, match="'huge' are too large to judge"):
        gaussian_variational_inference(build(body))


def test_only_the_shape_of_the_weights_can_give_a_warning() -> None:
    # Arrange: many weak relations hardly change a single variable, but the sum of all.
    cov = np.full((40, 40), 0.12) + 0.88 * np.eye(40)
    model = build(lambda: pm.MvNormal("x", np.zeros(40), cov=cov))

    # Act
    with pytest.warns(ConvergenceWarning, match="misses a part of the distribution"):
        result = gaussian_variational_inference(model)

    # Assert
    assert result.correction < 0.15
    assert result.pareto_shape > 0.7


def test_a_skewed_distribution_gets_a_too_large_deviation() -> None:
    # Act & Assert
    # For an exponential distribution, the mean is exact, and the deviation is sqrt(e - 1), not 1.
    with pytest.warns(ConvergenceWarning):
        result = gaussian_variational_inference(build(lambda: pm.Exponential("x", 1)))

    # Assert
    assert result.means["x"] == pytest.approx(1, abs=0.05)
    assert result.standard_deviations["x"] == pytest.approx((np.e - 1) ** 0.5, rel=0.05)
    # Inverse weights would give a shape near 2.6.
    assert result.pareto_shape < 1
    assert result.correction < 0.4


def test_too_few_iterations_are_an_error_with_the_result() -> None:
    # Arrange
    model = build(lambda: pm.Normal("x", 1000, 1, initval=0.0))

    # Act
    with pytest.raises(ConvergenceError, match="more iterations") as caught:
        gaussian_variational_inference(model, iterations=1000)

    # Assert
    assert isinstance(caught.value.result, GaussianVariationalInference)
    assert caught.value.result.lower_bounds.shape == (1000,)


def _standard() -> None:
    pm.Normal("x", 0, 1)


@pytest.mark.parametrize(
    ("shift", "factor", "expected"),
    [(0.1, 1, True), (0.5, 1, False), (0, 1.05, True), (0, 1.3, False)],
)
def test_the_mean_and_the_width_must_both_have_settled(
    shift: float, factor: float, expected: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: for a normal distribution with the deviation 1, the slopes are the shift and
    # 1 - factor^2, and at most 0.25 is allowed.
    fit = backend._fit

    def moved(*args: Any) -> Any:
        approximation, location, scale = fit(*args)
        return approximation, location + shift, scale * factor

    monkeypatch.setattr(backend, "_fit", moved)
    model = build(_standard)

    # Act & Assert
    if expected:
        gaussian_variational_inference(model, iterations=5000)
    else:
        with pytest.raises(ConvergenceError, match="has not settled.* The model has no data"):
            gaussian_variational_inference(model, iterations=5000)


def test_a_part_with_the_density_0_gives_a_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    evaluate = backend._evaluate

    def with_a_hole(*args: Any) -> Any:
        log_density, slopes, values = evaluate(*args)
        log_density[3] = -np.inf
        return log_density, slopes, values

    monkeypatch.setattr(backend, "_evaluate", with_a_hole)

    # Act
    with pytest.warns(ConvergenceWarning, match="density of model is 0 or infinite"):
        result = gaussian_variational_inference(build(_standard), iterations=5000)

    # Assert
    assert result.correction == result.pareto_shape == np.inf
    assert result.relative_effective_size == 0


def test_a_large_shape_gives_a_warning_although_the_weights_are_equal(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange: 2% of the distribution are four times as wide. The weights hardly show it.
    monkeypatch.setattr(backend, "_find_correction", lambda *_: (0.01, "x"))
    model = build(lambda: pm.NormalMixture("x", [0.98, 0.02], [0, 0], [1, 4]))

    # Act
    with pytest.warns(ConvergenceWarning, match="misses a part"):
        result = gaussian_variational_inference(model)

    # Assert
    assert 0.9 < result.relative_effective_size < 0.99


def test_the_largest_change_of_a_mean_or_deviation_is_found() -> None:
    # Arrange: the weights leave only the values 3 and 5.
    weights = np.array([0, 0, 0.5, 0.5])
    values = {
        "same": np.array([1.0, 1, 1, 1]),
        "mean": np.array([-5.0, -3, 3, 5]),
        "width": np.array([-9.0, 9, -1, 1]),
        "undefined": np.array([[1.0, np.nan], [2, 1], [1, np.inf], [2, 1]]),
    }

    # Act
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        changes = {n: backend._find_correction({n: x}, weights) for n, x in values.items()}

    # Assert
    assert changes["same"] == (0, "same")
    assert changes["mean"] == (pytest.approx(4 / 17**0.5), "mean")  # larger than 1 - 1 / sqrt(17)
    assert changes["width"] == (pytest.approx(1 - 1 / 41**0.5), "width")
    assert changes["undefined"] == (pytest.approx(0, abs=1e-12), "undefined")
    assert backend._find_correction(values, weights)[1] == "mean"

    # Here, both change, and the change of the deviation is larger: from 10 to 1.
    both = np.array([-15.0, 7, 7, 9])
    change = backend._find_correction({"both": both}, weights)
    assert change == (pytest.approx(1 - 1 / both.std()), "both")


def test_a_constant_does_not_change() -> None:
    # Arrange: because of rounding, the standard deviation of this constant is not exactly 0.
    table = np.full((1000, 1), 0.3)
    assert table.std() > 0
    weights = np.arange(1000) / np.arange(1000).sum()

    # Act & Assert
    assert backend._find_correction({"constant": table}, weights) == (0, "constant")


def test_the_seed_changes_the_draws() -> None:
    # Act
    first, second = (
        gaussian_variational_inference(build(_standard), iterations=5000, seed=seed)
        for seed in (0, 1)
    )

    # Assert
    assert not np.isin(first.draws["x"], second.draws["x"]).any()
    assert not np.array_equal(first.lower_bounds, second.lower_bounds)


def test_the_number_of_draws_does_not_change_the_approximation(
    approximation: GaussianVariationalInference,
) -> None:
    # Act
    other = gaussian_variational_inference(measurement(), draws=7)

    # Assert
    assert other.draws["table"].shape == (7, 2, 3)
    np.testing.assert_array_equal(other.means["x"], approximation.means["x"])


def test_more_draws_than_the_checks_need_are_returned() -> None:
    # Act
    result = gaussian_variational_inference(build(_standard), draws=60_000, iterations=5000)

    # Assert
    assert np.unique(result.draws["x"]).shape == (60_000,)


@pytest.mark.parametrize(("body", "message"), WRONG_MODELS)
def test_a_wrong_model_is_rejected(body: Callable[[], object], message: str) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=message):
        gaussian_variational_inference(build(body))


def test_another_start_helps_if_the_density_is_0_at_the_usual_one() -> None:
    # Arrange
    def without_0(start: float | None) -> None:
        x = pm.Normal("x", 0, 1, initval=start)
        pm.Potential("hole", pt.switch(pt.eq(x, 0), -np.inf, 0.0))

    # Act & Assert
    with pytest.raises(ValueError, match="because of hole.* the argument initval"):
        gaussian_variational_inference(build(lambda: without_0(None)))
    result = gaussian_variational_inference(build(lambda: without_0(1.0)))

    # Assert
    assert result.means["x"] == pytest.approx(0, abs=0.05)
    assert result.standard_deviations["x"] == pytest.approx(1, rel=0.05)


def test_a_warning_about_a_model_without_data_says_so() -> None:
    # Arrange
    def related() -> None:
        x = pm.Normal("x", 0, 1)
        pm.Normal("y", x, 0.3)

    # Act & Assert
    with pytest.warns(ConvergenceWarning, match="The model has no data, so check whether"):
        gaussian_variational_inference(build(related))


def test_something_else_than_a_model_is_rejected() -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="model must be a pymc.Model, not int"):
        gaussian_variational_inference(5)  # type: ignore[arg-type]


def test_a_run_that_pymc_ended_early_is_an_interruption(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: PyMC returns a shorter run after Ctrl+C.
    fit = pm.fit

    def shorter(iterations: int, **options: Any) -> Any:
        return fit(iterations // 2, **options)

    monkeypatch.setattr(pm, "fit", shorter)

    # Act & Assert
    with pytest.raises(KeyboardInterrupt):
        gaussian_variational_inference(measurement(), iterations=1000)


def test_an_infinite_density_during_the_run_is_an_error(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    def fail(iterations: int, **options: Any) -> Any:
        raise FloatingPointError("NaN occurred in optimization.")

    monkeypatch.setattr(pm, "fit", fail)

    # Act & Assert
    with pytest.raises(ConvergenceError, match="infinite or NaN") as caught:
        gaussian_variational_inference(measurement())
    assert caught.value.result is None


@pytest.mark.slow
def test_variables_in_very_different_units() -> None:
    # Arrange
    scales = np.geomspace(0.01, 100, 5)
    model = build(lambda: pm.Normal("x", 10 * scales, scales, shape=5))

    # Act
    result = gaussian_variational_inference(model)

    # Assert
    np.testing.assert_allclose(result.standard_deviations["x"], scales, rtol=0.05)
