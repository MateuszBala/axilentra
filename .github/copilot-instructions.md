# Axilentra repository instructions

## Work from the current implementation

- Axilentra is a pre-alpha Python library for scientific computing. Package
  code lives in `src/axilentra/`, tests in `tests/`, and Sphinx/MyST
  documentation in `docs/`.
- Verify current behavior against the code and [API reference](../docs/api/api.md).
  The [roadmap](../docs/ROADMAP.md), catalog, and proposed ADRs describe plans,
  not available features. Consult the [architecture overview](../docs/architecture/overview.md)
  before changing module or backend boundaries.

## Develop and validate

- Use `uv` and run the root `Makefile` targets from the repository root.
  `make init` sets up the development environment. Check `pyproject.toml`
  and the [support policy](../docs/SUPPORT_POLICY.md) for Python compatibility.
- Keep changes focused. Follow the [Python coding conventions](../docs/CODING_CONVENTIONS_PYTHON.md)
  for Python changes and the
  [shell script coding conventions](../docs/CODING_CONVENTIONS_SHELL_SCRIPT.md)
  for Bash scripts. Follow the
  [docstring conventions](../docs/DOCSTRING_CONVENTIONS.md) for public
  interfaces and the
  [Python testing conventions](../docs/TESTING_PYTHON_CONVENTIONS.md) for
  tests. Add regression tests for changed behavior.
- Use `make check` for linting, format checks, types, and tests. Use
  `make docs-check` for Markdown or public docstring changes. Inspect the
  generated HTML when changing autodoc or cross-references.
- Keep optional backends out of the base import path and follow the
  [dependency policy](../docs/DEPENDENCY_POLICY.md) when adding dependencies.

## Numerical methods and documentation

- Always read the [implementation checklist](../docs/IMPLEMENTATION_CHECKLIST.md)
  before starting work on a new or changed numerical method. Follow every
  applicable item, explain any that do not apply, and report unmet
  requirements rather than calling the implementation complete.
- For a new or changed numerical method, identify the corresponding catalog
  entry when applicable. Validate against an independent reference with
  justified tolerances and relevant edge cases. Follow the
  [numerical validation standard](../docs/NUMERICAL_VALIDATION_STANDARD.md).
- Update the API documentation and numerical limitations alongside the code.
  Use [NumPy-style docstrings](../docs/DOCSTRING_CONVENTIONS.md) and follow the
  [theory documentation standard](../docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md).
  Do not mark a catalog entry implemented without the required tests and docs.
- For numerical methods, follow the
  [numerical validation standard](../docs/NUMERICAL_VALIDATION_STANDARD.md).
- Base performance claims on measured results using the
  [benchmarking conventions](../docs/BENCHMARKING_CONVENTIONS.md).
- Follow the [tutorial conventions](../docs/TUTORIALS_CONVENTIONS.md) when
  adding or updating tutorials. For release work, follow the
  [version upgrade conventions](../docs/VERSION_UPGRADE_CONVENTIONS.md).

## Contribute

- Follow the [contribution guide](../docs/CONTRIBUTION.md). Use a working
  branch rather than committing directly to `main`.
- Follow the [commit granularity rules](../docs/COMMIT_CONVENTIONS.md#commit-granularity).
  Commit code and tests together, then documentation, tutorials, and
  benchmarks separately as applicable. Group by purpose, not file count.
- Write code comments, docstrings, repository documentation, and commit
  messages in English. Write PR titles, descriptions, and validation notes
  in Polish.
- Follow the [commit conventions](../docs/COMMIT_CONVENTIONS.md), including
  [LLM attribution](../docs/COMMIT_CONVENTIONS.md#llm-attribution). Use each
  contributing assistant's official `Co-authored-by` identity or, if it has
  none, an `Assisted-by` trailer with its tool or model name. Do not invent
  an email address.
