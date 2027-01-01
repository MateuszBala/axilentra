"""Contract and reference tests of the distributions and of the functions that evaluate them.

The reference values are integrals of the published densities, calculated with mpmath and at
least 15 digits. The other references are exact values and relations between distributions.
"""

import copy
import inspect
import math
import pickle
import sys
import threading
import warnings
from collections.abc import Callable
from typing import Any

import numpy as np
import pytest

from axilentra import vectorization_checks as checks
from axilentra._dispatch import resolve_backend
from axilentra.errors import (
    BackendUnavailableError,
    ConvergenceError,
    UnknownBackendError,
    UnknownMethodError,
    UnsupportedCapabilityError,
)
from axilentra.probability import (
    distribution_cumulative,
    distribution_density,
    distribution_quantile,
    generalized_error_distribution,
    generalized_hyperbolic_distribution,
    johnson_su_distribution,
    normal_inverse_gaussian_distribution,
    skewed_student_t_distribution,
    student_t_distribution,
)
from axilentra.registry import get_method
from axilentra.results import Distribution

pytest.importorskip("scipy")
pytestmark = pytest.mark.consistency

LN2 = math.log(2)
SQRT2 = math.sqrt(2)

# A point, its density, and the probability on the side of the point with less probability.
REFERENCES: list[tuple[Callable[..., Distribution], tuple[float, ...], list[Any]]] = [
    (
        student_t_distribution,
        (0.5,),
        [
            (-20.0, 0.00179109406523631, 0.071697480514230315),
            (-1.5, 0.075088039409177247, 0.25395089532405422),
            (0.25, 0.24687572597970286, 0.43455988484242546),
            (4.0, 0.01958652210453977, 0.15961004149433577),
        ],
    ),
    (
        student_t_distribution,
        (3.5,),
        [
            (-20.0, 8.5365466157572607e-6, 4.912908243274008e-5),
            (-1.5, 0.1216683248245423, 0.10890909350767262),
            (0.25, 0.3572577961514002, 0.40828039974753794),
            (4.0, 0.0077956494814780407, 0.010460308182701862),
        ],
    ),
    (
        student_t_distribution,
        (50,),
        [
            (-6.0, 3.9152846521362909e-7, 1.0944697425399964e-7),
            (-1.5, 0.12920321834422048, 0.06995141242921354),
            (0.25, 0.38450699615429853, 0.40180584263576756),
            (4.0, 0.0003342746881804939, 0.0001045951231820168),
        ],
    ),
    (
        skewed_student_t_distribution,
        (
            2.5,
            0.5,
        ),
        [
            (-5.0, 6.5329801473460499e-5, 0.00011937360778697734),
            (-0.5, 0.92265081704420037, 0.19871723888291268),
            (0.25, 0.41596144229446182, 0.23568991039843599),
            (8.0, 0.00034740422858046654, 0.0011835908684113348),
        ],
    ),
    (
        skewed_student_t_distribution,
        (
            8,
            -0.375,
        ),
        [
            (-5.0, 0.00094799329155707907, 0.00085193733564871007),
            (-0.5, 0.29653554542245682, 0.26400283984006074),
            (0.25, 0.44897697351980258, 0.45039799612530264),
            (3.0, 0.0011494903337871812, 0.00046221770093431358),
        ],
    ),
    (
        generalized_error_distribution,
        (0.75,),
        [
            (-20.0, 3.2800929606862983e-5, 9.5549462636303264e-5),
            (-1.5, 0.10827937171252443, 0.18902507629882656),
            (0.25, 0.2948787565514483, 0.41382186124459651),
            (4.0, 0.024821011762949898, 0.051444366163072062),
        ],
    ),
    (
        generalized_error_distribution,
        (1.25,),
        [
            (-6.0, 4.4832789037786833e-5, 2.2479675245797217e-5),
            (-1.5, 0.10207104513791551, 0.068029485160281164),
            (0.25, 0.44985048681749655, 0.37576152166495712),
            (4.0, 0.0018754295412348926, 0.0010293018695436488),
        ],
    ),
    (
        generalized_error_distribution,
        (8,),
        [
            (-1.25, 0.0013691180932574236, 3.177688344980732e-5),
            (-0.5, 0.52886068011416039, 0.23464980913242219),
            (0.25, 0.53092248099557658, 0.36726757946392405),
            (1.0, 0.19531844591423669, 0.01540979717473961),
        ],
    ),
    (
        johnson_su_distribution,
        (
            0.75,
            1.5,
        ),
        [
            (-20.0, 3.1998045045982701e-7, 8.5811002175274881e-7),
            (-1.5, 0.19285168782162641, 0.1486722693480614),
            (0.25, 0.3096445937325612, 0.13110143533875203),
            (4.0, 7.4539605946082828e-5, 4.9696519914887974e-5),
        ],
    ),
    (
        johnson_su_distribution,
        (
            -2,
            0.625,
        ),
        [
            (-5.0, 0.00012935541687623842, 0.00028524043567330265),
            (-0.5, 0.015807729915128339, 0.010702674065973677),
            (0.25, 0.044074131079326912, 0.03249452288882078),
            (500.0, 3.4018625218016037e-5, 0.010242400128937903),
        ],
    ),
    (
        generalized_hyperbolic_distribution,
        (
            1,
            5,
            3,
        ),
        [
            (-2.0, 1.1076354681948757e-6, 1.4722527825883717e-7),
            (-0.5, 0.026699429526679872, 0.004666084310179307),
            (0.75, 0.58687517190917633, 0.38996090526702944),
            (5.0, 0.00088666732350607114, 0.00046224099811027732),
        ],
    ),
    (
        generalized_hyperbolic_distribution,
        (
            -2.5,
            0.125,
            -0.0625,
        ),
        [
            (-20.0, 2.4083461598018797e-8, 9.5622529242010336e-8),
            (-0.5, 0.44817560862119293, 0.16565879998804781),
            (0.25, 0.69661460888473163, 0.28839930836631474),
            (6.0, 1.0758176179355094e-5, 1.1675062459229528e-5),
        ],
    ),
    (
        generalized_hyperbolic_distribution,
        (
            3,
            20,
            -15,
        ),
        [
            (-6.0, 1.1518326444209473e-7, 2.5965397187625118e-8),
            (-1.5, 0.77742156970172274, 0.42889274392364216),
            (-1.0, 0.64153149370545641, 0.17763656902379781),
            (0.5, 2.6047833748078471e-8, 1.0979366457882137e-9),
        ],
    ),
    (
        generalized_hyperbolic_distribution,
        (
            0.5,
            800,
            0,
        ),
        [
            (-0.25, 2.25417823758018e-10, 1.1398264628532951e-12),
            (-0.0625, 2.3661395089951394, 0.038645125553419642),
            (0.03125, 7.6326687417508275, 0.18844591477611446),
            (0.125, 0.022227200480252539, 0.0002092552078766626),
        ],
    ),
    (
        normal_inverse_gaussian_distribution,
        (
            0.5,
            0.25,
        ),
        [
            (-8.0, 4.9625963792696126e-5, 5.399053433494765e-5),
            (-0.5, 0.27748517878361061, 0.20121397783380127),
            (0.25, 0.40375159475647662, 0.47940009000609197),
            (30.0, 1.4862403631269033e-6, 5.0268387771210273e-6),
        ],
    ),
    (
        normal_inverse_gaussian_distribution,
        (
            50,
            -30,
        ),
        [
            (-2.0, 6.3309191829409718e-6, 4.0647958471155464e-7),
            (-1.0, 0.82844959908419748, 0.10614862708949638),
            (-0.5, 0.97498322882546904, 0.095802625972838624),
            (0.0, 0.00012902546750030387, 4.088585487524872e-6),
        ],
    ),
]
# Usual shape parameters of each distribution.
SHAPES: dict[Callable[..., Distribution], tuple[float, ...]] = {
    student_t_distribution: (4,),
    skewed_student_t_distribution: (5, -0.3),
    generalized_error_distribution: (1.3,),
    johnson_su_distribution: (0.7, 1.5),
    generalized_hyperbolic_distribution: (1, 5, 3),
    normal_inverse_gaussian_distribution: (2, -1),
}
EVALUATIONS = (distribution_density, distribution_cumulative, distribution_quantile)


