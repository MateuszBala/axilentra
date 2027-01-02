"""Contract and reference tests of the methods for incomplete knowledge of probabilities.

The references follow the definitions with rational numbers: all pairs of sets for
Dempster's rule, and all vertices of the set of distributions for the expected value.
"""

import itertools
import math
from collections.abc import Callable
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from axilentra import vectorization_checks as checks
from axilentra.errors import UnknownBackendError, UnsupportedCapabilityError
from axilentra.probability import (
    dempster_shafer_combination,
    interval_probability_expectation,
)
from axilentra.registry import get_method
from axilentra.results import DempsterShaferCombination

pytestmark = pytest.mark.consistency

# Each method as a function of one argument, with a valid value of this argument. All
# values stay valid if they are replaced by BINARY.
INPUTS: dict[tuple[str, str], tuple[Callable[..., Any], Any]] = {
    ("dempster_shafer_combination", "masses"): (
        dempster_shafer_combination,
        [[0, 0, 1, 0], [0, 0, 0, 1]],
    ),
    ("interval_probability_expectation", "values"): (
        lambda v, **o: interval_probability_expectation(v, [0, 0.25], [0.5, 1], **o),
        [3, 1],
    ),
    ("interval_probability_expectation", "lower"): (
        lambda x, **o: interval_probability_expectation([3, 5], x, [1, 1], **o),
        [0, 1],
    ),
    ("interval_probability_expectation", "upper"): (
        lambda x, **o: interval_probability_expectation([3, 5], [0, 0], x, **o),
        [1, 1],
    ),
}


def flatten(result: Any) -> list[Any]:
    """Return all fields of a result as lists."""
    return [np.asarray(getattr(result, name)).tolist() for name in result.__slots__]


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


@pytest.mark.parametrize(("name", "argument"), INPUTS)
def test_every_real_type_gives_the_same_result(name: str, argument: str) -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    function, value = INPUTS[name, argument]
    array = np.asarray(value)
    expected = flatten(function(array.astype(float)))
    frame = (pd.Series if array.ndim == 1 else pd.DataFrame)(array)
    frame.index = frame.index[::-1]
    (backend,) = get_method(f"probability.{name}").backends
    dtypes = set(backend.capabilities.dtypes)

    # Act & Assert
    assert flatten(function(value)) == expected
    assert flatten(function(frame)) == expected
    assert flatten(function(np.repeat(array, 2, axis=0)[::2])) == expected
    assert {"int16", "uint64", "float32"} <= dtypes
    for dtype in dtypes - {"bool"} | {">f8"}:
        assert flatten(function(array.astype(dtype))) == expected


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
        array.astype(object),
        np.ma.masked_array(array, np.ones_like(array)),
        "12",
        3,
        None,
    ]
    if argument != "values":
        unsuitable.append(array > 0.5)
    for values in unsuitable:
        with pytest.raises(TypeError, match=rf"^{argument}\b"):
            function(values)
    with pytest.raises(UnsupportedCapabilityError, match=rf"^{argument} must have"):
        function(np.ones((2, 2, 2)))
    with pytest.raises(OverflowError):
        function(np.full(array.shape, 10**400, dtype=object).tolist())


def test_input_is_not_modified_and_not_shared(method: tuple[Callable[..., Any], Any]) -> None:
    # Arrange
    function, argument = method
    array = np.asarray(argument, dtype=float)
    copy = array.copy()

    # Act
    results = [function(array)]
    if array.ndim == 2:
        results.append(function(array[:1]))

    # Assert
    np.testing.assert_array_equal(array, copy)
    for result in results:
        for name in result.__slots__:
            assert not np.shares_memory(getattr(result, name), array)


def test_registered_metadata() -> None:
    # Assert
    assert get_method("probability.dempster_shafer_combination").catalog_ids == ("C0117",)
    assert get_method("probability.interval_probability_expectation").catalog_ids == ("C0282",)


def make_sources(n: int) -> tuple[np.ndarray]:
    """Return two sources with n subsets, where n is a power of 2."""
    masses = np.arange(2 * n).reshape(2, n) % 7 + 1.0
    masses[:, 0] = 0
    return (masses / masses.sum(axis=1, keepdims=True),)


