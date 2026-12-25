# Python testing conventions

This document defines the testing standard for Python code.

## Table Of Contents

- [Language](#language)
- [General rules](#general-rules)
- [Test organization](#test-organization)
- [Test style](#test-style)
- [Coverage scope](#coverage-scope)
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

## Running and validation

- After changes, run the narrowest reasonable set of tests.
- Before finishing a larger change, run the full Python test suite.
- If the tests cannot be run, report this together with a justification.
