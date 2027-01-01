"""Tests for registry records and the internal method registry."""

from dataclasses import replace

import pytest

from axilentra._dispatch import load_backend
from axilentra._registry import (
    METHOD_REGISTRY,
    BackendInfo,
    Capabilities,
    Complexity,
    MethodAlias,
    MethodInfo,
    MethodRegistry,
    OptionalDependency,
    RetiredMethod,
)
from axilentra.errors import UnknownMethodError


def test_empty_registry_has_no_methods() -> None:
    # Act
    registry = MethodRegistry()

    # Assert
    assert len(registry) == 0
    assert list(registry) == []


def test_product_methods_refer_to_existing_implementations() -> None:
    # Act: the backends with PyMC import it only when they run, so it does not have to be installed.
    implementations = [
        load_backend(method, replace(backend, dependency=None))
        for method in METHOD_REGISTRY
        for backend in method.backends
    ]

    # Assert
    assert implementations
    assert all(callable(implementation) for implementation in implementations)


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
    other_method = replace(method_info, id="statistics.median", catalog_ids=("C0001",))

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
        ("id", None, ValueError, "canonical method identifier"),
        ("catalog_ids", ["C0001"], TypeError, "catalog_ids must be a tuple"),
        ("catalog_ids", ("X0001",), ValueError, "catalog_ids must contain"),
        ("catalog_ids", ("C0001", "C0001"), ValueError, "must not contain duplicates"),
        ("summary", " \t ", ValueError, "summary must be a non-empty string"),
        ("summary", "First line\nSecond line", ValueError, "summary must be a single line"),
        ("default_backend", "other", ValueError, "default_backend must name one"),
        ("default_backend", None, ValueError, "default_backend must name one"),
        ("backends", (), ValueError, "default_backend must name one"),
        ("backends", [], TypeError, "backends must be a tuple"),
        ("backends", ("native",), TypeError, "backends must be a tuple of BackendInfo"),
    ],
)
def test_method_info_rejects_invalid_fields(
    method_info: MethodInfo,
    field: str,
    value: object,
    error: type[Exception],
    message: str,
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        replace(method_info, **{field: value})  # type: ignore[arg-type]


def test_method_info_rejects_duplicate_backend_names(method_info: MethodInfo) -> None:
    # Arrange
    backend = method_info.backends[0]

    # Act & Assert
    with pytest.raises(ValueError, match="duplicate names"):
        replace(method_info, backends=(backend, backend))


@pytest.mark.parametrize(
    ("field", "value", "error", "message"),
    [
        ("name", "NumPy", ValueError, "backend name"),
        ("implementation", "axilentra.statistics.mean", ValueError, "module.path:callable"),
        ("supports_vectorization", 1, TypeError, "supports_vectorization must be a bool"),
        ("supports_vectorization", None, TypeError, "supports_vectorization must be a bool"),
        ("capabilities", None, TypeError, "capabilities must be"),
        ("complexity", "O(n)", TypeError, "complexity must be"),
        ("dependency", "numpy", TypeError, "dependency must be"),
    ],
)
def test_backend_info_rejects_invalid_fields(
    method_info: MethodInfo,
    field: str,
    value: object,
    error: type[Exception],
    message: str,
) -> None:
    # Arrange
    backend = method_info.backends[0]

    # Act & Assert
    with pytest.raises(error, match=message):
        replace(backend, **{field: value})  # type: ignore[arg-type]


def test_backend_info_requires_explicit_vectorization_support(
    capabilities: Capabilities, complexity: Complexity
) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="supports_vectorization"):
        BackendInfo(  # type: ignore[call-arg]
            name="native",
            implementation="axilentra.statistics._mean_native:mean",
            capabilities=capabilities,
            complexity=complexity,
        )


