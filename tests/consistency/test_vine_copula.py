"""Contract and reference tests of the vine copula."""

import itertools
import math
import sys
from fractions import Fraction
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
from axilentra.probability import vine_copula
from axilentra.registry import get_method
from axilentra.results import VineCopula

pv = pytest.importorskip("pyvinecopulib")
special = pytest.importorskip("scipy.special")
stats = pytest.importorskip("scipy.stats")

from axilentra.probability import _vine_copula_pyvinecopulib as backend  # noqa: E402

pytestmark = pytest.mark.consistency

STRUCTURES = ("chain", "star")
# Family, rotation, and parameters of a pair.
Pair = tuple[str, int, tuple[float, ...]]
CORRELATIONS = np.array(
    [
        [1, 0.6, 0.5, 0.2],
        [0.6, 1, 0.5, 0.1],
        [0.5, 0.5, 1, -0.4],
        [0.2, 0.1, -0.4, 1],
    ]
)

# A calculation without pyvinecopulib. Each position is a pair of numbers (p, 1 - p), so that it
# is accurate close to 0 and 1.
# ------------------------------------------------------------------------------------------------
Position = tuple[NDArray[np.float64], NDArray[np.float64]]


def _log(p: Any, q: Any) -> Any:
    return np.where(p < 0.5, np.log(p), np.log1p(-q))


def _log_complement(x: Any) -> Any:
    """Compute log(1 - exp(x)) for x up to 0."""
    return np.where(x > -0.7, np.log(-np.expm1(x)), np.log1p(-np.exp(x)))


def _from_log(x: Any) -> Position:
    return np.exp(x), -np.expm1(x)


def _evaluate_gaussian(u: Position, v: Position, r: float) -> Any:
    x, y = (np.where(t[0] < 0.5, special.ndtri(t[0]), -special.ndtri(t[1])) for t in (u, v))
    s = math.sqrt((1 - r) * (1 + r))
    z = (x - r * y) / s
    return -np.log(s) + (x - z) * (x + z) / 2, (special.ndtr(z), special.ndtr(-z))


def _evaluate_student(u: Position, v: Position, r: float, n: float) -> Any:
    x, y = (
        np.where(
            t[0] < 0.5,
            special.stdtrit(n, np.minimum(t[0], 0.5)),
            -special.stdtrit(n, np.minimum(t[1], 0.5)),
        )
        for t in (u, v)
    )
    s = np.sqrt((1 - r) * (1 + r) * (n + y * y) / (n + 1))
    z = (x - r * y) / s
    density = stats.t.logpdf(z, n + 1) - np.log(s) - stats.t.logpdf(x, n)
    return density, (special.stdtr(n + 1, z), special.stdtr(n + 1, -z))


def _evaluate_clayton(u: Position, v: Position, a: float) -> Any:
    x, y = -a * _log(*u), -a * _log(*v)
    g = np.logaddexp(0, x + _log_complement(-x) - y)
    density = np.log1p(a) + (1 + 1 / a) * x - y - (2 + 1 / a) * g
    return density, _from_log(-(1 + 1 / a) * g)


def _evaluate_gumbel(u: Position, v: Position, a: float) -> Any:
    x, y = -_log(*u), -_log(*v)
    lx, ly = np.log(x), np.log(y)
    g = np.logaddexp(0, a * (lx - ly))
    w = y * np.expm1(g / a)
    density = x - w + (a - 1) * (lx - ly) + (1 / a - 2) * g - ly + np.log(y + w + a - 1)
    return density, _from_log(-w + (1 / a - 1) * g)


def _evaluate_frank(u: Position, v: Position, a: float) -> Any:
    if a < 0:
        density, h = _evaluate_frank(u[::-1], v, -a)
        return density, h[::-1]
    difference = np.where(np.minimum(u[0], v[0]) > 0.5, v[1] - u[1], u[0] - v[0])
    x = np.log(-np.expm1(-a * u[0]))
    y = np.log(-np.expm1(-a * u[1])) - a * difference
    density = np.log(a) + np.log(-np.expm1(-a)) - a * difference - 2 * np.logaddexp(x, y)
    return density, (special.expit(x - y), special.expit(y - x))


def _evaluate_joe(u: Position, v: Position, a: float) -> Any:
    lx, ly = _log(*u[::-1]), _log(*v[::-1])
    g = np.logaddexp(0, a * (lx - ly) + _log_complement(a * ly))
    density = (1 / a - 2) * g + (a - 1) * (lx - ly) - ly + np.log(a - 1 + np.exp(a * ly + g))
    return density, _from_log((1 / a - 1) * g + _log_complement(a * lx))


EVALUATE = {
    "gaussian": _evaluate_gaussian,
    "student": _evaluate_student,
    "clayton": _evaluate_clayton,
    "gumbel": _evaluate_gumbel,
    "frank": _evaluate_frank,
    "joe": _evaluate_joe,
}


def evaluate_pair(pair: Pair, u: Position, v: Position) -> Any:
    """Compute the logarithm of the density and both conditional probabilities."""
    family, rotation, parameters = pair
    if family == "independence":
        return np.zeros_like(u[0]), u, v
    a = u[::-1] if rotation in (90, 180) else u
    b = v[::-1] if rotation in (180, 270) else v
    density, first = EVALUATE[family](a, b, *parameters)
    second = EVALUATE[family](b, a, *parameters)[1]
    return (
        density,
        first[::-1] if rotation in (90, 180) else first,
        second[::-1] if rotation in (180, 270) else second,
    )