@pytest.fixture(params=SHAPES, ids=lambda create: create.__name__)
def create(request: pytest.FixtureRequest) -> Callable[..., Distribution]:
    return request.param


def mirror(distribution: Distribution) -> Distribution:
    """Return the distribution of the values with the opposite sign."""
    items = tuple(
        (name, -value if name in ("skew", "location") else value)
        for name, value in distribution.items
    )
    return Distribution(distribution.name, items, distribution.backend)


def normal_probability(x: Any) -> Any:
    """Return the cumulative probability of the standard normal distribution."""
    return np.vectorize(lambda value: math.erfc(-value / SQRT2) / 2)(x)


# Results.


@pytest.mark.parametrize(
    ("create", "shape", "points"), REFERENCES, ids=lambda v: getattr(v, "__name__", None)
)
def test_results_match_integrals_of_the_density(
    create: Callable[..., Distribution], shape: tuple[float, ...], points: Any
) -> None:
    # Arrange
    x, density, tail = np.array(points).T
    distribution = create(*shape)

    # Act
    left = distribution_cumulative(distribution, x)
    right = distribution_cumulative(mirror(distribution), -x)

    # Assert
    np.testing.assert_allclose(distribution_density(distribution, x), density, rtol=1e-11)
    np.testing.assert_allclose(np.minimum(left, right), tail, rtol=1e-9)
    np.testing.assert_allclose(left + right, 1, rtol=1e-14)
    quantiles = np.where(
        left < 0.5,
        distribution_quantile(distribution, np.minimum(left, 0.5)),
        -distribution_quantile(mirror(distribution), np.minimum(right, 0.5)),
    )
    np.testing.assert_allclose(quantiles, x, rtol=1e-9)


