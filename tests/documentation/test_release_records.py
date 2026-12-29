"""Checks that the project plans record the release of the current version.

The version changes only in a release commit, so these tests fail if that commit
does not update the roadmap and the milestones.
"""

import re
from pathlib import Path

import pytest

import axilentra

ROOT = Path(__file__).resolve().parents[2]


def find_problems(version: str, changelog: str, roadmap: str, milestones: str) -> list[str]:
    """Describe where the documents do not record the release of a version."""
    released = re.search(
        rf"^## \[{re.escape(version)}\] - (\d{{4}}-\d{{2}}-\d{{2}})$", changelog, re.MULTILINE
    )
    if released is None:
        return [f"The changelog has no dated entry for {version}"]
    problems = []
    header = f"{version} (released, {released[1]})"
    if f"\n- [{header}](#" not in roadmap:
        problems.append(f"The roadmap table of contents has no entry {header!r}")
    if f"\n## {header}\n" not in roadmap:
        problems.append(f"The roadmap has no section {header!r}")
    else:
        section = roadmap.split(f"\n## {header}\n", 1)[1].split("\n## ", 1)[0]
        if "- [ ]" in section:
            problems.append(f"The roadmap section {header!r} has open items")

    rows = re.findall(
        rf"^\| (M\d+) — [^|]+ \| {re.escape(version)} \| ([^|]+) \| ([^|]+) \|$",
        milestones,
        re.MULTILINE,
    )
    for milestone, status, completed in rows:
        section = milestones.split(f"\n## {milestone} — ", 1)[1].split("\n## ", 1)[0]
        if f"**Status:** {status}" not in section or f"**Completed:** {completed}" not in section:
            problems.append(f"The table and the section of {milestone} differ")
        if status not in ("completed", "in progress"):
            problems.append(f"{milestone} targets {version} but is {status!r}")
        if status == "completed" and ("- [ ]" in section or completed == "—"):
            problems.append(f"{milestone} is completed but has open items or no date")
    return problems


def test_current_version_is_recorded() -> None:
    # Arrange
    names = ("CHANGELOG.md", "docs/ROADMAP.md", "docs/MILESTONES.md")
    documents = [(ROOT / name).read_text(encoding="utf-8") for name in names]

    # Act
    problems = find_problems(axilentra.__version__, *documents)

    # Assert
    assert problems == []


CHANGELOG = "\n## [1.2.0] - 2030-01-02\n"
ROADMAP = """
- [1.2.0 (released, 2030-01-02)](#120-released-2030-01-02)

## 1.2.0 (released, 2030-01-02)

- [x] Done.

## 1.3.0 (planned, —)

- [ ] Later.
"""
MILESTONES = """
| M01 — Example | 1.2.0 | completed | 2030-01-02 |

## M01 — Example

**Status:** completed
**Completed:** 2030-01-02

- [x] Done.
"""


def test_complete_records_are_accepted() -> None:
    # Act & Assert
    assert find_problems("1.2.0", CHANGELOG, ROADMAP, MILESTONES) == []


@pytest.mark.parametrize(
    ("document", "old", "new", "problem"),
    [
        ("changelog", "[1.2.0] - 2030-01-02", "[Unreleased]", "no dated entry"),
        ("roadmap", "## 1.2.0 (released, 2030-01-02)", "## 1.2.0 (planned, —)", "no section"),
        ("roadmap", "- [1.2.0 (released, 2030-01-02)]", "- [1.2.0 (planned, —)]", "contents"),
        ("roadmap", "2030-01-02)\n\n- [x]", "2030-01-02)\n\n- [ ]", "open items"),
        ("milestones", "completed | 2030-01-02", "planned | —", "'planned'"),
        ("milestones", "**Completed:** 2030-01-02", "**Completed:** —", "differ"),
        ("milestones", "- [x]", "- [ ]", "open items"),
    ],
)
def test_missing_records_are_reported(document: str, old: str, new: str, problem: str) -> None:
    # Arrange
    documents = {"changelog": CHANGELOG, "roadmap": ROADMAP, "milestones": MILESTONES}
    assert old in documents[document]
    documents[document] = documents[document].replace(old, new)

    # Act
    problems = find_problems("1.2.0", **documents)

    # Assert
    assert any(problem in item for item in problems)
