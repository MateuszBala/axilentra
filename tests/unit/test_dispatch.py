"""Tests for backend selection, capability checks and lazy loading.

The backends here are test doubles. They exercise the dispatcher and are not
evidence that a real backend satisfies the backend contract.
"""

import importlib
import sys
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path

import pytest

import axilentra._dispatch
from axilentra._dispatch import resolve_backend, select_backend
from axilentra._registry import MethodInfo, MethodRegistry, OptionalDependency
from axilentra.errors import (
    AxilentraError,
    BackendUnavailableError,
    UnknownBackendError,
    UnknownMethodError,
    UnsupportedCapabilityError,
)

MODULES = {
    "doubles_native": "def run(value):\n    return ('native', value)\n",
    "doubles_external": (
        "import doubles_library\n\ndef run(value):\n    return ('external', value)\n"
    ),
    "doubles_failing": "def run(value):\n    raise RuntimeError('execution failed')\n",
}


@pytest.fixture
def modules(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """Provide importable modules and forget them after the test."""
    for name, source in MODULES.items():
        (tmp_path / f"{name}.py").write_text(source, encoding="utf-8")
    monkeypatch.syspath_prepend(tmp_path)
    yield tmp_path
    for name in [name for name in sys.modules if name.startswith("doubles_")]:
        del sys.modules[name]


@pytest.fixture
def method(modules: Path, monkeypatch: pytest.MonkeyPatch, method_info: MethodInfo) -> MethodInfo:
    """Register a method with a native double and one that needs a library."""
    native, external = method_info.backends
    method = replace(
        method_info,
        backends=(
            # The default is declared last to show that order does not matter.
            replace(
                external,
                implementation="doubles_external:run",
                capabilities=replace(
                    external.capabilities, max_dimensions=None, dtypes=("float64", "float32")
                ),
                dependency=OptionalDependency("doubles-library", "doubles_library", "doubles"),
            ),
            replace(
                native,
                implementation="doubles_native:run",
                capabilities=replace(native.capabilities, parameters=()),
            ),
        ),
    )
    monkeypatch.setattr(axilentra._dispatch, "METHOD_REGISTRY", MethodRegistry((method,)))
    return method


def install_library(modules: Path, source: str = "") -> None:
    (modules / "doubles_library.py").write_text(source, encoding="utf-8")
    # The import system may have cached the directory without this file.
    importlib.invalidate_caches()


@pytest.mark.parametrize("name", [None, "native"])
def test_default_and_explicit_native_backend_run(method: MethodInfo, name: str | None) -> None:
    # Act
    result = resolve_backend(method.id, name)(1)

    # Assert
    assert result == ("native", 1)


def test_explicit_backend_runs_when_dependency_is_installed(
    method: MethodInfo, modules: Path
) -> None:
    # Arrange
    install_library(modules)

    # Act
    result = resolve_backend(method.id, "external")(1)

    # Assert
    assert result == ("external", 1)


def test_default_backend_does_not_import_other_backends(method: MethodInfo, modules: Path) -> None:
    # Arrange
    install_library(modules)

    # Act
    resolve_backend(method.id)

    # Assert
    assert "doubles_native" in sys.modules
    assert "doubles_external" not in sys.modules
    assert "doubles_library" not in sys.modules


def test_unknown_method_raises(method: MethodInfo) -> None:
    # Act & Assert
    with pytest.raises(UnknownMethodError):
        resolve_backend("statistics.unknown")


@pytest.mark.parametrize("name", ["scipy", "Native", ""])
def test_unknown_backend_lists_available_backends(method: MethodInfo, name: str) -> None:
    # Act & Assert
    with pytest.raises(UnknownBackendError) as captured:
        resolve_backend(method.id, name)

    # Assert
    assert isinstance(captured.value, AxilentraError)
    assert isinstance(captured.value, ValueError)
    assert str(captured.value) == (
        f"Unknown backend {name!r} for method 'statistics.mean'; "
        "available backends: 'external', 'native'"
    )


def test_backend_name_must_be_a_string(method: MethodInfo) -> None:
    # Act & Assert
    with pytest.raises(TypeError, match="backend must be a string or None"):
        select_backend(method, 1)  # type: ignore[arg-type]


def test_missing_dependency_explains_installation_without_fallback(method: MethodInfo) -> None:
    # Act & Assert
    with pytest.raises(BackendUnavailableError) as captured:
        resolve_backend(method.id, "external")

    # Assert
    message = str(captured.value)
    for expected in (
        "'external'",
        "'statistics.mean'",
        "'doubles-library'",
        'python -m pip install "axilentra[doubles]"',
    ):
        assert expected in message
    assert isinstance(captured.value.__cause__, ModuleNotFoundError)
    assert captured.value.__cause__.name == "doubles_library"
    assert "doubles_native" not in sys.modules


def test_missing_default_backend_does_not_fall_back(
    method: MethodInfo, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    registry = MethodRegistry((replace(method, default_backend="external"),))
    monkeypatch.setattr(axilentra._dispatch, "METHOD_REGISTRY", registry)

    # Act & Assert
    with pytest.raises(BackendUnavailableError):
        resolve_backend(method.id)


def test_missing_parent_of_nested_dependency_is_reported(
    method: MethodInfo, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    external, native = method.backends
    nested = replace(
        external, dependency=OptionalDependency("doubles", "doubles_parent.child", "doubles")
    )
    registry = MethodRegistry((replace(method, backends=(nested, native)),))
    monkeypatch.setattr(axilentra._dispatch, "METHOD_REGISTRY", registry)

    # Act & Assert
    with pytest.raises(BackendUnavailableError):
        resolve_backend(method.id, "external")


@pytest.mark.parametrize(
    ("source", "error", "message"),
    [
        ("import doubles_inner", ModuleNotFoundError, "doubles_inner"),
        ("import doubles", ModuleNotFoundError, "No module named 'doubles'"),
        ("raise ModuleNotFoundError('unnamed')", ModuleNotFoundError, "unnamed"),
        ("raise ImportError('binary is broken')", ImportError, "binary is broken"),
        ("raise RuntimeError('initialization failed')", RuntimeError, "initialization failed"),
    ],
)
def test_failure_inside_installed_dependency_is_not_reported_as_missing(
    method: MethodInfo, modules: Path, source: str, error: type[Exception], message: str
) -> None:
    # Arrange
    install_library(modules, source)

    # Act & Assert
    with pytest.raises(error, match=message) as captured:
        resolve_backend(method.id, "external")

    # Assert
    assert type(captured.value) is error


def test_execution_error_propagates_without_fallback(
    method: MethodInfo, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    external, native = method.backends
    failing = replace(external, implementation="doubles_failing:run", dependency=None)
    registry = MethodRegistry((replace(method, backends=(failing, native)),))
    monkeypatch.setattr(axilentra._dispatch, "METHOD_REGISTRY", registry)
    run = resolve_backend(method.id, "external")

    # Act & Assert
    with pytest.raises(RuntimeError, match="execution failed"):
        run(1)


@pytest.mark.parametrize(
    ("dimensions", "dtype", "parameters", "expected"),
    [
        (0, None, (), "input with 0 dimension(s), only 1"),
        (
            2,
            None,
            (),
            "input with 2 dimension(s), only 1; backends that support this call: 'external'",
        ),
        (1, "complex128", (), "input of type 'complex128'"),
        (1, "float32", (), "input of type 'float32'; backends that support this call: 'external'"),
        (
            1,
            "float64",
            ("axis",),
            "parameter 'axis'; backends that support this call: 'external'",
        ),
        (1, "float64", ("weights",), "parameter 'weights'"),
    ],
)
def test_unsupported_request_names_reason_and_alternatives(
    method: MethodInfo,
    dimensions: int,
    dtype: str | None,
    parameters: tuple[str, ...],
    expected: str,
) -> None:
    # Act & Assert
    with pytest.raises(UnsupportedCapabilityError) as captured:
        resolve_backend(method.id, dimensions=dimensions, dtype=dtype, parameters=parameters)

    # Assert
    assert isinstance(captured.value, AxilentraError)
    assert isinstance(captured.value, ValueError)
    assert str(captured.value) == (
        f"Backend 'native' of method 'statistics.mean' does not support {expected}"
    )


def test_supported_request_passes_capability_check(method: MethodInfo, modules: Path) -> None:
    # Arrange
    install_library(modules)

    # Act
    run = resolve_backend(
        method.id, "external", dimensions=5, dtype="float32", parameters=("axis",)
    )

    # Assert
    assert run(1) == ("external", 1)


def test_capabilities_are_checked_before_dependency_is_imported(method: MethodInfo) -> None:
    # Act & Assert: the library is missing, but the unsupported input is reported.
    with pytest.raises(UnsupportedCapabilityError):
        resolve_backend(method.id, "external", dimensions=0)