@pytest.mark.parametrize(
    ("distribution", "x", "density", "probability"),
    [
        (student_t_distribution(2), 1 / 2, 8 / 27, 2 / 3),
        (student_t_distribution(4), 3 / 2, 384 / 3125, 112 / 125),
        (skewed_student_t_distribution(4, 0.75), -0.6 * SQRT2, 15 * SQRT2 / 32, 1 / 8),
        (skewed_student_t_distribution(4, 0.75), 0.45 * SQRT2, 96 * SQRT2 / 625, 409 / 500),
        (generalized_error_distribution(1), LN2, 1 / 4, 3 / 4),
        (generalized_error_distribution(0.5), -1, 1 / (4 * math.e), 1 / math.e),
        (
            johnson_su_distribution(0, 1),
            3 / 4,
            0.8 * math.exp(-(LN2**2) / 2) / math.sqrt(2 * math.pi),
            normal_probability(LN2),
        ),
    ],
)
def test_exact_values(
    distribution: Distribution, x: float, density: float, probability: float
) -> None:
    # Act & Assert
    assert distribution_density(distribution, x) == pytest.approx(density, rel=1e-13)
    assert distribution_cumulative(distribution, x) == pytest.approx(probability, rel=1e-13)
    assert distribution_quantile(distribution, probability) == pytest.approx(x, rel=1e-13)


def test_related_distributions() -> None:
    # Arrange
    x = np.linspace(-6, 6, 25)
    root = math.sqrt
    pairs = [
        (skewed_student_t_distribution(5, 0), student_t_distribution(5, scale=root(3 / 5)), 1e-14),
        (
            normal_inverse_gaussian_distribution(1.5, 0.7),
            generalized_hyperbolic_distribution(-0.5, 1.5, 0.7),
            0,
        ),
        (
            generalized_hyperbolic_distribution(-2.5, 0.01, 0, scale=root(5)),
            student_t_distribution(5),
            1e-5,
        ),
    ]
    normals = [
        (generalized_error_distribution(2, scale=SQRT2), 1e-14),
        (student_t_distribution(1e10), 1e-9),
        (johnson_su_distribution(0, 1e4, scale=1e4), 1e-7),
        (normal_inverse_gaussian_distribution(1e4, 0, scale=100), 1e-4),
    ]

    # Act & Assert
    for first, second, tolerance in pairs:
        for evaluate in (distribution_density, distribution_cumulative):
            np.testing.assert_allclose(evaluate(first, x), evaluate(second, x), atol=tolerance)
    for distribution, tolerance in normals:
        result = distribution_cumulative(distribution, x)
        np.testing.assert_allclose(result, normal_probability(x), rtol=0, atol=tolerance)


