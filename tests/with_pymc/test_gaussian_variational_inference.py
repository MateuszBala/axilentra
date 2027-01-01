"""Contract and reference tests of the Gaussian variational inference."""

import logging
import re
import warnings
from collections.abc import Callable
from typing import Any

import numpy as np
import pymc as pm
import pytest
from conftest import WRONG_MODELS, assert_same, build, measurement, undefined

from axilentra.errors import ConvergenceError, ConvergenceWarning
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
    assert approximation.means["x"] == pytest.approx(58 / 5, abs=0.05 * 1.79)
    assert approximation.standard_deviations["x"] == pytest.approx((16 / 5) ** 0.5, rel=0.05)
    # The bound reaches the logarithm of the evidence, log N(12; 10, 20).
    evidence = -0.5 * np.log(2 * np.pi * 20) - 4 / 40
    assert approximation.lower_bounds[-2000:].mean() == pytest.approx(evidence, abs=0.05)
    assert approximation.correction < 0.05
    assert approximation.relative_effective_size > 0.99


def test_form_of_the_result(approximation: GaussianVariationalInference) -> None:
    names = ["x", "table", "empty", "double", "constant", "large"]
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
    with np.errstate(all="raise"), caplog.at_level(logging.DEBUG, logger="pymc"):
        again = gaussian_variational_inference(measurement())
    assert_same(approximation, again)
    assert not caplog.records
    assert capfd.readouterr() == ("", "")


def test_related_variables_give_too_small_deviations_and_a_warning() -> None:
    # Arrange: with the correlation 0.8, the deviation is sqrt(1 - 0.8^2) = 0.6 instead of 1.
    cov = [[1, 0.8], [0.8, 1]]
    model = build(lambda: pm.MvNormal("x", np.zeros(2), cov=cov))

    # Act
    with pytest.warns(ConvergenceWarning, match="standard deviation of 'x'") as caught:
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
    assert re.search(r"'root' is infinite or NaN in (49|50)\.\d\d% of the draws", message)
    assert "the derived value 'inverse' is infinite or NaN in 100.00% of the draws" in message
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
    # For an exponential distribution, the mean is exact, and the deviation is sqrt(e - 1), not 1.
    with pytest.warns(ConvergenceWarning):
        result = gaussian_variational_inference(build(lambda: pm.Exponential("x", 1)))
    assert result.means["x"] == pytest.approx(1, abs=0.05)
    assert result.standard_deviations["x"] == pytest.approx((np.e - 1) ** 0.5, rel=0.05)


def test_too_few_iterations_are_an_error_with_the_result() -> None:
    # Arrange
    model = build(lambda: pm.Normal("x", 1000, 1, initval=0.0))

    # Act
    with pytest.raises(ConvergenceError, match="more iterations") as caught:
        gaussian_variational_inference(model, iterations=1000)

    # Assert
    assert isinstance(caught.value.result, GaussianVariationalInference)
    assert caught.value.result.lower_bounds.shape == (1000,)


def test_the_number_of_draws_does_not_change_the_approximation(
    approximation: GaussianVariationalInference,
) -> None:
    other = gaussian_variational_inference(measurement(), draws=7)
    assert other.draws["table"].shape == (7, 2, 3)
    np.testing.assert_array_equal(other.means["x"], approximation.means["x"])


@pytest.mark.parametrize(("body", "message"), WRONG_MODELS)
def test_a_wrong_model_is_rejected(body: Callable[[], object], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        gaussian_variational_inference(build(body))


def test_something_else_than_a_model_is_rejected() -> None:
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
    scales = np.geomspace(0.01, 100, 5)
    model = build(lambda: pm.Normal("x", 10 * scales, scales, shape=5))
    result = gaussian_variational_inference(model)
    np.testing.assert_allclose(result.standard_deviations["x"], scales, rtol=0.05)
