"""Contract and reference tests of the stable distribution and its two backends.

The reference values invert the characteristic function with mpmath on the real axis, or use
the series in powers of the point far in the tail. The other references are exact values.
"""

import math
import pickle
import sys
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest

from axilentra import vectorization_checks as checks
from axilentra._dispatch import resolve_backend
from axilentra.errors import (
    BackendUnavailableError,
    ConvergenceError,
    UnknownBackendError,
    UnsupportedCapabilityError,
)
from axilentra.probability import (
    _stable_distribution_numpy,
    distribution_cumulative,
    distribution_density,
    distribution_quantile,
    stable_distribution,
)
from axilentra.probability._stable_distribution_tools import find_end, find_tangent
from axilentra.registry import get_method

pytestmark = pytest.mark.consistency

# Stability, skew, point, density, and cumulative probability in the form S0.
REFERENCES = [
    (1.5, 0.5, -4, 0.0067358872182152594, 0.014342274772347708),
    (1.5, 0.5, 0.003, 0.28422845246861495, 0.46303932891927502),
    (1.5, 0.5, 2, 0.095831732574472521, 0.8555351963787721),
    (1.003, 0.5, -2, 0.041027488705579696, 0.074886627198288429),
    (1.003, 0.5, 1, 0.16022424010998176, 0.66386309477031315),
    (1, 0.75, -3, 0.0085297300213395914, 0.023902095085150668),
    (1, 0.75, 0, 0.2760740985573203, 0.40224945570475492),
    (1, 0.75, 2.5, 0.067442172462057967, 0.78042180676260006),
    (0.75, -0.5, -3, 0.042385983429199123, 0.21384979226981313),
    (0.75, -0.5, 1, 0.12080979364309626, 0.85261665815129016),
    (1.875, -1, -3, 0.037779170070257865, 0.038798870028685211),
    (1.875, -1, 0.5, 0.26561664107685491, 0.66087875858654038),
    (1.25, 1, -2, 0.036909443282665706, 0.0097237660061004761),
    (1.25, 1, 3, 0.058147668150619796, 0.84027746497160483),
    (0.625, 1, 0, 0.24721300626972088, 0.32784493091400885),
    (0.625, 1, 4, 0.035875945735007722, 0.70633828891064973),
    (1.5, 0, -400, 9.3539408496488302e-8, 2.4938866969293712e-5),
    (0.75, 0, -1e6, 8.5467879724534906e-12, 1.1395817033629463e-5),
    (1.25, 0, -1e5, 1.8736861393205532e-12, 1.498948438369414e-7),
]
# Stability, skew, point, density, and probability above the point in the form S0.
LIGHT_TAILS = [
    (1, -1, 2.75, 5.9656407368532868e-8, 2.1005010276560836e-9),
    (1.5, -1, 5.5, 9.9352563958355791e-10, 1.0338398362283365e-10),
    (1.875, -1, 6, 5.0901282105053058e-6, 1.2737818902441562e-6),
    (1.5, -1, 8, 2.8200669645372426e-24, 1.5525688732857318e-25),
    # A light tail on the side of the skew, beside the limit between both calculations.
    (1.452194849850296, 0.3, 2.576375982958534, 0.055069370659590005, 0.092994630918948835),
]


@pytest.fixture(params=["numpy", "scipy"])
def backend(request: pytest.FixtureRequest) -> str:
    if request.param == "scipy":
        pytest.importorskip("scipy")
    return request.param


# Results of the default backend.