def test_mean_and_variance_match_the_documentation() -> None:
    # Arrange: the middle of each strip; the parts beyond the grid are negligible.
    u = (np.arange(-60_000, 60_000) + 0.5) / 5000
    x, width = np.sinh(u), np.cosh(u) / 5000
    w = math.exp(1 / 1.5**2)
    cases = [
        (student_t_distribution(8), 0, 8 / 6),
        (skewed_student_t_distribution(8, 0.6), 0, 1),
        (generalized_error_distribution(1.3), 0, math.gamma(3 / 1.3) / math.gamma(1 / 1.3)),
        (
            johnson_su_distribution(0.7, 1.5),
            -math.sqrt(w) * math.sinh(0.7 / 1.5),
            (w - 1) * (w * math.cosh(1.4 / 1.5) + 1) / 2,
        ),
        (normal_inverse_gaussian_distribution(5, 3), 3 / 4, 25 / 64),
    ]

    # Act & Assert
    for distribution, mean, variance in cases:
        weights = distribution_density(distribution, x) * width
        assert weights.sum() == pytest.approx(1, abs=1e-9)
        assert weights @ x == pytest.approx(mean, abs=1e-6)
        assert weights @ (x - mean) ** 2 == pytest.approx(variance, rel=1e-4)


def test_location_and_scale(create: Callable[..., Distribution]) -> None:
    # Arrange
    standard = create(*SHAPES[create])
    x, p = np.array([-3.0, -0.5, 0.25, 2.0]), np.array([1e-6, 0.3, 0.9])

    # Act & Assert
    for location, scale in ((3, 0.25), (-1e6, 1e-3), (0, 1e200), (1e-250, 1e-250)):
        distribution = create(*SHAPES[create], location=location, scale=scale)
        points = location + scale * x
        exact = (points - location) / scale
        density = distribution_density(distribution, points)
        np.testing.assert_allclose(density * scale, distribution_density(standard, exact))
        np.testing.assert_allclose(
            distribution_cumulative(distribution, points), distribution_cumulative(standard, exact)
        )
        np.testing.assert_allclose(
            distribution_quantile(distribution, p),
            location + scale * distribution_quantile(standard, p),
        )


def test_quantile_is_the_inverse(create: Callable[..., Distribution]) -> None:
    # Arrange
    distribution = create(*SHAPES[create])
    p = np.array([1e-12, 1e-5, 0.01, 0.3, 0.499999, 0.5, 0.500001, 0.8, 0.999])

    # Act
    quantiles = distribution_quantile(distribution, p)

    # Assert
    assert (np.diff(quantiles) > 0).all()
    np.testing.assert_allclose(distribution_cumulative(distribution, quantiles), p, rtol=1e-8)


# Points and probabilities.


def test_shapes_and_special_points(create: Callable[..., Distribution]) -> None:
    # Arrange
    distribution = create(*SHAPES[create])
    points = [[-math.inf, 0.5, math.nan], [0.25, math.inf, 1]]
    probabilities = [[0, 0.5, math.nan], [0.25, 1, 0.125]]

    # Act & Assert
    for evaluate, values, ends in (
        (distribution_density, points, (0, 0)),
        (distribution_cumulative, points, (0, 1)),
        (distribution_quantile, probabilities, (-math.inf, math.inf)),
    ):
        result = evaluate(distribution, values)
        assert isinstance(result, np.ndarray) and result.dtype == np.float64
        assert result.shape == (2, 3)
        assert (result[0, 0], result[1, 1]) == ends
        assert np.isnan(result).tolist() == np.isnan(values).tolist()
        single = [[evaluate(distribution, value) for value in row] for row in values]
        assert all(type(value) is float for row in single for value in row)
        np.testing.assert_allclose(result, single, rtol=1e-13)
        assert evaluate(distribution, np.empty((0, 4))).shape == (0, 4)
        assert evaluate(distribution, []).shape == (0,)


def test_every_real_type_gives_the_same_result() -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    distribution = student_t_distribution(4)
    dtypes = set(get_method("probability.student_t_distribution").backends[0].capabilities.dtypes)
    array = np.array([1, 0, 1])

    # Act & Assert
    for evaluate in EVALUATIONS:
        expected = evaluate(distribution, array.astype(float)).tolist()
        assert evaluate(distribution, pd.Series(array)).tolist() == expected
        assert evaluate(distribution, np.repeat(array, 2)[::2]).tolist() == expected
        for dtype in dtypes - {"bool"} | {">f8"}:
            assert evaluate(distribution, array.astype(dtype)).tolist() == expected
    booleans = distribution_density(distribution, array.astype(bool)).tolist()
    assert booleans == distribution_density(distribution, array).tolist()


