"""Contract and reference tests of the matrix decompositions.

The reference matrices are built with rational numbers from factors that are
known exactly. They do not depend on NumPy or on the code under test.
"""

import math
from collections.abc import Callable
from dataclasses import FrozenInstanceError
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from axilentra.errors import (
    ConvergenceError,
    UnknownBackendError,
    UnsupportedCapabilityError,
)
from axilentra.registry import get_method
from axilentra.statistics import (
    covariance_matrix,
    principal_component_analysis,
    singular_value_decomposition,
    zscore,
)
from axilentra.vectorization_checks import assert_vectorized

pytestmark = pytest.mark.consistency

EPSILON = 2.0**-52
METHODS: dict[str, Callable[..., Any]] = {
    "statistics.singular_value_decomposition": singular_value_decomposition,
    "statistics.principal_component_analysis": principal_component_analysis,
}
Matrix = list[list[Fraction]]


@pytest.fixture(params=METHODS.values(), ids=METHODS.keys())
def method(request: pytest.FixtureRequest) -> Callable[..., Any]:
    return request.param


def rebuild(result: Any) -> np.ndarray:
    """Compute the input from its decomposition."""
    if hasattr(result, "singular_values"):
        return (result.left_vectors * result.singular_values) @ result.right_vectors.T
    return result.mean + result.scores @ result.components.T


def reflect(vector: list[int]) -> Matrix:
    """Build the orthogonal matrix ``I - 2 v v^T / v^T v`` exactly."""
    square = sum(x * x for x in vector)
    return [
        [Fraction(i == j) - Fraction(2 * x * y, square) for j, y in enumerate(vector)]
        for i, x in enumerate(vector)
    ]


def compose(left: Matrix, singular_values: list[Fraction], right: Matrix) -> list[list[float]]:
    """Multiply the first columns of both factors and round only the result."""
    return [
        [float(sum(u[k] * s * v[k] for k, s in enumerate(singular_values))) for v in right]
        for u in left
    ]


def fix_signs(vectors: np.ndarray) -> np.ndarray:
    """Return the sign of each column under the documented rule."""
    return np.array([np.sign(max(c, key=lambda x: round(abs(x), 9))) for c in vectors.T.tolist()])


@pytest.mark.parametrize(
    ("rows", "columns"),
    [([1, 2, 3, 4, 5], [1, -2, 3]), ([2, -1, 3], [3, 1, 4, 1, 5]), ([1, 3], [2, 5])],
)
@pytest.mark.parametrize("scale", [1, Fraction(1, 10**200), 10**200])
def test_known_decomposition_is_found(rows: list[int], columns: list[int], scale: Any) -> None:
    """Bound the errors as LAPACK does.

    Singular values have an error of a small multiple of the largest one times
    the machine epsilon. For vectors, this is divided by the gap between
    neighboring singular values, which is at least a quarter of the largest.
    """
    # Arrange
    left, right = reflect(rows), reflect(columns)
    count = min(len(rows), len(columns))
    singular_values = [scale * Fraction(s) for s in (8, 5, 2)[:count]]
    matrix = compose(left, singular_values, right)
    expected_left = np.array(left, dtype=float)[:, :count]
    expected_right = np.array(right, dtype=float)[:, :count]
    signs = fix_signs(expected_right)

    # Act
    result = singular_value_decomposition(matrix)

    # Assert
    expected = np.array(singular_values, dtype=float)
    np.testing.assert_allclose(
        result.singular_values, expected, rtol=0, atol=20 * EPSILON * expected[0]
    )
    np.testing.assert_allclose(result.left_vectors, expected_left * signs, atol=80 * EPSILON)
    np.testing.assert_allclose(result.right_vectors, expected_right * signs, atol=80 * EPSILON)


@pytest.mark.parametrize("scale", [1, Fraction(1, 10**140), 10**140])
def test_known_components_are_found(scale: Any) -> None:
    """Use centered scores with exact variances, a known rotation and a mean."""
    # Arrange: the columns add up to 0 and are perpendicular. Their squares add up
    # to 144, 64 and 16, so the variances are 36, 16 and 4.
    scores = [[6, 4, 2], [6, -4, -2], [-6, 4, -2], [-6, -4, 2], [0, 0, 0]]
    rotation = reflect([1, 2, 4])
    shift = [3, -7, 11]
    table = [
        [
            float(scale * (shift[j] + sum(t * r for t, r in zip(row, rotation[j], strict=True))))
            for j in range(3)
        ]
        for row in scores
    ]
    expected = np.array(rotation, dtype=float)
    signs = fix_signs(expected)

    # Act
    result = principal_component_analysis(table)

    # Assert: the values are at most three times the largest deviation, so the
    # errors stay small multiples of the machine epsilon.
    factor = float(scale)
    np.testing.assert_allclose(result.mean / factor, shift, rtol=1e-14)
    np.testing.assert_allclose(result.variances / factor / factor, [36, 16, 4], rtol=1e-13)
    np.testing.assert_allclose(result.variance_shares, np.array([36, 16, 4]) / 56, rtol=1e-13)
    np.testing.assert_allclose(result.components, expected * signs, atol=1e-14)
    np.testing.assert_allclose(result.scores / factor, np.array(scores) * signs, atol=1e-13)


