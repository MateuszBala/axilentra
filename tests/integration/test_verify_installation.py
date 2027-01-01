"""Tests that the installation checks detect defects of a distribution."""

import importlib.util
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from types import ModuleType

import pytest

from axilentra.registry import BackendInfo, OptionalDependency, get_method

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/verify_installation.py"


@pytest.fixture
def script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("verify_installation", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _register(script: ModuleType, monkeypatch: pytest.MonkeyPatch, *backends: BackendInfo) -> None:
    method = replace(
        get_method("statistics.mean"), backends=backends, default_backend=backends[0].name
    )
    monkeypatch.setattr(script, "list_methods", lambda: (method,))


def _backend(name: str) -> BackendInfo:
    return next(b for b in get_method("statistics.mean").backends if b.name == name)


@pytest.fixture
def example_library(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    (tmp_path / "example_library.py").touch()
    monkeypatch.syspath_prepend(tmp_path)
    yield
    sys.modules.pop("example_library", None)


def _external_backend() -> BackendInfo:
    dependency = OptionalDependency("example-library", "example_library", "example")
    return replace(_backend("numpy"), name="external", dependency=dependency)


def test_list_extras_prints_the_extras_of_the_package() -> None:
    # Act
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--list-extras"], capture_output=True, text=True, check=True
    )

    # Assert
    assert result.stdout == "picard\npymc\npyvinecopulib\nscikit-learn\nscipy\n"


def test_list_extras_reads_the_registry(
    script: ModuleType, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Arrange
    _register(script, monkeypatch, _backend("native"), _external_backend())
    monkeypatch.setattr(sys, "argv", ["verify_installation.py", "--list-extras"])

    # Act
    script.main()

    # Assert
    assert capsys.readouterr().out == "example\n"


def test_check_package_rejects_another_version(script: ModuleType) -> None:
    # Act / Assert
    with pytest.raises(SystemExit, match="distribution version"):
        script.check_package("99.0.0")


def test_check_backends_rejects_an_eager_import(
    script: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    _register(script, monkeypatch, _backend("native"), _external_backend())
    monkeypatch.setitem(sys.modules, "example_library", ModuleType("example_library"))

    # Act / Assert
    with pytest.raises(SystemExit, match="imported \\['example_library'\\]"):
        script.check_backends(set())


@pytest.mark.usefixtures("example_library")
def test_check_backends_rejects_a_dependency_in_the_base_installation(
    script: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    _register(script, monkeypatch, _external_backend())

    # Act / Assert
    with pytest.raises(SystemExit, match="loaded without the extra 'example'"):
        script.check_backends(set())


def test_check_backends_rejects_an_implementation_that_is_not_callable(
    script: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    broken = replace(_backend("native"), implementation="axilentra.statistics._mean_native:__doc__")
    _register(script, monkeypatch, broken)

    # Act / Assert
    with pytest.raises(SystemExit, match="is not callable"):
        script.check_backends(set())


@pytest.mark.usefixtures("example_library")
def test_check_backends_rejects_a_missing_implementation(
    script: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    broken = replace(_external_backend(), implementation="axilentra.statistics._absent:mean")
    _register(script, monkeypatch, broken)

    # Act / Assert
    with pytest.raises(ModuleNotFoundError, match="_absent"):
        script.check_backends({"example"})


@pytest.mark.parametrize("arguments", [[], ["zip"], ["wheel", "sdist"]])
def test_check_distribution_rejects_invalid_arguments(arguments: list[str]) -> None:
    # Act
    result = subprocess.run(
        ["bash", str(ROOT / "scripts/check_distribution.sh"), *arguments],
        capture_output=True,
        text=True,
    )

    # Assert
    assert result.returncode == 2
    assert "Usage:" in result.stderr