def test_unsupported_points_raise() -> None:
    # Arrange
    distribution = student_t_distribution(4)
    masked = np.ma.masked_array([0.5, 0.5], [0, 1])

    # Act & Assert
    for evaluate, name in zip(EVALUATIONS, ("points", "points", "probabilities"), strict=True):
        for values in ("1", [0.5, "1"], [0.5j], None, masked, np.array([0.5], dtype=object)):
            with pytest.raises(TypeError, match=name):
                evaluate(distribution, values)
        with pytest.raises(ValueError, match="rows of equal length"):
            evaluate(distribution, [[0.5], [0.5, 0.5]])
        with pytest.raises(OverflowError):
            evaluate(distribution, 10**400)
        for wrong in (4, "student_t_distribution", student_t_distribution, None):
            with pytest.raises(TypeError, match="must be a Distribution, for example"):
                evaluate(wrong, 0.5)
    for wrong_probability in (-1e-9, 1.1, 95, -math.inf):
        with pytest.raises(ValueError, match=f"from 0 to 1, not {float(wrong_probability)}"):
            distribution_quantile(distribution, [0.5, wrong_probability])
    with pytest.raises(TypeError, match="booleans"):
        distribution_quantile(distribution, [True, False])


def test_input_is_not_modified_and_not_shared(create: Callable[..., Distribution]) -> None:
    # Arrange
    distribution = create(*SHAPES[create])
    values = np.array([0.25, 0.5, 0.75])

    # Act & Assert
    for evaluate in EVALUATIONS:
        result = evaluate(distribution, values)
        assert values.tolist() == [0.25, 0.5, 0.75]
        assert not np.shares_memory(result, values)


# Numerical limits.


def test_extreme_locations_and_scales() -> None:
    # Arrange
    largest = sys.float_info.max

    # Act & Assert
    far = student_t_distribution(4, location=-largest, scale=largest)
    expected = distribution_cumulative(student_t_distribution(4), 2)
    assert distribution_cumulative(far, largest) == pytest.approx(expected, rel=1e-14)
    narrow = student_t_distribution(4, scale=1e-300)
    assert distribution_cumulative(narrow, [-1e300, 1e300]).tolist() == [0, 1]
    assert distribution_density(narrow, [-1e300, 1e300]).tolist() == [0, 0]
    with pytest.raises(OverflowError, match="density"):
        distribution_density(student_t_distribution(4, scale=1e-309), 0)
    with pytest.raises(OverflowError, match="point divided by the scale"):
        distribution_cumulative(johnson_su_distribution(0, 1e-3, scale=1e-300), 1e300)
    with pytest.raises(OverflowError, match="quantile for the probability 0.99"):
        distribution_quantile(student_t_distribution(4, scale=largest), [0.5, 0.99])


def test_quantile_close_to_the_median_is_accepted() -> None:
    # Act & Assert: the probability of this quantile has an error of about 1e-8 in SciPy.
    quantile = distribution_quantile(student_t_distribution(4), 0.49999999)
    assert quantile == pytest.approx(-1e-8 / 0.375, abs=3e-8)


def test_skewed_student_t_beyond_ordinary_numbers() -> None:
    # Arrange: the largest number is nearly a normal distribution.
    largest = (1e10, 1e308, 1.7e308)

    # Act & Assert
    with np.errstate(all="raise"):
        for skew in (0.3, 0.9, -0.9):
            distributions = [skewed_student_t_distribution(nu, skew) for nu in largest]
            results = [distribution_cumulative(distribution, 0) for distribution in distributions]
            assert results == pytest.approx([results[0]] * 3, rel=1e-9)
        points = [5e-324, 1e-308, -3e61, 1e300]
        for evaluate in (distribution_cumulative, distribution_density):
            assert np.isfinite(evaluate(skewed_student_t_distribution(5, 0.3), points)).all()


def test_hyperbolic_probability_does_not_depend_on_the_settings_for_rounding() -> None:
    # Arrange
    distribution = normal_inverse_gaussian_distribution(1000, 900)

    # Act & Assert: the density is so small that its product with the spread is not a normal number.
    with np.errstate(all="raise"):
        assert distribution_cumulative(distribution, 11) == 1


@pytest.mark.parametrize(
    ("degrees_of_freedom", "point", "probability", "density"),
    [
        (0.1, 1e155, 1.3198724418623538e-16, 1.3198724418623539e-172),
        (0.1, 1e300, 4.1738031371732017e-31, 0),
        (0.5, 1e155, 1.0141455301466057e-78, 5.0707276507330287e-234),
        (0.5, 1e300, 3.207009754142229e-151, 0),
    ],
)
def test_student_t_very_far_from_the_center(
    degrees_of_freedom: float, point: float, probability: float, density: float
) -> None:
    # Arrange
    distribution = student_t_distribution(degrees_of_freedom)

    # Act & Assert
    with np.errstate(all="raise"):
        found = distribution_cumulative(distribution, [-point, point])
        np.testing.assert_allclose(found, [probability, 1 - probability], rtol=1e-12)
        np.testing.assert_allclose(
            distribution_density(distribution, [-point, point]), density, rtol=1e-12
        )