def test_components_match_published_example() -> None:
    """Use the example of the NIST handbook, section 6.5.5.2."""
    # Arrange
    table = [
        [7, 4, 3], [4, 1, 8], [6, 3, 5], [8, 6, 1], [8, 5, 7],
        [7, 2, 9], [5, 3, 3], [9, 5, 8], [7, 4, 5], [8, 2, 2],
    ]  # fmt: skip

    # Act
    result = principal_component_analysis(zscore(table, axis=0, ddof=1))

    # Assert: the handbook has three and two decimal places; it gives 0.91 for
    # 0.918, so some values are cut off instead of rounded.
    np.testing.assert_allclose(result.variances, [1.769, 0.927, 0.304], rtol=0, atol=0.001)
    expected = [[0.64, 0.38, -0.66], [0.69, 0.10, 0.72], [-0.34, 0.91, 0.20]]
    np.testing.assert_allclose(result.components, expected, rtol=0, atol=0.01)


@pytest.mark.parametrize("shape", [(40, 6), (6, 40), (7, 7), (2, 5), (9, 1)])
def test_factors_have_the_documented_properties(
    method: Callable[..., Any], shape: tuple[int, int]
) -> None:
    # Arrange
    table = np.random.default_rng(8).normal(size=shape) + 5

    # Act
    result = method(table)

    # Assert
    rows, columns = shape
    count = min(shape)
    np.testing.assert_allclose(rebuild(result), table, rtol=0, atol=1e-13)
    if method is singular_value_decomposition:
        left, sizes, right = result.left_vectors, result.singular_values, result.right_vectors
        np.testing.assert_allclose(left.T @ left, np.eye(count), atol=1e-14)
    else:
        left, sizes, right = result.scores, result.variances, result.components
        np.testing.assert_allclose(left.sum(axis=0), 0, atol=1e-12)
        covariance = left.T @ left / (rows - 1)
        np.testing.assert_allclose(covariance, np.diag(sizes), atol=1e-13)
        np.testing.assert_allclose(sizes.sum(), np.trace(covariance_matrix(table)), rtol=1e-13)
        np.testing.assert_allclose(result.variance_shares, sizes / sizes.sum(), rtol=1e-13)
    assert left.shape == (rows, count)
    assert sizes.shape == (count,)
    assert right.shape == (columns, count)
    assert {array.dtype for array in (left, sizes, right)} == {np.dtype("float64")}
    np.testing.assert_allclose(right.T @ right, np.eye(count), atol=1e-14)
    assert (np.diff(sizes) <= 0).all()
    assert sizes.min() >= 0


@pytest.mark.parametrize("order", [[0, 1], [1, 0]])
@pytest.mark.parametrize("flip", [1, -1])
def test_sign_does_not_depend_on_rounding(order: list[int], flip: int) -> None:
    # Arrange: both elements of each vector have the magnitude 1 / sqrt(2), and
    # tiny changes decide which one is larger.
    tables = [
        flip * np.array([[2.0, 1.0 + change], [1.0, 2.0]])[:, order]
        for change in (-1e-12, 0.0, 1e-12)
    ]

    # Act & Assert
    for table in tables:
        right = singular_value_decomposition(table).right_vectors
        np.testing.assert_allclose(right * math.sqrt(2), [[1, 1], [1, -1]], atol=1e-11)


@pytest.mark.parametrize("value", [0.1, 1.0])
def test_degenerate_tables(value: float, recwarn: pytest.WarningsRecorder) -> None:
    # Arrange: the mean of three values 0.1 is rounded, that of three ones is not.
    varying = [[value, 1.0], [value, 2.0], [value, 4.0]]

    # Act
    zero = singular_value_decomposition(np.zeros((3, 2)))
    constant = principal_component_analysis([[value, 5.0]] * 3)
    partly = principal_component_analysis(varying)

    # Assert
    np.testing.assert_array_equal(zero.singular_values, [0, 0])
    np.testing.assert_array_equal(constant.variances, [0, 0])
    np.testing.assert_array_equal(constant.variance_shares, [math.nan] * 2)
    np.testing.assert_array_equal(constant.scores, np.zeros((3, 2)))
    np.testing.assert_allclose(constant.mean, [value, 5.0])
    np.testing.assert_allclose(partly.variances, [7 / 3, 0], atol=1e-15)
    np.testing.assert_allclose(partly.components, [[0, 1], [1, 0]], atol=1e-15)
    assert len(recwarn) == 0


def test_small_variances_stay_accurate() -> None:
    # Arrange: the variance along the second direction is about 1e-18 times the
    # first, which a covariance matrix in double precision cannot show.
    along = np.array([-1.0, 1.0, -1.0, 1.0])
    across = 2.0**-30 * np.array([-1.0, -1.0, 1.0, 1.0])

    # Act
    result = principal_component_analysis(np.column_stack([along + across, along - across]))

    # Assert
    np.testing.assert_allclose(result.variances, [8 / 3, 8 / 3 * 2.0**-60], rtol=1e-6)


