"""Contract and exact reference tests of the covariance and correlation matrices.

The references follow the definitions with rational numbers, independently of
NumPy and of the code under test.
"""

import math
import random
from collections.abc import Callable
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from axilentra.errors import UnknownBackendError, UnsupportedCapabilityError
from axilentra.registry import get_method
from axilentra.statistics import correlation_matrix, covariance_matrix
from axilentra.vectorization_checks import assert_vectorized

pytestmark = pytest.mark.consistency

UNIT_ROUNDOFF = 2.0**-53
METHODS: dict[str, Callable[..., Any]] = {
    "statistics.covariance_matrix": covariance_matrix,
    "statistics.correlation_matrix": correlation_matrix,
}


@pytest.fixture(params=METHODS.values(), ids=METHODS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def exact_products(table: list[list[float]]) -> list[list[Fraction]]:
    """Sum the products of the exact deviations for each pair of columns."""
    columns = [[Fraction(x) for x in column] for column in zip(*table, strict=True)]
    deviations = [[x - sum(column) / len(column) for x in column] for column in columns]
    return [[sum(map(Fraction.__mul__, a, b)) for b in deviations] for a in deviations]


def square_root(value: Fraction) -> float:
    """Round the root of a number that may be outside the range of `float`."""
    exponent = (value.numerator.bit_length() - value.denominator.bit_length()) // 2
    return math.ldexp(math.sqrt(value / Fraction(4) ** exponent), exponent)


def build_tables() -> dict[str, list[list[float]]]:
    generator = random.Random(20261229)

    def table(rows: int, scales: list[float], shift: float = 0.0) -> list[list[float]]:
        return [
            [scale * (generator.random() - 0.3) + shift for scale in scales] for _ in range(rows)
        ]

    return {
        "two rows": table(2, [1.0, 1.0]),
        "one column": table(20, [1.0]),
        "wide": table(3, [1.0] * 8),
        "long": table(300, [1.0, 2.0, 3.0]),
        "different scales": table(30, [1e-150, 1e-3, 1.0, 1e5, 1e150]),
        "shifted": table(50, [1.0, 1.0, 1.0], shift=1e6),
    }


TABLES = build_tables()


@pytest.mark.parametrize("name", TABLES)
@pytest.mark.parametrize("ddof", [0, 1])
def test_covariance_matches_exact_reference(name: str, ddof: int) -> None:
    """Bound the error relative to the product of both standard deviations.

    Each scaled deviation has a few roundings, and one that is relative to the
    values divided by the scale. The products are added with at most ``n``
    roundings.
    """
    # Arrange
    table = TABLES[name]
    products = exact_products(table)
    roots = [square_root(products[k][k]) for k in range(len(products))]

    # Act
    result = covariance_matrix(table, ddof=ddof)

    # Assert
    rows = len(table)
    for j, row in enumerate(products):
        for k, product in enumerate(row):
            expected = product / (rows - ddof)
            size = Fraction(roots[j]) * Fraction(roots[k]) / (rows - ddof)
            shift = max(
                max(abs(line[column]) for line in table) / (roots[column] / math.sqrt(rows))
                for column in (j, k)
            )
            tolerance = Fraction((rows + 20 + 8 * shift) * UNIT_ROUNDOFF) * size
            assert abs(Fraction(result[j, k]) - expected) <= tolerance, (j, k)


@pytest.mark.parametrize("name", TABLES)
def test_correlation_matches_exact_reference(name: str) -> None:
    # Arrange
    table = TABLES[name]
    products = exact_products(table)
    roots = [Fraction(square_root(products[k][k])) for k in range(len(products))]
    expected = [
        [float(product / (roots[j] * roots[k])) for k, product in enumerate(row)]
        for j, row in enumerate(products)
    ]

    # Act
    result = correlation_matrix(table)

    # Assert: as for the covariance; the shifted table has values of about 1e6
    # times their spread.
    shift = 5e6 if name == "shifted" else 10
    tolerance = (len(table) + 20 + 8 * shift) * UNIT_ROUNDOFF
    np.testing.assert_allclose(result, expected, rtol=0, atol=tolerance)


def test_covariance_matches_published_example() -> None:
    """Use the example of the NIST handbook, section 6.5.4.1."""
    # Arrange
    table = [
        [4.0, 2.0, 0.60],
        [4.2, 2.1, 0.59],
        [3.9, 2.0, 0.58],
        [4.3, 2.1, 0.62],
        [4.1, 2.2, 0.63],
    ]

    # Act
    result = covariance_matrix(table)

    # Assert: the published values are exact in decimal arithmetic.
    expected = [[0.025, 0.0075, 0.00175], [0.0075, 0.0070, 0.00135], [0.00175, 0.00135, 0.00043]]
    np.testing.assert_allclose(result, expected, rtol=1e-12)


def test_exact_results() -> None:
    # Arrange
    table = [[1, 6, 1], [2, 4, 3], [3, 2, 1]]

    # Act & Assert
    np.testing.assert_allclose(
        covariance_matrix(table), [[1, -2, 0], [-2, 4, 0], [0, 0, 4 / 3]], rtol=1e-15, atol=1e-15
    )
    np.testing.assert_allclose(
        correlation_matrix(table), [[1, -1, 0], [-1, 1, 0], [0, 0, 1]], rtol=1e-15, atol=1e-15
    )


def test_results_are_symmetric_and_bounded(method: Callable[..., Any]) -> None:
    # Arrange: the columns are nearly multiples of one another.
    generator = np.random.default_rng(5)
    base = generator.normal(size=(200, 1))
    table = base * generator.normal(size=30) + 1e-9 * generator.normal(size=(200, 30))

    # Act
    result = method(table)

    # Assert
    assert result.dtype == np.float64
    np.testing.assert_array_equal(result, result.T)
    if method is correlation_matrix:
        assert np.abs(result).max() == 1.0
        np.testing.assert_array_equal(np.diagonal(result), 1.0)
    else:
        assert np.linalg.eigvalsh(result).min() >= -1e-13 * np.trace(result)


@pytest.mark.parametrize("special", [math.nan, math.inf, -math.inf])
def test_special_values_affect_only_their_own_variable(
    method: Callable[..., Any], special: float, recwarn: pytest.WarningsRecorder
) -> None:
    # Arrange
    table = np.random.default_rng(2).normal(size=(100, 20))
    others = np.delete(np.arange(20), 7)
    expected = method(table[:, others])
    table[3, 7] = special

    # Act
    with np.errstate(all="raise"):
        result = method(table)

    # Assert
    assert np.isnan(result[7]).all()
    assert np.isnan(result[:, 7]).all()
    np.testing.assert_allclose(result[np.ix_(others, others)], expected, rtol=0, atol=1e-14)
    assert len(recwarn) == 0


@pytest.mark.parametrize("constant", [7.0, 0.1, 1e300 / 7])
def test_constant_variable(constant: float, recwarn: pytest.WarningsRecorder) -> None:
    # Arrange: the sum of three times 0.1 is rounded, so its mean is not 0.1.
    table = [[constant, 1.0], [constant, 2.0], [constant, 4.0]]

    # Act
    covariance = covariance_matrix(table)
    correlation = correlation_matrix(table)

    # Assert
    np.testing.assert_allclose(covariance, [[0, 0], [0, 7 / 3]], rtol=1e-15)
    np.testing.assert_array_equal(correlation, [[math.nan, math.nan], [math.nan, 1.0]])
    assert len(recwarn) == 0


def test_one_observation() -> None:
    # Act & Assert
    np.testing.assert_array_equal(covariance_matrix([[1, 2]], ddof=0), np.zeros((2, 2)))
    np.testing.assert_array_equal(correlation_matrix([[1, 2]]), np.full((2, 2), math.nan))
    with pytest.raises(ValueError, match="ddof must be smaller"):
        covariance_matrix([[1, 2]])


def test_very_large_and_small_variables_can_be_combined() -> None:
    # Arrange
    table = [[1e200, 1e-200, 1e150], [-1e200, -1e-200, 1e150], [0.0, 0.0, -2e150]]

    # Act
    result = correlation_matrix(table)
    covariance = covariance_matrix([[1e150, 1e-200], [-1e150, -1e-200]], ddof=0)

    # Assert
    np.testing.assert_allclose(result, [[1, 1, 0], [1, 1, 0], [0, 0, 1]], atol=1e-15)
    np.testing.assert_allclose(covariance, [[1e300, 1e-50], [1e-50, 0]], rtol=1e-15)


@pytest.mark.parametrize(
    ("table", "functions"),
    [
        ([[1e200, 1.0], [-1e200, 2.0]], [covariance_matrix]),
        ([[1.6e308, 1.0], [1.6e308, 2.0]], [covariance_matrix, correlation_matrix]),
        ([[1.6e308], [-1.6e308], [-1.6e308]], [covariance_matrix, correlation_matrix]),
        ([[10**400], [1]], [covariance_matrix, correlation_matrix]),
    ],
)
def test_overflow_of_finite_values_raises(table: Any, functions: list[Callable[..., Any]]) -> None:
    # Arrange: a variable with an infinity must not hide the overflow.
    with_infinity = [[math.inf if i == 0 else 0.0, *row] for i, row in enumerate(table)]

    # Act & Assert
    for function in functions:
        for values in (table, with_infinity):
            with pytest.raises(OverflowError):
                function(values)


@pytest.mark.parametrize("values", [np.empty((0, 3)), np.empty((3, 0)), [[], []]])
def test_empty_tables_raise(method: Callable[..., Any], values: Any) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="at least one observation and one variable"):
        method(values)