@pytest.mark.parametrize(("stability", "skew", "x", "density", "cumulative"), REFERENCES)
def test_results_match_the_characteristic_function(
    stability: float, skew: float, x: float, density: float, cumulative: float
) -> None:
    # Arrange
    distribution = stable_distribution(stability, skew, parameterization="S0")
    mirrored = stable_distribution(stability, -skew, parameterization="S0")

    # Act & Assert
    assert distribution_density(distribution, x) == pytest.approx(density, rel=1e-13)
    assert distribution_density(mirrored, -x) == pytest.approx(density, rel=1e-13)
    assert distribution_cumulative(distribution, x) == pytest.approx(cumulative, rel=1e-13)
    assert distribution_cumulative(mirrored, -x) == pytest.approx(1 - cumulative, rel=1e-13)
    assert distribution_quantile(distribution, cumulative) == pytest.approx(x, rel=1e-12, abs=1e-15)


@pytest.mark.parametrize(("stability", "skew", "x", "density", "tail"), LIGHT_TAILS)
def test_light_tail_has_a_small_relative_error(
    stability: float, skew: float, x: float, density: float, tail: float
) -> None:
    # Arrange
    mirrored = stable_distribution(stability, -skew, parameterization="S0")

    # Act & Assert
    assert distribution_density(mirrored, -x) == pytest.approx(density, rel=1e-12)
    assert distribution_cumulative(mirrored, -x) == pytest.approx(tail, rel=1e-12)
    assert distribution_quantile(mirrored, tail) == pytest.approx(-x, rel=1e-12)


@pytest.mark.parametrize("stability", [0.1, 0.10949277805899049, 0.12, 0.2, 0.4])
def test_values_close_to_the_end_match_another_formula(stability: float) -> None:
    # Arrange: this integral for positive stable variables (Kanter, 1975) has no oscillations.
    # The distance from the end needs the same rounding of the end as in the package.
    end = find_end(stability, 1)
    points = end + np.geomspace(1e-16, 10, 200)
    distances = (points - end)[points > end]
    nodes, weights = np.polynomial.legendre.leggauss(300)
    angles, weights = (nodes + 1) * math.pi / 2, weights / 2
    power = stability / (1 - stability)
    factors = (
        (np.sin(stability * angles) / np.sin(angles)) ** (1 / (1 - stability))
        * np.sin((1 - stability) * angles)
        / np.sin(stability * angles)
    )
    scaled = distances * math.cos(math.pi / 2 * stability) ** (1 / stability)
    exponents = scaled[:, None] ** -power * factors
    cumulative = np.exp(-exponents) @ weights
    density = power / distances * ((exponents * np.exp(-exponents)) @ weights)
    distribution = stable_distribution(stability, 1, parameterization="S0")

    # Act
    results = [
        evaluate(distribution, points[points > end])
        for evaluate in (distribution_cumulative, distribution_density)
    ]

    # Assert
    for result, expected in zip(results, (cumulative, density), strict=True):
        ordinary = expected > 1e-250
        assert ordinary.sum() > 50
        np.testing.assert_allclose(result[ordinary], expected[ordinary], rtol=1e-10)
        assert (result[~ordinary] < 1e-240).all()


@pytest.mark.parametrize("skew", [0.5, 0.9999, 0.999999, -0.9999])
@pytest.mark.parametrize("stability", [0.1, 0.103, 0.109, 0.3, 0.7])
def test_values_beside_the_location_of_the_form_s1(stability: float, skew: float) -> None:
    # Arrange: the probability up to this location has an exact formula.
    tangent = math.tan(math.pi / 2 * stability)
    exact = 0.5 - math.atan(skew * tangent) / (math.pi * stability)
    neighbors = [-skew * find_tangent(stability)]
    for direction in (-math.inf, math.inf):
        point = neighbors[0]
        for _ in range(3):
            point = math.nextafter(point, direction)
            neighbors.append(point)
    distribution = stable_distribution(stability, skew, parameterization="S0")

    # Act
    result = distribution_cumulative(distribution, sorted(neighbors))

    # Assert: no number between the neighbors may be far away.
    assert result[3] == pytest.approx(exact, rel=1e-9)
    assert (np.diff(result) >= -1e-13).all()
    assert (np.abs(result - exact) < 0.1).all()


