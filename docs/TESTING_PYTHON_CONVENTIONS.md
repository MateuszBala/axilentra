# Python testing conventions

This document defines the testing standard for Python code.

## Table Of Contents

- [Language](#language)
- [General rules](#general-rules)
- [Test organization](#test-organization)
- [Test style](#test-style)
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

## Coverage scope

- Test valid paths, error paths and edge cases.
- For fixed bugs, add a regression test.
- For new or changed numerical methods, follow the
  [numerical validation standard](NUMERICAL_VALIDATION_STANDARD.md).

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
- Before finishing a larger change, run the full Python test suite.
- If the tests cannot be run, report this together with a justification.