@pytest.mark.parametrize("values", [[1.0, 2.0], [], np.ones((2, 2, 2))])
def test_other_dimensions_raise(method: Callable[..., Any], values: Any) -> None:
    # Act & Assert
    with pytest.raises(UnsupportedCapabilityError, match="dimension"):
        method(values)


@pytest.mark.parametrize(
    "values",
    [
        3.0,
        None,
        [["1", "2"]],
        [[1.0, None]],
        [[1j, 2.0]],
        np.array([[1, 2]], dtype=object),
        np.ma.array([[1.0, 2.0]], mask=[[False, True]]),
        [[1.0, 2.0], np.ma.array([1.0, 999.0], mask=[False, True])],
        [[1.0, 2.0], np.array([1, 3], dtype="timedelta64[ns]")],
    ],
    ids=repr,
)
def test_unsupported_values_raise_type_error(method: Callable[..., Any], values: Any) -> None:
    # Act & Assert
    with pytest.raises(TypeError):
        method(values)


def test_other_invalid_arguments_raise(method: Callable[..., Any]) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="inhomogeneous"):
        method([[1.0], [2.0, 3.0]])
    with pytest.raises(UnknownBackendError, match="'numpy'"):
        method([[1.0], [2.0]], backend="native")


@pytest.mark.parametrize(("ddof", "error"), [(-1, ValueError), (2, ValueError), (0.5, TypeError)])
def test_invalid_ddof_raises(ddof: Any, error: type[Exception]) -> None:
    # Act & Assert
    with pytest.raises(error, match="ddof"):
        covariance_matrix([[1.0], [2.0]], ddof=ddof)