def make_intervals(n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return values and intervals of probabilities around equal ones."""
    x = np.arange(n)
    return (x * 7 % 11 - 4.0, (x % 3) / (2 * n), (2 + x % 2) / (2 * n))


def test_combination_is_vectorized() -> None:
    # Arrange
    def run(masses: np.ndarray) -> np.ndarray:
        return dempster_shafer_combination(masses).belief

    def refer(masses: np.ndarray) -> np.ndarray:
        return np.array([float(x) for x in combine_exactly(masses.tolist())[1]])

    # Act: the rule needs 3^d products for d outcomes, so compare the steps with them.
    products = (3**12 - 3**6) / (2**12 - 2**6)
    results = [
        checks.check_source(run),
        checks.check_interpreter_scaling(
            run, make_sources, sizes=(2**6, 2**12), max_ops_per_element=0.1 * products
        ),
        checks.check_output_type(run, make_sources, n=256),
        checks.check_no_input_mutation(run, make_sources, n=256),
        checks.check_matches_reference(run, refer, make_sources, sizes=(2, 4, 16, 64)),
    ]

    # Assert
    assert all(result.passed for result in results), checks.format_report(results)


def test_expectation_is_vectorized() -> None:
    # Act & Assert
    checks.assert_vectorized(
        lambda v, low, high: interval_probability_expectation(v, low, high).lower,
        make_intervals,
        reference=lambda v, low, high: float(expect_exactly(v, low, high)[0]),
        edge_sizes=(4,),
        reference_sizes=(4, 17, 100),
    )


def test_strict_floating_point_settings_have_no_effect() -> None:
    # Arrange: these numbers underflow, or could overflow, in an intermediate step.
    masses = [[0, 1e-200, 1e-200, 1], [0, 1e-200, 1, 1e-200]]
    largest, p = np.finfo(float).max, [0.8500737920007034, 0.14992620799929665]
    intervals = [
        ([1.7e308, -1.7e308, 5e-324], [0.1, 0.2, 0], [0.7, 0.9, 1e-300]),
        ([1, 2, 3], [1e-310, 1, 5e-7], [1, 1, 1]),
        ([largest, largest], p, p),
    ]

    def run() -> list[Any]:
        limits = [interval_probability_expectation(*case) for case in intervals]
        return [dempster_shafer_combination(masses), *limits]

    # Act
    expected = run()
    with np.errstate(all="raise"):
        result = run()
        with pytest.raises(ValueError, match="sum inf"):
            dempster_shafer_combination([[0, 1e308, 1e308, 0]])

    # Assert
    assert [flatten(x) for x in result] == [flatten(x) for x in expected]
    assert result[-1].lower == result[-1].upper == largest


# Combination with Dempster's rule.


def combine_exactly(masses: Any) -> tuple[list[Fraction], list[Fraction], list[Fraction], Fraction]:
    """Follow the definition for all pairs of sets."""
    size = len(masses[0])
    products = {i: Fraction(x) for i, x in enumerate(masses[0]) if x}
    for source in masses[1:]:
        new: dict[int, Fraction] = {}
        for (a, x), (b, y) in itertools.product(products.items(), enumerate(source)):
            new[a & b] = new.get(a & b, Fraction(0)) + x * Fraction(y)
        products = new
    conflict = products.pop(0, Fraction(0))
    agreement = sum(products.values(), Fraction(0))
    result = [products.get(i, Fraction(0)) / agreement for i in range(size)]
    belief = [
        sum((result[b] for b in range(size) if b & ~a == 0), Fraction(0)) for a in range(size)
    ]
    plausibility = [
        sum((result[b] for b in range(size) if b & a), Fraction(0)) for a in range(size)
    ]
    return result, belief, plausibility, conflict / (conflict + agreement)


def assert_exact(result: DempsterShaferCombination, masses: Any, tolerance: float = 1e-13) -> None:
    """Compare a result with rational numbers; zeros must be exact."""
    combined, belief, plausibility, conflict = combine_exactly(np.asarray(masses).tolist())
    for actual, expected in (
        (result.masses, combined),
        (result.belief, belief),
        (result.plausibility, plausibility),
    ):
        np.testing.assert_allclose(actual, [float(x) for x in expected], rtol=tolerance, atol=0)
    assert result.conflict == pytest.approx(float(conflict), rel=0, abs=1e-14)
    assert isinstance(result.conflict, float)


def draw_sources(generator: np.random.Generator, sources: int, outcomes: int) -> np.ndarray:
    """Return random masses of very different size, with many zeros."""
    shape = (sources, 2**outcomes)
    masses = 10.0 ** generator.uniform(-12, 0, shape) * (generator.random(shape) < 0.6)
    masses[:, 0] = 0
    masses[:, -1] += 1e-3
    return masses / masses.sum(axis=1, keepdims=True)


def test_combination_of_a_small_example() -> None:
    # Act
    result = dempster_shafer_combination([[0, 0.6, 0, 0.4], [0, 0, 0.5, 0.5]])

    # Assert
    np.testing.assert_allclose(result.masses, [0, 3 / 7, 2 / 7, 2 / 7], rtol=1e-15)
    np.testing.assert_allclose(result.belief, [0, 3 / 7, 2 / 7, 1], rtol=1e-15)
    np.testing.assert_allclose(result.plausibility, [0, 5 / 7, 4 / 7, 1], rtol=1e-15)
    assert result.conflict == pytest.approx(0.3, rel=1e-15)


def test_example_of_zadeh() -> None:
    # Arrange: both sources exclude what the other one believes.
    sources = np.zeros((2, 8))
    sources[0, [1, 2]] = sources[1, [4, 2]] = 0.99, 0.01

    # Act
    result = dempster_shafer_combination(sources)
    careful = dempster_shafer_combination(0.99 * sources + 0.01 * np.eye(8)[7])

    # Assert
    assert result.masses.tolist() == [0, 0, 1, 0, 0, 0, 0, 0]
    assert result.conflict == pytest.approx(0.9999, rel=1e-15)
    assert careful.masses[2] == pytest.approx(29601 / 1999801, rel=1e-13)
    assert careful.masses[1] == pytest.approx(980100 / 1999801, rel=1e-13)


@pytest.mark.parametrize("outcomes", [1, 2, 3, 5, 6])
def test_combination_matches_rational_numbers(outcomes: int) -> None:
    # Arrange
    generator = np.random.default_rng(outcomes)

    # Act & Assert
    for sources in (1, 2, 3, 6):
        masses = draw_sources(generator, sources, outcomes)
        assert_exact(dempster_shafer_combination(masses), masses)


def test_combination_of_many_outcomes(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: small blocks lead to many recursive steps.
    masses = draw_sources(np.random.default_rng(1), 3, 7)
    expected = dempster_shafer_combination(masses)

    # Act & Assert
    for block in (0, 1, 4):
        monkeypatch.setattr(
            "axilentra.probability._dempster_shafer_combination_numpy._BLOCK_OUTCOMES", block
        )
        result = dempster_shafer_combination(masses)
        assert_exact(result, masses)
        np.testing.assert_allclose(result.masses, expected.masses, rtol=1e-14, atol=0)


def test_combination_of_twelve_outcomes_by_commonalities() -> None:
    # Arrange: the sum of the masses of all supersets is multiplied by the rule.
    masses = make_sources(2**12)[0]

    def add_supersets(numbers: np.ndarray) -> np.ndarray:
        sums = numbers.copy()
        for i in range(12):
            parts = sums.reshape(-1, 2, 2**i)
            parts[:, 0] += parts[:, 1]
        return sums

    # Act
    result = dempster_shafer_combination(masses)

    # Assert
    product = add_supersets(masses[0]) * add_supersets(masses[1])
    actual = add_supersets(result.masses) * (1 - result.conflict)
    np.testing.assert_allclose(actual[1:], product[1:], rtol=1e-13)


def test_order_of_the_sources_does_not_matter() -> None:
    # Arrange
    masses = draw_sources(np.random.default_rng(2), 5, 4)
    expected = dempster_shafer_combination(masses)

    # Act & Assert
    for order in itertools.islice(itertools.permutations(range(5)), 0, 120, 7):
        result = dempster_shafer_combination(masses[list(order)])
        np.testing.assert_allclose(result.masses, expected.masses, rtol=1e-14, atol=0)
        assert result.conflict == pytest.approx(expected.conflict, rel=1e-14)
    first = dempster_shafer_combination(masses[:2])
    both = dempster_shafer_combination(np.vstack((first.masses, masses[2:])))
    np.testing.assert_allclose(both.masses, expected.masses, rtol=1e-14, atol=0)


def test_products_of_tiny_masses_are_not_lost() -> None:
    # Arrange: the products are far below the range of double precision, but not the result.
    masses = np.zeros((3, 16))
    masses[0, [1, 8]] = 1, 1e-64
    masses[1, [1, 8, 2]] = 1e-162, 1e-130, 1
    masses[2, [1, 8, 4]] = 1e-162, 1e-130, 1

    # Act & Assert
    for order in itertools.permutations(range(3)):
        result = dempster_shafer_combination(masses[list(order)])
        np.testing.assert_allclose(result.masses[[1, 8]], [0.5, 0.5], rtol=1e-13)


@pytest.mark.parametrize("count", [100, 160, 400])
def test_lost_masses_never_change_the_result_silently(count: int) -> None:
    # Arrange: many sources for one outcome are followed by as many for the other one.
    first, second = [0, 0.99, 0.01, 0], [0, 0.01, 0.99, 0]
    blocks = [first] * count + [second] * count

    # Act
    mixed = dempster_shafer_combination([first, second] * count)

    # Assert
    np.testing.assert_allclose(mixed.masses, [0, 0.5, 0.5, 0], rtol=1e-12)
    if count == 100:
        result = dempster_shafer_combination(blocks)
        np.testing.assert_allclose(result.masses, mixed.masses, rtol=1e-12)
    else:
        with pytest.raises(ValueError, match="another order"):
            dempster_shafer_combination(blocks)
    # An outcome that stays without support can disappear.
    assert dempster_shafer_combination([first] * count * 5).masses.tolist() == [0, 1, 0, 0]


def test_very_many_sources_are_not_refused() -> None:
    # Arrange: rounding errors of the check must not grow with the number of sources.
    pairs = {0.99: [[0, 0.99, 0.01, 0], [0, 0.01, 0.99, 0]], 0.6: [[0, 0.6, 0.4, 0]] * 2}
    pairs[0.6][1] = [0, 0.4, 0.6, 0]

    # Act & Assert
    for pair in pairs.values():
        result = dempster_shafer_combination(pair * 15_000)
        np.testing.assert_allclose(result.masses, [0, 0.5, 0.5, 0], rtol=1e-9)


def test_rounding_of_the_smallest_numbers_is_not_silent() -> None:
    # Arrange: masses below 2.2e-308 lose digits, and their errors cancel in the
    # plausibility of each outcome.
    sources = np.zeros((3, 32))
    sources[0, [3, 12, 5, 10, 16]] = 1.6e-160, 1.6e-160, 1.4e-160, 1.4e-160, 1
    sources[1, [15, 16]] = 5e-324 / 1e-160, 1
    sources[2, [15, 16]] = 1, 1e-200

    # Act & Assert
    exact = float(combine_exactly(sources[[0, 1, 2, 2]].tolist())[1][3])
    result = dempster_shafer_combination(sources[[0, 2, 1, 2]])
    assert result.belief[3] == pytest.approx(exact, rel=1e-12)
    with pytest.raises(ValueError, match="another order"):
        dempster_shafer_combination(sources[[0, 1, 2, 2]])


def test_properties_of_the_combination() -> None:
    # Arrange
    generator = np.random.default_rng(3)
    for _ in range(100):
        masses = draw_sources(generator, int(generator.integers(1, 5)), 4)

        # Act
        result = dempster_shafer_combination(masses)
        ignorant = dempster_shafer_combination(np.vstack((masses, np.eye(16)[-1])))

        # Assert
        assert result.masses[0] == result.belief[0] == result.plausibility[0] == 0
        assert result.belief[-1] == result.plausibility[-1] == 1
        assert (result.belief <= result.plausibility).all()
        np.testing.assert_allclose(result.belief + result.plausibility[::-1], 1, atol=1e-14)
        np.testing.assert_allclose(ignorant.masses, result.masses, rtol=1e-14, atol=0)


def test_single_source_is_returned_unchanged() -> None:
    # Arrange
    masses = np.array([[-0.0, 0.1, 0.2, 0.7 + 9e-7]])

    # Act
    result = dempster_shafer_combination(masses)

    # Assert
    assert result.masses.tolist() == masses[0].tolist()
    assert not np.signbit(result.masses).any()
    assert result.conflict == 0
    np.testing.assert_allclose(result.belief, [0, 0.1, 0.2, 1])
    np.testing.assert_allclose(result.plausibility, [0, 0.8, 0.9, 1], rtol=2e-6)
    large = dempster_shafer_combination([[0, 0.5, 0, 0.5 + 9e-7, 0, 0, 0, 0]])
    assert large.belief[3] == large.plausibility[3] == 1


@pytest.mark.parametrize("change", [-9e-7, 9e-7])
def test_rounded_sums_cancel(change: float) -> None:
    # Arrange: a difference of 1 and the conflict would multiply the change by 10,000.
    sources = np.zeros((2, 8))
    sources[0, [1, 2]] = sources[1, [4, 2]] = 0.99, 0.01
    expected = dempster_shafer_combination(sources)

    # Act
    result = dempster_shafer_combination(sources * (1 + change))

    # Assert
    np.testing.assert_allclose(result.masses, expected.masses, rtol=1e-14)
    assert result.conflict == pytest.approx(expected.conflict, rel=1e-14)
    single = np.random.default_rng(0).random(256, dtype=np.float32)
    single[0] = 0
    assert dempster_shafer_combination([single / single.sum()]).conflict == 0


def test_strong_contradictions() -> None:
    # Act & Assert: the digits do not depend on the conflict until the numbers underflow.
    for agreement in (1e-12, 1e-100, 1e-280):
        masses = [[0, 1, 0, agreement], [0, 0, 1, 2 * agreement]]
        result = dempster_shafer_combination(masses)
        np.testing.assert_allclose(result.masses[1:3], [2 / 3, 1 / 3], rtol=1e-11)
        assert result.conflict <= 1
    with pytest.raises(ValueError, match="contradict each other completely, because each outcome"):
        dempster_shafer_combination([[0, 1, 0, 0], [0, 0, 1, 0]])
    strong = [[0, 1, 0, 1e-300], [0, 0, 1, 1e-300]]
    many = [[0, 0.99, 0.01, 0]] * 170 + [[0, 0, 1, 0]]
    for masses in (strong, many):
        with pytest.raises(ValueError, match="too strongly for double precision: .* another order"):
            dempster_shafer_combination(masses)
    assert dempster_shafer_combination(many[::-1]).masses.tolist() == [0, 0, 1, 0]


@pytest.mark.parametrize(
    ("masses", "error", "message"),
    [
        ([0, 0.5, 0.5, 0], UnsupportedCapabilityError, "one row for each source"),
        (np.ones((0, 4)), ValueError, "at least one row"),
        (
            [[0, 0.5, 0.5]],
            ValueError,
            r"2\*\*d columns for d outcomes, .* not 3: .* has the column 2\*\*i",
        ),
        ([[1.0]], ValueError, "columns for d outcomes, .* not 1"),
        (np.ones((2, 0)), ValueError, "columns for d outcomes, .* not 0"),
        ([[0, math.nan, 0, 1]], ValueError, "masses must be finite"),
        ([[0, math.inf, 0, 1]], ValueError, "masses must be finite"),
        (
            [[0, 1, 0, 0], [0, 1, 0, -1e-17]],
            ValueError,
            "source 1, counted from 0, has -1e-17 in the column 3",
        ),
        (
            [[0, 1, 0, 0], [0.1, 0.9, 0, 0]],
            ValueError,
            "empty set, but source 1, counted from 0, has 0.1",
        ),
        (
            [[0, 1, 0, 0], [0, 0.3, 0.3, 0.3]],
            ValueError,
            "source 1, counted from 0, have the sum 0.9: give the missing",
        ),
        ([[0, 1, 0, 2e-6]], ValueError, "the sum 1.000002: divide"),
        ([[0, 50, 0, 50]], ValueError, "sum 100: divide rounded numbers or percentages"),
        ([[0, 1], [0]], ValueError, "masses must have rows of equal length"),
    ],
)
def test_unsuitable_masses_raise(masses: Any, error: type[Exception], message: str) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        dempster_shafer_combination(masses)


# Expected value for intervals of probabilities.


def expect_exactly(values: Any, lower: Any, upper: Any) -> tuple[Fraction, Fraction]:
    """Move the free probability to the smallest, or to the largest values first."""
    v, low, high = (
        [Fraction(x) for x in np.asarray(a, dtype=float).tolist()] for a in (values, lower, upper)
    )
    results = []
    for sign in (1, -1):
        rest, total = 1 - sum(low), sum(p * x for p, x in zip(low, v, strict=True))
        for i in sorted(range(len(v)), key=lambda i: sign * v[i]):
            part = min(rest, high[i] - low[i])
            rest, total = rest - part, total + part * v[i]
        assert rest == 0
        results.append(total)
    return results[0], results[1]


def check_all_vertices(values: Any, lower: Any, upper: Any) -> tuple[Fraction, Fraction]:
    """Compute the expected value for every vertex of the set of distributions."""
    v, low, high = ([Fraction(float(x)) for x in a] for a in (values, lower, upper))
    count, results = len(v), []
    for free in range(count):
        ends = [(low[i], high[i]) for i in range(count) if i != free]
        for others in itertools.product(*ends):
            p = list(others)
            p.insert(free, 1 - sum(others))
            if low[free] <= p[free] <= high[free]:
                results.append(sum((a * b for a, b in zip(p, v, strict=True)), Fraction(0)))
    return min(results), max(results)


def draw_intervals(
    generator: np.random.Generator, count: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return random values and intervals around a random distribution."""
    p = generator.dirichlet(np.full(count, generator.choice([0.1, 1, 10])))
    width = generator.choice([1e-9, 0.01, 0.3]) * generator.random((2, count))
    values = generator.choice([1e-300, 1, 1e308]) * generator.uniform(-1, 1, count)
    if generator.random() < 0.3:
        values = np.round(values / np.abs(values).max() * 2)
    return values, np.maximum(p - width[0], 0), np.minimum(p + width[1], 1)


def test_expectation_of_small_examples() -> None:
    # Arrange
    cases = [
        ([-10, 5, 20], [0.1, 0.3, 0.2], [0.4, 0.6, 0.5], (2, 11)),
        # No distribution reaches the upper ends 0.9.
        ([1, 2, 3], [0, 0, 0.5], [0.9, 0.9, 0.6], (2, 2.6)),
        ([7], [0.2], [1], (7, 7)),
        ([3, 1, 2], [0, 0, 0], [1, 1, 1], (1, 3)),
        ([1, 2, 4], [0.25, 0.25, 0.5], [0.25, 0.25, 0.5], (2.75, 2.75)),
        ([True, False, True], [0.1, 0.2, 0.3], [0.5, 0.5, 0.5], (0.5, 0.8)),
    ]

    # Act & Assert
    for values, lower, upper, expected in cases:
        result = interval_probability_expectation(values, lower, upper)
        assert (result.lower, result.upper) == pytest.approx(expected, rel=1e-15)
        assert isinstance(result.lower, float)
        assert isinstance(result.upper, float)


def test_expectation_matches_rational_numbers() -> None:
    # Arrange
    generator = np.random.default_rng(4)
    for _ in range(400):
        count = int(generator.integers(1, 7))
        case = draw_intervals(generator, count)
        if not math.fsum(case[1]) <= 1 <= math.fsum(case[2]):
            continue
        exact = expect_exactly(*case)

        # Act
        result = interval_probability_expectation(*case)

        # Assert
        assert exact == check_all_vertices(*case)
        size = float(np.abs(case[0]).max())
        assert abs(result.lower - float(exact[0])) <= 1e-15 * size + 5e-324
        assert abs(result.upper - float(exact[1])) <= 1e-15 * size + 5e-324
        assert result.lower <= result.upper


@pytest.mark.parametrize("kind", ["equal", "random", "misleading"])
def test_expectation_of_many_outcomes(kind: str) -> None:
    # Arrange: rounding errors must not grow with the number of outcomes.
    count = 30_000
    generator = np.random.default_rng(5)
    values = generator.normal(size=count)
    lower, upper = np.full(count, 0.5 / count), np.full(count, 1.5 / count)
    if kind == "random":
        p = generator.dirichlet(np.ones(count))
        lower, upper = p * generator.random(count), p * (1 + generator.random(count))
    if kind == "misleading":
        # After the first outcome, rounded sums ignore all other widths.
        values = np.arange(count) / count
        lower, upper = np.zeros(count), np.full(count, 1e-17)
        upper[0], upper[-1] = 1 - 1e-13, 1

    # Act
    result = interval_probability_expectation(values, lower, upper)

    # Assert
    exact = expect_exactly(values, lower, upper)
    size = np.abs(values).max()
    assert abs(result.lower - float(exact[0])) <= 1e-15 * size
    assert abs(result.upper - float(exact[1])) <= 1e-15 * size


def test_expectation_matches_linear_programming() -> None:
    # Arrange
    optimize = pytest.importorskip("scipy.optimize")
    generator = np.random.default_rng(6)
    for _ in range(20):
        p = generator.dirichlet(np.ones(8))
        lower, upper = p * generator.random(8), np.minimum(p + 0.2 * generator.random(8), 1)
        values = generator.normal(size=8)

        # Act
        result = interval_probability_expectation(values, lower, upper)

        # Assert
        for sign, actual in ((1, result.lower), (-1, result.upper)):
            program = optimize.linprog(
                sign * values, A_eq=[[1] * 8], b_eq=[1], bounds=list(zip(lower, upper, strict=True))
            )
            assert actual == pytest.approx(sign * program.fun, abs=1e-9)


def test_very_different_values() -> None:
    # Act & Assert: the scaling must keep the small value.
    result = interval_probability_expectation([1e308, 1e-20], [0, 0], [1, 1])
    assert (result.lower, result.upper) == (1e-20, 1e308)
    result = interval_probability_expectation([1.7e308, 1.7e308], [0.1, 0.1], [0.9, 0.9])
    assert (result.lower, result.upper) == (1.7e308, 1.7e308)
    result = interval_probability_expectation([5e-324, 1e-323], [0, 0], [1, 1])
    assert (result.lower, result.upper) == (5e-324, 1e-323)
    # The products of the smallest numbers underflow without scaling, and an impossible
    # outcome must not change the scale.
    for impossible in (0, 1e300):
        values, p = [0, *[2e-323] * 9, impossible], [*[0.1] * 10, 0]
        assert interval_probability_expectation(values, p, p).lower == 2e-323
    # Dividing by the largest value would remove most digits of the other one.
    p = [2.0**-1070, 1]
    result = interval_probability_expectation([2.0**1000, 1.1 * 2.0**-70], p, p)
    assert result.lower * 2.0**70 == pytest.approx(2.1, rel=1e-15)


def test_rounding_cannot_give_an_impossible_result() -> None:
    # Arrange: without a correction, the first result is above all values, and in the
    # second case the upper end is below the lower end.
    fifth = [0.2] * 5
    lower = [0.16482034005451718, 0.8351796599454826]
    upper = [0.16482034005451723, 0.8351796599454829]

    # Act
    equal = interval_probability_expectation([0.1] * 5, fifth, fifth)
    narrow = interval_probability_expectation([0.8, 0.9], lower, upper)

    # Assert
    assert equal.lower == equal.upper == 0.1
    assert narrow.lower <= narrow.upper


def test_properties_of_the_expectation() -> None:
    # Arrange
    generator = np.random.default_rng(7)
    for _ in range(50):
        p = generator.dirichlet(np.ones(6))
        lower, upper = 0.8 * p, np.minimum(1.3 * p, 1)
        values, order = generator.normal(size=6), generator.permutation(6)

        # Act
        result = interval_probability_expectation(values, lower, upper)
        mirrored = interval_probability_expectation(-values, lower, upper)
        mixed = interval_probability_expectation(values[order], lower[order], upper[order])
        wider = interval_probability_expectation(values, 0.7 * p, np.minimum(1.4 * p, 1))

        # Assert
        assert (mirrored.lower, mirrored.upper) == (-result.upper, -result.lower)
        assert (mixed.lower, mixed.upper) == pytest.approx((result.lower, result.upper), abs=1e-15)
        assert wider.lower <= result.lower <= p @ values <= result.upper <= wider.upper


def test_ends_that_miss_the_sum_by_rounding_are_divided() -> None:
    # Arrange: a rare outcome with a huge value. Giving it the missing probability of
    # 6.5e-9 would change the result from -1 to -7.5.
    rounded = np.array([0.1, 0.2, 0.7, 1e-9], dtype=np.float32)
    values = [0, 0, 0, -1e9]

    # Act & Assert
    result = interval_probability_expectation(values, rounded, rounded)
    assert result.lower == result.upper == pytest.approx(-1, rel=1e-7)
    for change in (-9e-7, 9e-7):
        p = np.array([0.5, 0.3, 0.2]) * (1 + change)
        lower, upper = (p, np.ones(3)) if change > 0 else (np.zeros(3), p)
        result = interval_probability_expectation(np.array([-10, 5, 20]) + 1e9, lower, upper)
        assert result.lower == result.upper == pytest.approx(1e9 + 0.5, rel=1e-15)
    result = interval_probability_expectation([0, 1, 1e300], [0, 0, 0], [0.5, 0.4999991, 0])
    assert result.lower == result.upper == pytest.approx(0.5, rel=1e-6)


def test_tolerance_of_the_sum() -> None:
    # Arrange
    def combine(change: float) -> object:
        return dempster_shafer_combination([[0, 0.5, 0.25, 0.25 + change]])

    def limit_lower(change: float) -> object:
        return interval_probability_expectation([1, 2], [0.5, 0.5 + abs(change)], [1, 1])

    def limit_upper(change: float) -> object:
        return interval_probability_expectation([1, 2], [0, 0], [0.5, 0.5 - abs(change)])

    # Act & Assert
    for function in (combine, limit_lower, limit_upper):
        for sign in (-1, 1):
            function(sign * 0.999e-6)
            with pytest.raises(ValueError, match="sum"):
                function(sign * 1.001e-6)


@pytest.mark.parametrize(
    ("values", "lower", "upper", "message"),
    [
        ([], [], [], "at least one outcome"),
        ([1, 2], [0], [1, 1], "but have 2, 1, and 2 numbers"),
        ([1, 2], [0, 0], [1], "but have 2, 2, and 1 numbers"),
        ([math.nan, 2], [0, 0], [1, 1], "values must be finite"),
        ([1, math.inf], [0, 0], [1, 1], "values must be finite"),
        ([1, 2], [0, math.nan], [1, 1], "lower must be finite"),
        ([1, 2], [0, 0], [1, math.inf], "upper must be finite"),
        (
            [1, 2],
            [0, -1e-17],
            [1, 1],
            "lower must not be negative: outcome 1, counted from 0, .*numpy.maximum",
        ),
        (
            [1, 2],
            [0, 0],
            [1, 1 + 1e-15],
            "upper must be at most 1: outcome 1, .* percentages by 100.*numpy.minimum",
        ),
        (
            [1, 2],
            [0, 0.1 + 0.2],
            [1, 0.3],
            "lower must not exceed upper: outcome 1, .* are swapped.* as upper",
        ),
        ([1, 2], [0.6, 0.5], [1, 1], "the sum of lower is 1.1, .* wider intervals, or divide"),
        ([1, 2], [0, 0], [0.4, 0.5], "the sum of upper is 0.9, but must be at least 1"),
        ([1, 2], [0.5, 0.500002], [1, 1], "the sum of lower is 1.000002,"),
        ([1, 2], [0, 0], [0.5, 0.499998], "the sum of upper is 0.999998,"),
    ],
)
def test_unsuitable_intervals_raise(values: Any, lower: Any, upper: Any, message: str) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=message):
        interval_probability_expectation(values, lower, upper)
