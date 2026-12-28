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
    )


def test_product_registry_starts_empty() -> None:
    assert len(METHOD_REGISTRY) == 0
    assert list(METHOD_REGISTRY) == []


def test_registry_looks_up_method_and_catalog_ids(method_info: MethodInfo) -> None:
    registry = MethodRegistry((method_info,))

    assert len(registry) == 1
    assert list(registry) == [method_info]
    assert registry.get("statistics.mean") is method_info
    assert registry.get_by_catalog_id("C0001") is method_info
    assert registry.get_by_catalog_id("E0001") is method_info


def test_registry_rejects_duplicate_method_ids(method_info: MethodInfo) -> None:
    with pytest.raises(ValueError, match="Duplicate canonical method identifier"):
        MethodRegistry((method_info, method_info))


def test_registry_rejects_catalog_id_associated_with_multiple_methods(
    method_info: MethodInfo,
) -> None:
    other_method = MethodInfo(
        id="statistics.median",
        catalog_ids=("C0001",),
        summary="Computes the median of input values.",
        implementation="axilentra.statistics.median:median",
    )

    with pytest.raises(ValueError, match="Catalog identifier is already associated"):
        MethodRegistry((method_info, other_method))


def test_registry_rejects_non_method_entries() -> None:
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
    ],
)
def test_method_info_rejects_invalid_fields(
    field: str,
    value: object,
    error: type[Exception],
    message: str,
) -> None:
    fields: dict[str, object] = {
        "id": "statistics.mean",
        "catalog_ids": ("C0001",),
        "summary": "Computes the arithmetic mean.",
        "implementation": "axilentra.statistics.mean:mean",
    }
    fields[field] = value

    with pytest.raises(error, match=message):
        MethodInfo(**fields)  # type: ignore[arg-type]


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
    registry = MethodRegistry((method_info,))

    with pytest.raises(KeyError):
        if lookup == "method":
            registry.get(identifier)
        else:
            registry.get_by_catalog_id(identifier)