def test_exact_values(backend: str) -> None:
    # Arrange
    cases = [
        (1.5, 1, 0, 2 / 3, math.gamma(5 / 3) * math.sqrt(3) / (2 * math.pi * 2 ** (1 / 3))),
        (1, 0, 1, 3 / 4, 1 / (2 * math.pi)),
        (0.5, 1, 2, math.erfc(1 / 2), math.exp(-1 / 4) / (4 * math.sqrt(math.pi))),
        (2, 0, 1, math.erfc(-1 / 2) / 2, math.exp(-1 / 4) / (2 * math.sqrt(math.pi))),
        (0.5, 0, 0, 1 / 2, 2 / math.pi),
    ]

    # Act & Assert
    for stability, skew, x, probability, density in cases:
        distribution = stable_distribution(stability, skew, backend=backend)
        assert distribution_cumulative(distribution, x) == pytest.approx(probability, rel=1e-12)
        assert distribution_density(distribution, x) == pytest.approx(density, rel=1e-12)
        if x == 0 and backend == "scipy":
            continue  # SciPy rounds points beside the center, so its quantile is less accurate.
        quantile = distribution_quantile(distribution, probability)
        assert quantile == pytest.approx(x, rel=1e-9, abs=1e-9)


def test_stability_2_is_a_normal_distribution() -> None:
    # Arrange
    x = np.concatenate([-np.logspace(-6, 1.7, 40), [0], np.logspace(-6, 1.7, 40)])
    probability = np.array([math.erfc(-value / 2) / 2 for value in x])

    # Act & Assert
    for skew in (-1, 0, 0.5, 1):
        distribution = stable_distribution(2, skew)
        cumulative = distribution_cumulative(distribution, x)
        np.testing.assert_allclose(cumulative, probability, rtol=1e-12, atol=1e-300)
        density = distribution_density(distribution, x)
        exact = np.exp(-(x**2) / 4) / math.sqrt(4 * math.pi)
        np.testing.assert_allclose(density, exact, rtol=1e-12, atol=1e-300)
        quantiles = distribution_quantile(distribution, [1e-20, 0.3, 0.5])
        np.testing.assert_allclose(quantiles, [-13.0989270, -0.7416143, 0], rtol=1e-6, atol=1e-9)


def test_density_is_the_derivative_of_the_cumulative_probability() -> None:
    # Arrange: Gauss's rule with 16 nodes for each of 60 ranges
    nodes, weights = np.polynomial.legendre.leggauss(16)
    ends = np.linspace(-15, 15, 61)
    x = ends[:-1, None] + (nodes + 1) / 4

    # Act & Assert
    for stability, skew in ((0.8, 0.95), (0.9999, -0.5), (1, 1), (1.05, -1), (1.7, 0.3)):
        distribution = stable_distribution(stability, skew, parameterization="S0")
        areas = distribution_density(distribution, x) @ weights / 4
        increases = np.diff(distribution_cumulative(distribution, ends))
        np.testing.assert_allclose(areas, increases, rtol=0, atol=1e-6)
        assert (increases >= 0).all()


def test_result_changes_smoothly_at_the_stability_1() -> None:
    # Arrange
    x = np.array([-50, -2, 0, 0.5, 30])
    exact = distribution_cumulative(stable_distribution(1, 0.5), x)

    # Act & Assert
    for difference in (1e-12, -1e-12, 1e-9, -1e-9):
        near = stable_distribution(1 + difference, 0.5, parameterization="S0")
        np.testing.assert_allclose(distribution_cumulative(near, x), exact, rtol=1e-7)


