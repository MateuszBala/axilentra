"""Tests of the Bayesian methods that do not need PyMC. The others are in `tests/with_pymc`."""

from collections.abc import Callable
from importlib.util import find_spec
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray

from axilentra import vectorization_checks as checks
from axilentra.errors import (
    BackendUnavailableError,
    UnknownBackendError,
    UnsupportedCapabilityError,
)
from axilentra.probability import (
    _hierarchical_tools,
    gaussian_variational_inference,
    hierarchical_normal_model,
    no_u_turn_sampling,
)

pytest.importorskip("scipy.special")

from axilentra.probability._hierarchical_tools import (  # noqa: E402
    find_log_density,
    find_mismatch,
    find_scale,
)

pytestmark = pytest.mark.consistency

SCHOOLS = (
    np.array([28.0, 8, -3, 7, -1, 1, 18, 12]),
    np.array([15.0, 10, 16, 11, 9, 11, 10, 18]),
)
# A call of each method without a model, which stops before PyMC is needed.
CALLS: list[Callable[..., Any]] = [
    lambda **options: no_u_turn_sampling(None, 100, **options),  # type: ignore[arg-type]
    lambda **options: hierarchical_normal_model([1, 2], [1, 1], 10, **options),
    lambda **options: gaussian_variational_inference(None, **options),  # type: ignore[arg-type]
]


# --- scale of the prior ---


def test_scale_by_hand() -> None:
    # Act
    # Q = 4, and the variance between groups is 2 / (0.09 - 0.0033 / 0.09) = 37.5; the median is 5.
    found = find_scale(np.array([10.0, 20, 30]), np.array([5.0, 5, 10]))

    # Assert
    assert found == pytest.approx(62.5**0.5)


def test_scale_of_groups_without_visible_differences_is_the_median_error() -> None:
    # Act & Assert
    assert find_scale(*SCHOOLS) == pytest.approx(11)


@pytest.mark.parametrize("factor", [2.0**40, 1e150, 1e-150])
def test_scale_follows_the_units(factor: float) -> None:
    # Arrange
    y, s = SCHOOLS

    # Act & Assert
    assert find_scale(y * factor + 3 * factor, s * factor) == pytest.approx(11 * factor)


def test_one_useless_group_does_not_change_the_scale() -> None:
    # Act
    found = find_scale(np.array([10.0, 12, 11, 11]), np.array([1.0, 1, 1, 1000]))

    # Assert
    assert found == pytest.approx(1)


# --- exact distribution of the spread ---


def _exact_draws(
    y: NDArray[np.float64], s: NDArray[np.float64], scale: float, count: int, seed: int = 0
) -> NDArray[np.float64]:
    points = np.linspace(-30, 10, 40001)
    logs = find_log_density(points, y, s, scale)
    cumulative = np.cumsum(np.exp(logs - logs.max()))
    uniform = np.random.default_rng(seed).random(count)
    return np.asarray(np.exp(np.interp(uniform, cumulative / cumulative[-1], points)))


def test_density_of_two_groups_by_hand() -> None:
    # Arrange: for estimates 0 and d with equal errors s, and v = s^2 + t^2, the density is
    # prior * v^(-1/2) * exp(-d^2 / (4 v)).
    t, d, s, a = np.array([0.1, 1.0, 7.0]), 3.0, 1.0, 2.0
    variance = s**2 + t**2
    expected = np.log(t / (1 + (t / a) ** 2)) - np.log(variance) / 2 - d**2 / (4 * variance)

    # Act
    found = find_log_density(np.log(t), np.array([0, d]), np.full(2, s), a)

    # Assert
    np.testing.assert_allclose(found - found[0], expected - expected[0], rtol=1e-12)