@pytest.mark.parametrize("special", [math.nan, math.inf, -math.inf])
def test_values_that_are_not_finite_raise(method: Callable[..., Any], special: float) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="must be finite"):
        method([[1.0, 2.0], [special, 3.0], [4.0, 4.0]])
    with pytest.raises(ValueError, match="must be finite"):
        method([[1.7e308, 2.0], [1.7e308, special]])


@pytest.mark.parametrize(
    ("function", "table"),
    [
        (singular_value_decomposition, [[1.7e308, 1.7e308], [1.7e308, 1.7e308]]),
        (principal_component_analysis, [[1e200, 1.0], [-1e200, 2.0]]),
        (principal_component_analysis, [[1.6e308, 1.0], [1.6e308, 2.0]]),
        (singular_value_decomposition, [[10**400], [1]]),
        (principal_component_analysis, [[10**400], [1]]),
    ],
)
def test_overflow_raises(function: Callable[..., Any], table: Any) -> None:
    # Act & Assert
    with pytest.raises(OverflowError):
        function(table)


@pytest.mark.parametrize("values", [np.empty((0, 3)), np.empty((3, 0)), [[], []]])
def test_empty_tables_raise(method: Callable[..., Any], values: Any) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="at least one observation and one variable"):
        method(values)


def test_one_row() -> None:
    # Act
    result = singular_value_decomposition([[3, -4]])

    # Assert
    np.testing.assert_allclose(result.singular_values, [5])
    np.testing.assert_allclose(result.right_vectors, [[-0.6], [0.8]])
    np.testing.assert_allclose(result.left_vectors, [[-1]])
    with pytest.raises(ValueError, match="at least two observations"):
        principal_component_analysis([[3, -4]])


@pytest.mark.parametrize("values", [[1.0, 2.0], [], np.ones((2, 2, 2))])
def test_other_dimensions_raise(method: Callable[..., Any], values: Any) -> None:
    # Act & Assert
    with pytest.raises(UnsupportedCapabilityError, match="dimension"):
        method(values)


@pytest.mark.parametrize(
    "values",
    [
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


@pytest.mark.parametrize("identifier", METHODS)
def test_declared_dtypes_give_double_precision(identifier: str) -> None:
    # Arrange
    (backend,) = get_method(identifier).backends
    values = [[0, 1], [1, 1], [1, 0], [0, 0], [1, 1]]
    expected = rebuild(METHODS[identifier](values))

    # Act & Assert
    for dtype in backend.capabilities.dtypes:
        result = METHODS[identifier](np.array(values, dtype=dtype), backend=backend.name)
        np.testing.assert_array_equal(rebuild(result), expected, strict=True)


def test_input_is_not_modified(method: Callable[..., Any]) -> None:
    # Arrange
    values = np.array([[3.0, 1.0, 2.0], [9.0, 7.0, 8.5]])
    original = values.copy()
    values.flags.writeable = False

    # Act
    method(values)

    # Assert
    np.testing.assert_array_equal(values, original)


def test_result_fields_cannot_be_reassigned(method: Callable[..., Any]) -> None:
    # Arrange
    result = method([[1.0, 2.0], [3.0, 5.0]])

    # Act & Assert
    for name in type(result).__slots__:
        with pytest.raises(FrozenInstanceError):
            setattr(result, name, None)


@pytest.mark.parametrize("dtype", ["float64", "float32", "int64"])
@pytest.mark.parametrize("strided", [False, True])
def test_methods_are_vectorized(method: Callable[..., Any], dtype: str, strided: bool) -> None:
    # Arrange
    def make_args(n: int) -> tuple[np.ndarray]:
        step = 2 if strided else 1
        values = np.arange(1, 1 + 3 * (n + 2) * step) ** 3 % 101
        return (values.astype(dtype).reshape(-1, 3)[::step],)

    def decompose_and_rebuild(values: np.ndarray) -> np.ndarray:
        return rebuild(method(values))

    # Act & Assert: the product of the factors is the input itself.
    assert_vectorized(
        decompose_and_rebuild, make_args, reference=lambda values: values.astype(float)
    )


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
    missing = frame.assign(a=[1.0, 2.0, 3.0], b=pd.Series([1, None, 2], dtype="Int64"))

    # Act
    result = method(frame)

    # Assert
    np.testing.assert_array_equal(rebuild(result), rebuild(method(np.array(columns).T)))
    with pytest.raises((TypeError, ValueError)):
        method(missing)


def test_failed_iteration_raises_a_convergence_error(
    method: Callable[..., Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    def fail(*args: Any, **options: Any) -> None:
        raise np.linalg.LinAlgError("SVD did not converge")

    monkeypatch.setattr(np.linalg, "svd", fail)

    # Act & Assert
    with pytest.raises(ConvergenceError, match="did not converge") as caught:
        method([[1.0, 2.0], [3.0, 5.0]])
    assert isinstance(caught.value.__cause__, np.linalg.LinAlgError)
