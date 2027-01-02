"""Contract and reference tests of the weights of models and of the related methods.

The references follow the published definitions with rational numbers or high precision,
without the scaling and the decompositions of the code under test.
"""

import itertools
import math
import sys
import tracemalloc
from collections.abc import Callable
from decimal import Decimal, localcontext
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from axilentra.errors import UnknownBackendError, UnsupportedCapabilityError
from axilentra.probability import (
    akaike_weights,
    bates_granger_combination,
    bayesian_model_averaging,
    hellinger_distance,
    interval_intersection,
    inverse_error_weighting,
    polynomial_chaos_basis,
)
from axilentra.registry import get_method
from axilentra.vectorization_checks import assert_vectorized

pytestmark = pytest.mark.consistency

ERRORS = [[1, 2], [-1, -1], [1, 1], [-1, -2]]

# Each method as a function of one argument, with a valid value of this argument. All
# values stay valid if they are replaced by zeros and ones.
INPUTS: dict[tuple[str, str], tuple[Callable[..., Any], Any]] = {
    ("hellinger_distance", "p"): (lambda p, **o: hellinger_distance(p, [0, 1], **o), [1, 0]),
    ("hellinger_distance", "q"): (lambda q, **o: hellinger_distance([0, 1], q, **o), [1, 0]),
    ("akaike_weights", "criteria"): (akaike_weights, [2, 0, 4]),
    ("inverse_error_weighting", "errors"): (inverse_error_weighting, ERRORS),
    ("bates_granger_combination", "errors"): (bates_granger_combination, ERRORS),
    ("bayesian_model_averaging", "log_evidences"): (
        lambda e, **o: bayesian_model_averaging(e, [0, 4], [1, 3], **o),
        [1, 0],
    ),
    ("bayesian_model_averaging", "means"): (
        lambda m, **o: bayesian_model_averaging([1, 0], m, [1, 3], **o),
        [0, 4],
    ),
    ("bayesian_model_averaging", "variances"): (
        lambda v, **o: bayesian_model_averaging([1, 0], [0, 4], v, **o),
        [1, 3],
    ),
    ("bayesian_model_averaging", "prior"): (
        lambda p, **o: bayesian_model_averaging([1, 0], [0, 4], [1, 3], prior=p, **o),
        [1, 0],
    ),
    ("interval_intersection", "lower"): (
        lambda x, **o: interval_intersection(x, [5, 6], **o),
        [1, 2],
    ),
    ("interval_intersection", "upper"): (
        lambda x, **o: interval_intersection([0, 0], x, **o),
        [6, 5],
    ),
    ("polynomial_chaos_basis", "points"): (
        lambda x, **o: polynomial_chaos_basis(x, 3, **o),
        [1, 2],
    ),
}


def flatten(result: Any) -> list[Any]:
    """Return all arrays of a result as lists."""
    if hasattr(result, "__slots__") and not isinstance(result, np.ndarray):
        return [np.asarray(getattr(result, name)).tolist() for name in result.__slots__]
    return [np.asarray(result).tolist()]


@pytest.fixture(params=INPUTS.values(), ids=map(".".join, INPUTS))
def method(request: pytest.FixtureRequest) -> tuple[Callable[..., Any], Any]:
    return request.param


# Common contract.


def test_backends_are_equal_and_unknown_ones_raise(method: tuple[Callable[..., Any], Any]) -> None:
    # Arrange
    function, argument = method

    # Act & Assert
    assert flatten(function(argument)) == flatten(function(argument, backend="numpy"))
    with pytest.raises(UnknownBackendError):
        function(argument, backend="missing")


def test_every_real_type_gives_the_same_result(method: tuple[Callable[..., Any], Any]) -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    function, argument = method
    expected = flatten(function(np.asarray(argument, dtype=float)))
    array = np.asarray(argument)
    frame = (pd.Series if array.ndim == 1 else pd.DataFrame)(array)
    frame.index = frame.index[::-1]

    # Act & Assert
    assert flatten(function(argument)) == expected
    assert flatten(function(frame)) == expected
    assert flatten(function(np.repeat(array, 2, axis=0)[::2])) == expected
    for dtype in ("int8", "int64", "float16", "float32", ">f8"):
        assert flatten(function(array.astype(dtype))) == expected


@pytest.mark.parametrize(("name", "argument"), INPUTS)
def test_declared_dtypes_give_the_same_result(name: str, argument: str) -> None:
    # Arrange
    function, value = INPUTS[name, argument]
    binary = np.array([[1, 0], [0, 1], [1, 1]] if np.ndim(value) == 2 else [1, 0], dtype=float)
    expected = flatten(function(binary))
    (backend,) = get_method(f"probability.{name}").backends

    # Act & Assert
    assert {"int16", "uint64", "float32"} <= set(backend.capabilities.dtypes)
    for dtype in backend.capabilities.dtypes:
        if (argument, dtype) != ("prior", "bool"):
            assert flatten(function(binary.astype(dtype))) == expected


@pytest.mark.parametrize(("name", "argument"), INPUTS)
def test_unsupported_types_raise(name: str, argument: str) -> None:
    # Arrange
    function, value = INPUTS[name, argument]
    array = np.asarray(value, dtype=float)
    mixed = array.astype(object)
    mixed.flat[-1] = "1"

    # Act & Assert
    unsuitable = [
        mixed.tolist(),
        array.astype(complex),
        array.astype(str),
        array.astype(str).tolist(),
        array.astype(object),
        np.ma.masked_array(array, np.ones_like(array)),
        "12",
        3,
    ]
    for values in unsuitable if argument == "prior" else [*unsuitable, None]:
        with pytest.raises(TypeError, match=rf"^{argument}\b"):
            function(values)
    with pytest.raises((UnsupportedCapabilityError, ValueError)):
        function(np.ones((2, 2, 2)))
    with pytest.raises(OverflowError):
        function(np.full(array.shape, 10**400, dtype=object).tolist())


