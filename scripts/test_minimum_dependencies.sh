#!/usr/bin/env bash
# Task: Test the package with the oldest versions of its dependencies that
#       pyproject.toml allows and that have wheels for the current Python.
#       The project environment (.venv) is not changed. PyMC has a test of its
#       own, see scripts/test_pymc.sh.
# Arguments: None
# Last edited: 2027-01-01
# Script version: 1.2.0

set -euo pipefail

if ! command -v uv >/dev/null 2>&1; then
  echo "Error: required tool 'uv' is not installed." >&2
  exit 1
fi

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT
PINS="$WORK_DIR/minimum.txt"

EXTRAS_TEXT="$(uv run --isolated python scripts/verify_installation.py --list-extras)"
EXTRA_OPTIONS=()
while IFS= read -r extra; do
  if [[ -n "$extra" && "$extra" != "pymc" ]]; then
    EXTRA_OPTIONS+=(--extra "$extra")
  fi
done <<< "$EXTRAS_TEXT"

PYTHON_VERSION="$(uv run --isolated python -c 'import platform; print(platform.python_version())')"
uv pip compile --quiet pyproject.toml "${EXTRA_OPTIONS[@]}" \
  --python-version "$PYTHON_VERSION" --resolution lowest-direct \
  --only-binary :all: --no-header --no-annotate --output-file "$PINS"
echo "Minimum dependencies for Python $PYTHON_VERSION:"
cat "$PINS"

# The requirements take precedence over the versions in the isolated environment.
RUN=(uv run --isolated --python "$PYTHON_VERSION" --with-requirements "$PINS")
"${RUN[@]}" python - "$PINS" <<'PY'
import sys
from importlib.metadata import version

for line in open(sys.argv[1]):
    name, _, expected = line.split(";")[0].strip().partition("==")
    if version(name) != expected:
        sys.exit(f"Error: {name} {version(name)} is active instead of {expected}")
PY
"${RUN[@]}" pytest -q -o addopts='' tests/consistency tests/unit
