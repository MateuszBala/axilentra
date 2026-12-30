"""Checks the folders, names, and index of the notebook tutorials."""

import re
from pathlib import Path

import pytest

NOTEBOOKS = Path(__file__).resolve().parents[2] / "tutorials/notebooks/notebooks"
# Tutorials written before an advanced variant was required. Remove a number when it gets one,
# and do not add any: see docs/TUTORIALS_CONVENTIONS.md.
WITHOUT_ADVANCED_VARIANT = {f"{number:02}" for number in range(1, 9)}


def find_tutorials(variant: str) -> set[str]:
    return {path.stem for path in (NOTEBOOKS / variant).glob("*.ipynb")}


def test_every_tutorial_has_a_simple_and_an_advanced_variant() -> None:
    # Act
    simple = find_tutorials("simple")
    advanced = {name.removesuffix("-advanced") for name in find_tutorials("advanced")}
    missing = {name.split("-")[1] for name in simple - advanced}

    # Assert
    assert simple
    assert advanced <= simple
    assert missing == WITHOUT_ADVANCED_VARIANT


@pytest.mark.parametrize(
    ("variant", "pattern"),
    [
        ("simple", r"tutorial-\d{2}-[a-z0-9-]+(?<!-advanced)"),
        ("advanced", r"tutorial-\d{2}-[a-z0-9-]+-advanced"),
    ],
)
def test_tutorial_names_follow_the_conventions(variant: str, pattern: str) -> None:
    assert all(re.fullmatch(pattern, name) for name in find_tutorials(variant))


def test_notebooks_are_in_a_variant_folder_and_in_the_index() -> None:
    # Arrange
    index = (NOTEBOOKS / "README.md").read_text(encoding="utf-8")

    # Act
    linked = re.findall(r"^\| \[.+?\]\((.+?)\.ipynb\)", index, re.MULTILINE)

    # Assert
    assert [path.name for path in NOTEBOOKS.glob("*.ipynb")] == ["template.ipynb"]
    assert sorted(linked) == sorted(
        f"{variant}/{name}"
        for variant in ("simple", "advanced")
        for name in find_tutorials(variant)
    )