def test_quantiles_of_rare_values() -> None:
    # Arrange
    p = np.array([1e-60, 1e-20, 1e-9, 1e-4, 0.4999, 0.5, 0.6, 1 - 1e-9])

    # Act & Assert
    for stability, skew in ((0.3, 0.5), (1, 0.3), (1.5, 0), (1.5, 1), (1.99, -0.9)):
        distribution = stable_distribution(stability, skew, parameterization="S0")
        quantiles = distribution_quantile(distribution, p)
        assert (np.diff(quantiles) > 0).all()
        np.testing.assert_allclose(distribution_cumulative(distribution, quantiles), p, rtol=1e-6)
    symmetric = distribution_quantile(stable_distribution(1.5, 0), [1e-4, 1e-5])
    np.testing.assert_allclose(symmetric, [-158.54464, -735.54606], rtol=1e-7)
    with pytest.raises(OverflowError, match="probability 1e-100"):
        distribution_quantile(stable_distribution(0.2, 0.9), [0.5, 1e-100])


# Contract of both backends.


def test_location_scale_and_parameterization(backend: str) -> None:
    # Arrange
    x, p = np.array([-3.0, -0.4, 0.3, 2.0]), np.array([0.05, 0.3, 0.9])
    location, scale = 2.0, 3.0

    # Act & Assert
    for stability, skew in ((1.5, 0.5), (0.8, -0.5), (1, 0.5), (2, 0.5)):
        standard = stable_distribution(stability, skew, parameterization="S0", backend=backend)
        if stability == 1:
            shift = skew * scale * 2 / math.pi * math.log(scale)
        else:
            shift = skew * scale * math.tan(math.pi * stability / 2)
        for name, center in (("S0", location), ("S1", location + shift)):
            distribution = stable_distribution(
                stability,
                skew,
                location=location,
                scale=scale,
                parameterization=name,
                backend=backend,
            )
            points = center + scale * x
            np.testing.assert_allclose(
                distribution_cumulative(distribution, points),
                distribution_cumulative(standard, x),
                rtol=1e-10,
            )
            np.testing.assert_allclose(
                distribution_density(distribution, points) * scale,
                distribution_density(standard, x),
                rtol=1e-10,
            )
            np.testing.assert_allclose(
                distribution_quantile(distribution, p),
                center + scale * distribution_quantile(standard, p),
                rtol=1e-9,
            )


def test_mean_is_the_location_in_the_form_s1() -> None:
    # Arrange: beyond the grid, the tails follow a power law.
    u = (np.arange(-4000, 4000) + 0.5) / 200
    x, width = 5 + np.sinh(u), np.cosh(u) / 200

    # Act
    density = distribution_density(stable_distribution(1.9, 0.5, location=5), x)

    # Assert
    assert density * width @ (x - 5) == pytest.approx(0, abs=1e-6)


def test_ends_of_one_sided_distributions(backend: str) -> None:
    # Arrange
    tangent = math.tan(math.pi * 0.35)

    # Act & Assert
    for name, end in (("S1", 2.0), ("S0", 2 - 3 * tangent)):
        options: dict[str, Any] = {"location": 2, "scale": 3, "backend": backend}
        options["parameterization"] = name
        right = stable_distribution(0.7, 1, **options)
        assert distribution_quantile(right, 0) == pytest.approx(end, rel=1e-14)
        assert distribution_quantile(right, 1) == math.inf
        assert distribution_cumulative(right, [end - 1, end - 1e9]).tolist() == [0, 0]
        assert distribution_density(right, [end - 1, end - 1e9]).tolist() == [0, 0]
        assert 0 < distribution_cumulative(right, end + 1) < 1
        options["location"] = -2
        left = stable_distribution(0.7, -1, **options)
        assert distribution_quantile(left, 0) == -math.inf
        assert distribution_quantile(left, 1) == pytest.approx(-end, rel=1e-14)
        assert distribution_cumulative(left, [-end + 1, -end + 1e9]).tolist() == [1, 1]
        assert distribution_density(left, [-end + 1, -end + 1e9]).tolist() == [0, 0]


