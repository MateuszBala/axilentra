"""Checks that the catalog report agrees with the backlog and the registry."""

import re
from pathlib import Path

from axilentra.registry import list_methods

ROOT = Path(__file__).resolve().parents[2]
REPORT = (ROOT / "docs/CATALOG_STATUS.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
BACKLOG = (ROOT / "docs/IMPLEMENTATION_PROGRESS.md").read_text(encoding="utf-8")
TOTAL = 1194


def _section(title: str) -> str:
    return REPORT.split(f"\n## {title}\n", 1)[1].split("\n## ", 1)[0]


def _counts(title: str) -> dict[str, int]:
    rows = re.findall(r"^\| ([^|]+) \| ([\d,]+) \|", _section(title), re.MULTILINE)
    return {name: int(count.replace(",", "")) for name, count in rows}


def _backlog_ids(pattern: str) -> set[str]:
    return set(re.findall(rf"^- {pattern}", BACKLOG, re.MULTILINE))


def test_delivery_status_matches_backlog_and_registry() -> None:
    # Arrange
    registered = {source_id for method in list_methods() for source_id in method.catalog_ids}
    implemented = _backlog_ids(r"\[x\] \*\*([CE]\d{4})\*\* — .* — IMPLEMENTED — ")
    aliased = _backlog_ids(r"\[x\] \*\*([CE]\d{4})\*\* — .* — ALIAS — ")
    families = _backlog_ids(r"\[x\] \*\*([CE]\d{4})\*\* — .* — FAMILY — ")
    excluded = _backlog_ids(r"\[x\] \*\*([CE]\d{4})\*\* — .* — EXCLUDED — ")
    checked = _backlog_ids(r"\[x\] \*\*([CE]\d{4})\*\*")
    open_entries = _backlog_ids(r"\[ \] \*\*([CE]\d{4})\*\*")

    # Act
    counts = _counts("Delivery status")

    # Assert
    assert implemented | aliased == registered
    assert not implemented & aliased
    assert implemented | aliased | families | excluded == checked
    assert counts["Implemented"] == len(implemented)
    assert counts["Aliased"] == len(aliased)
    assert counts["Family"] == len(families)
    assert counts["Rejected"] == len(excluded)
    assert counts["Deferred"] == len(open_entries)
    assert sum(counts.values()) == TOTAL


def test_readme_badges_match_the_delivery_status() -> None:
    # Arrange
    counts = _counts("Delivery status")
    implemented = counts["Implemented"]
    progress = 100 * implemented / (implemented + counts["Deferred"])

    # Act
    badges = re.findall(r"img\.shields\.io/badge/((?:methods|progress)-[^-]+)-", README)

    # Assert: "%25" is the percent sign in a URL.
    assert badges == [f"methods-{implemented}", f"progress-{progress:.1f}%25"]


def test_classification_counts_match_the_listed_entries() -> None:
    # Arrange
    sections = {
        "Proposed alias": "Proposed aliases",
        "Variant": "Variants",
        "Possible overlap": "Possible overlaps",
        "Not an algorithm": "Concepts that are not algorithms",
        "Unresolved source": "Unresolved source entries",
    }
    versions = dict(
        re.findall(
            r"^- \[[ x]\] \*\*([CE]\d{4})\*\* .* — `(\d+\.\d+\.\d+)`$", BACKLOG, re.MULTILINE
        )
    )

    # Act
    counts = _counts("Preliminary classification")

    # Assert
    assert sum(counts.values()) == TOTAL
    seen: set[str] = set()
    for name, title in sections.items():
        rows = re.findall(r"^\| \[([CE]\d{4})\].*\| ([^|]+) \|$", _section(title), re.MULTILINE)
        ids = {source_id for source_id, _ in rows}
        assert counts[name] == len(rows) == len(ids), name
        assert not ids & seen, name
        seen |= ids
        for source_id, version in rows:
            if "source fragment" not in version:
                assert version == versions[source_id], source_id