def test_density_does_not_depend_on_the_blocks(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    points = np.linspace(-3, 3, 50)
    expected = find_log_density(points, *SCHOOLS, 11.0)
    monkeypatch.setattr(_hierarchical_tools, "_BLOCK", 20)

    # Act & Assert
    np.testing.assert_array_equal(find_log_density(points, *SCHOOLS, 11.0), expected)


@pytest.mark.parametrize("groups", [2, 8, 300, 1000])
def test_exact_draws_match_and_wrong_ones_do_not(groups: int) -> None:
    # Arrange
    y, s = np.random.default_rng(3).normal(0, 1.5, groups), np.ones(groups)
    spread = _exact_draws(y, s, 1.0, 8000)

    # Act
    good = find_mismatch(spread, y, s, 1.0)
    wrong = find_mismatch(spread * (1.5 if groups < 10 else 1.1), y, s, 1.0)

    # Assert
    assert good.difference < 0.025
    assert good.entropy * 8000 < 10
    assert wrong.difference > 0.1
    assert wrong.entropy * 400 > 10


@pytest.mark.parametrize("groups", [3, 10_000])
def test_evenly_placed_draws_match_almost_exactly(groups: int) -> None:
    # Arrange: quantiles of the exact distribution, which is very narrow for many groups.
    y, s = np.random.default_rng(0).normal(0, 1.5, groups), np.ones(groups)
    points = np.linspace(-0.3, 0.6, 6001) if groups > 10 else np.linspace(-20, 20, 40001)
    logs = find_log_density(points, y, s, 1.0)
    density = np.exp(logs - logs.max())
    density /= density.sum()
    cumulative = np.cumsum(density) - density / 2
    draws = np.exp(np.interp((np.arange(4000) + 0.5) / 4000, cumulative, points))

    # Act
    mismatch = find_mismatch(draws, y, s, 1.0)

    # Assert: without quantiles in the grid, 10,000 groups give 0.0013 and 4.2.
    assert mismatch.difference < 0.001
    assert mismatch.entropy * 4000 < 2.5


def test_missing_large_peak_is_found() -> None:
    # Arrange: two groups 9 errors apart, and a much too small scale. The distribution has one
    # peak near the scale and one near 6.
    y, s = np.array([0.0, 9]), np.ones(2)
    draws = _exact_draws(y, s, 1e-10, 8000)

    # Act & Assert
    assert np.mean(draws < 1e-3) > 0.9
    assert find_mismatch(draws, y, s, 1e-10).difference < 0.025
    assert find_mismatch(draws[draws > 1e-3], y, s, 1e-10).difference > 0.9


def test_missing_small_peak_is_found() -> None:
    # Arrange: with a larger scale, only about 3% of the distribution is near the scale.
    y, s, scale = np.array([0.0, 9]), np.ones(2), 3e-6
    draws = _exact_draws(y, s, scale, 2000)
    lower = np.mean(_exact_draws(y, s, scale, 400_000, seed=1) < 1e-3)
    assert 0.02 < lower < 0.04
    assert find_mismatch(draws, y, s, scale).entropy * 2000 < 10
    upper = draws[draws > 1e-3]

    # Act
    found = find_mismatch(upper, y, s, scale)

    # Assert: the difference alone could be a coincidence, and the relative entropy is not.
    assert found.difference < 2 / 2000**0.5
    assert found.entropy * 2000 > 10
    assert (found.share, found.place) == (0, pytest.approx(upper.min()))
    assert found.exact == pytest.approx(lower, abs=0.002)
    # Without any draw in a part with the probability q, the relative entropy is -log(1 - q).
    assert found.entropy == pytest.approx(-np.log1p(-found.exact))


@pytest.mark.parametrize("scale", [1e-100, 1e-20, 1e20, 1e100])
@pytest.mark.parametrize("error", [1e-90, 1e90])
def test_mismatch_of_extreme_numbers_is_finite(scale: float, error: float) -> None:
    # Act
    with np.errstate(all="raise", under="ignore"):
        found = find_mismatch(np.ones(100), np.array([0.0, 1, 2]), np.array([1, 1, error]), scale)

    # Assert
    assert 0 <= found.difference <= 1
    assert 0 <= found.entropy < 20


def test_source_is_vectorized() -> None:
    # Act
    result = checks.check_source_file(str(_hierarchical_tools.__file__))

    # Assert
    assert result.passed, result.details


# --- arguments ---


@pytest.mark.parametrize(
    ("estimates", "errors", "message"),
    [
        ([1, 2], [1, 1, 1], "estimates has 2 elements, but standard_errors has 3"),
        ([1], [1], "at least two groups"),
        ([], [], "at least two groups"),
        ([1, np.nan], [1, 1], "estimates must be finite"),
        ([1, 2], [1, np.inf], "standard_errors must be finite"),
        ([1, 2], [1, 0], "standard_errors must be positive"),
        ([1, 2], [1, -1], "standard_errors must be positive"),
        ([1, 2], [1e-60, 1e60], "1e100 times the smallest"),
    ],
)
def test_wrong_groups_are_rejected(
    estimates: list[float], errors: list[float], message: str
) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=message):
        hierarchical_normal_model(estimates, errors, 10)


