"""Integration tests for version updates and release readiness."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
FILES = (
    "pyproject.toml",
    "README.md",
    "src/axilentra/__init__.py",
    "scripts/update_version_in_files.sh",
    "scripts/check_release_readiness.sh",
)


@pytest.fixture
def release_repo(tmp_path: Path) -> tuple[Path, dict[str, str]]:
    repo = tmp_path / "repo"
    repo.mkdir()
    for name in FILES:
        target = repo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    template = tmp_path / "template"
    template.mkdir()
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    gh = bin_dir / "gh"
    gh.write_text(
        '#!/bin/sh\ncase "$1" in\n'
        '  auth) exit "${AUTH_EXIT:-0}";;\n'
        '  repo) printf "%s\\n" "${PERMISSION:-ADMIN}";;\n'
        "  *) exit 1;;\nesac\n"
    )
    gh.chmod(0o755)
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(
        PATH=f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_AUTHOR_NAME="Test",
        GIT_AUTHOR_EMAIL="test@example.invalid",
        GIT_COMMITTER_NAME="Test",
        GIT_COMMITTER_EMAIL="test@example.invalid",
    )

    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=repo, env=env, check=True, capture_output=True)

    git("-c", f"init.templateDir={template}", "init", "-q", "-b", "main")
    git("add", *FILES)
    git("commit", "-qm", "Initial")
    return repo, env


def _script(
    repo: Path, env: dict[str, str], script: str, *args: str
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", f"scripts/{script}", *args],
        cwd=repo,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


@pytest.mark.parametrize("version", ["1.2.3", "v1.2.3"])
def test_version_update_changes_all_version_files(
    release_repo: tuple[Path, dict[str, str]], version: str
) -> None:
    repo, env = release_repo
    result = _script(repo, env, "update_version_in_files.sh", version)
    assert result.returncode == 0, result.stderr
    assert 'version = "1.2.3"' in (repo / "pyproject.toml").read_text()
    assert '__version__ = "1.2.3"' in (repo / "src/axilentra/__init__.py").read_text()
    assert "badge/version-1.2.3-informational" in (repo / "README.md").read_text()


@pytest.mark.parametrize("version", ["", "1.2", "1.2.3;exit 0", "v1.2.3.4"])
def test_invalid_version_does_not_change_files(
    release_repo: tuple[Path, dict[str, str]], version: str
) -> None:
    repo, env = release_repo
    before = {name: (repo / name).read_bytes() for name in FILES}
    result = _script(repo, env, "update_version_in_files.sh", version)
    assert result.returncode != 0
    assert result.stderr
    assert before == {name: (repo / name).read_bytes() for name in FILES}


def test_readiness_succeeds_for_clean_main_and_admin(
    release_repo: tuple[Path, dict[str, str]],
) -> None:
    repo, env = release_repo
    result = _script(repo, env, "check_release_readiness.sh")
    assert result.returncode == 0, result.stderr
    assert "checks passed" in result.stdout


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("branch", "must be checked on main"),
        ("dirty", "working tree must be clean"),
        ("auth", "not signed in"),
        ("permission", "requires ADMIN"),
        ("mismatch", "versions do not match"),
    ],
)
def test_readiness_rejects_invalid_conditions(
    release_repo: tuple[Path, dict[str, str]], case: str, message: str
) -> None:
    repo, env = release_repo
    if case == "branch":
        subprocess.run(["git", "checkout", "-qb", "feature"], cwd=repo, env=env, check=True)
    elif case == "dirty":
        (repo / "untracked").write_text("dirty")
    elif case == "auth":
        env["AUTH_EXIT"] = "1"
    elif case == "permission":
        env["PERMISSION"] = "WRITE"
    elif case == "mismatch":
        (repo / "src/axilentra/__init__.py").write_text('__version__ = "1.2.3"\n')
        subprocess.run(["git", "add", "."], cwd=repo, env=env, check=True)
        subprocess.run(["git", "commit", "-qm", "Mismatch"], cwd=repo, env=env, check=True)
    result = _script(repo, env, "check_release_readiness.sh")
    assert result.returncode != 0
    assert message in result.stderr
