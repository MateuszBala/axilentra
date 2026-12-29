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
    matches = list(re.finditer(rf"(?m)^### [0-9]+\. {re.escape(heading)}[ \t]*$", document))
    assert len(matches) == 1, f"Expected exactly one release section: {heading}"
    section = document[matches[0].end() :]
    section = section.split("\n### ", maxsplit=1)[0]
    commands = re.findall(r"```bash\n(.*?)\n```", section, re.DOTALL)
    assert commands, f"No Bash commands found in {heading}"
    return "\n".join(commands)


@pytest.mark.parametrize("has_previous_release", [False, True], ids=["first", "subsequent"])
def test_release_commit_and_tag_include_all_version_updates(
    tmp_path: Path, has_previous_release: bool
) -> None:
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
        "docs/ROADMAP.md",
        "docs/MILESTONES.md",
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
    if has_previous_release:
        run("git", "tag", "-a", f"v{original_version}", "-m", "Previous release")
    previous_tags = run("git", "tag", "--list").splitlines()
    assert previous_tags == ([f"v{original_version}"] if has_previous_release else [])
    records = ("CHANGELOG.md", "docs/ROADMAP.md", "docs/MILESTONES.md")
    for name in records:
        with (repository / name).open("a") as record:
            record.write(f"\nRelease {version}\n")

    document = (root / "docs/VERSION_UPGRADE_CONVENTIONS.md").read_text()
    for heading in (
        "Update the package version and README badge",
        "Commit release metadata",
        "Create release tag",
    ):
        run("bash", "-e", "-c", _release_commands(document, heading))

    version_patterns = {
        "pyproject.toml": rf'^version\s*=\s*"{re.escape(version)}"$',
        "src/axilentra/__init__.py": rf'^__version__\s*=\s*"{re.escape(version)}"$',
        "README.md": rf"badge/version-{re.escape(version)}-informational",
        **{name: rf"Release {re.escape(version)}" for name in records},
    }
    for ref in ("HEAD", tag):
        for name, pattern in version_patterns.items():
            contents = run("git", "show", f"{ref}:{name}")
            assert re.search(pattern, contents, re.MULTILINE), f"{ref}:{name} has no release update"

    assert run("git", "cat-file", "-t", tag).strip() == "tag"
    assert run("git", "rev-parse", f"{tag}^{{}}") == run("git", "rev-parse", "HEAD")
    assert run("git", "status", "--porcelain") == ""


@pytest.mark.parametrize(
    "document",
    [
        "### 1. Another section\n",
        "### 1. Create release tag\n### 2. Create release tag\n",
    ],
)
def test_release_commands_reject_missing_or_ambiguous_sections(document: str) -> None:
    # Act & Assert
    with pytest.raises(AssertionError, match="Expected exactly one release section"):
        _release_commands(document, "Create release tag")


def test_failed_release_command_reports_stderr(tmp_path: Path) -> None:
    command = ("bash", "-c", "echo 'specific failure' >&2; exit 23")
    with pytest.raises(AssertionError, match="specific failure") as error:
        _run(command, tmp_path, os.environ.copy())
    assert "exited with 23" in str(error.value)