def test_input_is_not_modified_and_not_shared(method: tuple[Callable[..., Any], Any]) -> None:
    # Arrange
    function, argument = method
    array = np.asarray(argument, dtype=float)
    copy = array.copy()

    # Act
    result = function(array)

    # Assert
    np.testing.assert_array_equal(array, copy)
    for name in getattr(result, "__slots__", ()):
        assert not np.shares_memory(getattr(result, name), array)


def test_registered_metadata() -> None:
    # Assert
    identifiers = {
        "hellinger_distance": ("C0258",),
        "akaike_weights": ("E0142",),
        "inverse_error_weighting": ("E0145",),
        "bates_granger_combination": ("E0143",),
        "bayesian_model_averaging": ("C0049", "C0050"),
        "interval_intersection": ("E0144",),
        "polynomial_chaos_basis": ("C0485",),
    }
    assert identifiers.keys() == {name for name, _ in INPUTS} == VECTORIZATION.keys()
    for name, expected in identifiers.items():
        assert get_method(f"probability.{name}").catalog_ids == expected


def make_table(n: int) -> tuple[np.ndarray]:
    """Return errors of three models that are not linearly dependent."""
    x = np.arange(n, dtype=float)
    return (np.column_stack((x % 7 + 1, x % 5 - 2, x % 3 + 0.5)),)


def make_probabilities(n: int) -> tuple[np.ndarray, np.ndarray]:
    """Return two distributions with n cells."""
    x = np.arange(n) % 7 + 1.0
    return x / x.sum(), x[::-1] / x.sum()


VECTORIZATION: dict[str, tuple[Callable[..., Any], Callable[..., Any], Callable[..., Any]]] = {
    "hellinger_distance": (
        hellinger_distance,
        make_probabilities,
        lambda p, q: exact_hellinger(p, q),
    ),
    "akaike_weights": (
        akaike_weights,
        lambda n: (np.arange(n) % 7.0,),
        lambda c: (
            np.array([math.exp(-x / 2) for x in c.tolist()])
            / math.fsum(math.exp(-x / 2) for x in c.tolist())
        ),
    ),
    "inverse_error_weighting": (
        inverse_error_weighting,
        make_table,
        lambda e: np.array([float(x) for x in exact_inverse_errors(e.tolist())]),
    ),
    "bates_granger_combination": (
        bates_granger_combination,
        make_table,
        lambda e: np.array([float(x) for x in exact_combination(e.tolist())]),
    ),
    "bayesian_model_averaging": (
        lambda m: bayesian_model_averaging([0, 1, 2], m, np.abs(m)).variance,
        make_table,
        lambda m: np.array(
            [bayesian_model_averaging([0, 1, 2], row, np.abs(row)).variance for row in m]
        ),
    ),
    "interval_intersection": (
        lambda x: interval_intersection(x, x + 4, axis=1).lower,
        make_table,
        lambda x: np.array([interval_intersection(row, row + 4).lower for row in x]),
    ),
    "polynomial_chaos_basis": (
        lambda x: polynomial_chaos_basis(x, 4).values,
        make_table,
        lambda x: np.concatenate([polynomial_chaos_basis([row], 4).values for row in x.tolist()]),
    ),
}


def test_strict_floating_point_settings_have_no_effect() -> None:
    # Arrange: these numbers overflow or underflow in an intermediate step.
    errors = [[1e-300, 1.7e308], [1e-300, -1.7e308], [-1e-300, 1.7e308]]
    calls: list[Callable[[], Any]] = [
        lambda: hellinger_distance([1, 0, 1e-310], [0, 1, 0]),
        lambda: akaike_weights([0, 1e308, -1e308]),
        lambda: inverse_error_weighting(errors),
        lambda: bates_granger_combination(errors),
        lambda: inverse_error_weighting(np.multiply(ERRORS, [1e-200, 1])),
        lambda: bates_granger_combination(np.multiply(ERRORS, [1e-160, 1e150])),
        lambda: bayesian_model_averaging([-1e308, 1e308, 0], [0, 1e-300, 1], [1, 1e-300, 1]),
        lambda: polynomial_chaos_basis([[1e-200, 1e-200]], 2),
    ]

    # Act & Assert
    for call in calls:
        expected = flatten(call())
        with np.errstate(all="raise"):
            assert flatten(call()) == expected
    with np.errstate(all="raise"):
        with pytest.raises(ValueError, match="sum 1, not inf"):
            hellinger_distance([1e308, 1e308], [0.5, 0.5])
        with pytest.raises(OverflowError, match="exceeds"):
            bayesian_model_averaging([0, 0], [-1.7e308, 1.7e308], [1, 1])
        with pytest.raises(OverflowError, match="exceeds"):
            polynomial_chaos_basis([1e200], 2)


@pytest.mark.parametrize("name", VECTORIZATION)
def test_methods_are_vectorized(name: str) -> None:
    # Arrange
    function, make_arguments, reference = VECTORIZATION[name]

    # Act & Assert
    assert_vectorized(
        function, make_arguments, reference=reference, edge_sizes=(4,), reference_sizes=(4, 17, 100)
    )