def test_shapes_and_special_points(backend: str) -> None:
    # Arrange
    distribution = stable_distribution(1.5, 0.5, backend=backend)
    points = [[-math.inf, 0.5, math.nan], [0.25, math.inf, 1]]
    probabilities = [[0, 0.5, math.nan], [0.25, 1, 0.125]]

    # Act & Assert
    for evaluate, values, ends in (
        (distribution_density, points, (0, 0)),
        (distribution_cumulative, points, (0, 1)),
        (distribution_quantile, probabilities, (-math.inf, math.inf)),
    ):
        result = evaluate(distribution, values)
        assert (result[0, 0], result[1, 1]) == ends
        assert np.isnan(result).tolist() == np.isnan(values).tolist()
        single = [[evaluate(distribution, value) for value in row] for row in values]
        np.testing.assert_allclose(result, single, rtol=1e-12)
        assert evaluate(distribution, np.empty((0, 4))).shape == (0, 4)


def test_result_of_a_point_does_not_depend_on_the_others() -> None:
    # Arrange: more points than one block
    distribution = stable_distribution(1.2, 0.7)
    x = np.sinh(np.linspace(-20, 20, 5000))

    # Act
    together = distribution_cumulative(distribution, x)

    # Assert
    np.testing.assert_allclose(
        distribution_cumulative(distribution, x[::7]), together[::7], rtol=1e-13
    )
    assert (np.diff(together) >= 0).all()


def test_backends_agree_where_scipy_is_accurate() -> None:
    # Arrange
    pytest.importorskip("scipy")
    p = np.array([0.01, 0.1, 0.3, 0.8, 0.99])
    shapes = [(stability, skew) for stability in (1.15, 1.5, 1.95) for skew in (-0.9, 0.2, 0.6)]
    shapes += [(0.5, 0), (0.8, 0), (1.1, 0)]

    # Act & Assert
    for shape in shapes:
        own, other = (stable_distribution(*shape, backend=name) for name in ("numpy", "scipy"))
        x = distribution_quantile(own, p)
        x = x[np.abs(x) > 0.02]
        for evaluate in (distribution_density, distribution_cumulative):
            np.testing.assert_allclose(evaluate(own, x), evaluate(other, x), rtol=0, atol=1e-10)
        quantiles = distribution_quantile(other, p[1:4])
        expected = distribution_quantile(own, p[1:4])
        np.testing.assert_allclose(quantiles, expected, rtol=1e-8, atol=1e-10)


# Parameters and backends.


@pytest.mark.parametrize(
    ("arguments", "options", "message"),
    [
        ((0, 0), {}, "stability"),
        ((-1, 0), {}, "stability"),
        ((2.1, 0), {}, "at most 2, not 2.1"),
        ((math.nan, 0), {}, "stability"),
        ((1.5, 1.1), {}, "from -1 to 1, not 1.1"),
        ((1.5, -1.1), {}, "from -1 to 1"),
        ((1.5, math.nan), {}, "skew"),
        ((1.5, 0), {"scale": 0}, "scale"),
        ((1.5, 0), {"location": math.inf}, "location"),
        ((1.5, 0), {"parameterization": "S2"}, "'S0' or 'S1', not 'S2'"),
    ],
)
def test_invalid_parameters_raise(arguments: Any, options: Any, message: str) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=message) as captured:
        stable_distribution(*arguments, **options)
    assert not isinstance(captured.value, UnsupportedCapabilityError)


def test_unsupported_types_raise() -> None:
    # Act & Assert
    for value in ("1", True, None, [1], 1j):
        with pytest.raises(TypeError, match="stability must be a real number"):
            stable_distribution(value, 0)
        with pytest.raises(TypeError, match="skew must be a real number"):
            stable_distribution(1.5, value)
    with pytest.raises(TypeError, match="parameterization must be a string"):
        stable_distribution(1.5, 0, parameterization=1)
    with pytest.raises(UnknownBackendError, match="'numpy', 'scipy'"):
        stable_distribution(1.5, 0, backend="missing")


