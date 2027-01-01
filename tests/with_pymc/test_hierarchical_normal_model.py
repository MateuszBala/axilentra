"""Contract and reference tests of the hierarchical normal model."""

import warnings

import numpy as np
import pymc as pm
import pytest
from conftest import assert_same
from exact_hierarchical import Array, Exact
from numpy.typing import NDArray

from axilentra.errors import ConvergenceError, ConvergenceWarning
from axilentra.probability import _hierarchical_normal_model_pymc as backend
from axilentra.probability import hierarchical_normal_model
from axilentra.results import HierarchicalNormalModel

SCHOOLS = (
    np.array([28.0, 8, -3, 7, -1, 1, 18, 12]),
    np.array([15.0, 10, 16, 11, 9, 11, 10, 18]),
)


def assert_quantiles(result: HierarchicalNormalModel, y: Array, s: Array, groups: int = 10) -> None:
    """Compare three quantiles of all variables with the integration, in standard errors."""
    exact = Exact(y, s, result.spread_scale)
    for p in (0.1, 0.5, 0.9):
        error = (p * (1 - p) / result.effective_size) ** 0.5
        points = {"spread": exact.spread_quantile(p), "mean": exact.mean_quantile(p)}
        for name, point in points.items():
            assert abs(np.mean(getattr(result, name) < point) - p) < 5 * error, (name, p)
        for group in range(min(len(y), groups)):
            share = np.mean(result.effects[:, group] < exact.effect_quantile(group, p))
            assert abs(share - p) < 5 * error, (group, p)


@pytest.fixture(scope="module")
def schools() -> HierarchicalNormalModel:
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # good data give no warning
        return hierarchical_normal_model(*SCHOOLS, 8000)


def test_exact_calculation_agrees_with_known_values() -> None:
    # Act
    # Two-dimensional integration with another program: see the theory page.
    exact = Exact(*SCHOOLS, 11.0)
    mean = exact.center + exact.unit * float(exact.weights @ exact.mean)
    first = exact.center + exact.unit * float(exact.weights @ exact.effects[:, 0])

    # Assert
    assert mean == pytest.approx(7.861, abs=5e-4)
    assert first == pytest.approx(10.22, abs=5e-3)


def test_draws_agree_with_the_integration(schools: HierarchicalNormalModel) -> None:
    # Assert
    assert_quantiles(schools, *SCHOOLS)


def test_a_given_scale_is_used_in_the_units_of_the_data() -> None:
    # Act
    result = hierarchical_normal_model(*SCHOOLS, 8000, spread_scale=3.0)

    # Assert
    assert result.spread_scale == 3
    assert_quantiles(result, *SCHOOLS)


