"""Checks that every method has a theory page whose examples run."""

import re
from pathlib import Path

import pytest

from axilentra.registry import list_methods

THEORY = Path(__file__).resolve().parents[2] / "docs/theory"
PAGES = {
    page.relative_to(THEORY).as_posix(): page.read_text(encoding="utf-8")
    for page in sorted(THEORY.glob("*/*.md"))
}


@pytest.mark.parametrize("method", list_methods(), ids=lambda method: method.id)
def test_method_has_one_theory_page_that_names_its_identifiers(method) -> None:
    # Act
    pages = [text for text in PAGES.values() if f"`{method.id}`" in text]

    # Assert
    assert len(pages) == 1
    assert all(catalog_id in pages[0] for catalog_id in method.catalog_ids)


@pytest.mark.parametrize("page", PAGES)
def test_theory_page_ends_with_references(page: str) -> None:
    # Act
    headings = re.findall(r"^## (.+)$", PAGES[page], re.MULTILINE)

    # Assert
    assert headings[-1] == "References and Further Reading"


@pytest.mark.parametrize("page", PAGES)
def test_theory_page_examples_print_the_documented_output(
    page: str, capsys: pytest.CaptureFixture[str]
) -> None:
    # Arrange
    examples = re.findall(r"^```python\n(.*?)^```$", PAGES[page], re.MULTILINE | re.DOTALL)
    outputs = re.findall(r"^```text\n(.*?)^```$", PAGES[page], re.MULTILINE | re.DOTALL)
    namespace: dict[str, object] = {}

    # Act
    for example in examples:
        exec(compile(example, page, "exec"), namespace)

    # Assert
    assert examples
    assert capsys.readouterr().out == "".join(outputs)