def test_stabilities_beyond_the_checked_range_raise(backend: str) -> None:
    # Act & Assert
    with pytest.raises(UnsupportedCapabilityError, match="at least 0.1"):
        stable_distribution(0.05, 0, backend=backend)
    for stability in (0.994, 1.006, 1.004, 1 - 1e-12):
        if backend == "scipy":
            with pytest.raises(UnsupportedCapabilityError, match="from 1 by less than 0.007"):
                stable_distribution(stability, 0, backend=backend)
        else:
            distribution = stable_distribution(stability, 0, backend=backend)
            assert distribution_cumulative(distribution, 0) == pytest.approx(0.5, rel=1e-13)


def test_one_method_covers_both_catalog_entries() -> None:
    # Act
    method = get_method("probability.stable_distribution")

    # Assert
    assert method.catalog_ids == ("C0014", "C0581")
    assert method.default_backend == "numpy"
    assert [entry.supports_vectorization for entry in method.backends] == [True, False]


def test_distribution_remembers_its_backend(backend: str) -> None:
    # Arrange
    distribution = stable_distribution(1.5, 0.5, scale=2, backend=backend)

    # Act & Assert
    assert repr(distribution) == (
        "stable_distribution(stability=1.5, skew=0.5, location=0.0, scale=2.0, "
        f"parameterization='S1', backend='{backend}')"
    )
    assert pickle.loads(pickle.dumps(distribution)) == distribution
    assert (distribution == stable_distribution(1.5, 0.5, scale=2)) is (backend == "numpy")