def compute_directly(trees: list[list[Pair]], positions: Any, structure: str) -> Any:
    """Compute the logarithm of the density. The columns have the order of the structure."""
    columns = [(column, 1 - column) for column in np.asarray(positions).T]
    total = np.zeros(len(positions))
    with np.errstate(all="ignore"):
        if structure == "star":
            for tree in trees:
                done = [
                    evaluate_pair(pair, columns[0], column)
                    for pair, column in zip(tree, columns[1:], strict=True)
                ]
                total += sum(result[0] for result in done)
                columns = [result[2] for result in done]
            return total
        left, right = columns[:-1], columns[1:]
        for tree in trees:
            done = [evaluate_pair(*args) for args in zip(tree, left, right, strict=True)]
            total += sum(result[0] for result in done)
            left, right = [r[1] for r in done[:-1]], [r[2] for r in done[1:]]
    return total


def read_trees(result: VineCopula) -> list[list[Pair]]:
    """Sort the pairs of a result into trees."""
    pairs = iter(result.pairs)
    return [
        [(p.family, p.rotation, p.parameters) for p in itertools.islice(pairs, size)]
        for size in range(len(result.order) - 1, 0, -1)
    ]


def build_model(trees: list[list[Pair]], structure: str) -> Any:
    """Create a model of the package with given pairs for the order 0, 1, 2, ..."""
    names = {"independence": "indep"}
    rows = []
    for tree in trees:
        row = []
        for family, rotation, parameters in tree if structure == "chain" else tree[::-1]:
            if structure == "star":
                rotation = {90: 270, 270: 90}.get(rotation, rotation)
            kind = getattr(pv.BicopFamily, names.get(family, family))
            numbers = np.array(parameters, dtype=float).reshape(-1, 1)
            row.append(pv.Bicop(kind, rotation, numbers) if parameters else pv.Bicop())
        rows.append(row)
    numbers = list(range(1, len(trees) + 2))
    shape = pv.DVineStructure(numbers) if structure == "chain" else pv.CVineStructure(numbers[::-1])
    return pv.Vinecop.from_structure(structure=shape, pair_copulas=rows)


def repeat_pair(pair: Pair, columns: int) -> list[list[Pair]]:
    """Use the same pair everywhere in a model."""
    return [[pair] * size for size in range(columns - 1, 0, -1)]


def use_model(monkeypatch: pytest.MonkeyPatch, trees: list[list[Pair]], structure: str) -> None:
    """Replace the fitted model by a given one."""
    model = build_model(trees, structure)
    monkeypatch.setattr(backend, "_fit_model", lambda *_: model)


def draw_normal(rows: int, seed: int = 4) -> NDArray[np.float64]:
    """Draw four related variables with different units and shapes."""
    rng = np.random.default_rng(seed)
    table = rng.multivariate_normal(np.zeros(4), CORRELATIONS, rows)
    table[:, 0] = np.exp(table[:, 0]) + table[:, 1] ** 2 / 2
    return table


def draw_clayton(rows: int, parents: tuple[int, ...], seed: int) -> NDArray[np.float64]:
    """Draw variables that are high together with the variable on which each one depends."""
    rng = np.random.default_rng(seed)
    columns = [rng.random(rows)]
    for parent, a in zip(parents, (2.0, 1.5, 1.5), strict=True):
        share = rng.random(rows) ** (-a / (1 + a)) - 1
        columns.append((share * columns[parent] ** -a + 1) ** (-1 / a))
    return 1 - np.column_stack(columns)


