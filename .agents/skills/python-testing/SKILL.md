---
name: python-testing
description: 'Use when adding or changing Python tests, debugging test failures, or validating Python behavior in Axilentra.'
---

# Test Python behavior

## Procedure

1. Read the [Python testing conventions](../../../docs/TESTING_PYTHON_CONVENTIONS.md).
2. Write deterministic tests for observable behavior, not implementation
   details. Cover normal, invalid, and boundary inputs; add a regression test
   for each fixed defect.
3. Use small fixtures, Arrange-Act-Assert, and parametrization for similar
   cases. Keep test names, comments, and test reports in English.
4. For numerical methods, also follow the
   [numerical validation standard](../../../docs/NUMERICAL_VALIDATION_STANDARD.md):
   independently sourced expected values, justified tolerances, and relevant
   shapes, dtypes, and edge cases.
5. Run the narrowest relevant pytest selection, then `make check` for a
   complete change. Report any skipped checks in English.
