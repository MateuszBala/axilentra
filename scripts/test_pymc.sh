#!/usr/bin/env bash
# Task: Test the methods that use PyMC in an isolated environment, and measure
#       the coverage of their backends. The project environment (.venv) is not
#       changed.
# Arguments: [--minimum] [PYTEST_OPTION ...]
#       --minimum uses the oldest versions of PyMC and Numba that pyproject.toml
#       allows.
# Last edited: 2027-01-01
# Script version: 1.0.0

set -euo pipefail

if ! command -v uv >/dev/null 2>&1; then
  echo "Error: required tool 'uv' is not installed." >&2
  exit 1
fi

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

RUN=(uv run --isolated --no-default-groups --group pymc-test --extra pymc)
if [[ "${1:-}" == "--minimum" ]]; then
  shift
  # For example: pymc = ["pymc>=6.5", "numba>=0.68"]
  mapfile -t OLDEST < <(sed -nE 's/^pymc = \[(.*)\]$/\1/p' pyproject.toml | grep -oE '[a-z]+>=[0-9.]+')
  if [[ "${OLDEST[0]:-}" != pymc* ]]; then
    echo "Error: could not read the minimum version of PyMC from pyproject.toml." >&2
    exit 1
  fi
  for requirement in "${OLDEST[@]}"; do
    RUN+=(--with "${requirement/>=/==}")
  done
fi

"${RUN[@]}" python -c 'import numba, numpy, pymc
print("PyMC", pymc.__version__, "NumPy", numpy.__version__, "Numba", numba.__version__)'
# The options of pyproject.toml are replaced, because they leave these tests out.
"${RUN[@]}" pytest -q -o addopts='' --doctest-modules \
  --cov --cov-config=tests/with_pymc/coverage.toml --cov-report=term-missing \
  "$@" tests/with_pymc \
  tests/documentation/test_theory_pages.py::test_examples_with_pymc_print_nearly_the_documented_output \
  src/axilentra/probability/_gaussian_variational_inference.py \
  src/axilentra/probability/_hierarchical_normal_model.py \
  src/axilentra/probability/_no_u_turn_sampling.py
