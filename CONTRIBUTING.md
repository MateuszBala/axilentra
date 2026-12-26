# Contributing to Axilentra

The [contribution guide](docs/CONTRIBUTION.md) explains how to set up a
development environment, report an issue, and submit a pull request.

- Follow the [Python coding conventions](docs/CODING_CONVENTIONS_PYTHON.md)
  for Python changes and the
  [shell script coding conventions](docs/CODING_CONVENTIONS_SHELL_SCRIPT.md)
  for Bash scripts.
- Follow the [docstring conventions](docs/DOCSTRING_CONVENTIONS.md) for
  public interfaces and the
  [Python testing conventions](docs/TESTING_PYTHON_CONVENTIONS.md) for tests.
- For numerical methods, follow the
  [numerical validation standard](docs/NUMERICAL_VALIDATION_STANDARD.md) and
  [theory documentation standard](docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md).
  Reuse or add verified sources in `docs/theory/theory.bib` for theory citations.
- Follow the [tutorial conventions](docs/TUTORIALS_CONVENTIONS.md) when
  adding or updating tutorials, the
  [benchmarking conventions](docs/BENCHMARKING_CONVENTIONS.md) for performance
  claims, and the
  [version upgrade conventions](docs/VERSION_UPGRADE_CONVENTIONS.md) for releases.
- Split work into [focused commits](docs/COMMIT_CONVENTIONS.md#commit-granularity)
  and follow the [commit conventions](docs/COMMIT_CONVENTIONS.md).
- Follow the [code review conventions](docs/CODE_REVIEW_CONVENTIONS.md)
  when preparing, reviewing, or responding to a pull request.
- If you use an LLM to write or modify code, make sure it adds its own
  [attribution trailer](docs/COMMIT_CONVENTIONS.md#llm-attribution) to each affected commit.
- Run `make check` before submitting a pull request. Run `make docs-check` if
  you change the documentation.
- Follow the [Code of Conduct](CODE_OF_CONDUCT.md) in project spaces. Report
  vulnerabilities privately as described in the [Security Policy](SECURITY.md).
