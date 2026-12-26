"""Verify bibliography integration using the real Sphinx configuration."""

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.skipif(
    any(
        importlib.util.find_spec(module) is None
        for module in ("sphinx", "myst_parser", "sphinxcontrib.bibtex", "sphinx_rtd_theme")
    ),
    reason="documentation dependencies are not installed",
)


@pytest.mark.parametrize("key, succeeds", [("testsource", True), ("missing-source", False)])
def test_sphinx_resolves_bibliography_and_rejects_unknown_key(
    tmp_path: Path, key: str, succeeds: bool
) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "conf.py").write_text(
        (ROOT / "docs/conf.py").read_text() + "\nintersphinx_mapping = {}\n"
    )
    shutil.copytree(ROOT / "docs/_static", docs / "_static")
    shutil.copytree(ROOT / "assets/branding", tmp_path / "assets/branding")
    (docs / "theory").mkdir()
    original = (ROOT / "docs/theory/theory.bib").read_text()
    (docs / "theory/theory.bib").write_text(
        original
        + "\n@book{testsource, author={Example Author}, title={Example Title}, "
        + "publisher={Example Publisher}, year={2020}}\n"
    )
    (docs / "index.md").write_text(
        f"# Bibliography test\n\nCitation: {{cite}}`{key}`.\n\n```{{bibliography}}\n```\n"
    )
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-b",
            "html",
            "-W",
            "--keep-going",
            str(docs),
            str(tmp_path / "html"),
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    output = result.stdout + result.stderr
    if succeeds:
        assert result.returncode == 0, output
        html = (tmp_path / "html/index.html").read_text()
        assert "Example Title" in html
        assert "Example Author" in html or "Author" in html
    else:
        assert result.returncode != 0
        assert key in output
