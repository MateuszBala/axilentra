"""Tests for tutorial output directories."""

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

HELPER = Path(__file__).resolve().parents[2] / "tutorials/notebooks/notebooks/tools/paths.py"


@pytest.fixture
def paths(tmp_path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location("tutorial_paths", HELPER)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.TEMPORARY_DIR = tmp_path / ".tmp"
    return module


@pytest.mark.parametrize("name", ["tutorial-01-example", "tutorial-01-example.ipynb"])
def test_output_directory_is_created_and_reused(paths: ModuleType, name: str) -> None:
    result = paths.output_dir(name)
    assert result == paths.TEMPORARY_DIR / "tutorial-01-example"
    assert result.is_dir()
    assert paths.output_dir(name) == result


@pytest.mark.parametrize(
    "name",
    ["", ".", "..", "tutorial-", "template.ipynb", "../tutorial-01", "tutorial-01/escape"],
)
def test_invalid_names_are_rejected(paths: ModuleType, name: str) -> None:
    with pytest.raises(ValueError, match="Invalid tutorial name"):
        paths.output_dir(name)
    assert not paths.TEMPORARY_DIR.exists()


def test_symlink_to_outside_directory_is_rejected(paths: ModuleType, tmp_path: Path) -> None:
    paths.TEMPORARY_DIR.mkdir()
    (paths.TEMPORARY_DIR / "tutorial-01").symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(ValueError, match="outside temporary directory"):
        paths.output_dir("tutorial-01")
