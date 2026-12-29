"""Tests for the internal method registry."""

import pytest

from axilentra._registry import METHOD_REGISTRY, MethodInfo, MethodRegistry


@pytest.fixture
def method_info() -> MethodInfo:
    return MethodInfo(
        id="statistics.mean",
        catalog_ids=("C0001", "E0001"),
        summary="Computes the arithmetic mean of input values.",
        implementation="axilentra.statistics.mean:mean",
        supports_vectorization=True,
    )


def test_product_registry_starts_empty() -> None:
    # Act
    count = len(METHOD_REGISTRY)
    methods = list(METHOD_REGISTRY)

    # Assert
    assert count == 0
    assert methods == []


def test_registry_looks_up_method_and_catalog_ids(method_info: MethodInfo) -> None:
    # Arrange
    registry = MethodRegistry((method_info,))

    # Act
    count = len(registry)
    methods = list(registry)
    method = registry.get("statistics.mean")
    catalog_method = registry.get_by_catalog_id("C0001")
    extension_method = registry.get_by_catalog_id("E0001")

    # Assert
    assert count == 1
    assert methods == [method_info]
    assert method is method_info
    assert catalog_method is method_info
    assert extension_method is method_info


def test_registry_rejects_duplicate_method_ids(method_info: MethodInfo) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="Duplicate canonical method identifier"):
        MethodRegistry((method_info, method_info))


def test_registry_rejects_catalog_id_associated_with_multiple_methods(
    method_info: MethodInfo,
) -> None:
    # Arrange
    other_method = MethodInfo(
        id="statistics.median",
        catalog_ids=("C0001",),
        summary="Computes the median of input values.",
        implementation="axilentra.statistics.median:median",
        supports_vectorization=False,
    )

    # Act & Assert
    with pytest.raises(ValueError, match="Catalog identifier is already associated"):
        MethodRegistry((method_info, other_method))


def test_registry_rejects_non_method_entries() -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="only MethodInfo"):
        MethodRegistry((object(),))  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("field", "value", "error", "message"),
    [
        ("id", "Mean", ValueError, "canonical method identifier"),
        ("catalog_ids", ["C0001"], TypeError, "catalog_ids must be a tuple"),
        ("catalog_ids", ("X0001",), ValueError, "catalog_ids must contain"),
        ("catalog_ids", ("C0001", "C0001"), ValueError, "must not contain duplicates"),
        ("summary", " \t ", ValueError, "summary must be a non-empty string"),
        ("summary", "First line\nSecond line", ValueError, "summary must be a single line"),
        ("implementation", "axilentra.statistics.mean", ValueError, "module.path:callable"),
        ("supports_vectorization", 1, TypeError, "supports_vectorization must be a bool"),
        ("supports_vectorization", None, TypeError, "supports_vectorization must be a bool"),
        ("supports_vectorization", "true", TypeError, "supports_vectorization must be a bool"),
    ],
)
def test_method_info_rejects_invalid_fields(
    field: str,
    value: object,
    error: type[Exception],
    message: str,
) -> None:
    # Arrange
    fields: dict[str, object] = {
        "id": "statistics.mean",
        "catalog_ids": ("C0001",),
        "summary": "Computes the arithmetic mean.",
        "implementation": "axilentra.statistics.mean:mean",
        "supports_vectorization": True,
    }
    fields[field] = value

    # Act & Assert
    with pytest.raises(error, match=message):
        MethodInfo(**fields)  # type: ignore[arg-type]


@pytest.mark.parametrize("supports_vectorization", [True, False])
def test_registry_returns_declared_vectorization_support(supports_vectorization: bool) -> None:
    # Arrange
    method = MethodInfo(
        id="statistics.mean",
        catalog_ids=("C0001",),
        summary="Computes the arithmetic mean.",
        implementation="axilentra.statistics.mean:mean",
        supports_vectorization=supports_vectorization,
    )
    registry = MethodRegistry((method,))

    # Act
    registered_method = registry.get_by_catalog_id("C0001")

    # Assert
    assert registered_method.supports_vectorization is supports_vectorization


def test_method_info_requires_explicit_vectorization_support() -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="supports_vectorization"):
        MethodInfo(  # type: ignore[call-arg]
            id="statistics.mean",
            catalog_ids=("C0001",),
            summary="Computes the arithmetic mean.",
            implementation="axilentra.statistics.mean:mean",
        )


@pytest.mark.parametrize(
    ("lookup", "identifier"),
    [
        ("method", "statistics.unknown"),
        ("catalog", "C9999"),
    ],
)
def test_registry_raises_key_error_for_unknown_identifiers(
    method_info: MethodInfo,
    lookup: str,
    identifier: str,
) -> None:
    # Arrange
    registry = MethodRegistry((method_info,))

    # Act & Assert
    with pytest.raises(KeyError):
        if lookup == "method":
            registry.get(identifier)
        else:
            registry.get_by_catalog_id(identifier)
