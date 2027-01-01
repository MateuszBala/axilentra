"""Checks the folders, names, and index of the notebook tutorials."""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
NOTEBOOKS = ROOT / "tutorials/notebooks/notebooks"
PAGES = ROOT / "docs/tutorials"
THEORY = ROOT / "docs/theory"


def find_tutorials(variant: str) -> set[str]:
    return {path.stem for path in (NOTEBOOKS / variant).glob("*.ipynb")}


def test_every_tutorial_has_a_simple_and_an_advanced_variant() -> None:
    # Act
    simple = find_tutorials("simple")
    advanced = {name.removesuffix("-advanced") for name in find_tutorials("advanced")}

    # Assert
    assert simple
    assert advanced == simple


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


def test_every_tutorial_has_a_page_in_the_documentation_and_its_index() -> None:
    # Arrange
    index = (PAGES / "tutorials.md").read_text(encoding="utf-8")

    # Act
    pages = {path.stem for path in PAGES.glob("*.md")} - {"tutorials"}

    # Assert
    assert pages == find_tutorials("simple")
    assert set(re.findall(r"^\| .+? \| \[.+?\]\((.+?)\.md\)", index, re.MULTILINE)) == pages


@pytest.mark.parametrize("name", sorted(find_tutorials("simple")))
def test_tutorial_page_links_both_notebooks_by_their_title(name: str) -> None:
    # Arrange
    text = (PAGES / f"{name}.md").read_text(encoding="utf-8")

    # Act
    links = re.findall(
        r"^\*\*Notebook:\*\* \[(.+)\]\(.+/notebooks/notebooks/(.+)\)$", text, re.MULTILINE
    )

    # Assert
    assert [path for _, path in links] == [
        f"simple/{name}.ipynb",
        f"advanced/{name}-advanced.ipynb",
    ]
    for title, path in links:
        cells = json.loads((NOTEBOOKS / path).read_text(encoding="utf-8"))["cells"]
        assert "".join(cells[0]["source"]).startswith(f"# {title}\n")


def test_tutorial_and_theory_pages_link_each_other() -> None:
    # Arrange
    methods = {
        path.relative_to(THEORY).with_suffix("").as_posix()
        for path in THEORY.glob("*/*.md")
        if path.parent.name != "guides"
    }

    # Act
    from_tutorials = {
        (path.stem, method)
        for path in PAGES.glob("tutorial-*.md")
        for method in re.findall(r"\(\.\./theory/(\w+/\w+)\.md\)", path.read_text(encoding="utf-8"))
    }
    from_theory = {
        (tutorial, method)
        for method in methods
        for tutorial in re.findall(
            r"\(\.\./\.\./tutorials/(.+?)\.md\)",
            (THEORY / f"{method}.md").read_text(encoding="utf-8"),
        )
    }

    # Assert
    assert from_tutorials == from_theory
    assert {method for _, method in from_theory} == methods