# The calculation above.
# ------------------------------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("family", "parameters", "point", "density", "conditional"),
    # These numbers come from mpmath with 60 digits and the definitions of the copulas.
    [
        ("gaussian", (0.99,), (0.3, 0.6), -13.0034056422674, 1.94971037684269e-8),
        ("gaussian", (0.99,), (0.0001, 0.0003), 6.27349132045613, 0.0112860625793307),
        ("gaussian", (0.99,), (0.9999, 0.9995), 3.52518104898104, 0.999463672504011),
        ("gaussian", (-0.6,), (0.3, 0.6), 0.252300884181819, 0.320790186007365),
        ("gaussian", (-0.6,), (0.0001, 0.0003), -18.9434334946944, 2.55236925089116e-13),
        ("gaussian", (-0.6,), (0.9999, 0.9995), -18.1847796647893, 0.999999999999447),
        (
            "student",
            (
                0.7,
                2.5,
            ),
            (0.3, 0.6),
            -0.131661453426692,
            0.13695769231573,
        ),
        (
            "student",
            (
                0.7,
                2.5,
            ),
            (0.0001, 0.0003),
            6.71734090267116,
            0.049581881660767,
        ),
        (
            "student",
            (
                0.7,
                2.5,
            ),
            (0.9999, 0.9995),
            5.88497667030898,
            0.979284651155382,
        ),
        ("clayton", (28,), (0.3, 0.6), -15.5299996095096, 1.86264514204425e-9),
        ("clayton", (28,), (0.0001, 0.0003), -19.2821201694126, 1.45708072488559e-14),
        ("clayton", (28,), (0.9999, 0.9995), 3.35057134711263, 0.997144214049537),
        ("clayton", (1.5,), (0.3, 0.6), -0.0747687039694394, 0.132427410113316),
        ("clayton", (1.5,), (0.0001, 0.0003), 6.91074237999711, 0.047840655235725),
        ("clayton", (1.5,), (0.9999, 0.9995), 0.915390836766146, 0.999750206174725),
        ("gumbel", (30,), (0.3, 0.6), -21.130086447249, 7.96148195422433e-12),
        ("gumbel", (30,), (0.0001, 0.0003), 5.80143564614518, 0.00814815369209485),
        ("gumbel", (30,), (0.9999, 0.9995), -35.7114354230663, 1.0),
        ("gumbel", (1.5,), (0.3, 0.6), 0.0090615938989546, 0.242718303080953),
        ("gumbel", (1.5,), (0.0001, 0.0003), 3.13027601618539, 0.00269880649039468),
        ("gumbel", (1.5,), (0.9999, 0.9995), 5.98962643762507, 0.971827842240317),
        ("frank", (20,), (0.3, 0.6), -3.00920518174882, 0.00246651129980405),
        ("frank", (20,), (0.0001, 0.0003), 2.98775617998963, 0.00198607295874221),
        ("frank", (20,), (0.9999, 0.9995), 2.98377203690132, 0.998021839781979),
        ("frank", (-35,), (0.3, 0.6), -0.00415116070120937, 0.0293114472561245),
        ("frank", (-35,), (0.0001, 0.0003), -31.4306519385106, 2.23399145089078e-18),
        ("frank", (-35,), (0.9999, 0.9995), -31.4236519385106, 1.0),
        ("joe", (15,), (0.3, 0.6), -4.83898475854595, 0.000393830493221309),
        ("joe", (15,), (0.0001, 0.0003), 2.70246206579189, 0.00149267650221335),
        ("joe", (15,), (0.9999, 0.9995), -12.2921709849858, 0.999999999968282),
        ("joe", (2,), (0.3, 0.6), 0.0181022822789173, 0.269826162839251),
        ("joe", (2,), (0.0001, 0.0003), 0.69274725052662, 0.000199930014993402),
        ("joe", (2,), (0.9999, 0.9995), 5.9326337518011, 0.980580670599444),
    ],
)
def test_reference_calculation_of_a_pair(
    family: str,
    parameters: tuple[float, ...],
    point: tuple[float, float],
    density: float,
    conditional: float,
) -> None:
    # Arrange
    u, v = ((np.array([t]), np.array([1 - t])) for t in point)

    # Act
    result = evaluate_pair((family, 0, parameters), u, v)

    # Assert
    assert result[0][0] == pytest.approx(density, rel=1e-9)
    assert result[1][0][0] == pytest.approx(conditional, rel=1e-9)


def compute_fraction(point: tuple[Fraction, ...], structure: str) -> Fraction:
    """Compute the density with exact numbers, if all pairs are Clayton copulas with 1."""

    def join(u: Fraction, v: Fraction) -> Fraction:
        return 1 / (1 / u + 1 / v - 1)

    def condition(u: Fraction, v: Fraction) -> Fraction:
        return join(u, v) ** 2 / v**2

    density, left, right = Fraction(1), list(point[:-1]), list(point[1:])
    columns = list(point)
    while len(columns) > 1:
        if structure == "star":
            left, right = [columns[0]] * (len(columns) - 1), columns[1:]
        for u, v in zip(left, right, strict=True):
            density *= 2 * join(u, v) ** 3 / (u * v) ** 2
        conditional = [condition(v, u) for u, v in zip(left, right, strict=True)]
        left, right = (
            [condition(u, v) for u, v in zip(left, right, strict=True)][:-1],
            conditional[1:],
        )
        columns = conditional
    return density