# Hellinger distance.


def exact_hellinger(p: Any, q: Any) -> float:
    """Follow the definition with 400 digits, enough for the smallest numbers."""
    with localcontext() as context:
        context.prec = 400
        terms = [
            (Decimal(float(a)).sqrt() - Decimal(float(b)).sqrt()) ** 2
            for a, b in zip(p, q, strict=True)
        ]
        return float((sum(terms) / 2).sqrt())


def test_hellinger_of_small_examples() -> None:
    # Act & Assert
    assert hellinger_distance([9 / 25, 16 / 25], [16 / 25, 9 / 25]) == pytest.approx(0.2, rel=1e-15)
    p, q = [4 / 9, 4 / 9, 1 / 9], [1 / 9, 4 / 9, 4 / 9]
    assert hellinger_distance(p, q) == pytest.approx(1 / 3, rel=1e-15)
    assert hellinger_distance(q, p) == hellinger_distance(p, q)
    assert hellinger_distance([1, 0, 0], [0, 0.5, 0.5]) == 1
    assert hellinger_distance([1], [1]) == 0
    assert isinstance(hellinger_distance([1], [1]), float)


@pytest.mark.parametrize("change", [1e-1, 1e-6, 1e-10, 1e-14])
def test_hellinger_of_close_distributions_is_accurate(change: float) -> None:
    # Arrange: the common formula with 1 minus the sum of products has no correct digit here.
    generator = np.random.default_rng(5)
    p = generator.dirichlet(np.ones(50))
    q = p * (1 + change * generator.uniform(-1, 1, 50))
    q /= q.sum()

    # Act & Assert
    assert hellinger_distance(p, q) == pytest.approx(exact_hellinger(p, q), rel=1e-14, abs=0)


def test_hellinger_does_not_underflow() -> None:
    # Arrange: the distributions differ only in the last bit of a tiny number.
    tiny = 1e-300
    p, q = [1.0, tiny], [1.0, np.nextafter(tiny, 1)]

    # Act & Assert
    result = hellinger_distance(p, q)
    assert result == pytest.approx(exact_hellinger(p, q), rel=1e-14, abs=0)
    assert result > 0


def test_hellinger_of_normal_distributions() -> None:
    # Arrange: fine cells approximate the known distance of N(0, 1) and N(1, 2²).
    edges = np.linspace(-20, 20, 81)
    first, second = (
        np.diff([0.5 * math.erfc(-(x - m) / s / math.sqrt(2)) for x in edges])
        for m, s in ((0, 1), (1, 2))
    )
    exact = math.sqrt(1 - math.sqrt(4 / 5) * math.exp(-1 / 20))

    # Act & Assert: cells only hide differences.
    result = hellinger_distance(first, second)
    assert exact * 0.98 < result < exact


def test_hellinger_accepts_rounded_sums_only() -> None:
    # Act & Assert
    assert hellinger_distance([0.5, 0.5 + 9e-7], [0.5, 0.5]) < 1e-6
    assert hellinger_distance([1 + 9e-7, 0], [0, 1 + 9e-7]) == 1
    shares = np.random.default_rng(0).random(1000, dtype=np.float32)
    assert hellinger_distance(shares / shares.sum(), shares / shares.sum()) == 0
    for p in ([0.5, 0.5 + 2e-6], [0.5, 0.5 - 2e-6], [3, 7], [1e308, 1e308]):
        with pytest.raises(ValueError, match="p must contain probabilities with the sum 1"):
            hellinger_distance(p, [0.5, 0.5])


@pytest.mark.parametrize(
    ("p", "error", "message"),
    [
        ([], ValueError, "at least one probability"),
        ([1 + 1e-17, -1e-17], ValueError, "not be negative: replace tiny .* rounding with 0"),
        ([1, 1], ValueError, "sum 1, not 2: divide counts .* Multiply densities by the widths"),
        ([math.nan, 1], ValueError, "finite"),
        ([math.inf, 0], ValueError, "finite"),
        ([True, False], TypeError, "not booleans"),
        ([[0.5, 0.5]], UnsupportedCapabilityError, "one dimension, not 2: .*numpy.ravel"),
    ],
)
def test_unsuitable_distributions_raise(p: Any, error: type[Exception], message: str) -> None:
    # Act & Assert
    with pytest.raises(error, match=f"^p must .*{message}"):
        hellinger_distance(p, [0.5, 0.5])
    with pytest.raises(error, match=f"^q must .*{message}"):
        hellinger_distance([0.5, 0.5], p)


def test_different_numbers_of_cells_raise() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="same cells, but have 1 and 2"):
        hellinger_distance([1.0], [0.5, 0.5])


# Akaike weights.


def test_akaike_weights_of_exact_and_published_examples() -> None:
    # Act & Assert
    result = akaike_weights([0, 2 * math.log(2), 4 * math.log(2)])
    np.testing.assert_allclose(result, [4 / 7, 2 / 7, 1 / 7], rtol=1e-15)
    # Wagenmakers and Farrell 2004, table 1; the source cuts 0.08247 to 0.0824.
    result = akaike_weights([204, 202, 206, 206, 214])
    np.testing.assert_allclose(result, [0.2242, 0.6094, 0.0825, 0.0825, 0.0015], atol=5e-5)
    assert akaike_weights([-7]).tolist() == [1]


def test_akaike_weights_do_not_depend_on_the_level() -> None:
    # Act & Assert: without the smallest value, the exponentials would all be 0 or infinite.
    expected = akaike_weights([0, 2, 7])
    for level in (-1e9, 2000, 1e9):
        np.testing.assert_array_equal(akaike_weights(np.array([0, 2, 7]) + level), expected)


