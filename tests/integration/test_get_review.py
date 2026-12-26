"""Tests for the review-thread export helper."""

import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / ".github/get_review.sh"


@pytest.fixture
def review_environment(tmp_path: Path) -> tuple[Path, dict[str, str]]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    git = bin_dir / "git"
    git.write_text("#!/bin/sh\nprintf 'feature/test\\n'\n")
    git.chmod(0o755)
    gh = bin_dir / "gh"
    gh.write_text(
        """#!/usr/bin/env python3
import json
import os
import sys

args = sys.argv[1:]
if args[:2] == ["auth", "status"]:
    sys.exit(0)
if args[:2] == ["repo", "view"]:
    print("owner/repo")
    sys.exit(0)
if args[:2] == ["pr", "list"]:
    print(json.dumps([{"number": 42}]))
    sys.exit(0)
if os.environ.get("REVIEW_FAILURE") == "api":
    print("API unavailable", file=sys.stderr)
    sys.exit(1)
if args[:2] != ["api", "graphql"]:
    sys.exit(2)
query = next(x for x in args if x.startswith("query="))
cursor = next((x.split("=", 1)[1] for x in args if x.startswith("endCursor=")), None)
page = {"hasNextPage": True, "endCursor": "next"} if cursor is None else {
    "hasNextPage": False, "endCursor": None
}
if os.environ.get("REVIEW_FAILURE") == "pagination":
    page = {"hasNextPage": True, "endCursor": None}
if "reviewThreads(" in query:
    thread = {"id": "thread1", "isResolved": cursor is None, "isOutdated": False,
              "path": "file.py", "line": 7, "startLine": None}
    print(json.dumps({"data": {"repository": {"pullRequest": {
        "url": "https://example.invalid/pr/42", "title": "Title",
        "reviewThreads": {"nodes": [thread], "pageInfo": page}
    }}}}))
else:
    comment = {"author": {"login": "reviewer"}, "createdAt": "2026-01-01",
               "url": "https://example.invalid/comment/" + str(cursor),
               "body": "first comment" if cursor is None else "important reply"}
    print(json.dumps({"data": {"node": {"comments": {"nodes": [comment], "pageInfo": page}}}}))
"""
    )
    gh.chmod(0o755)
    env = os.environ.copy()
    env["PATH"] = f"{bin_dir}{os.pathsep}{env['PATH']}"
    return tmp_path, env


def _run_review(workdir: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(SCRIPT)], cwd=workdir, env=env, text=True, capture_output=True, check=False
    )


def test_exports_later_threads_and_all_comment_pages(
    review_environment: tuple[Path, dict[str, str]],
) -> None:
    workdir, env = review_environment
    result = _run_review(workdir, env)
    assert result.returncode == 0, result.stderr
    reports = list((workdir / ".tmp/code-reviews").glob("*.md"))
    assert len(reports) == 1
    report = reports[0].read_text()
    assert "file.py:L7" in report
    assert "first comment" in report
    assert "important reply" in report
    assert "No unresolved threads" not in report


@pytest.mark.parametrize("failure", ["pagination", "api"])
def test_reports_api_and_pagination_failures(
    review_environment: tuple[Path, dict[str, str]], failure: str
) -> None:
    workdir, env = review_environment
    env["REVIEW_FAILURE"] = failure
    result = _run_review(workdir, env)
    assert result.returncode != 0
    assert result.stderr
    assert not list((workdir / ".tmp/code-reviews").glob("*.md"))