@pytest.mark.parametrize("identifier", METHODS)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    (backend,) = get_method(identifier).backends
    values = [[0, 1], [1, 1], [1, 0], [0, 0], [1, 1]]

    # Act & Assert
    for dtype in backend.capabilities.dtypes:
        result = METHODS[identifier](np.array(values, dtype=dtype), backend=backend.name)
        np.testing.assert_array_equal(result, METHODS[identifier](values), strict=True)


def test_input_is_not_modified(method: Callable[..., Any]) -> None:
    # Arrange
    values = np.array([[3.0, 1.0, 2.0], [9.0, 7.0, 8.5]])
    original = values.copy()
    values.flags.writeable = False

    # Act
    result = method(values)

    # Assert
    np.testing.assert_array_equal(values, original)
    assert not np.shares_memory(result, values)


@pytest.mark.parametrize("dtype", ["float64", "float32", "int64"])
@pytest.mark.parametrize("strided", [False, True])
def test_methods_are_vectorized(method: Callable[..., Any], dtype: str, strided: bool) -> None:
    # Arrange
    def make_args(n: int) -> tuple[np.ndarray]:
        step = 2 if strided else 1
        values = np.arange(1, 1 + 3 * (n + 2) * step) ** 3 % 101
        return (values.astype(dtype).reshape(-1, 3)[::step],)

    def reference(values: np.ndarray) -> np.ndarray:
        products = exact_products(values.tolist())
        if method is covariance_matrix:
            return np.array([[float(p / (len(values) - 1)) for p in row] for row in products])
        roots = [square_root(products[k][k]) for k in range(3)]
        return np.array(
            [
                [float(p) / roots[j] / roots[k] for k, p in enumerate(r)]
                for j, r in enumerate(products)
            ]
        )

    # Act & Assert
    assert_vectorized(method, make_args, reference=reference)


@pytest.mark.parametrize("dtypes", [("int64", "float64"), ("Int64", "float64"), ("Int64", "Int64")])
def test_pandas_tables_are_accepted(method: Callable[..., Any], dtypes: tuple[str, str]) -> None:
    # Arrange
    pd = pytest.importorskip("pandas")
    columns = [[0, 1, 5], [3, 8, 4]]
    frame = pd.DataFrame(
        {
            name: pd.Series(column, dtype=dtype)
            for name, column, dtype in zip("ab", columns, dtypes, strict=True)
        }
    )
    missing = frame.assign(b=pd.Series([1, None, 2], dtype="Int64"), a=[1.0, 2.0, 3.0])

    # Act
    result = method(frame)

    # Assert
    np.testing.assert_array_equal(result, method(np.array(columns).T), strict=True)
    with pytest.raises(TypeError, match="NAType"):
        method(missing)