def test_tails_have_no_jump_where_the_formula_changes() -> None:
    # Arrange: the formula changes at 1e150.
    points = np.array([-1.001e150, -0.999e150])
    ratio = 0.999 / 1.001

    # Act & Assert
    for nu in (0.1, 0.9, 1.5):
        low, high = distribution_cumulative(student_t_distribution(nu), points)
        assert low / high == pytest.approx(ratio**nu, rel=1e-12)
    low, high = distribution_cumulative(skewed_student_t_distribution(2.01, 0.3), points)
    assert low / high == pytest.approx(ratio**2.01, rel=1e-12)


def test_hyperbolic_distributions_of_several_threads_keep_warnings_visible(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange: the first call waits until the second one hides the warnings, too, and the second one
    # ends last.
    stats = pytest.importorskip("scipy.stats")
    distribution = generalized_hyperbolic_distribution(1, 1.5, 0.3)
    second_started, first_ended = threading.Event(), threading.Event()
    calls: list[int] = []
    integrate = stats.genhyperbolic.cdf

    def wait(*args: Any) -> Any:
        calls.append(threading.get_ident())
        if len(calls) == 1:
            second_started.wait(1)
        else:
            second_started.set()
            first_ended.wait(1)
        return integrate(*args)

    def evaluate() -> None:
        distribution_cumulative(distribution, -1)
        first_ended.set()

    monkeypatch.setattr(stats.genhyperbolic, "cdf", wait)
    filters = list(warnings.filters)
    threads = [threading.Thread(target=evaluate) for _ in range(2)]

    # Act
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    # Assert
    assert len(set(calls)) == 2
    assert list(warnings.filters) == filters


def test_johnson_su_density_very_far_from_the_center() -> None:
    # Arrange
    distribution = johnson_su_distribution(1, 0.05)
    expected = [7.9308073491657553e-235, 1.3725926163446404e-228, 0, 0]

    # Act & Assert
    with np.errstate(all="raise"):
        found = distribution_density(distribution, [1e155, -1e160, math.inf, -math.inf])
        assert distribution_density(johnson_su_distribution(0, 1e306), 1e155) == 0
    np.testing.assert_allclose(found, expected, rtol=1e-12)


def test_wrong_results_of_scipy_become_errors() -> None:
    # Act & Assert
    for distribution, probability in (
        (student_t_distribution(3), 1e-300),
        (skewed_student_t_distribution(2.5, 0.3), 1e-170),
    ):
        with pytest.raises(ConvergenceError, match=f"probability {probability}"):
            distribution_quantile(distribution, [0.5, probability])


def test_distant_points_of_hyperbolic_distributions() -> None:
    # Arrange: SciPy alone gives 0.5, 0, and 1342177 for these cases.
    wide = generalized_hyperbolic_distribution(0.5, 100, 0)
    narrow = generalized_hyperbolic_distribution(0.5, 800, 0)

    # Act & Assert
    assert distribution_cumulative(wide, [-1e4, 1e4]).tolist() == [0, 1]
    assert distribution_cumulative(narrow, [-30, 30]).tolist() == [0, 1]
    assert distribution_quantile(narrow, 0.01) == pytest.approx(-0.08233, abs=1e-5)
    unit = normal_inverse_gaussian_distribution(1, 0)
    assert distribution_density(unit, [-1e9, 1e9]).tolist() == [0, 0]
    assert distribution_cumulative(unit, [-1e9, 1e9]).tolist() == [0, 1]


def test_failed_integral_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    from scipy import stats

    distribution = generalized_hyperbolic_distribution(1, 5, 3)
    density = stats.genhyperbolic.pdf

    # Act & Assert: a peak that is lost only beyond the mean
    original = stats.genhyperbolic.sf
    monkeypatch.setattr(
        stats.genhyperbolic, "sf", lambda x, *shape: np.where(x > 2, 0, original(x, *shape))
    )
    with pytest.raises(ConvergenceError, match="density at the point 5$"):
        distribution_cumulative(distribution, [0, 5])
    moved = generalized_hyperbolic_distribution(1, 5, 3, location=-100, scale=10)
    with pytest.raises(ConvergenceError, match="density at the point -70$"):
        distribution_cumulative(moved, [-100, -70])
    with pytest.raises(ConvergenceError, match="probability 0.9999"):
        distribution_quantile(distribution, [0.5, 0.9999])
    monkeypatch.setattr(
        stats.genhyperbolic, "pdf", lambda x, *shape: np.where(x > 2, np.nan, density(x, *shape))
    )
    with pytest.raises(ConvergenceError, match="density at the point 3.0"):
        distribution_density(distribution, [0, 3])
    # A part of the peak that is lost at the mean is noticed when the distribution is created.
    monkeypatch.setattr(stats.genhyperbolic, "pdf", density)
    monkeypatch.setattr(stats.genhyperbolic, "sf", lambda x, *shape: original(x, *shape) / 2)
    with pytest.raises(UnsupportedCapabilityError, match="cannot integrate the density"):
        generalized_hyperbolic_distribution(1, 5, 3)


# Parameters.


@pytest.mark.parametrize(
    ("create", "shape", "message"),
    [
        (student_t_distribution, (0,), "degrees_of_freedom"),
        (student_t_distribution, (-4,), "degrees_of_freedom"),
        (student_t_distribution, (math.inf,), "degrees_of_freedom"),
        (skewed_student_t_distribution, (2, 0), "degrees_of_freedom"),
        (skewed_student_t_distribution, (5, 1), "skew"),
        (skewed_student_t_distribution, (5, -1), "skew"),
        (generalized_error_distribution, (0,), "shape"),
        (johnson_su_distribution, (math.nan, 1), "skew"),
        (johnson_su_distribution, (0, 0), "tail"),
        (generalized_hyperbolic_distribution, (math.nan, 5, 3), "order"),
        (generalized_hyperbolic_distribution, (1, 0, 0), "tail"),
        (generalized_hyperbolic_distribution, (1, 3, 3), "between -tail and tail"),
        (generalized_hyperbolic_distribution, (1, 3, -4), "between -tail and tail"),
        (normal_inverse_gaussian_distribution, (3, -4), "between -tail and tail"),
    ],
)
def test_invalid_shapes_raise(
    create: Callable[..., Distribution], shape: tuple[float, ...], message: str
) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=message) as captured:
        create(*shape)
    assert not isinstance(captured.value, UnsupportedCapabilityError)