@pytest.mark.parametrize(
    ("field", "value", "error", "message"),
    [
        ("min_dimensions", True, TypeError, "min_dimensions must be an integer"),
        ("min_dimensions", None, TypeError, "min_dimensions must be an integer"),
        ("min_dimensions", -1, ValueError, "min_dimensions must be non-negative"),
        ("max_dimensions", 1.0, TypeError, "max_dimensions must be an integer"),
        ("max_dimensions", 0, ValueError, "must not be smaller than min_dimensions"),
        ("dtypes", "float64", TypeError, "dtypes must be a tuple"),
        ("dtypes", (), ValueError, "dtypes must not be empty"),
        ("dtypes", ("float64", "float64"), ValueError, "dtypes must not contain duplicates"),
        ("parameters", (" ",), ValueError, "each item of parameters"),
        ("devices", (), ValueError, "devices must not be empty"),
        ("streaming", 0, TypeError, "streaming must be a bool"),
        ("domain", "", ValueError, "domain must be a non-empty string"),
    ],
)
def test_capabilities_reject_invalid_fields(
    capabilities: Capabilities,
    field: str,
    value: object,
    error: type[Exception],
    message: str,
) -> None:
    # Act & Assert
    with pytest.raises(error, match=message):
        replace(capabilities, **{field: value})  # type: ignore[arg-type]


def test_capabilities_accept_unlimited_dimensions_and_no_parameters(
    capabilities: Capabilities,
) -> None:
    # Act
    result = replace(capabilities, min_dimensions=0, max_dimensions=None, parameters=())

    # Assert
    assert result.max_dimensions is None
    assert result.parameters == ()


@pytest.mark.parametrize("field", ["time", "auxiliary_space", "variables", "assumptions"])
def test_complexity_rejects_blank_fields(complexity: Complexity, field: str) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=f"{field} must be a non-empty string"):
        replace(complexity, **{field: " "})


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("package", "scikit learn", "package name"),
        ("import_name", "sklearn-base", "import name"),
        ("extra", "Scikit_Learn", "extra name"),
    ],
)
def test_optional_dependency_rejects_invalid_names(field: str, value: str, message: str) -> None:
    # Arrange
    dependency = OptionalDependency("scikit-learn", "sklearn", "scikit-learn")

    # Act & Assert
    with pytest.raises(ValueError, match=message):
        replace(dependency, **{field: value})


def test_registry_resolves_alias_to_canonical_method(
    method_info: MethodInfo, method_alias: MethodAlias
) -> None:
    # Arrange
    registry = MethodRegistry((method_info,), (method_alias,))

    # Act
    method = registry.get("statistics.old_mean")
    alias = registry.get_alias("statistics.old_mean")
    canonical_alias = registry.get_alias("statistics.mean")

    # Assert
    assert method is method_info
    assert alias is method_alias
    assert canonical_alias is None
    assert list(registry) == [method_info]


def test_registry_rejects_alias_that_collides_with_method(
    method_info: MethodInfo, method_alias: MethodAlias
) -> None:
    # Arrange
    other_method = replace(method_info, id="statistics.old_mean", catalog_ids=())

    # Act & Assert
    with pytest.raises(ValueError, match="collides with a canonical identifier"):
        MethodRegistry((method_info, other_method), (method_alias,))


def test_registry_rejects_duplicate_aliases(
    method_info: MethodInfo, method_alias: MethodAlias
) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="Duplicate alias identifier"):
        MethodRegistry((method_info,), (method_alias, method_alias))


@pytest.mark.parametrize("target", ["statistics.unknown", "statistics.old_mean"])
def test_registry_rejects_alias_to_unknown_method_or_other_alias(
    method_info: MethodInfo, method_alias: MethodAlias, target: str
) -> None:
    # Arrange
    other_alias = replace(method_alias, id="statistics.older_mean", target=target)

    # Act & Assert
    with pytest.raises(ValueError, match="Alias target is not a registered method"):
        MethodRegistry((method_info,), (method_alias, other_alias))


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"id": "old"}, "alias identifier"),
        ({"target": "mean"}, "alias target"),
        ({"target": "statistics.old_mean"}, "must not target itself"),
        ({"deprecated_in": "0.2"}, "deprecated_in must use"),
        ({"earliest_removal": "0.04.0"}, "earliest_removal must use"),
        ({"earliest_removal": None}, "earliest_removal must use"),
        ({"earliest_removal": "0.2.0"}, "must be later than deprecated_in"),
        ({"earliest_removal": "0.2.1"}, "release between"),
        ({"deprecated_in": "1.2.0", "earliest_removal": "1.9.0"}, "later major version"),
    ],
)
def test_alias_rejects_invalid_metadata(
    method_alias: MethodAlias, changes: dict[str, str], message: str
) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match=message):
        replace(method_alias, **changes)


