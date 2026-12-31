"""Checks that the API pages list all public names."""

import re
from pathlib import Path

import pytest

from axilentra import array_tools, probability, results, statistics

API = Path(__file__).resolve().parents[2] / "docs/api"


@pytest.mark.parametrize(
    ("page", "names"),
    [
        ("array_tools", array_tools.__all__),
        ("probability", probability.__all__),
        ("statistics", statistics.__all__),
    ],
)
def test_page_lists_all_public_names(page: str, names: list[str]) -> None:
    # Act
    text = (API / f"{page}.md").read_text(encoding="utf-8")
    listed = re.findall(rf"^\.\. auto\w+:: axilentra\.{page}\.(\w+)$", text, re.MULTILINE)

    # Assert
    assert sorted(listed) == sorted(names)


def test_pages_list_all_result_types() -> None:
    # Arrange
    types = [
        name for name, value in vars(results).items() if hasattr(value, "__dataclass_fields__")
    ]

    # Act
    text = "".join(page.read_text(encoding="utf-8") for page in sorted(API.glob("*.md")))

    # Assert
    assert [name for name in types if f"axilentra.results.{name}\n" not in text] == []
