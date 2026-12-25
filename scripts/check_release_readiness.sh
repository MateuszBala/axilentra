#!/usr/bin/env bash
# Task: Check whether the repository is ready for a release.
# Arguments: None
# Last edited: 2026-12-25
# Script version: 1.0.0

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

BRANCH="$(git branch --show-current)"
if [[ "$BRANCH" != "main" ]]; then
  echo "Error: release readiness must be checked on main (current branch: ${BRANCH:-detached HEAD})." >&2
  exit 1
fi

if [[ -n "$(git status --porcelain --untracked-files=all)" ]]; then
  echo "Error: working tree must be clean before release readiness can be checked." >&2
  exit 1
fi

if ! command -v gh >/dev/null 2>&1; then
  echo "Error: required tool 'gh' is not installed." >&2
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "Error: you are not signed in to gh. Run: gh auth login" >&2
  exit 1
fi

PERMISSION="$(gh repo view --json viewerPermission -q '.viewerPermission')"
if [[ "$PERMISSION" != "ADMIN" ]]; then
  echo "Error: release readiness requires ADMIN permission (current permission: ${PERMISSION:-unknown})." >&2
  exit 1
fi

PYPROJECT_VERSION="$(sed -nE 's/^version[[:space:]]*=[[:space:]]*"([^"]+)"/\1/p' pyproject.toml | head -n1)"
PACKAGE_VERSION="$(sed -nE 's/^__version__[[:space:]]*=[[:space:]]*"([^"]+)"/\1/p' src/axilentra/__init__.py | head -n1)"
README_VERSION="$(sed -nE 's/.*badge\/version-([0-9]+\.[0-9]+\.[0-9]+)-informational.*/\1/p' README.md | head -n1)"

if [[ -z "$PYPROJECT_VERSION" || -z "$PACKAGE_VERSION" || -z "$README_VERSION" ]]; then
  echo "Error: could not read a version from pyproject.toml, src/axilentra/__init__.py, or the README badge." >&2
  exit 1
fi

if [[ ! "$PYPROJECT_VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "Error: pyproject.toml version must match X.Y.Z (found: $PYPROJECT_VERSION)." >&2
  exit 1
fi

if [[ "$PYPROJECT_VERSION" != "$PACKAGE_VERSION" || "$PYPROJECT_VERSION" != "$README_VERSION" ]]; then
  echo "Error: release versions do not match:" >&2
  echo "- pyproject.toml: $PYPROJECT_VERSION" >&2
  echo "- src/axilentra/__init__.py: $PACKAGE_VERSION" >&2
  echo "- README badge: $README_VERSION" >&2
  exit 1
fi

echo "Release readiness checks passed for version ${PYPROJECT_VERSION}."
echo "Branch: main; working tree: clean; GitHub permission: ADMIN."
