# Python testing conventions

This document defines the testing standard for Python code.

## Table Of Contents

- [Language](#language)
- [General rules](#general-rules)
- [Test organization](#test-organization)
- [Test style](#test-style)
- [Arrange-Act-Assert markers](#arrange-act-assert-markers)
- [Coverage scope](#coverage-scope)
- [Contract test scopes](#contract-test-scopes)
- [Running and validation](#running-and-validation)

## Language

- Write test names, descriptions and comments in English.
- Technical names of frameworks and markers may remain in their original form.

## General rules

- Tests should describe behavior, not implementation.
- Every change in business logic requires a test or a test update.
- Tests must be deterministic and independent of the execution order.

## Test organization

- Place tests next to the corresponding project modules or in a dedicated test directory.
- File names: test_<module>.py.
- Test function names: test_<expected_behavior>.

## Test style

- Use the Arrange-Act-Assert layout.
- Use parametrization for multiple similar inputs.
- Implement shared data setup through fixtures.

## Arrange-Act-Assert markers

Mark each phase immediately before its code using `# Arrange`, `# Act`,
`# Assert`, or the combined `# Act & Assert` marker described below.
Separate the phases with blank lines. These rules apply to tests with or
without parameters, including parametrized tests and tests using fixtures.

- **Arrange:** Prepare the data or objects needed by the test.
- **Act:** Perform the operation being tested.
- **Assert:** Check the expected result or behavior.

Use only phases that contain code. Omit `# Arrange` when the test does not
need local setup; receiving a parameter or fixture alone does not require an
empty Arrange block. Use `# Act & Assert` when the operation and its
verification occur together, such as within a `pytest.raises` context. Add a
separate `# Assert` only when there are further checks to perform. Do not
combine phases merely because they are short.

### With local setup

```python
def test_strips_surrounding_whitespace():
    # Arrange
    text = "  hello  "

    # Act
    result = text.strip()

    # Assert
    assert result == "hello"
```

### Without local setup

```python
def test_strips_whitespace_from_literal():
    # Act
    result = "  hello  ".strip()

    # Assert
    assert result == "hello"
```

### With local setup and combined Act and Assert

```python
import pytest


def test_missing_value_raises():
    # Arrange
    values = [1, 2]

    # Act & Assert
    with pytest.raises(ValueError) as error:
        values.index(3)

    # Assert
    assert str(error.value) == "3 is not in list"
```

### Without local setup and with combined Act and Assert

```python
import pytest


def test_invalid_integer_raises():
    # Act & Assert
    with pytest.raises(ValueError, match="invalid literal"):
        int("not a number")
```

## Coverage scope

- Test valid paths, error paths and edge cases.
- For fixed bugs, add a regression test.
- For new or changed numerical methods, follow the
  [numerical validation standard](NUMERICAL_VALIDATION_STANDARD.md).
- Test the vectorization status of every numerical implementation as required
  by the [vectorization policy](VECTORIZATION_POLICY.md#verification-and-review),
  adapting diagnostics to its supported behavior. Follow the
  [verification guide](VECTORIZATION_TESTING.md) for additional review and
  evidence.

## Contract test scopes

Contract tests check documented observable behavior, not internal
implementation details. They do not by themselves establish numerical
correctness.

- **Public API:** Test the contract of each API actually delivered, including
  documented inputs, outputs and errors as applicable.
- **Registry:** Test registry rules separately, including identity validation,
  catalog associations and empty state. Test public discovery and lookup once
  those interfaces are delivered.
- **Backends:** Apply shared contract cases to each implementation for the
  capabilities it declares. Test documented differences and rejection of
  unsupported capabilities explicitly; do not silently skip a required case.

Use small controlled fixtures to exercise shared test mechanics when useful.
Fixtures and test doubles are not product methods and do not establish that
real native implementations and adapters satisfy their contracts. For each
released numerical method, test every supported backend against the shared
contract and independent numerical references, with justified tolerances and
documented edge cases. See the [backend contract](architecture/backend_contract.md)
and [numerical validation standard](NUMERICAL_VALIDATION_STANDARD.md).

## Running and validation

- After changes, run the narrowest reasonable set of tests.
- Before finishing a larger change, run `make check` for the standard Python
  tests and static checks. Tests in `tests/release/` are excluded from normal
  pytest collection and run explicitly with `make test-release` when preparing
  a release or validating changes to those tests.
- Tests that need PyMC are in `tests/with_pymc/`. `make check` leaves them out,
  because PyMC cannot be installed together with the development dependencies.
  Run `make test-pymc` after a change that affects them. Put a test there only
  if it really needs PyMC. The command also runs the examples of theory pages and
  guides that use PyMC, and compares their numbers with a small tolerance.
  For an environment with PyMC to work in, run
  `UV_PROJECT_ENVIRONMENT=.venv-pymc uv sync --no-default-groups --extra pymc --group pymc-test`.
  Without the first part, the command would replace `.venv`.
- If the tests cannot be run, report this together with a justification.
