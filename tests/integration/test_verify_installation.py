"""Tests that the installation checks detect defects of a distribution."""

import importlib.util
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from types import ModuleType

import pytest

from axilentra.registry import BackendInfo, get_method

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


def test_list_extras_reads_the_registry() -> None:
    # Act
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--list-extras"], capture_output=True, text=True, check=True
    )

    # Assert
    assert result.stdout.split() == ["numpy"]


def test_check_package_rejects_another_version(script: ModuleType) -> None:
    # Act / Assert
    with pytest.raises(SystemExit, match="distribution version"):
        script.check_package("99.0.0")


def test_check_backends_rejects_an_eager_import(
    script: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    _register(script, monkeypatch, _backend("native"), _backend("numpy"))
    monkeypatch.setitem(sys.modules, "numpy", ModuleType("numpy"))

    # Act / Assert
    with pytest.raises(SystemExit, match="imported \\['numpy'\\]"):
        script.check_backends(set())


def test_check_backends_rejects_a_dependency_in_the_base_installation(
    script: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    _register(script, monkeypatch, _backend("numpy"))

    # Act / Assert
    with pytest.raises(SystemExit, match="loaded without the extra 'numpy'"):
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


def test_check_backends_rejects_a_missing_implementation(
    script: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    broken = replace(_backend("numpy"), implementation="axilentra.statistics._absent:mean")
    _register(script, monkeypatch, broken)

    # Act / Assert
    with pytest.raises(ModuleNotFoundError, match="_absent"):
        script.check_backends({"numpy"})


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
