"""Contract tests for the public registry interface."""

import importlib
import inspect
import subprocess
import sys
import warnings
from dataclasses import FrozenInstanceError, replace

import pytest

import axilentra.registry
from axilentra._registry import MethodAlias, MethodInfo, MethodRegistry
from axilentra.errors import AxilentraError, UnknownMethodError
from axilentra.registry import get_method, list_methods


@pytest.fixture
def populated_registry(
    monkeypatch: pytest.MonkeyPatch, method_info: MethodInfo, method_alias: MethodAlias
) -> MethodRegistry:
    """Replace the product registry with fictitious methods, declared out of order."""
    other_method = replace(method_info, id="signal.filter", catalog_ids=())
    registry = MethodRegistry((method_info, other_method), (method_alias,))
    monkeypatch.setattr(axilentra.registry, "METHOD_REGISTRY", registry)
    return registry


def test_empty_registry_lists_no_methods(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    monkeypatch.setattr(axilentra.registry, "METHOD_REGISTRY", MethodRegistry())

    # Act
    methods = list_methods()

    # Assert
    assert methods == ()


@pytest.mark.usefixtures("populated_registry")
def test_methods_are_listed_by_identifier_without_aliases() -> None:
    # Act
    identifiers = [method.id for method in list_methods()]

    # Assert
    assert identifiers == ["signal.filter", "statistics.mean"]


@pytest.mark.usefixtures("populated_registry")
def test_canonical_lookup_returns_metadata_without_warning(method_info: MethodInfo) -> None:
    # Act
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        method = get_method("statistics.mean")

    # Assert
    assert method == method_info


@pytest.mark.usefixtures("populated_registry")
def test_alias_lookup_warns_the_caller_and_returns_canonical_method() -> None:
    # Act
    with pytest.warns(DeprecationWarning) as captured:
        method = get_method("statistics.old_mean")

    # Assert
    assert method.id == "statistics.mean"
    assert len(captured) == 1
    assert captured[0].filename == __file__
    message = str(captured[0].message)
    for expected in ("statistics.old_mean", "'statistics.mean'", "0.2.0", "0.4.0"):
        assert expected in message


@pytest.mark.usefixtures("populated_registry")
@pytest.mark.parametrize(
    "method_id", ["statistics.unknown", "Statistics.Mean", " statistics.mean", "C0001", ""]
)
def test_unknown_method_raises_documented_error(method_id: str) -> None:
    # Act & Assert
    with pytest.raises(UnknownMethodError) as captured:
        get_method(method_id)

    # Assert
    assert isinstance(captured.value, AxilentraError)
    assert isinstance(captured.value, LookupError)
    assert str(captured.value) == f"Unknown method: {method_id!r}"


@pytest.mark.parametrize("method_id", [None, 1, ["statistics.mean"]])
def test_non_string_identifier_raises_type_error(method_id: object) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="method_id must be a string"):
        get_method(method_id)  # type: ignore[arg-type]


@pytest.mark.usefixtures("populated_registry")
def test_returned_metadata_is_read_only() -> None:
    # Arrange
    method = get_method("statistics.mean")

    # Act & Assert
    with pytest.raises(FrozenInstanceError):
        method.default_backend = "external"  # type: ignore[misc]


def test_registry_access_imports_no_optional_dependency() -> None:
    # Arrange
    script = (
        "import sys\n"
        "before = set(sys.modules)\n"
        "from axilentra.registry import list_methods\n"
        "list_methods()\n"
        "roots = {name.partition('.')[0] for name in set(sys.modules) - before}\n"
        "print(sorted(roots - set(sys.stdlib_module_names) - {'axilentra', 'numpy'}))\n"
    )

    # Act
    result = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True, check=True
    )

    # Assert
    assert result.stdout.strip() == "[]"


@pytest.mark.parametrize("method", list_methods(), ids=lambda method: method.id)
def test_records_name_the_options_of_the_functions(method: MethodInfo) -> None:
    # Arrange
    module, name = f"axilentra.{method.id}".rsplit(".", 1)
    parameters = inspect.signature(getattr(importlib.import_module(module), name)).parameters
    options = {key for key, value in parameters.items() if value.default is not value.empty}

    # Act
    declared = {key for info in method.backends for key in info.capabilities.parameters}

    # Assert
    assert declared == options - {"backend"}