@pytest.mark.parametrize(
    ("create", "shape", "message"),
    [
        (student_t_distribution, (0.05,), "at least 0.1, not 0.05"),
        (generalized_error_distribution, (100,), "up to 20, not 100"),
        (generalized_hyperbolic_distribution, (10.5, 5, 3), "order from -10 to 10, not 10.5"),
        (generalized_hyperbolic_distribution, (1, 1, 0.999), "skew up to 0.99"),
        (normal_inverse_gaussian_distribution, (1e6, 0), "tail from 0.01 to 10000"),
        (normal_inverse_gaussian_distribution, (0.005, 0), "tail from 0.01 to 10000"),
        (generalized_hyperbolic_distribution, (10, 0.01, 0.0099), "standard deviation up to"),
    ],
)
def test_shapes_beyond_the_checked_range_raise(
    create: Callable[..., Distribution], shape: tuple[float, ...], message: str
) -> None:
    # Act & Assert
    with pytest.raises(UnsupportedCapabilityError, match=message):
        create(*shape)


def test_location_scale_and_backend_are_checked(create: Callable[..., Distribution]) -> None:
    # Arrange
    shape = SHAPES[create]

    # Act & Assert
    for options, message in (
        ({"location": math.nan}, "location"),
        ({"scale": 0}, "scale"),
        ({"scale": -1}, "scale"),
        ({"scale": math.inf}, "scale"),
    ):
        with pytest.raises(ValueError, match=message):
            create(*shape, **options)
    for value in ("1", True, None, [1], 1j):
        with pytest.raises(TypeError, match="must be a real number"):
            create(value, *shape[1:])
        with pytest.raises(TypeError, match="scale must be a real number"):
            create(*shape, scale=value)
    with pytest.raises(UnknownBackendError):
        create(*shape, backend="missing")
    with pytest.raises(TypeError, match="backend"):
        create(*shape, backend=1)
    assert create(*shape, backend="scipy") == create(*shape)