def test_akaike_weights_of_large_differences() -> None:
    # Arrange
    criteria = [0, 1400.5, 3, 5000, math.inf, 1.7e308]
    with localcontext() as context:
        context.prec = 80
        terms = [(-Decimal(c) / 2).exp() for c in criteria[:4]]
        expected = [float(t / sum(terms)) for t in terms] + [0, 0]

    # Act & Assert
    np.testing.assert_allclose(akaike_weights(criteria), expected, rtol=1e-12)
    assert akaike_weights([-1.7e308, 1.7e308]).tolist() == [1, 0]


@pytest.mark.parametrize(
    ("criteria", "message"),
    [
        ([], "must not be empty"),
        ([1, math.nan], "NaN or minus infinity"),
        ([1, -math.inf], "NaN or minus infinity"),
        ([math.inf, math.inf], "at least one finite"),
    ],
)
def test_unsuitable_criteria_raise(criteria: Any, message: str) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=message):
        akaike_weights(criteria)


# Weights from past errors.


def exact_combination(errors: Any) -> list[Fraction]:
    """Solve the normal equations with rational numbers."""
    rows = [[Fraction(float(e)) for e in row] for row in errors]
    count = len(rows[0])
    system = [
        [sum((r[i] * r[j] for r in rows), Fraction(0)) for j in range(count)] + [Fraction(1)]
        for i in range(count)
    ]
    for i in range(count):
        pivot = next(k for k in range(i, count) if system[k][i])
        system[i], system[pivot] = system[pivot], system[i]
        system[i] = [x / system[i][i] for x in system[i]]
        for k in range(count):
            if k != i:
                system[k] = [
                    x - system[k][i] * y for x, y in zip(system[k], system[i], strict=True)
                ]
    solution = [row[-1] for row in system]
    return [x / sum(solution) for x in solution]


def exact_inverse_errors(errors: Any) -> list[Fraction]:
    """Follow the definition with rational numbers."""
    sums = [
        sum((Fraction(float(e)) ** 2 for e in column), Fraction(0))
        for column in zip(*errors, strict=True)
    ]
    return [1 / s / sum(1 / x for x in sums) for s in sums]


def test_weights_of_small_examples() -> None:
    # Act & Assert
    np.testing.assert_allclose(inverse_error_weighting(ERRORS), [5 / 7, 2 / 7], rtol=1e-15)
    np.testing.assert_allclose(bates_granger_combination(ERRORS), [2, -1], rtol=1e-14)
    # For errors that are not related, both methods agree.
    unrelated = [[1, 2], [1, -2], [-1, 2], [-1, -2]]
    for function in (inverse_error_weighting, bates_granger_combination):
        np.testing.assert_allclose(function(unrelated), [0.8, 0.2], rtol=1e-14)
        assert function([[-3]]).tolist() == [1]


def test_constant_error_gives_a_small_weight() -> None:
    # Arrange: the first model is always wrong by about 10. Its variance is tiny.
    errors = [[10.1, 1], [9.9, -1], [10.1, -1], [9.9, 1]]

    # Act & Assert
    assert inverse_error_weighting(errors)[0] == pytest.approx(0.0099, abs=1e-4)


@pytest.mark.parametrize("scales", [(1, 1, 1), (1, 1e-8, 1e8), (1e-140, 1e-150, 1), (1e300, 1, 1)])
def test_weights_match_rational_numbers(scales: tuple[float, ...]) -> None:
    # Arrange
    errors = np.random.default_rng(8).normal(size=(12, 3)) @ [[1, 0.5, 0.2], [0, 1, 0.3], [0, 0, 1]]
    errors = errors * scales

    # Act & Assert
    for function, exact in (
        (inverse_error_weighting, exact_inverse_errors),
        (bates_granger_combination, exact_combination),
    ):
        expected = [float(x) for x in exact(errors)]
        np.testing.assert_allclose(function(errors), expected, rtol=1e-13)


def test_extreme_errors_do_not_overflow() -> None:
    # Arrange
    errors = np.array([[1e-300, 1.7e308], [1e-300, -1.7e308], [-1e-300, 1.7e308]])

    # Act & Assert
    assert inverse_error_weighting(errors).tolist() == [1, 0]
    assert bates_granger_combination(errors).tolist() == [1, 0]
    smallest = [[5e-324, 1e-323], [5e-324, -1e-323], [5e-324, 1e-323]]
    np.testing.assert_allclose(inverse_error_weighting(smallest), [0.8, 0.2], rtol=1e-15)


def test_combination_has_the_smallest_error_for_the_given_data() -> None:
    # Arrange
    generator = np.random.default_rng(3)
    errors = generator.normal(size=(40, 4)) + generator.normal(size=(40, 1)) + 0.5
    weights = bates_granger_combination(errors)
    smallest = np.square(errors @ weights).mean()

    # Act & Assert
    assert weights.sum() == pytest.approx(1, rel=1e-14)
    for _ in range(50):
        change = generator.normal(size=4)
        change -= change.mean()
        assert np.square(errors @ (weights + 0.1 * change)).mean() > smallest


