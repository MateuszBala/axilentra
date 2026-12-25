# ADR-0002: Use a `src/` Layout for the Python Package

## Status

Accepted. This record documents the package layout already used by the
repository.

## Context

Tests and documentation need to import the package consistently. A package
directory at the root of a checkout can be imported directly by virtue of
the working directory, masking mistakes in packaging or installation. The
repository also contains documentation, tutorials, and benchmarks that
should not appear as package modules.

## Options Considered

- **Flat layout:** a top-level `axilentra/` directory is simple to browse
  but can shadow the installed distribution when running from the repository.
- **`src/` layout:** requires installing the project before importing it, but
  makes the boundary between distributable Python code and repository tooling
  explicit.

## Decision

Keep the Python package under `src/axilentra/`. In `pyproject.toml`, configure
Hatchling to include that package in the wheel. Use the installed package
for development, tests, and documentation rather than adding `src/`
manually to `PYTHONPATH`.

## Consequences

Contributors need an install step, typically `uv sync`, before running
project commands. Editable development installs still reflect source
changes. An editable import is not proof that the wheel is correct:
release validation must also verify a build and installation of the
distribution artifact.