def test_missing_scipy_is_reported(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    distribution = student_t_distribution(4)
    monkeypatch.setitem(sys.modules, "scipy", None)

    # Act & Assert
    with pytest.raises(BackendUnavailableError, match=r"axilentra\[scipy\]"):
        student_t_distribution(4)
    for evaluate in EVALUATIONS:
        with pytest.raises(BackendUnavailableError, match=r"axilentra\[scipy\]"):
            evaluate(distribution, 0.5)


# The type.


@pytest.mark.parametrize("create", SHAPES)
def test_parameters_have_the_order_of_the_function(create: Callable[..., Distribution]) -> None:
    # Act
    names = list(inspect.signature(create).parameters)

    # Assert
    assert [*create(*SHAPES[create]).parameters, "backend"] == names


def test_distribution_can_be_compared_copied_and_printed() -> None:
    # Arrange
    distribution = student_t_distribution(4, scale=2)

    # Act & Assert
    assert repr(distribution) == (
        "student_t_distribution(degrees_of_freedom=4.0, location=0.0, scale=2.0, backend='scipy')"
    )
    assert eval(repr(distribution)) == distribution
    assert distribution == student_t_distribution(np.float32(4), scale=2.0)
    assert hash(distribution) == hash(student_t_distribution(4, scale=2))
    assert distribution != student_t_distribution(4)
    assert distribution != generalized_error_distribution(4, scale=2)
    assert pickle.loads(pickle.dumps(distribution)) == distribution
    assert copy.deepcopy(distribution) == distribution
    parameters = distribution.parameters
    assert parameters == {"degrees_of_freedom": 4, "location": 0, "scale": 2}
    parameters["scale"] = 5.0
    assert distribution.parameters["scale"] == 2
    with pytest.raises(AttributeError):
        distribution.name = "other_distribution"


@pytest.mark.parametrize(
    ("fields", "error", "message"),
    [
        ((1, (), "scipy"), TypeError, "name must be a string"),
        (("x_distribution", (), None), TypeError, "backend must be a string"),
        (("edgeworth_expansion", (), "numpy"), ValueError, "not the name of a distribution"),
        (("x_distribution", [], "scipy"), TypeError, "tuple of pairs"),
        (("x_distribution", (("a", 1.0, 2.0),), "scipy"), TypeError, "tuple of pairs"),
        (("x_distribution", ((1, 1.0),), "scipy"), TypeError, "tuple of pairs"),
        (("x_distribution", (("a", 1.0), ("a", 2.0)), "scipy"), ValueError, "repeat"),
        (("x_distribution", (("a", math.nan),), "scipy"), ValueError, "a must be finite"),
        (("x_distribution", (("a", 1),), "scipy"), TypeError, "a must be a float"),
    ],
)
def test_fields_of_a_distribution_are_checked(
    fields: Any, error: type[Exception], message: str
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        Distribution(*fields)


def test_distribution_can_contain_another_one_and_unknown_names_raise() -> None:
    # Arrange
    inner = student_t_distribution(4)

    # Act
    outer = Distribution("missing_distribution", (("inner", inner), ("kind", "S1")), "scipy")

    # Assert
    assert outer.parameters["inner"] is inner
    assert hash(outer) == hash(pickle.loads(pickle.dumps(outer)))
    with pytest.raises(UnknownMethodError):
        distribution_density(outer, 0)


# Implementation.


def test_metadata_tell_whether_the_backend_is_vectorized(
    create: Callable[..., Distribution],
) -> None:
    # Arrange
    distribution = create(*SHAPES[create])
    run = resolve_backend(f"probability.{create.__name__}")
    (backend,) = get_method(f"probability.{create.__name__}").backends
    # SciPy evaluates these distributions for one point after another.
    slow = create in (generalized_hyperbolic_distribution, normal_inverse_gaussian_distribution)

    # Act & Assert
    assert backend.supports_vectorization is not slow
    for quantity in ("density", "cumulative", "quantile"):

        def evaluate(values: Any, quantity: str = quantity) -> Any:
            return run(quantity, values, distribution.parameters)

        if slow:
            values = np.linspace(0.01, 0.99, 5)
            single = [evaluate(values[i : i + 1])[0] for i in range(5)]
            np.testing.assert_allclose(evaluate(values), single, rtol=1e-13)
        else:
            checks.assert_vectorized(evaluate, lambda n: (np.linspace(0.01, 0.99, n),))
