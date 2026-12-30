---
name: numerical-method-implementation
description: 'Use when adding, changing, debugging, or validating a numerical method or backend adapter in Axilentra.'
---

# Implement a numerical method

Use this workflow for numerical algorithms and adapters. Do not treat roadmap
or catalog entries as implemented behavior.

## Procedure

1. Read the [implementation checklist](../../../docs/IMPLEMENTATION_CHECKLIST.md)
   and identify the catalog item, canonical method, and mathematical variant.
2. Define the public API contract and consult the
   [API stability policy](../../../docs/API_STABILITY_POLICY.md) and
   [dependency policy](../../../docs/DEPENDENCY_POLICY.md) as applicable.
3. Check and convert input with the shared functions in
   [`axilentra.array_tools`](../../../docs/api/array_tools.md). Add helpers that
   other methods can use there, with their own tests.
   Implement code with deterministic tests, including boundary and invalid
   inputs, regression cases, supported dtypes, and backends.
4. Validate against an independent analytical, published, or independently
   validated reference. Justify tolerances and follow the
   [numerical validation standard](../../../docs/NUMERICAL_VALIDATION_STANDARD.md).
   Follow the [vectorization verification guide](../../../docs/VECTORIZATION_TESTING.md),
   including its checklist and reporting requirements for coding assistants.
5. Update public docstrings and theory documentation. Reuse or add verified
   sources in `docs/theory/theory.bib` for theory citations. Add a
   simple and an advanced user tutorial and a benchmark when required by the checklist.
6. Run `make check`, `make docs-check`, and
   `make -C tutorials/notebooks verify` when applicable. Record evidence,
   limitations, and skipped checks.

Do not mark the method implemented or complete while checklist requirements
remain unmet. Explain items that do not apply.