def test_a_table_of_groups_is_rejected() -> None:
    # Act & Assert
    with pytest.raises(UnsupportedCapabilityError, match="standard_errors must have one dimension"):
        hierarchical_normal_model([1, 2], [[1, 1]], 10)


@pytest.mark.parametrize("values", [["a", "b"], [1j, 2], np.ma.array([1.0, 2])])
def test_groups_of_an_unsupported_type_are_rejected(values: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError):
        hierarchical_normal_model(values, [1, 1], 10)


@pytest.mark.parametrize("scale", [0, -1, np.nan, np.inf])
def test_spread_scale_outside_the_limits_is_rejected(scale: float) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="spread_scale must be finite and above 0"):
        hierarchical_normal_model([1, 2], [1, 1], 10, spread_scale=scale)


@pytest.mark.parametrize("scale", [True, "1", [1.0]])
def test_spread_scale_of_an_unsupported_type_is_rejected(scale: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="spread_scale"):
        hierarchical_normal_model([1, 2], [1, 1], 10, spread_scale=scale)


@pytest.mark.parametrize(
    "options",
    [
        {"draws": 99},
        {"warmup": 0},
        {"chains": 1},
        {"target_accept": 1},
        {"target_accept": 0},
        {"seed": -1},
    ],
)
def test_options_of_the_sampler_outside_the_limits_are_rejected(options: dict[str, Any]) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=next(iter(options))):
        no_u_turn_sampling(None, **{"draws": 100} | options)  # type: ignore[arg-type]


@pytest.mark.parametrize("options", [{"draws": 0}, {"seed": -1}])
def test_options_of_the_hierarchical_model_outside_the_limits_are_rejected(
    options: dict[str, Any],
) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=next(iter(options))):
        hierarchical_normal_model([1, 2], [1, 1], **{"draws": 10} | options)


@pytest.mark.parametrize("options", [{"iterations": 999}, {"draws": 0}, {"seed": -1}])
def test_options_of_the_approximation_outside_the_limits_are_rejected(
    options: dict[str, Any],
) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=next(iter(options))):
        gaussian_variational_inference(None, **options)  # type: ignore[arg-type]


@pytest.mark.parametrize("call", CALLS)
def test_a_seed_that_is_not_an_integer_is_rejected(call: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="seed must be an integer"):
        call(seed=1.0)


@pytest.mark.parametrize("call", CALLS)
def test_an_unknown_backend_is_rejected(call: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(UnknownBackendError, match="'pymc'"):
        call(backend="numpy")


@pytest.mark.skipif(find_spec("pymc") is not None, reason="PyMC is installed")
@pytest.mark.parametrize("call", CALLS)
def test_the_missing_extra_is_named(call: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(BackendUnavailableError, match=r"axilentra\[pymc\]"):
        call()