@pytest.mark.parametrize("structure", STRUCTURES)
def test_density_matches_exact_fractions(structure: str, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    half, third, quarter = Fraction(1, 2), Fraction(1, 3), Fraction(1, 4)
    known = {
        "chain": {(half, half, half): (576, 343), (half, quarter, 3 * quarter): (359424, 390625)},
        "star": {(half, half, half): (576, 343), (half, quarter, 3 * quarter): (138240, 240737)},
    }

    # Act & Assert
    for point, fraction in known[structure].items():
        assert compute_fraction(point, structure) == Fraction(*fraction)
    for point in (*known[structure], (half, third, quarter, 3 * quarter), (half,) * 5):
        trees = repeat_pair(("clayton", 0, (1.0,)), len(point))
        use_model(monkeypatch, trees, structure)
        row = [[float(number) for number in point]]
        values = np.random.default_rng(1).random((20, len(point)))
        result = vine_copula(values, row, range(len(point)), structure=structure)
        expected = float(compute_fraction(point, structure))
        assert result.density[0] == pytest.approx(expected, rel=1e-13)
        assert math.exp(compute_directly(trees, row, structure)[0]) == pytest.approx(expected)


# Fitted models.
# ------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("criterion", ["bic", "aic"])
@pytest.mark.parametrize("structure", STRUCTURES)
def test_density_and_likelihood_match_the_reference(structure: str, criterion: str) -> None:
    # Arrange
    values, order = draw_normal(400), [2, 0, 3, 1]
    points = np.random.default_rng(5).uniform(0.05, 0.95, (1000, 4))

    # Act
    result = vine_copula(values, points, order, structure=structure, criterion=criterion)

    # Assert
    trees = read_trees(result)
    assert any(rotation in (90, 270) for tree in trees for _, rotation, _ in tree)
    expected = np.exp(compute_directly(trees, points[:, order], structure))
    np.testing.assert_allclose(result.density, expected, rtol=1e-7)
    positions = stats.rankdata(values, axis=0) / 401
    likelihood = compute_directly(trees, positions[:, order], structure).sum()
    assert result.log_likelihood == pytest.approx(likelihood, rel=1e-9)
    assert result.parameter_count == sum(len(pair.parameters) for pair in result.pairs)
    assert (result.structure, result.order) == (structure, (2, 0, 3, 1))


@pytest.mark.parametrize(
    ("structure", "pairs"),
    [
        (
            "chain",
            [
                ((2, 0), ()),
                ((0, 3), ()),
                ((3, 1), ()),
                ((2, 3), (0,)),
                ((0, 1), (3,)),
                ((2, 1), (0, 3)),
            ],
        ),
        (
            "star",
            [
                ((2, 0), ()),
                ((2, 3), ()),
                ((2, 1), ()),
                ((0, 3), (2,)),
                ((0, 1), (2,)),
                ((3, 1), (2, 0)),
            ],
        ),
    ],
)
def test_order_determines_the_pairs(structure: str, pairs: list[Any]) -> None:
    # Arrange
    values, order = draw_normal(300), [2, 0, 3, 1]

    # Act
    result = vine_copula(values, [[0.5] * 4], order, structure=structure)

    # Assert
    assert [(pair.variables, pair.given) for pair in result.pairs] == pairs
    for pair in result.pairs[:3]:
        # The first tree contains the copulas of two variables without the others.
        alone = vine_copula(values[:, pair.variables], [[0.5, 0.5]], [0, 1]).pairs[0]
        assert (pair.family, pair.rotation) == (alone.family, alone.rotation)
        assert pair.parameters == pytest.approx(alone.parameters, rel=1e-4)


def test_structures_agree_for_two_and_three_columns() -> None:
    # Arrange
    values = draw_normal(300)
    points = np.random.default_rng(6).random((200, 4))

    def compute(columns: int, order: list[int], structure: str) -> NDArray[np.float64]:
        table, rows = values[:, :columns], points[:, :columns]
        return vine_copula(table, rows, order, structure=structure).density

    # Act & Assert
    pair = compute(2, [1, 0], "chain")
    np.testing.assert_allclose(compute(2, [1, 0], "star"), pair, rtol=1e-9)
    chain = compute(3, [0, 1, 2], "chain")
    for order in ([1, 0, 2], [1, 2, 0]):
        np.testing.assert_allclose(compute(3, order, "star"), chain, rtol=1e-7)
    for order in itertools.permutations(range(4)):
        different = compute(4, list(order), "star") / compute(4, [0, 1, 2, 3], "chain")
        assert np.nanmax(np.abs(different - 1)) > 0.01


@pytest.mark.parametrize("structure", STRUCTURES)
def test_only_the_order_of_the_data_matters(structure: str) -> None:
    # Arrange
    values, order = draw_normal(200), [2, 0, 3, 1]
    points = np.random.default_rng(7).random((300, 4))
    expected = vine_copula(values, points, order, structure=structure)
    reversed_columns = [3 - column for column in order]
    same_model = order[::-1] if structure == "chain" else [2, 0, 1, 3]

    # Act & Assert
    for table in (values, np.exp(values / 10), stats.rankdata(values, axis=0), values.tolist()):
        result = vine_copula(table, points, order, structure=structure)
        np.testing.assert_array_equal(result.density, expected.density)
        assert (result.pairs, result.log_likelihood) == (expected.pairs, expected.log_likelihood)
    moved = vine_copula(values[:, ::-1], points[:, ::-1], reversed_columns, structure=structure)
    np.testing.assert_array_equal(moved.density, expected.density)
    other = vine_copula(values, points, same_model, structure=structure)
    np.testing.assert_allclose(other.density, expected.density, rtol=1e-6)
    infinite = values.copy()
    infinite[infinite[:, 1].argmax(), 1] = np.inf
    result = vine_copula(infinite, points, order, structure=structure)
    np.testing.assert_array_equal(result.density, expected.density)


@pytest.mark.parametrize("structure", STRUCTURES)
def test_density_has_the_integral_one(structure: str) -> None:
    # Arrange: Gauss-Legendre nodes after a substitution that puts more of them at the edges
    nodes, weights = np.polynomial.legendre.leggauss(60)
    x = (nodes + 1) / 2
    grid, weights = x**2 * (3 - 2 * x), weights * 3 * x * (1 - x)
    points = np.stack(np.meshgrid(grid, grid, grid, indexing="ij"), axis=-1).reshape(-1, 3)
    values = draw_normal(300)[:, 1:]

    # Act
    density = vine_copula(values, points, [1, 2, 0], structure=structure).density

    # Assert
    total = np.nansum(density * np.prod(np.meshgrid(*[weights] * 3), axis=0).ravel())
    assert total == pytest.approx(1, abs=1e-4)


@pytest.mark.parametrize("criterion", ["bic", "aic"])
@pytest.mark.parametrize("structure", STRUCTURES)
def test_best_family_is_selected(structure: str, criterion: str) -> None:
    # Arrange
    values = draw_normal(250)
    positions = stats.rankdata(values, axis=0) / 251
    price = {"bic": math.log(250), "aic": 2.0}[criterion]
    candidates = [("gaussian", 0), ("student", 0), ("frank", 0)]
    candidates += itertools.product(("clayton", "gumbel", "joe"), (0, 90, 180, 270))

    # Act
    result = vine_copula(values, [[0.5] * 4], range(4), structure=structure, criterion=criterion)

    # Assert
    for pair in result.pairs[:3]:
        u, v = ((positions[:, k], 1 - positions[:, k]) for k in pair.variables)
        chosen = evaluate_pair((pair.family, pair.rotation, pair.parameters), u, v)[0].sum()
        score = price * len(pair.parameters) - 2 * chosen
        table = np.asfortranarray(positions[:, pair.variables])
        for family, rotation in candidates:
            other = pv.Bicop(getattr(pv.BicopFamily, family), rotation)
            other.fit(table, pv.FitControlsBicop(parametric_method="mle"))
            count = other.parameters.size
            assert score <= price * count - 2 * other.loglik(table) + 1e-4
        for place, sign in itertools.product(range(len(pair.parameters)), (-1, 1)):
            changed = list(pair.parameters)
            changed[place] *= 1 + sign * 0.01
            moved = evaluate_pair((pair.family, pair.rotation, tuple(changed)), u, v)[0].sum()
            assert moved < chosen + 1e-6


@pytest.mark.parametrize(
    ("family", "parameters"),
    [
        ("gaussian", [0.7]),
        ("student", [0.6, 3]),
        ("clayton", [3]),
        ("gumbel", [2.5]),
        ("frank", [8]),
        ("joe", [3]),
    ],
)
def test_family_of_simulated_data_is_found(family: str, parameters: list[float]) -> None:
    # Arrange
    rotations = (0, 90, 180, 270) if family in ("clayton", "gumbel", "joe") else (0,)
    member = getattr(pv.BicopFamily, family)
    # A turned Joe copula looks nearly like a Clayton copula, and the data cannot always tell.
    similar = {"clayton": "joe", "joe": "clayton"}.get(family)

    # Act & Assert
    for rotation in rotations:
        true = pv.Bicop(member, rotation, np.array(parameters, dtype=float)[:, None])
        values = true.sample(1000, seeds=[1, 2, 3])
        for structure in STRUCTURES:
            (pair,) = vine_copula(values, [[0.5, 0.5]], [0, 1], structure=structure).pairs
            if (pair.family, pair.rotation) != (similar, (rotation + 180) % 360):
                assert (pair.family, pair.rotation) == (family, rotation)
                assert pair.parameters[0] == pytest.approx(parameters[0], rel=0.15)


def test_no_family_is_left_out_before_the_comparison() -> None:
    # Arrange: with its own selection in advance, the package finds the normal copula here, although
    # the criterion of the Frank copula is better by 3.4.
    values = np.random.default_rng(53).normal(size=(200, 2))
    values[:, 1] += 0.5 * values[:, 0]

    # Act
    result = vine_copula(values, [[0.5, 0.5]], [0, 1])

    # Assert
    assert result.pairs[0].family == "frank"


def test_criteria_can_select_different_models() -> None:
    # Arrange: independent data, in which AIC finds relations that do not exist
    values = np.random.default_rng(0).standard_normal((1000, 4))

    # Act
    counts = {
        name: vine_copula(values, [[0.5] * 4], range(4), criterion=name).parameter_count
        for name in ("bic", "aic")
    }

    # Assert
    assert counts["bic"] < counts["aic"]


def test_suitable_structure_has_the_better_criterion() -> None:
    # Arrange: each column depends on the previous one, or all depend on the first one
    data = {"chain": draw_clayton(400, (0, 1, 2), 1), "star": draw_clayton(400, (0, 0, 0), 1)}

    # Act & Assert
    for suitable, values in data.items():
        scores = {}
        for structure in STRUCTURES:
            results = [
                vine_copula(values, [[0.5] * 4], order, structure=structure)
                for order in itertools.permutations(range(4))
                # The other half of the orders gives the same models.
                if (order[0] < order[3] if structure == "chain" else order[2] < order[3])
            ]
            scores[structure] = min(
                math.log(400) * r.parameter_count - 2 * r.log_likelihood for r in results
            )
        assert min(scores, key=lambda name: scores[name]) == suitable


def test_large_normal_sample_gives_the_normal_copula() -> None:
    # Arrange
    values = draw_normal(8000)[:, 1:]
    correlation = CORRELATIONS[1:, 1:]
    points = np.random.default_rng(8).uniform(0.1, 0.9, (200, 3))
    x = special.ndtri(points)
    joint = stats.multivariate_normal(np.zeros(3), correlation).pdf(x)
    expected = joint / stats.norm.pdf(x).prod(axis=1)

    # Act & Assert
    for structure in STRUCTURES:
        density = vine_copula(values, points, [0, 1, 2], structure=structure).density
        assert np.median(np.abs(density / expected - 1)) < 0.04


# Uncertain results.
# ------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("structure", STRUCTURES)
def test_points_at_the_edge_have_no_density(structure: str) -> None:
    # Arrange
    points = [[0, 0.5, 0.5, 0.5], [0.5, 0.5, 1, 0.5], [0.5, 1e-7, 0.5, 0.5], [0.5] * 4]

    # Act
    density = vine_copula(draw_normal(100), points, range(4), structure=structure).density

    # Assert
    assert np.isnan(density).tolist() == [True, True, True, False]


@pytest.mark.parametrize("structure", STRUCTURES)
def test_nearly_impossible_points_have_no_density(
    structure: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: the package returns 0.0090 instead of 0.0176 for the first point.
    trees: list[list[Pair]] = [[("gaussian", 0, (0.7,))] * 2, [("joe", 0, (3.0,))]]
    use_model(monkeypatch, trees, structure)
    edge = 1 - 1e-4
    points = np.array([[edge, 0.1, edge], [0.9, 0.5, 0.9]])
    if structure == "star":  # The column in the middle of the chain is the center.
        points = points[:, [1, 0, 2]]
    values = np.random.default_rng(1).random((20, 3))

    # Act
    density = vine_copula(values, points, range(3), structure=structure).density

    # Assert
    expected = np.exp(compute_directly(trees, points, structure))
    assert math.isnan(density[0])
    assert density[1] == pytest.approx(expected[1], rel=1e-9)


@pytest.mark.parametrize(
    ("structure", "pair", "point", "package", "exact"),
    # The arguments are far enough from 0 and 1. The exact logarithms come from mpmath.
    [
        ("chain", ("frank", 0, (20.0,)), [0.1] * 20, 265.57, 308.47),
        (
            "star",
            ("gumbel", 180, (21.64944251032428,)),
            [
                1.8064233639459343e-06,
                1.0000000000000008e-06,
                1.0000000000000008e-06,
                1.0042541194071594e-06,
            ],
            20.317,
            20.386,
        ),
    ],
)
def test_errors_of_the_package_are_found_by_moving_the_probabilities(
    structure: str,
    pair: Pair,
    point: list[float],
    package: float,
    exact: float,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange: the limits are higher here, because the fit does not return such a strong pair.
    monkeypatch.setitem(backend._LARGEST_PARAMETERS, "gumbel", 30.0)
    use_model(monkeypatch, repeat_pair(pair, len(point)), structure)
    values = np.random.default_rng(1).random((20, len(point)))
    model = build_model(repeat_pair(pair, len(point)), structure)

    # Act
    logarithms, distances, changes = backend._evaluate_model(model, np.array([point]), structure)
    result = vine_copula(values, [point], range(len(point)), structure=structure)

    # Assert
    assert logarithms[0] == pytest.approx(package, abs=0.01)
    assert abs(logarithms[0] - exact) > 0.01
    assert distances[0] >= 1e-6
    assert changes[0] > 0.01
    assert np.isnan(result.density).all()


@pytest.mark.parametrize(
    ("pair", "point"),
    [
        # The first attempt changes the logarithm by 0.0003 and the second one by 0.034.
        (
            ("joe", 180, (11.123102416249994,)),
            [0.2858765898711052, 0.9714943276058248, 0.2939542187603511, 0.2904620695705711],
        ),
        # The first attempt changes it by 0.031 and the second one by 0.00003.
        (
            ("gumbel", 0, (16.029862103419763,)),
            [0.9151774600315128, 0.8157120745091071, 0.9158552447657474, 0.8518382967114495],
        ),
    ],
)
def test_one_of_both_attempts_is_enough_to_refuse_a_point(
    pair: Pair, point: list[float], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    trees = repeat_pair(pair, 4)
    use_model(monkeypatch, trees, "chain")
    values = np.random.default_rng(1).random((20, 4))

    # Act
    changes = backend._evaluate_model(build_model(trees, "chain"), np.array([point]), "chain")[2]
    density = vine_copula(values, [point], range(4)).density

    # Assert
    assert 0.01 < changes[0] < 0.1
    assert math.isnan(density[0])


@pytest.mark.parametrize("structure", STRUCTURES)
@pytest.mark.parametrize("columns", [4, 10])
def test_ordinary_points_are_not_refused(columns: int, structure: str) -> None:
    # Arrange: a common cause, and a different strength for each column
    rng = np.random.default_rng(columns)
    strength = np.linspace(0.3, 1.5, columns)
    values = rng.normal(size=(300, columns)) + strength * rng.normal(size=(300, 1))
    positions = stats.rankdata(values, axis=0) / 301

    # Act
    result = vine_copula(values, positions, range(columns), structure=structure)

    # Assert
    assert np.isfinite(result.density).all()
    assert result.log_likelihood == pytest.approx(np.log(result.density).sum(), rel=1e-12)


@pytest.mark.parametrize("structure", STRUCTURES)
def test_strong_relations_within_the_limits_are_accurate(
    structure: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    values = np.random.default_rng(1).random((20, 4))
    points = np.clip(np.linspace(0.1, 0.9, 30)[:, None] + [0, 0.02, -0.03, 0.01], 0.05, 0.95)

    # Act & Assert
    for pair in (("frank", 0, (20.0,)), ("joe", 0, (14.0,)), ("gumbel", 0, (19.0,))):
        trees = [[pair] * 3, [("gaussian", 0, (0.3,))] * 2, [("clayton", 90, (0.5,))]]
        use_model(monkeypatch, trees, structure)
        density = vine_copula(values, points, range(4), structure=structure).density
        reliable = ~np.isnan(density)
        assert reliable.sum() > 20
        expected = np.exp(compute_directly(trees, points, structure))
        np.testing.assert_allclose(density[reliable], expected[reliable], rtol=1e-4)


@pytest.mark.parametrize(
    ("pair", "message"),
    [
        (("joe", 0, (28.0,)), "columns 0 and 1 depend .* joe with the parameter 28, .* is 15"),
        (("gumbel", 90, (40.0,)), "gumbel with the parameter 40, and the limit is 19.9"),
        (("clayton", 180, (27.95,)), "clayton with the parameter 27.95, and the limit is 27.9"),
        (("frank", 0, (-34.95,)), "frank with the parameter -34.95, and the limit is -34.9"),
        (("frank", 0, (25.0,)), "frank with the parameter 25, and the limit is 20"),
        (("gaussian", 0, (-0.9999999,)), "columns 0 and 1 carry almost the same information"),
    ],
)
def test_too_strong_relations_raise(
    pair: Pair, message: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    values = np.random.default_rng(1).random((20, 3))
    independent: Pair = ("independence", 0, ())

    # Act & Assert
    use_model(monkeypatch, [[pair, independent], [independent]], "chain")
    with pytest.raises(ValueError, match=message):
        vine_copula(values, [[0.5] * 3], range(3))
    use_model(monkeypatch, [[independent] * 2, [pair]], "chain")
    with pytest.raises(ValueError, match="columns 0 and 2, given column 1, "):
        vine_copula(values, [[0.5] * 3], range(3))


def test_parameter_at_the_end_of_the_search_raises() -> None:
    # Arrange: the package stops at 20 for Gumbel and at -35 for Frank. It cannot draw data from a
    # Frank copula beyond this end, so they come from the inverse of the conditional probability.
    member = pv.BicopFamily.gumbel
    gumbel = pv.Bicop(member, 0, np.array([[24.0]])).sample(2000, seeds=[1, 2, 3])
    u, p = np.random.default_rng(1).random((2, 2000))
    a = 45.0  # The parameter -45 is the parameter 45 with one reversed column.
    rest = (1 - p) * np.exp(-a * u)
    v = -np.log((p * np.exp(-a) + rest) / (p + rest)) / a

    # Act & Assert
    with pytest.raises(ValueError, match="gumbel with the parameter 20, and the limit is 19.9"):
        vine_copula(gumbel, [[0.5, 0.5]], [0, 1])
    with pytest.raises(ValueError, match="frank with the parameter -35, and the limit is -34.9"):
        vine_copula(np.column_stack([u, 1 - v]), [[0.5, 0.5]], [0, 1])


@pytest.mark.parametrize("structure", STRUCTURES)
def test_strong_opposite_relations_are_accurate(
    structure: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    independent: Pair = ("independence", 0, ())
    trees = [[("frank", 0, (-34.0,))] * 2, [independent]]
    use_model(monkeypatch, trees, structure)
    values = np.random.default_rng(1).random((20, 3))
    middle = np.linspace(0.1, 0.9, 30)
    points = np.column_stack([middle, 1 - middle, middle + 0.02])
    if structure == "star":
        points = points[:, [1, 0, 2]]

    # Act
    density = vine_copula(values, points, range(3), structure=structure).density

    # Assert
    expected = np.exp(compute_directly(trees, points, structure))
    np.testing.assert_allclose(density, expected, rtol=1e-9)


def test_density_beyond_the_range_of_numbers_is_nan(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: each of the 119 pairs multiplies the density by about 707.
    independent: Pair = ("independence", 0, ())
    trees = [[("gaussian", 0, (1 - 1e-6,))] * 119]
    trees += [[independent] * count for count in range(118, 0, -1)]
    use_model(monkeypatch, trees, "chain")
    values = np.random.default_rng(1).random((20, 120))

    # Act
    density = vine_copula(values, [[0.5] * 120], range(120)).density

    # Assert
    assert math.isnan(density[0])


def test_likelihood_of_impossible_rows_is_nan(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: the density of some rows is below the smallest number of the package.
    use_model(monkeypatch, [[("gaussian", 0, (0.999,))]], "chain")
    values = np.random.default_rng(1).random((20, 2))

    # Act
    result = vine_copula(values, [[0.5, 0.5]], [0, 1])

    # Assert
    assert math.isnan(result.log_likelihood)
    assert math.isfinite(result.density[0])


def test_unreliable_likelihood_is_nan(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: the package moves the argument 1e-12 to 1e-10, and the error is 125.
    trees: list[list[Pair]] = [[("clayton", 0, (2.0,))] * 2, [("joe", 90, (3.0,))]]
    use_model(monkeypatch, trees, "chain")
    values = np.random.default_rng(1).random((20, 3))
    ranks = backend._rank_data(values)
    ranks[0] = [21e-12, 10.5, 10.5]

    # Act
    usual = vine_copula(values, [[0.5] * 3], range(3))
    monkeypatch.setattr(backend, "_rank_data", lambda _: ranks)
    result = vine_copula(values, [[0.5] * 3], range(3))

    # Assert
    assert math.isfinite(usual.log_likelihood)
    assert math.isnan(result.log_likelihood)
    assert result.density == usual.density


# Input.
# ------------------------------------------------------------------------------------------------
def test_no_points_give_an_empty_result() -> None:
    # Act
    result = vine_copula(draw_normal(50), np.empty((0, 4)), range(4))

    # Assert
    assert result.density.shape == (0,)
    assert len(result.pairs) == 6


@pytest.mark.parametrize("structure", STRUCTURES)
def test_one_column_with_few_different_values_is_allowed(structure: str) -> None:
    # Arrange
    values = draw_normal(200)
    values[:, 0] = values[:, 0] > 2

    # Act & Assert
    for order in ([0, 1, 2, 3], [1, 0, 2, 3]):
        result = vine_copula(values, [[0.5] * 4], order, structure=structure)
        assert np.isfinite(result.density).all()


def test_limits_for_equal_values() -> None:
    # Arrange: ratings in equal steps, first from 1 to 5 and then from 1 to 10
    related = draw_normal(1000)[:, 1:]
    positions = stats.rankdata(related, axis=0) / 1001

    # Act & Assert
    with pytest.raises(ValueError, match="columns 0, 1, 2 .* equal values .* less rounded data"):
        vine_copula(np.ceil(positions * 5), [[0.5] * 3], range(3))
    assert np.isfinite(vine_copula(np.ceil(positions * 10), [[0.5] * 3], range(3)).density)
    for share, message in ((0.39, None), (0.45, "columns 0, 1, 2 .* equal values")):
        middle = np.where(np.abs(positions - 0.5) < share / 2, 0.5, positions)
        if message is None:
            assert len(vine_copula(middle, [[0.5] * 3], range(3)).pairs) == 3
        else:
            with pytest.raises(ValueError, match=message):
                vine_copula(middle, [[0.5] * 3], range(3))


def test_limit_for_the_same_order() -> None:
    # Arrange: the second column repeats a part of the first one, and the rest is moved by one row.
    first = np.random.default_rng(2).permutation(200).astype(float)

    def repeat(share: float) -> NDArray[np.float64]:
        second, rest = first.copy(), int(200 * (1 - share))
        second[:rest] = np.roll(first[:rest], 1)
        return np.column_stack([first, second])

    # Act & Assert
    assert len(vine_copula(repeat(0.5), [[0.5, 0.5]], [0, 1]).pairs) == 1
    with pytest.raises(ValueError, match="columns 0 and 1 of values have the same"):
        vine_copula(repeat(0.85), [[0.5, 0.5]], [0, 1])


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda table: table[:9], "at least 10 rows, not 9"),
        (lambda table: np.where(table == table[3, 1], np.nan, table), "must not contain NaN"),
        (lambda table: table * [1, 1, 0], "column 2 of values is constant: remove it"),
        (lambda table: np.column_stack([table[:, :2] > 0, table[:, 2]]), "columns 0, 1 .* equal"),
        (lambda table: np.where(table > 0.8, table, 0), "columns 0, 1, 2 .* equal values"),
        (lambda table: np.column_stack([table[:, :2], -table[:, 0]]), "columns 0 and 2 .* order"),
        (lambda table: np.column_stack([table[:, :2], table[:, 1]]), "columns 1 and 2 .* order"),
    ],
)
@pytest.mark.parametrize("structure", STRUCTURES)
def test_unsuitable_data_raise(structure: str, change: Any, message: str) -> None:
    # Arrange
    values = change(np.random.default_rng(3).normal(size=(50, 3)))

    # Act & Assert
    with pytest.raises(ValueError, match=message):
        vine_copula(values, [[0.5] * 3], [0, 1, 2], structure=structure)


@pytest.mark.parametrize(
    ("arguments", "error", "message"),
    [
        ({"order": [0, 1, 1]}, ValueError, r"from 0 to 2 once, not \[0, 1, 1\]"),
        ({"order": [1, 2, 3]}, ValueError, "from 0 to 2 once"),
        ({"order": [0, 1]}, ValueError, "from 0 to 2 once"),
        ({"order": [0, 1, -1]}, ValueError, "order must be at least 0"),
        ({"order": [0.0, 1.0, 2.0]}, TypeError, "list of whole column numbers"),
        ({"order": [False, True, 2]}, TypeError, "list of whole column numbers"),
        ({"order": np.array([False, True, True])}, TypeError, "list of whole column numbers"),
        ({"order": ["a", "b", "c"]}, TypeError, "list of whole column numbers, such as .* names"),
        ({"order": {2, 0, 1}}, TypeError, "list of whole column numbers"),
        ({"order": None}, TypeError, "list of whole column numbers"),
        ({"structure": None}, TypeError, "structure must be a string"),
        ({"criterion": np.array(["bic", "aic"])}, TypeError, "criterion must be a string"),
        ({"structure": "C-vine"}, ValueError, "'chain' or 'star', not 'C-vine'"),
        ({"criterion": "BIC"}, ValueError, "'bic' or 'aic', not 'BIC'"),
        ({"points": [[0.5, 0.5, 1.2]]}, ValueError, "from 0 to 1, not 1.2"),
        ({"points": [[0.5, math.nan, 0.5]]}, ValueError, "from 0 to 1, not nan"),
        ({"points": [[0.5, 0.5]]}, ValueError, "points must have 3 columns"),
        ({"points": [0.5, 0.5, 0.5]}, UnsupportedCapabilityError, r"\[\[0.5, 0.5\]\]"),
        ({"values": [[1]] * 10, "points": [[0.5]], "order": [0]}, ValueError, "two columns"),
        ({"values": [["a"] * 3] * 10}, TypeError, "values must be real numbers"),
        ({"backend": "missing"}, UnknownBackendError, "missing"),
    ],
)
def test_invalid_arguments_raise_before_the_model_is_fitted(
    arguments: dict[str, Any],
    error: type[Exception],
    message: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange: a wrong order can crash Python inside the package.
    monkeypatch.delattr(backend, "_fit_model")
    valid = {"values": draw_normal(50)[:, :3], "points": [[0.5] * 3], "order": [0, 1, 2]}

    # Act & Assert
    with pytest.raises(error, match=message):
        vine_copula(**(valid | arguments))


def test_missing_package_raises_an_error_with_the_extra(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    monkeypatch.setitem(sys.modules, "pyvinecopulib", None)
    monkeypatch.delitem(sys.modules, backend.__name__)

    # Act & Assert
    with pytest.raises(BackendUnavailableError, match=r"axilentra\[pyvinecopulib\]"):
        vine_copula(draw_normal(50), [[0.5] * 4], range(4))


def test_registration_and_vectorization() -> None:
    # Arrange
    info = get_method("probability.vine_copula")
    model = build_model(repeat_pair(("clayton", 0, (1.0,)), 3), "chain")

    # Act & Assert
    assert info.catalog_ids == ("C0715",)
    checks.assert_vectorized(
        backend._evaluate_model,
        lambda n: (model, np.random.default_rng(n).random((n, 3)), "chain"),
    )