@pytest.mark.parametrize(
    ("deprecated_in", "earliest_removal", "version", "released", "expected"),
    [
        ("0.2.0", "0.4.0", "0.4.0", ("0.1.0", "0.2.0", "0.3.0"), True),
        ("0.2.0", "0.4.0", "0.4.0", ("0.2.0", "0.2.1"), True),
        # The intermediate release was never published.
        ("0.2.0", "0.4.0", "0.4.0", ("0.1.0", "0.2.0"), False),
        # The deprecation itself was never published.
        ("0.2.0", "0.4.0", "0.4.0", ("0.1.0", "0.3.0"), False),
        ("0.2.0", "0.4.0", "0.3.1", ("0.2.0", "0.3.0"), False),
        # Versions compare as numbers, not text.
        ("0.9.0", "0.11.0", "0.11.0", ("0.9.0", "0.10.0"), True),
        ("1.3.0", "2.0.0", "2.0.0", ("1.3.0",), True),
        ("1.3.0", "2.0.0", "1.9.0", ("1.3.0", "1.4.0"), False),
        ("1.3.0", "2.0.0", "2.0.0", ("1.2.0",), False),
    ],
)
def test_alias_removal_requires_completed_deprecation_period(
    method_alias: MethodAlias,
    deprecated_in: str,
    earliest_removal: str,
    version: str,
    released: tuple[str, ...],
    expected: bool,
) -> None:
    # Arrange
    alias = replace(method_alias, deprecated_in=deprecated_in, earliest_removal=earliest_removal)

    # Act
    result = alias.can_be_removed_in(version, released)

    # Assert
    assert result is expected


def test_registry_does_not_resolve_retired_method(method_info: MethodInfo) -> None:
    # Arrange
    retired = RetiredMethod("statistics.former_mean", "Arithmetic mean", "statistics.mean")
    registry = MethodRegistry((method_info,), retired=(retired,))

    # Act & Assert
    with pytest.raises(UnknownMethodError, match="no longer available.*use 'statistics.mean'"):
        registry.get("statistics.former_mean")


def test_retired_method_without_successor_does_not_suggest_one() -> None:
    # Arrange
    registry = MethodRegistry(retired=(RetiredMethod("statistics.old", "A former method"),))

    # Act & Assert
    with pytest.raises(UnknownMethodError) as captured:
        registry.get("statistics.old")

    # Assert
    assert str(captured.value) == "Method is no longer available: 'statistics.old'"


@pytest.mark.parametrize("reserved_id", ["statistics.mean", "statistics.old_mean"])
def test_registry_rejects_reuse_of_retired_identifier(
    method_info: MethodInfo, method_alias: MethodAlias, reserved_id: str
) -> None:
    # Arrange
    retired = RetiredMethod(reserved_id, "A former method")

    # Act & Assert
    with pytest.raises(ValueError, match="must not be reused"):
        MethodRegistry((method_info,), (method_alias,), (retired,))


def test_registry_rejects_duplicate_retired_identifiers() -> None:
    # Arrange
    retired = RetiredMethod("statistics.old", "A former method")

    # Act & Assert
    with pytest.raises(ValueError, match="Duplicate retired identifier"):
        MethodRegistry(retired=(retired, retired))


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"id": "old"}, "retired method identifier"),
        ({"former_meaning": ""}, "former_meaning must be"),
        ({"successor": "mean"}, "successor identifier"),
        ({"successor": "statistics.old"}, "must not succeed itself"),
    ],
)
def test_retired_method_rejects_invalid_metadata(changes: dict[str, str], message: str) -> None:
    # Arrange
    retired = RetiredMethod("statistics.old", "A former method")

    # Act & Assert
    with pytest.raises(ValueError, match=message):
        replace(retired, **changes)


@pytest.mark.parametrize("field", ["aliases", "retired"])
def test_registry_rejects_wrong_alias_and_retired_entries(field: str) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match=f"{field} must contain only"):
        MethodRegistry(**{field: (object(),)})  # type: ignore[arg-type]


def test_registry_raises_for_unknown_method(method_info: MethodInfo) -> None:
    # Arrange
    registry = MethodRegistry((method_info,))

    # Act & Assert
    with pytest.raises(UnknownMethodError, match="Unknown method: 'statistics.unknown'"):
        registry.get("statistics.unknown")


def test_registry_raises_for_unknown_catalog_id(method_info: MethodInfo) -> None:
    # Arrange
    registry = MethodRegistry((method_info,))

    # Act & Assert
    with pytest.raises(KeyError):
        registry.get_by_catalog_id("C9999")
