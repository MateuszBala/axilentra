"""Tests of the mandatory parts of docstrings in the package."""

import ast
from collections.abc import Iterator
from pathlib import Path

import pytest

PACKAGE = Path(__file__).resolve().parents[2] / "src" / "axilentra"


def functions() -> Iterator[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]]:
    """Yield every function of the package with its location."""
    for path in sorted(PACKAGE.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            # Overloads only state types; the implementation has the docstring.
            if "overload" not in map(ast.unparse, node.decorator_list):
                yield f"{path.relative_to(PACKAGE)}:{node.name}", node


@pytest.mark.parametrize(("location", "function"), [pytest.param(*f, id=f[0]) for f in functions()])
def test_function_describes_itself_and_its_parameters(
    location: str, function: ast.FunctionDef | ast.AsyncFunctionDef
) -> None:
    """Every function has a docstring, with a section for its parameters."""
    # Arrange: collect the parameters that a caller passes.
    arguments = function.args
    names = {a.arg for a in (*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs)}

    # Act: read the docstring.
    text = ast.get_docstring(function)

    # Assert: the mandatory parts exist.
    assert text, f"{location} has no docstring"
    if names - {"self", "cls"}:
        assert "\nParameters\n----------\n" in text, f"{location} does not describe its parameters"
