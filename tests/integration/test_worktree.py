"""Tests for the worktree Makefile target."""

import os
import subprocess
from pathlib import Path

import pytest

MAKEFILE = Path(__file__).resolve().parents[2] / "Makefile"


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    template = tmp_path / "template"
    template.mkdir()
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_AUTHOR_NAME="Test",
        GIT_AUTHOR_EMAIL="test@example.invalid",
        GIT_COMMITTER_NAME="Test",
        GIT_COMMITTER_EMAIL="test@example.invalid",
    )
    subprocess.run(
        ["git", "-c", f"init.templateDir={template}", "init", "-q"],
        cwd=repo,
        env=env,
        check=True,
    )
    subprocess.run(
        ["git", "commit", "--allow-empty", "-qm", "Initial"], cwd=repo, env=env, check=True
    )
    return repo


def _make(repo: Path, branch: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["make", "-f", str(MAKEFILE), "worktree", f"BRANCH_NAME={branch}"],
        cwd=repo,
        text=True,
        capture_output=True,
        check=False,
    )


def test_missing_base_branch_reports_failure(repository: Path) -> None:
    result = _make(repository, "feature/new")
    assert result.returncode != 0
    assert "Created worktree" not in result.stdout
    assert not (repository / "worktrees/feature-new").exists()


def test_creates_and_reuses_worktree(repository: Path) -> None:
    subprocess.run(["git", "branch", "develop"], cwd=repository, check=True)
    result = _make(repository, "feature/new")
    assert result.returncode == 0, result.stderr
    assert (repository / "worktrees/feature-new/.git").is_file()
    again = _make(repository, "feature/new")
    assert again.returncode == 0
    assert "already exists" in again.stdout


def test_missing_branch_is_rejected(repository: Path) -> None:
    result = _make(repository, "")
    assert result.returncode != 0
    assert "set BRANCH_NAME" in result.stderr
