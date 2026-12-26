"""Regression tests for the documented release procedure."""

import os
import re
import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest


def _run(command: tuple[str, ...], repository: Path, env: dict[str, str]) -> str:
    result = subprocess.run(
        command, cwd=repository, env=env, check=False, capture_output=True, text=True
    )
    assert result.returncode == 0, (
        f"Command {command!r} exited with {result.returncode}\n"
        f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
    )
    return result.stdout


def _release_commands(document: str, heading: str) -> str:
    section = document.split(f"### {heading}\n", maxsplit=1)[1]
    section = section.split("\n### ", maxsplit=1)[0]
    commands = re.findall(r"```bash\n(.*?)\n```", section, re.DOTALL)
    assert commands, f"No Bash commands found in {heading}"
    return "\n".join(commands)


def test_release_commit_and_tag_include_all_version_updates(tmp_path: Path) -> None:
    """The documented release steps commit all version updates before tagging."""
    root = Path(__file__).resolve().parents[2]
    repository = tmp_path / "repository"
    repository.mkdir()
    template = tmp_path / "empty-git-template"
    template.mkdir()
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for tool in ("bash", "git", "sed", "grep", "head", "dirname"):
        executable = shutil.which(tool)
        assert executable is not None, f"Required tool not found: {tool}"
        (bin_dir / tool).symlink_to(executable)
    files = (
        "pyproject.toml",
        "README.md",
        "CHANGELOG.md",
        "src/axilentra/__init__.py",
        "scripts/update_version_in_files.sh",
    )
    for name in files:
        destination = repository / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, destination)

    original_version = tomllib.loads((repository / "pyproject.toml").read_text())["project"][
        "version"
    ]
    version = "8675309.42.17" if original_version != "8675309.42.17" else "8675309.42.18"
    tag = f"v{version}"
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(
        {
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "Release test",
            "GIT_AUTHOR_EMAIL": "release-test@example.invalid",
            "GIT_COMMITTER_NAME": "Release test",
            "GIT_COMMITTER_EMAIL": "release-test@example.invalid",
            "PATH": str(bin_dir),
            "VERSION": version,
            "TAG": tag,
        }
    )

    def run(*command: str) -> str:
        return _run(command, repository, env)

    run("git", "-c", f"init.templateDir={template}", "init", "-q")
    run("git", "add", *files)
    run("git", "commit", "-qm", "Initial state")
    with (repository / "CHANGELOG.md").open("a") as changelog:
        changelog.write(f"\nRelease {version}\n")

    document = (root / "docs/VERSION_UPGRADE_CONVENTIONS.md").read_text()
    for heading in (
        "2. Update the package version and README badge",
        "4. Commit release metadata",
        "5. Create release tag",
    ):
        run("bash", "-e", "-c", _release_commands(document, heading))

    version_patterns = {
        "pyproject.toml": rf'^version\s*=\s*"{re.escape(version)}"$',
        "src/axilentra/__init__.py": rf'^__version__\s*=\s*"{re.escape(version)}"$',
        "README.md": rf"badge/version-{re.escape(version)}-informational",
        "CHANGELOG.md": rf"Release {re.escape(version)}",
    }
    for ref in ("HEAD", tag):
        for name, pattern in version_patterns.items():
            contents = run("git", "show", f"{ref}:{name}")
            assert re.search(pattern, contents, re.MULTILINE), f"{ref}:{name} has no release update"

    assert run("git", "status", "--porcelain") == ""


def test_failed_release_command_reports_stderr(tmp_path: Path) -> None:
    command = ("bash", "-c", "echo 'specific failure' >&2; exit 23")
    with pytest.raises(AssertionError, match="specific failure") as error:
        _run(command, tmp_path, os.environ.copy())
    assert "exited with 23" in str(error.value)
