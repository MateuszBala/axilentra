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

# Pages written before an advanced example was required. Remove a page when it gets one, and
# do not add any: see section 4.9 of docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md.
WITHOUT_ADVANCED_EXAMPLE = {
    f"statistics/{name}.md"
    for name in (
        "arithmetic_mean",
        "correlation_matrix",
        "covariance_matrix",
        "cumulant",
        "distance_correlation",
        "distance_correlation_matrix",
        "energy_distance",
        "expectile",
        "interquartile_range",
        "kernel_density",
        "median_absolute_deviation",
        "principal_component_analysis",
        "quantile",
        "quantile_regression",
        "singular_value_decomposition",
        "zscore",
    )
}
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
def test_theory_page_has_a_simple_and_an_advanced_example(page: str) -> None:
    # Act
    sections = re.split(r"^## ", PAGES[page], flags=re.MULTILINE)
    simple = [text for text in sections if text.startswith("Worked practical example\n")]
    advanced = [text for text in sections if text.startswith("Advanced example: ")]

    # Assert
    assert len(simple) == 1
    assert bool(advanced) == (page not in WITHOUT_ADVANCED_EXAMPLE)
    for example in simple + advanced:
        assert re.findall(r"^### (.+)$", example, re.MULTILINE) == SUBSECTIONS
        assert "```{figure}" in example.split(f"### {SUBSECTIONS[-1]}\n")[1]
    for example in advanced:
        data = example.split("#### The data\n")
        assert len(data) == 2
        assert "```{figure}" in data[1].split("\n#### ")[0]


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