@pytest.mark.parametrize("dtype", [np.float32, np.float64])
def test_dependent_errors_raise(dtype: type) -> None:
    # Arrange: the last model is the mean of the others, or repeats one of them.
    errors = np.random.default_rng(1).normal(size=(30, 4))
    combined = np.column_stack((errors, errors.mean(axis=1))).astype(dtype)
    repeated = np.column_stack((errors, 3 * errors[:, 0])).astype(dtype)

    # Act & Assert
    for table in (combined, repeated, [[1, -2], [2, -4], [3, -6]]):
        with pytest.raises(ValueError, match="linearly dependent"):
            bates_granger_combination(table)


def test_rounded_dependent_errors_raise() -> None:
    # Arrange: rounding to single precision hides the dependence partly.
    generator = np.random.default_rng(12)
    for _ in range(300):
        models = int(generator.integers(2, 17))
        errors = generator.normal(size=(3 * models, models))
        errors[:, -1] = errors[:, :-1] @ generator.normal(size=models - 1)

        # Act & Assert
        with pytest.raises(ValueError, match="linearly dependent"):
            bates_granger_combination(errors.astype(np.float32))


def test_limit_of_the_linear_dependence() -> None:
    # Act & Assert: the ratio of the singular values of these tables is just above and below
    # the limit.
    accepted, rejected = 2.0**-21.9, 2.0**-22.1
    weights = bates_granger_combination([[1, 1], [accepted, -accepted], [0, 0]])
    np.testing.assert_allclose(weights, [0.5, 0.5], rtol=1e-3)
    with pytest.raises(ValueError, match="linearly dependent"):
        bates_granger_combination([[1, 1], [rejected, -rejected], [0, 0]])


def test_strongly_related_errors_are_accepted() -> None:
    # Arrange: the models differ only by about 1e-5 of their errors.
    generator = np.random.default_rng(2)
    errors = generator.normal(size=(30, 2))
    errors[:, 1] = errors[:, 0] + 1e-5 * errors[:, 1]

    # Act & Assert
    expected = [float(x) for x in exact_combination(errors)]
    np.testing.assert_allclose(bates_granger_combination(errors), expected, rtol=1e-6)


