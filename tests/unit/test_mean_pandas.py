"""Tests of the arithmetic mean with real pandas objects.

pandas is not a dependency of the package. It converts a table whose columns
include a nullable type to an object array, unlike a table of ordinary columns.
"""

from typing import Any

import numpy as np
import pytest

from axilentra.statistics import mean

pd = pytest.importorskip("pandas")

NUMBERS = {
    "ordinary": ("int64", "float64"),
    "one nullable": ("Int64", "float64"),
    "all nullable": ("Int64", "Int64"),
    "nullable float": ("Float32", "Int64"),
    "nullable boolean": ("boolean", "Int64"),
}


def build_frame(first: str, second: str) -> Any:
    return pd.DataFrame({"a": pd.Series([0, 1], dtype=first), "b": pd.Series([3, 8], dtype=second)})


@pytest.mark.parametrize("dtypes", NUMBERS.values(), ids=NUMBERS.keys())
def test_numpy_accepts_tables_of_numbers(dtypes: tuple[str, str]) -> None:
    # Arrange
    frame = build_frame(*dtypes)

    # Act
    total = mean(frame, backend="numpy")
    columns = mean(frame, axis=0, backend="numpy")
    rows = mean(frame, axis=1, backend="numpy")
    nested = mean([frame, frame], backend="numpy")

    # Assert
    assert total == nested == 3.0
    np.testing.assert_array_equal(columns, [0.5, 5.5], strict=True)
    np.testing.assert_array_equal(rows, [1.5, 4.5], strict=True)


@pytest.mark.parametrize("dtype", ["int64", "Int64", "Float64"])
@pytest.mark.parametrize("backend", ["native", "numpy"])
def test_columns_are_accepted(backend: str, dtype: str) -> None:
    # Act & Assert
    assert mean(pd.Series([1, 2, 6], dtype=dtype), backend=backend) == 3.0


@pytest.mark.parametrize("nested", [False, True])
@pytest.mark.parametrize(
    ("value", "message"),
    [
        (pd.NA, "NAType"),
        ("2", "str"),
        (None, "NoneType"),
        (1j, "complex"),
        (np.ma.masked, "MaskedConstant"),
    ],
    ids=["missing", "text", "none", "complex", "masked"],
)
def test_numpy_rejects_tables_with_other_values(value: Any, message: str, nested: bool) -> None:
    # Arrange
    frame = pd.DataFrame({"a": pd.Series([1, 2], dtype="Int64")})
    frame["b"] = pd.Series([1.5, value], dtype=object)
    values: Any = [frame, frame] if nested else frame

    # Act & Assert
    with pytest.raises(TypeError, match=message):
        mean(values, backend="numpy")


@pytest.mark.parametrize("dtype", ["m8[ns]", "M8[ns]", "m8[s]"])
@pytest.mark.parametrize("axis", [None, 0])
def test_numpy_rejects_times_next_to_a_nullable_table(dtype: str, axis: int | None) -> None:
    # Arrange
    numbers = build_frame("Int64", "float64")
    times = np.array([[10, 20], [30, 40]], dtype=dtype)

    # Act & Assert
    for other in (times, pd.DataFrame(times)):
        with pytest.raises(TypeError, match="real numbers"):
            mean([numbers, other], axis=axis, backend="numpy")


def test_labels_that_look_like_array_attributes_are_ignored() -> None:
    # Arrange
    ordinary = pd.DataFrame({"dtype": [1.0, 2.0], "b": [3.0, 6.0]}, index=["kind", "itemsize"])
    nullable = build_frame("Int64", "Int64")
    nullable.columns = pd.MultiIndex.from_tuples([("dtype", "kind"), ("dtype", "itemsize")])

    # Act & Assert
    for frame in (ordinary, nullable):
        assert mean(frame, backend="numpy") == mean([frame, frame], backend="numpy") == 3.0


def test_numpy_does_not_skip_missing_values_in_one_column() -> None:
    # Arrange
    column = pd.Series([1, None], dtype="Int64")

    # Act & Assert
    assert np.isnan(mean(column, backend="numpy"))
    assert np.isnan(mean(column.to_frame(), backend="numpy"))


def test_object_columns_are_rejected_directly_and_in_a_list() -> None:
    # Arrange
    column = pd.Series([1, 2], dtype=object)

    # Act & Assert
    for values in (column, [column, column]):
        with pytest.raises(TypeError, match="object"):
            mean(values, backend="numpy")
