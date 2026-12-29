#!/usr/bin/env bash
# Task: Build a distribution, install it in a temporary environment, and
#       verify it without and with the extras of its backends.
# Arguments: <wheel|sdist>
# Last edited: 2026-12-29
# Script version: 1.0.0

set -euo pipefail

if [[ $# -ne 1 || ( "$1" != "wheel" && "$1" != "sdist" ) ]]; then
  echo "Usage: $0 <wheel|sdist>" >&2
  exit 2
fi
if ! command -v uv >/dev/null 2>&1; then
  echo "Error: required tool 'uv' is not installed." >&2
  exit 1
fi

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT
VERIFY="$ROOT_DIR/scripts/verify_installation.py"

VERSION="$(sed -nE 's/^version[[:space:]]*=[[:space:]]*"([^"]+)"/\1/p' "$ROOT_DIR/pyproject.toml" | head -n1)"
if [[ -z "$VERSION" ]]; then
  echo "Error: could not read the version from pyproject.toml." >&2
  exit 1
fi

# Build both, so that the wheel is built from the sdist, as for a release.
uv build --quiet --sdist --wheel --out-dir "$WORK_DIR/dist" "$ROOT_DIR"
if [[ "$1" == "wheel" ]]; then
  ARTIFACT="$WORK_DIR/dist/axilentra-$VERSION-py3-none-any.whl"
else
  ARTIFACT="$WORK_DIR/dist/axilentra-$VERSION.tar.gz"
fi
if [[ ! -f "$ARTIFACT" ]]; then
  echo "Error: expected distribution was not built: $ARTIFACT" >&2
  exit 1
fi

uv venv --quiet --python "$(command -v python3)" "$WORK_DIR/env"
PYTHON="$WORK_DIR/env/bin/python"
cd "$WORK_DIR"

uv pip install --python "$PYTHON" "$ARTIFACT"
"$PYTHON" -I "$VERIFY" "$VERSION"

EXTRAS_TEXT="$("$PYTHON" -I "$VERIFY" --list-extras)"
if [[ -n "$EXTRAS_TEXT" ]]; then
  mapfile -t EXTRAS <<< "$EXTRAS_TEXT"
  EXTRAS_LIST="$(IFS=,; echo "${EXTRAS[*]}")"
  uv pip install --python "$PYTHON" "axilentra[$EXTRAS_LIST] @ file://$ARTIFACT"
  "$PYTHON" -I "$VERIFY" "$VERSION" "${EXTRAS[@]}"
fi
