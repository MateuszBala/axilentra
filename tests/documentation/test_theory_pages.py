"""Checks that every method has a theory page, and that the examples of pages and guides run."""

import re
from importlib.util import find_spec
from pathlib import Path

import pytest

from axilentra.registry import list_methods

THEORY = Path(__file__).resolve().parents[2] / "docs/theory"
PAGES = {
    page.relative_to(THEORY).as_posix(): page.read_text(encoding="utf-8")
    for page in sorted(THEORY.glob("*/*.md"))
}
GUIDES = [page for page in PAGES if page.startswith("guides/")]
METHOD_PAGES = [page for page in PAGES if page not in GUIDES]
PYMC_METHODS = [
    method.id.split(".")[1] for method in list_methods() if method.default_backend == "pymc"
]
# Their examples run with the other tests of these methods, see `make test-pymc`.
PYMC_PAGES = [
    page
    for page in PAGES
    if re.search(rf"^(import pymc|from .* import .*({'|'.join(PYMC_METHODS)}))", PAGES[page], re.M)
]
NUMBER = re.compile(r"-?\d+(?:\.\d+)?")

SUBSECTIONS = [
    "Problem statement",
    "Mathematical setup",
    "Step-by-step mathematical solution",
    "Reproduction with Python and Axilentra",
    "Results and example visualizations",
]


@pytest.mark.parametrize("method", list_methods(), ids=lambda method: method.id)
def test_method_has_one_theory_page_that_names_its_identifiers(method) -> None:
    # Act
    pages = [PAGES[page] for page in METHOD_PAGES if f"`{method.id}`" in PAGES[page]]

    # Assert
    assert len(pages) == 1
    assert all(catalog_id in pages[0] for catalog_id in method.catalog_ids)


@pytest.mark.parametrize("page", METHOD_PAGES)
def test_theory_page_ends_with_tutorials_and_references(page: str) -> None:
    # Act
    headings = re.findall(r"^## (.+)$", PAGES[page], re.MULTILINE)

    # Assert
    assert headings[-2:] == ["Tutorials", "References and Further Reading"]


@pytest.mark.parametrize("page", METHOD_PAGES)
def test_theory_page_has_a_simple_and_an_advanced_example(page: str) -> None:
    # Act
    sections = re.split(r"^## ", PAGES[page], flags=re.MULTILINE)
    simple = [text for text in sections if text.startswith("Worked practical example\n")]
    advanced = [text for text in sections if text.startswith("Advanced example: ")]

    # Assert
    assert len(simple) == 1
    assert len(advanced) >= 1
    for example in simple + advanced:
        assert re.findall(r"^### (.+)$", example, re.MULTILINE) == SUBSECTIONS
        assert "```{figure}" in example.split(f"### {SUBSECTIONS[-1]}\n")[1]
    for example in advanced:
        data = example.split("#### The data\n")
        assert len(data) == 2
        assert "```{figure}" in data[1].split("\n#### ")[0]


def test_every_page_is_in_the_table_of_contents() -> None:
    # Act
    contents = (THEORY / "theory.md").read_text(encoding="utf-8")
    listed = re.findall(r"^(\w+/\w+\.md)$", contents, re.MULTILINE)

    # Assert
    assert sorted(listed) == sorted(PAGES)


@pytest.mark.parametrize("guide", GUIDES)
def test_guide_has_numbered_chapters_with_exercises(guide: str) -> None:
    # Act
    sections = re.split(r"^## ", PAGES[guide], flags=re.MULTILINE)[1:]
    chapters = [section for section in sections if re.match(r"\d+\. ", section)]

    # Assert
    assert [int(chapter.split(".")[0]) for chapter in chapters] == [*range(1, len(chapters) + 1)]
    for chapter in chapters:
        headings = re.findall(r"^### (.+)$", chapter, re.MULTILINE)
        assert headings[-2:] == ["Exercises", "Solutions"], chapter.splitlines()[0]
    assert sections[-1].startswith("References and Further Reading\n")


@pytest.mark.parametrize("guide", GUIDES)
def test_guide_and_theory_pages_link_each_other(guide: str) -> None:
    # Act
    from_guide = {f"{page}.md" for page in re.findall(r"\(\.\./(\w+/\w+)\.md", PAGES[guide])}
    to_guide = {page for page in METHOD_PAGES if f"../{guide}" in PAGES[page]}

    # Assert
    assert to_guide
    assert to_guide <= from_guide


def _run_examples(page: str) -> str:
    """Run all examples of a page one after the other, and return the documented output."""
    examples = re.findall(r"^```python\n(.*?)^```$", PAGES[page], re.MULTILINE | re.DOTALL)
    outputs = re.findall(r"^```text\n(.*?)^```$", PAGES[page], re.MULTILINE | re.DOTALL)
    namespace: dict[str, object] = {}
    for example in examples:
        exec(compile(example, page, "exec"), namespace)
    assert examples
    return "".join(outputs)


@pytest.mark.parametrize("page", [page for page in PAGES if page not in PYMC_PAGES])
def test_theory_page_examples_print_the_documented_output(
    page: str, capsys: pytest.CaptureFixture[str]
) -> None:
    # Act
    expected = _run_examples(page)

    # Assert
    assert capsys.readouterr().out == expected


@pytest.mark.skipif(find_spec("pymc") is None, reason="PyMC has an environment of its own")
@pytest.mark.parametrize("page", PYMC_PAGES)
def test_examples_with_pymc_print_nearly_the_documented_output(
    page: str, capsys: pytest.CaptureFixture[str]
) -> None:
    # Act
    expected = _run_examples(page)
    found = capsys.readouterr().out

    # Assert: another processor or version of PyMC gives slightly different random draws.
    assert NUMBER.sub("#", found) == NUMBER.sub("#", expected)
    numbers = [float(number) for number in NUMBER.findall(expected)]
    assert [float(number) for number in NUMBER.findall(found)] == pytest.approx(
        numbers, rel=0.1, abs=0.05
    )