def test_default_backend_works_without_scipy(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    monkeypatch.setitem(sys.modules, "scipy", None)
    monkeypatch.delitem(
        sys.modules, "axilentra.probability._stable_distribution_scipy", raising=False
    )

    # Act & Assert
    assert distribution_cumulative(stable_distribution(1.5, 0), 0) == pytest.approx(0.5)
    with pytest.raises(BackendUnavailableError, match=r"axilentra\[scipy\]"):
        stable_distribution(1.5, 0, backend="scipy")


def test_settings_of_scipy_are_not_used_and_not_changed(
    backend: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    stats = pytest.importorskip("scipy.stats")
    distribution = stable_distribution(1.5, 0.5, backend=backend)
    expected = [distribution_cumulative(distribution, 1), distribution_quantile(distribution, 0.3)]

    # Act & Assert
    for name in ("S0", "S1"):
        monkeypatch.setattr(stats.levy_stable, "parameterization", name)
        results = [
            distribution_cumulative(distribution, 1),
            distribution_quantile(distribution, 0.3),
        ]
        assert results == expected
        assert stats.levy_stable.parameterization == name


# Failures.


def raise_error(values: Any) -> Any:
    """Fail like SciPy for an integral."""
    raise ValueError("f(a) and f(b) must have different signs")


@pytest.mark.parametrize(
    ("functions", "evaluate", "message"),
    [
        ({"pdf": raise_error}, distribution_density, "SciPy failed for the stability 1.5"),
        ({"pdf": lambda x: x * np.nan}, distribution_density, "no finite number"),
        ({"cdf": lambda x: x * 0}, distribution_cumulative, "lost the probability of the tail"),
        ({"cdf": lambda x: x * 0 + 1}, distribution_cumulative, "lost the probability"),
        ({"ppf": lambda p: p * np.inf}, distribution_quantile, "no finite number"),
        ({"ppf": lambda p: p * 0 + 1}, distribution_quantile, "no quantile for the prob.* 0.25"),
        (
            {"ppf": lambda p: p * 0, "cdf": lambda x: x * 0 + 0.25, "pdf": lambda x: x * 0 + 0.5},
            distribution_quantile,
            "no quantile for the probability 0.25",
        ),
        # SciPy returns no number at a point that the caller did not name.
        (
            {"cdf": lambda x: x * 0 + 1e-20, "pdf": lambda x: np.where(x < -2, np.nan, 0.1)},
            distribution_cumulative,
            "tail at the point -2;",
        ),
        ({"cdf": lambda x: x * np.nan}, distribution_quantile, "the probability 0.25"),
        ({"pdf": lambda x: x * np.nan}, distribution_quantile, "the probability 0.25"),
    ],
)
def test_wrong_results_of_scipy_become_errors(
    monkeypatch: pytest.MonkeyPatch, functions: Any, evaluate: Any, message: str
) -> None:
    # Arrange
    stats = pytest.importorskip("scipy.stats")
    distribution = stable_distribution(1.5, 0, backend="scipy")
    cauchy = {"pdf": stats.cauchy.pdf, "cdf": stats.cauchy.cdf, "ppf": stats.cauchy.ppf}
    monkeypatch.setattr(
        stats, "levy_stable", lambda *shape: SimpleNamespace(**{**cauchy, **functions})
    )

    # Act & Assert
    with pytest.raises(ConvergenceError, match=message) as captured:
        evaluate(distribution, -2 if "point -2" in message else 0.25)
    assert "use the backend 'numpy'" in str(captured.value)


def test_error_of_scipy_names_the_point_of_the_caller() -> None:
    # Arrange
    pytest.importorskip("scipy")
    distribution = stable_distribution(1.5, 0.5, location=1000, scale=10, backend="scipy")

    # Act & Assert
    with pytest.raises(ConvergenceError, match="tail at the point -5000; use the backend"):
        distribution_cumulative(distribution, [990, -5000])


def test_small_rounding_errors_of_scipy_are_removed(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    stats = pytest.importorskip("scipy.stats")
    distribution = stable_distribution(1.5, 0, backend="scipy")
    functions = SimpleNamespace(pdf=lambda x: x * 0 - 1e-20, cdf=lambda x: x * 0 - 1e-14)
    monkeypatch.setattr(stats, "levy_stable", lambda *shape: functions)

    # Act & Assert
    assert distribution_cumulative(distribution, -1e6) == 0
    assert distribution_density(distribution, -1e6) == 0


def test_failures_of_the_own_algorithm_become_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    distribution = stable_distribution(1.5, 0)

    # Act & Assert
    with monkeypatch.context() as patch:
        patch.setattr(_stable_distribution_numpy, "_MOST_STEPS", 1)
        with pytest.raises(ConvergenceError, match="probability 0.3 did not converge"):
            distribution_quantile(distribution, [0.5, 0.3])
    with monkeypatch.context() as patch:
        patch.setattr(_stable_distribution_numpy, "_LARGEST_EXPONENT", -1e9)
        with pytest.raises(ConvergenceError, match="point 0.25 did not converge"):
            distribution_density(distribution, 0.25)
        with pytest.raises(ConvergenceError, match="probability 0.3 did not converge"):
            distribution_quantile(distribution, 0.3)
        moved = stable_distribution(1.5, 0.5, location=1000, scale=10)
        with pytest.raises(ConvergenceError, match="point -5000 did not converge"):
            distribution_density(moved, -5000)


def test_default_backend_is_vectorized() -> None:
    # Arrange
    parameters = stable_distribution(1.5, 0.5).parameters
    run = resolve_backend("probability.stable_distribution")

    # Act & Assert
    for quantity in ("density", "cumulative", "quantile"):

        def evaluate(values: Any, quantity: str = quantity) -> Any:
            return run(quantity, values, parameters)

        # Blocks of points and the steps of the search cause a few operations. A separate
        # calculation for each point would need several thousand.
        limit = 100 if quantity == "quantile" else 10
        result = checks.check_interpreter_scaling(
            evaluate,
            lambda n: (np.linspace(0.01, 0.99, n),),
            sizes=(64, 2048),
            max_ops_per_element=limit,
        )
        assert result.passed, result
