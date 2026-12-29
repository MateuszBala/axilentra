"""Integrity checks for catalog backlog and roadmap identifiers."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKLOG = ROOT / "docs/IMPLEMENTATION_PROGRESS.md"
ROADMAP = ROOT / "docs/ROADMAP.md"


def test_backlog_covers_each_source_id_once() -> None:
    expected = {f"C{i:04d}" for i in range(1, 767)} | {f"E{i:04d}" for i in range(1, 359)}
    backlog_ids = re.findall(
        r"^- \[[ xX]\] \*\*([CE]\d{4})\*\*", BACKLOG.read_text(encoding="utf-8"), re.MULTILINE
    )
    assert len(backlog_ids) == len(set(backlog_ids)) == len(expected)
    assert set(backlog_ids) == expected


def test_unresolved_fragments_and_excluded_hardware_are_tracked() -> None:
    backlog = BACKLOG.read_text(encoding="utf-8")
    fragments = {
        "C0308",
        "C0311",
        "C0436",
        "C0437",
        "C0478",
        "C0582",
        "C0610",
        "C0697",
    }
    fragment_heading = re.search(r"^## Source fragments — audit only.*$", backlog, re.MULTILINE)
    assert fragment_heading is not None
    section = backlog[fragment_heading.end() :].split("\n## ", 1)[0]
    assert set(re.findall(r"^- \[ \] \*\*(C\d{4})\*\*", section, re.MULTILINE)) == fragments
    assert re.search(r"^- \[ \] \*\*C0241\*\*.*unresolved", backlog, re.MULTILINE)
    assert re.search(r"^- \[x\] \*\*C0213\*\*.*EXCLUDED", backlog, re.MULTILINE)


def test_roadmap_assignments_match_backlog() -> None:
    roadmap = ROADMAP.read_text(encoding="utf-8")
    assignments: dict[str, str] = {}
    version = ""
    for line in roadmap.splitlines():
        heading = re.match(r"^## (\d+\.\d+\.\d+) \(", line)
        if heading:
            version = heading.group(1)
        for source_id in re.findall(r"\[([CE]\d{4})\]\(IMPLEMENTATION_PROGRESS\.md#", line):
            assert source_id not in assignments, source_id
            assignments[source_id] = version

    backlog = BACKLOG.read_text(encoding="utf-8")
    backlog_versions = dict(
        re.findall(
            r"^- \[[ xX]\] \*\*([CE]\d{4})\*\* — .* — `(\d+\.\d+\.\d+)`$",
            backlog,
            re.MULTILINE,
        )
    )
    fragment_heading = re.search(r"^## Source fragments — audit only.*$", backlog, re.MULTILINE)
    assert fragment_heading is not None
    fragments_section = backlog[fragment_heading.end() :]
    fragments_section = fragments_section.split("\n## ", 1)[0]
    fragments = set(
        re.findall(r"^\- \[[ xX]\] \*\*([CE]\d{4})\*\*", fragments_section, re.MULTILINE)
    )
    assert set(assignments) == set(backlog_versions) - fragments
    for source_id, version in assignments.items():
        assert backlog_versions.get(source_id) == version, source_id