@pytest.mark.parametrize("function", [inverse_error_weighting, bates_granger_combination])
@pytest.mark.parametrize(
    ("errors", "error", "message"),
    [
        ([1, 2, 3], UnsupportedCapabilityError, "two dimensions"),
        ([[0], [0]], ValueError, r"column 0 \(counted from 0\) are 0"),
        ([[1, 0], [2, 0], [3, 0]], ValueError, r"column 1 \(counted from 0\) are 0"),
        ([[1, math.nan], [2, 1], [3, 1]], ValueError, "finite"),
        ([[1, math.inf], [2, 1], [3, 1]], ValueError, "finite"),
        (np.ones((0, 2)), ValueError, "errors must not be empty"),
        (np.ones((2, 0)), ValueError, "errors must not be empty"),
        ([[1, 2], [3]], ValueError, "inhomogeneous"),
    ],
)
def test_unsuitable_errors_raise(
    function: Callable[..., Any], errors: Any, error: type[Exception], message: str
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        function(errors)


def test_combination_needs_more_observations_than_models() -> None:
    # Act & Assert
    for errors in ([[1, 2]], [[1, 2], [2, 1]]):
        with pytest.raises(ValueError, match="more rows than columns.* or the best single model"):
            bates_granger_combination(errors)
        assert inverse_error_weighting(errors).sum() == pytest.approx(1)


# Bayesian model averaging.


def test_averaging_of_small_examples() -> None:
    # Act
    equal = bayesian_model_averaging([math.log(3), 0], [0, 4], [1, 3])
    unequal = bayesian_model_averaging([math.log(3), 0], [0, 4], [1, 3], prior=[0.25, 0.75])

    # Assert
    np.testing.assert_allclose(equal.weights, [0.75, 0.25], rtol=1e-15)
    assert (equal.mean, equal.variance) == pytest.approx((1, 4.5), rel=1e-15)
    np.testing.assert_allclose(unequal.weights, [0.5, 0.5], rtol=1e-15)
    assert (unequal.mean, unequal.variance) == pytest.approx((2, 6), rel=1e-15)
    assert isinstance(equal.mean, float)
    assert isinstance(equal.variance, float)


def test_averaging_of_several_points_equals_single_calls() -> None:
    # Arrange
    generator = np.random.default_rng(4)
    means, variances = generator.normal(size=(6, 3)), generator.random((6, 3))
    evidences, prior = [-1000, -1001, -999.5], [0.2, 0.5, 0.3]

    # Act
    table = bayesian_model_averaging(evidences, means, variances, prior=prior)

    # Assert
    for i in range(6):
        single = bayesian_model_averaging(evidences, means[i], variances[i], prior=prior)
        assert table.mean[i] == pytest.approx(single.mean, rel=1e-14)
        assert table.variance[i] == pytest.approx(single.variance, rel=1e-14)
    point = bayesian_model_averaging(evidences, means[:1], variances[:1], prior=prior)
    assert np.shape(point.mean) == np.shape(point.variance) == (1,)
    empty = bayesian_model_averaging(evidences, np.ones((0, 3)), np.ones((0, 3)))
    assert empty.weights.shape == (3,)
    assert empty.mean.shape == empty.variance.shape == (0,)


def test_averaging_matches_rational_numbers() -> None:
    # Arrange
    generator = np.random.default_rng(6)
    for _ in range(200):
        count = int(generator.integers(1, 7))
        evidences = generator.normal(0, 10, count) * generator.choice([1, 1, 40], count)
        scale = 10.0 ** generator.integers(-140, 140)
        means = scale * generator.normal(size=count)
        variances = scale**2 * generator.random(count) * generator.integers(0, 2, count)

        # Act
        result = bayesian_model_averaging(evidences, means, variances)

        # Assert
        w = [Fraction(x) for x in result.weights.tolist()]
        m = [Fraction(x) for x in means.tolist()]
        mean = sum(a * b for a, b in zip(w, m, strict=True)) / sum(w)
        variance = sum(
            a * (Fraction(v) + (b - mean) ** 2)
            for a, b, v in zip(w, m, variances.tolist(), strict=True)
        ) / sum(w)
        size = float(sum(a * abs(b) for a, b in zip(w, m, strict=True)))
        assert abs(result.mean - float(mean)) <= 1e-14 * size
        assert result.variance == pytest.approx(float(variance), rel=1e-13, abs=0)


def test_weights_match_the_akaike_weights() -> None:
    # Arrange
    evidences = np.array([-1203.5, -1200, -1210])

    # Act
    result = bayesian_model_averaging(evidences, [0, 0, 0], [1, 1, 1])

    # Assert
    np.testing.assert_allclose(result.weights, akaike_weights(-2 * evidences), rtol=1e-14)


def test_rejected_models_have_no_influence() -> None:
    # Act: huge numbers of a model with the weight 0 would spoil the variance.
    result = bayesian_model_averaging([-math.inf, 0, 0], [1e200, 1, 2], [1e300, 0, 0])
    opposite = [-1.7e308, 1.7e308, 1.7e308]
    huge = bayesian_model_averaging([-math.inf, 0, 0], opposite, [1, 0, 0])
    excluded = bayesian_model_averaging([5000, 0, 1], [9, 0, 0], [9, 1, 1], prior=[0, 0.5, 0.5])

    # Assert
    assert result.weights.tolist() == [0, 0.5, 0.5]
    assert (result.mean, result.variance) == pytest.approx((1.5, 0.25), rel=1e-15)
    assert (huge.mean, huge.variance) == (1.7e308, 0)
    np.testing.assert_allclose(excluded.weights, [0, 0.2689414213699951, 0.7310585786300049])
    assert (excluded.mean, excluded.variance) == (0, 1)


def test_disagreement_is_accurate_for_large_and_equal_means() -> None:
    # Act
    close = bayesian_model_averaging([0, 0], [1e8, 1e8 + 1], [1, 1])

    # Assert: the squares of the means would lose every digit of the first result.
    assert close.variance == 1.25
    generator = np.random.default_rng(10)
    for _ in range(100):
        value = float(generator.normal())
        equal = bayesian_model_averaging(generator.normal(size=4), [value] * 4, [0] * 4)
        assert (equal.mean, equal.variance) == (value, 0)


def test_large_evidence_keeps_the_digits_of_the_prior() -> None:
    # Act
    result = bayesian_model_averaging([1e15, 1e15], [0, 1], [1, 1], prior=[0.3, 0.7])

    # Assert
    np.testing.assert_allclose(result.weights, [0.3, 0.7], rtol=1e-15)


@pytest.mark.parametrize(
    ("arguments", "prior", "error", "message"),
    [
        (([], [], []), None, ValueError, "must not be empty"),
        (([math.nan, 0], [0, 0], [1, 1]), None, ValueError, "NaN or plus infinity"),
        (([math.inf, 0], [0, 0], [1, 1]), None, ValueError, "NaN or plus infinity"),
        (([-math.inf] * 2, [0, 0], [1, 1]), None, ValueError, "at least one model"),
        (([0, -math.inf], [0, 0], [1, 1]), [0, 1], ValueError, "at least one model"),
        (
            ([0, 0], [0, 0, 0], [1, 1, 1]),
            None,
            ValueError,
            "each of the 2 models, not 3: rows are points",
        ),
        (([0, 0], [0, 0], [1]), None, ValueError, "same shape"),
        (([0, 0], [[0, 0]], [1, 1]), None, ValueError, "same shape"),
        (([0, 0], [0, math.nan], [1, 1]), None, ValueError, "means must be finite"),
        (([0, 0], [0, 0], [1, math.inf]), None, ValueError, "variances must be finite"),
        (([0, 0], [0, 0], [1, -1e-9]), None, ValueError, "not be negative"),
        (([0, 0], [0, 0], [1, 1]), [1, 1], ValueError, "sum 1, not 2: divide .* in float64$"),
        (([0, 0], [0, 0], [1, 1]), [1], ValueError, "prior must have one number"),
        (([0, 0], [0, 0], [1, 1]), [True, False], TypeError, "prior"),
        (([0, 0], [0, 0], [1, 1]), [[0.5, 0.5]], UnsupportedCapabilityError, "prior"),
        (([[0, 0]], [0, 0], [1, 1]), None, UnsupportedCapabilityError, "log_evidences"),
        (([0, 0], [[[0, 0]]], [[[1, 1]]]), None, UnsupportedCapabilityError, "dimension"),
        (([0, 0], [-1.7e308, 1.7e308], [1, 1]), None, OverflowError, "exceeds"),
        (([0, 0], [-1e200, 1e200], [1, 1]), None, OverflowError, "exceeds"),
    ],
)
def test_unsuitable_models_raise(
    arguments: tuple[Any, ...], prior: Any, error: type[Exception], message: str
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        bayesian_model_averaging(*arguments, prior=prior)


# Intersection of intervals.


def test_intersection_matches_a_check_of_every_number() -> None:
    # Arrange
    generator = np.random.default_rng(9)
    ends = np.sort(generator.integers(0, 6, size=(300, 3, 2)), axis=-1)
    lower, upper = ends[..., 0], ends[..., 1]

    # Act
    result = interval_intersection(lower, upper, axis=1)

    # Assert
    for i in range(300):
        common = [x for x in range(6) if ((lower[i] <= x) & (x <= upper[i])).all()]
        expected = [min(common), max(common)] if common else [math.nan, math.nan]
        np.testing.assert_array_equal([result.lower[i], result.upper[i]], expected)


def test_intersection_of_special_intervals() -> None:
    # Arrange
    cases = [
        ([0, 1], [1, 2], (1, 1)),
        ([0, 2], [1, 3], (math.nan, math.nan)),
        ([-math.inf, 1], [math.inf, 2], (1, 2)),
        ([-math.inf], [math.inf], (-math.inf, math.inf)),
        ([0, 1], [5, math.inf], (1, 5)),
        ([0, math.nan], [5, 3], (math.nan, math.nan)),
        ([0, 1], [math.nan, 3], (math.nan, math.nan)),
    ]

    # Act & Assert
    for lower, upper, expected in cases:
        result = interval_intersection(lower, upper)
        assert isinstance(result.lower, float)
        assert isinstance(result.upper, float)
        np.testing.assert_array_equal([result.lower, result.upper], expected)


def test_intersection_follows_the_axis() -> None:
    # Arrange
    lower, upper = np.zeros((2, 3, 4)), np.ones((2, 3, 4))
    lower[1, 2, 3] = 0.5

    # Act & Assert
    for axis in range(-3, 3):
        result = interval_intersection(lower, upper, axis=axis)
        np.testing.assert_array_equal(result.lower, lower.max(axis=axis))
        assert result.upper.shape == result.lower.shape
    assert interval_intersection(np.ones((2, 0)), np.ones((2, 0))).lower.shape == (0,)


@pytest.mark.parametrize(
    ("lower", "upper", "options", "error", "message"),
    [
        ([2, 0], [1, 5], {}, ValueError, "swapped"),
        ([0.1 + 0.2], [0.3], {}, ValueError, "differ only by rounding"),
        ([math.inf], [math.inf], {}, ValueError, "infinity"),
        ([-math.inf], [-math.inf], {}, ValueError, "infinity"),
        ([1, 2], [3], {}, ValueError, "same shape"),
        ([], [], {}, ValueError, "at least one interval"),
        (np.ones((0, 0)), np.ones((0, 0)), {}, ValueError, "at least one interval"),
        ([1], [2], {"axis": 1}, ValueError, "out of range"),
        ([1], [2], {"axis": 0.0}, TypeError, "axis"),
        ([1], [2], {"axis": None}, TypeError, "axis"),
    ],
)
def test_unsuitable_intervals_raise(
    lower: Any, upper: Any, options: dict[str, Any], error: type[Exception], message: str
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        interval_intersection(lower, upper, **options)


# Polynomial chaos basis.


def exact_polynomials(kind: str, degree: int, x: Fraction) -> list[float]:
    """Use the recursions of the polynomials that are not normalized."""
    values = [Fraction(1), x]
    for k in range(1, degree):
        if kind == "hermite":
            values.append(x * values[k] - k * values[k - 1])
        else:
            values.append(((2 * k + 1) * x * values[k] - k * values[k - 1]) / (k + 1))
    with localcontext() as context:
        context.prec = 60
        result = []
        for k, value in enumerate(values[: degree + 1]):
            square = Decimal(math.factorial(k)) if kind == "hermite" else 1 / Decimal(2 * k + 1)
            decimal = Decimal(value.numerator) / Decimal(value.denominator)
            result.append(float(decimal / square.sqrt()))
    return result


def test_basis_of_small_examples() -> None:
    # Act
    legendre = polynomial_chaos_basis([0.5], 3, polynomials="legendre")
    hermite = polynomial_chaos_basis([[2, 3]], 2)

    # Assert
    expected = [1, math.sqrt(3) / 2, -math.sqrt(5) / 8, -7 * math.sqrt(7) / 16]
    np.testing.assert_allclose(legendre.values, [expected], rtol=1e-15)
    assert legendre.degrees.tolist() == [[0], [1], [2], [3]]
    expected = [1, 2, 3, 3 / math.sqrt(2), 6, 8 / math.sqrt(2)]
    np.testing.assert_allclose(hermite.values, [expected], rtol=1e-15)
    assert hermite.degrees.dtype == np.int64


@pytest.mark.parametrize("variables", [1, 2, 3, 5])
@pytest.mark.parametrize("degree", [0, 1, 2, 4])
def test_order_of_the_polynomials(variables: int, degree: int) -> None:
    # Arrange: sort by the total degree, then by falling degrees of the first variables.
    every = [d for d in itertools.product(range(degree + 1), repeat=variables) if sum(d) <= degree]
    every.sort(key=lambda d: (sum(d), [-x for x in d]))

    # Act
    basis = polynomial_chaos_basis(np.ones((2, variables)), degree)

    # Assert
    assert basis.degrees.tolist() == [list(d) for d in every]
    assert basis.values.shape == (2, math.comb(variables + degree, degree))


@pytest.mark.parametrize(
    ("kind", "points"), [("hermite", [-6.5, 0.0, 0.3, 11.0]), ("legendre", [-1.0, -0.99, 0.3, 1.0])]
)
def test_high_degrees_match_rational_numbers(kind: Any, points: list[float]) -> None:
    # Act
    values = polynomial_chaos_basis(points, 180, polynomials=kind).values

    # Assert: near a root, compare with the size of the neighboring degrees.
    expected = np.array([exact_polynomials(kind, 180, Fraction(x)) for x in points])
    size = np.maximum(np.abs(expected[:, 1:]), np.abs(expected[:, :-1]))
    assert (np.abs(values - expected)[:, 1:] <= 1e-12 * size).all()


@pytest.mark.parametrize("kind", ["hermite", "legendre"])
def test_basis_is_orthonormal(kind: Any) -> None:
    # Arrange: this quadrature is exact for products of two of the polynomials.
    module = np.polynomial.hermite_e if kind == "hermite" else np.polynomial.legendre
    gauss = module.hermegauss if kind == "hermite" else module.leggauss
    nodes, weights = gauss(8)
    points = np.array(list(itertools.product(nodes, repeat=2)))
    shares = np.outer(weights, weights).ravel() / weights.sum() ** 2

    # Act
    values = polynomial_chaos_basis(points, 6, polynomials=kind).values

    # Assert
    products = values.T @ (shares[:, np.newaxis] * values)
    np.testing.assert_allclose(products, np.eye(values.shape[1]), atol=1e-13)


def test_coefficients_give_the_mean_and_the_variance() -> None:
    # Arrange: for two standard normal variables, (x + y)² has the mean 2 and the variance 8.
    points = np.random.default_rng(7).normal(size=(50, 2))
    basis = polynomial_chaos_basis(points, 2)

    # Act
    coefficients = np.linalg.lstsq(basis.values, points.sum(axis=1) ** 2)[0]

    # Assert
    expected = [2, 0, 0, math.sqrt(2), 2, math.sqrt(2)]
    np.testing.assert_allclose(coefficients, expected, atol=1e-12)


def test_basis_of_special_sizes() -> None:
    # Act & Assert
    assert polynomial_chaos_basis([], 2).values.shape == (0, 3)
    assert polynomial_chaos_basis(np.ones((0, 4)), 2).values.shape == (0, 15)
    assert polynomial_chaos_basis([5, 6], 0).values.tolist() == [[1], [1]]
    assert np.isfinite(polynomial_chaos_basis([1.7], 1000).values).all()


@pytest.mark.parametrize("size", [300, 1000, 20_000])
def test_basis_that_is_too_large_raises_quickly(size: int) -> None:
    # Act & Assert: some of these numbers of columns have thousands of digits.
    assert math.comb(2 * size, size) > sys.maxsize
    with pytest.raises(MemoryError, match="more elements than an array can hold"):
        polynomial_chaos_basis(np.zeros((1, size)), size)


@pytest.mark.parametrize("polynomials", ["hermite", "legendre"])
@pytest.mark.parametrize(
    ("points", "variables", "degree"), [(0, 30, 4), (300, 10, 5), (200_000, 1, 10), (200_000, 2, 2)]
)
def test_calculation_needs_little_more_memory_than_the_results(
    points: int, variables: int, degree: int, polynomials: str
) -> None:
    # Arrange
    table = np.random.default_rng(13).uniform(-1, 1, size=(points, variables))
    polynomial_chaos_basis(table[:1], 1, polynomials=polynomials)

    # Act
    tracemalloc.start()
    basis = polynomial_chaos_basis(table, degree, polynomials=polynomials)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    # Assert
    assert peak < 1.5 * (basis.values.nbytes + basis.degrees.nbytes)


@pytest.mark.parametrize("size", [1, 40, 100, 2**18])
def test_blocks_do_not_change_the_result(size: int, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: the 20 polynomials need more than the smallest block.
    monkeypatch.setattr("axilentra.probability._polynomial_chaos_basis_numpy._BLOCK_SIZE", size)
    table = np.random.default_rng(13).normal(size=(13, 3))

    # Act
    values = polynomial_chaos_basis(table, 3).values

    # Assert
    for point, row in zip(table, values, strict=True):
        np.testing.assert_array_equal(row, polynomial_chaos_basis([point], 3).values[0])


def test_refused_memory_is_explained(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    def refuse(*_args: Any, **_options: Any) -> None:
        raise MemoryError

    monkeypatch.setattr("axilentra.probability._polynomial_chaos_basis_numpy.np.empty", refuse)

    # Act & Assert
    with pytest.raises(MemoryError, match="10 columns and needs 4e-07 GB"):
        polynomial_chaos_basis([[1, 2]] * 3, 3)


@pytest.mark.parametrize(
    ("points", "degree", "options", "error", "message"),
    [
        ([1, math.nan], 2, {}, ValueError, "finite"),
        ([math.inf], 2, {}, ValueError, "finite"),
        (np.ones((3, 0)), 2, {}, ValueError, "at least one variable"),
        ([1], -1, {}, ValueError, "degree"),
        ([1], 1.0, {}, TypeError, "degree"),
        ([1], True, {}, TypeError, "degree"),
        ([1], 1, {"polynomials": None}, TypeError, "polynomials must be a string"),
        ([1], 1, {"polynomials": "laguerre"}, ValueError, "'hermite' or 'legendre'"),
        ([1 + 1e-15], 1, {"polynomials": "legendre"}, ValueError, "between -1 and 1"),
        (np.ones((2, 2, 2)), 1, {}, UnsupportedCapabilityError, "dimension"),
        ([1e200], 2, {}, OverflowError, "exceeds"),
    ],
)
def test_unsuitable_points_raise(
    points: Any, degree: Any, options: dict[str, Any], error: type[Exception], message: str
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        polynomial_chaos_basis(points, degree, **options)