def _replace_draws(
    monkeypatch: pytest.MonkeyPatch,
    *,
    low: float = 0,
    high: float = 1,
    shift: float = 0,
    divergences: int = 0,
    repeats: int = 1,
) -> None:
    """Replace PyMC by exact draws of the spread between two probabilities."""
    rng = np.random.default_rng(0)

    def draw(
        y: Array, s: Array, scale: float, length: int, seed: int
    ) -> tuple[Array, Array, NDArray[np.bool_]]:
        exact = Exact(y, s, scale)
        places = low + (high - low) * (np.arange(4 * length) + 0.5) / (4 * length)
        spread = np.array([exact.spread_quantile(p) for p in rng.permutation(places)])
        mean = np.repeat(rng.standard_normal((4, length // repeats)), repeats, axis=1)
        diverged = np.zeros((4, length), dtype=bool)
        diverged[0, :divergences] = True
        return mean + shift * np.arange(4)[:, np.newaxis], spread.reshape(4, length), diverged

    monkeypatch.setattr(backend, "_draw_mean_and_spread", draw)


@pytest.mark.parametrize(
    ("low", "high", "expected"),
    [
        pytest.param(0, 1, "", id="complete"),
        # The effective size is about 8000, so the limit 10 belongs to a missing part of 0.125%.
        pytest.param(0.0008, 1, "", id="below the limit"),
        pytest.param(0.003, 1, "0.00% of them are below", id="above the limit"),
        pytest.param(0, 0.99, "0.00% of them are above", id="other side"),
        pytest.param(0.07, 1, "0.00% of them are below", id="7%"),
        pytest.param(0.2, 1, "error", id="20%"),
    ],
)
def test_limits_for_a_missing_part(
    low: float, high: float, expected: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    _replace_draws(monkeypatch, low=low, high=high)

    # Act & Assert
    if expected == "error":
        with pytest.raises(ConvergenceError, match="0.00% of them are below"):
            hierarchical_normal_model(*SCHOOLS, 100)
    elif expected:
        with pytest.warns(ConvergenceWarning, match=expected):
            hierarchical_normal_model(*SCHOOLS, 100)
    else:
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            hierarchical_normal_model(*SCHOOLS, 100)


def test_divergent_draws_give_a_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    _replace_draws(monkeypatch, divergences=3)

    # Act & Assert
    with pytest.warns(ConvergenceWarning, match="3 draw.s. diverged"):
        hierarchical_normal_model(*SCHOOLS, 100)


def test_chains_that_disagree_are_an_error_although_the_spread_is_almost_right(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    _replace_draws(monkeypatch, low=0.02, shift=3)

    # Act & Assert
    with pytest.raises(ConvergenceError, match="0.00% of them are below.* R-hat .* 'mean'"):
        hierarchical_normal_model(*SCHOOLS, 100)


def test_effective_size_is_the_smaller_one(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: each draw of the mean is repeated four times.
    _replace_draws(monkeypatch, repeats=4)

    # Act & Assert
    assert 1500 < hierarchical_normal_model(*SCHOOLS, 100).effective_size < 2600


def test_form_of_the_result(schools: HierarchicalNormalModel) -> None:
    # Assert
    assert schools.spread_scale == pytest.approx(11)
    assert schools.mean.shape == schools.spread.shape == (8000,)
    assert schools.effects.shape == (8000, 8)
    assert schools.effective_size > 1000


def test_results_follow_the_units_and_a_shift(schools: HierarchicalNormalModel) -> None:
    # Arrange
    y, s = SCHOOLS

    # Act & Assert
    large = hierarchical_normal_model(y * 2.0**40, s * 2.0**40, 8000)
    np.testing.assert_array_equal(large.effects, schools.effects * 2.0**40)
    for factor, shift in ((1e150, 0), (1e-150, 1e-144)):
        other = hierarchical_normal_model(y * factor + shift, s * factor, 8000)
        effects = (other.effects - shift) / factor
        np.testing.assert_allclose(effects, schools.effects, rtol=1e-6, atol=1e-6)


def test_a_surrounding_model_of_the_caller_is_not_changed(
    schools: HierarchicalNormalModel,
) -> None:
    # Act
    with pm.Model() as model:
        pm.Normal("x")
        again = hierarchical_normal_model(*SCHOOLS, 8000)

    # Assert
    assert_same(again, schools)
    assert [v.name for v in model.free_RVs] == ["x"]


def test_any_number_of_rows() -> None:
    # Act & Assert
    one = hierarchical_normal_model(*SCHOOLS, 1)
    assert one.effects.shape == (1, 8)
    assert one.effective_size > 1000  # from at least 8000 internal draws
    many = hierarchical_normal_model([1, 4], [1, 2], 8001)
    assert many.effects.shape == (8001, 2)


def test_effects_follow_their_distribution_for_each_row_and_seed() -> None:
    # Arrange: with equal errors, the noise of a row can be calculated back from the result.
    y, s = np.array([0.0, 10, 20]), np.array([2.0, 2, 2])

    def noise(seed: int) -> Array:
        result = hierarchical_normal_model(y, s, 8000, seed=seed)
        mean, spread = result.mean[:, np.newaxis], result.spread[:, np.newaxis]
        weight = spread**2 / (spread**2 + s**2)
        center = weight * y + (1 - weight) * mean
        return np.asarray((result.effects - center) / (s * np.sqrt(weight)))

    # Act
    first, second = noise(0), noise(1)

    # Assert
    for numbers in (first, second):
        assert abs(numbers.mean()) < 0.03
        assert numbers.std() == pytest.approx(1, abs=0.03)
        assert abs(np.corrcoef(numbers.T) - np.eye(3)).max() < 0.05
    assert abs(np.corrcoef(first.ravel(), second.ravel())[0, 1]) < 0.05


def test_few_rows_come_from_the_whole_length_of_all_chains(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange: the mean of each draw is its number, so that the chosen rows are visible.
    name = "axilentra.probability._hierarchical_normal_model_pymc._draw_mean_and_spread"
    lengths = []

    def numbered(
        y: Array, s: Array, scale: float, length: int, seed: int
    ) -> tuple[Array, Array, Array]:
        lengths.append(length)
        table = np.arange(4.0 * length).reshape(4, length)
        return table, 1 + 0 * table, np.zeros((4, length), dtype=bool)

    monkeypatch.setattr(name, numbered)

    # Act: these draws are no good sample, so the function raises an error with the result.
    with pytest.raises(ConvergenceError) as caught:
        hierarchical_normal_model([0, 1], [1, 1], 20)
    assert caught.value.result is not None
    rows = np.asarray(caught.value.result.mean)

    # Assert
    length = lengths[0]
    chains, places = np.divmod(np.rint(rows), length)
    np.testing.assert_array_equal(chains, np.tile(np.arange(4), 5))
    np.testing.assert_array_equal(places, np.repeat(np.arange(5) * (length // 5), 4))


def test_the_arguments_are_not_changed() -> None:
    # Arrange
    y, s = (numbers.copy() for numbers in SCHOOLS)
    for numbers in (y, s):
        numbers.flags.writeable = False

    # Act
    hierarchical_normal_model(y, s, 10)


@pytest.mark.parametrize(
    ("estimates", "errors"),
    [
        pytest.param([1.0, 4], [1.0, 2], id="two groups"),
        pytest.param([5.0, 5], [1.0, 1], id="two equal groups"),
        pytest.param([0.0, 50], [0.01, 100], id="two very different errors"),
        pytest.param([10.0, 12, 11, 11], [1.0, 1, 1, 1000], id="one useless group"),
        pytest.param([1.0, 2, 30, -100, 1.5], [0.01, 0.1, 10, 100, 1], id="many orders"),
        pytest.param([5.0] * 6, [1.0, 2, 1, 3, 1, 2], id="equal estimates"),
    ],
)
def test_difficult_data_agree_with_the_integration(
    estimates: list[float], errors: list[float], capfd: pytest.CaptureFixture[str]
) -> None:
    # Arrange
    y, s = np.array(estimates), np.array(errors)

    # Act
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        result = hierarchical_normal_model(y, s, 8000)

    # Assert
    assert_quantiles(result, y, s)
    assert capfd.readouterr() == ("", "")  # PyTensor can print long internal messages


def test_a_scale_in_wrong_units_is_an_error() -> None:
    # Act
    with pytest.raises(ConvergenceError, match="units of estimates") as caught:
        hierarchical_normal_model([0, 9], [1, 1], 1000, spread_scale=1e-10)

    # Assert
    assert isinstance(caught.value.result, HierarchicalNormalModel)
    assert caught.value.result.mean.shape == (1000,)


def test_a_scale_extremely_far_from_the_data_is_rejected() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="use the units of estimates"):
        hierarchical_normal_model([0, 9], [1, 1], 1000, spread_scale=1e-200)


def test_a_small_missing_part_gives_a_warning() -> None:
    # Act: about 3% of the spread is near 3e-6, and the chains never go there.
    with pytest.warns(ConvergenceWarning, match=r"0\.00% of them are below") as caught:
        result = hierarchical_normal_model([0, 9], [1, 1], 8000, spread_scale=3e-6)

    # Assert: without the warning, an interval of 95% would begin near 2 instead of 1e-5.
    assert len(caught) == 1
    assert "units of estimates" in str(caught[0].message)
    assert np.quantile(result.spread, 0.025) > 0.5


def test_a_result_beyond_double_precision_is_an_error() -> None:
    # Act & Assert
    with pytest.raises(OverflowError):
        hierarchical_normal_model([1.7e308, 1e308], [1e307, 1e308], 8000)


def test_an_overflow_is_an_error() -> None:
    # Act & Assert
    with pytest.raises(OverflowError, match="differences of estimates"):
        hierarchical_normal_model([-1.7e308, 1.7e308], [1, 1], 10)


@pytest.mark.slow
def test_random_data_agree_with_the_integration() -> None:
    # Arrange
    rng = np.random.default_rng(0)

    # Act & Assert
    for seed in range(10):
        size = (2, 3, 10, 300)[seed % 4]
        s = 10 ** rng.uniform(-1, 1, size)
        y = rng.normal(0, 2, size) + s * rng.standard_normal(size)
        assert_quantiles(hierarchical_normal_model(y, s, 8000, seed=seed), y, s, groups=3)
