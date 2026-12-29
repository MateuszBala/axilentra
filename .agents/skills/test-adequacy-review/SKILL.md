---
name: test-adequacy-review
description: 'Use this skill to review whether Axilentra tests protect documented behavior and detect meaningful defects and regressions: verify behavior-to-test traceability, contract coverage, regression tests, controlled mutations, validation strength, determinism, test execution, and documented examples.'
---

# Review test adequacy

You stand for a tester whose concern is the next release: if someone breaks this
behavior later, will a test fail? The governing documents are the
[testing conventions](../../../docs/TESTING_PYTHON_CONVENTIONS.md) and the
[implementation checklist](../../../docs/IMPLEMENTATION_CHECKLIST.md). Where
relevant, also apply the
[numerical validation standard](../../../docs/NUMERICAL_VALIDATION_STANDARD.md),
[backend contract](../../../docs/architecture/backend_contract.md), and
[vectorization policy](../../../docs/VECTORIZATION_POLICY.md). Test code style
belongs to `code-review`. Follow
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Procedure

1. **Scope.** Take the diff under `src/` and `tests/`, and other changes that affect
   behavior or test execution: dependencies, pytest configuration, the Makefile,
   CI, and fixtures.
2. **List the behavior changes** from the code, not from commit messages: new and
   changed behavior, defaults, fixed defects, and error paths. Link each to its
   documented contract and report contracts that are unclear.
3. **Map each behavior to the test that would fail if it broke.** Read the inputs
   and assertions; names, coverage, and a passing run are not proof. Classify it as
   `protected`, `partially protected`, `unprotected`, or `unknown`. Shared contract
   tests and parametrization count.
4. **Confirm the risky mappings by mutation:** fixed defects, public behavior,
   numerical results, boundaries, and error handling. Follow
   [references/mutation-testing.md](references/mutation-testing.md). State which
   mappings were confirmed by mutation and which only by reading. Exhaustive
   mutation is not required.
5. **Check required contracts** for public API, registry, backends, numerical
   results, and optional dependencies, as the standards demand. A skipped backend
   test verifies nothing, and a contract test on a test double says nothing about
   real methods. Planned functionality needs no tests.
6. **Check assertions.** Look for tests that only check that code runs, compare the
   code with itself, mock what they should test, accept any exception, or ignore a
   required shape, dtype, or value. A focused test need not check everything.
7. **Check fixed defects.** The regression test must reproduce the original failure
   and assert the corrected behavior. Where practical, show that it fails on the
   defective code. Failing because an interface did not exist yet does not count.
8. **Find reduced protection** in the diff: removed tests or cases, weaker
   assertions, looser tolerances, new skips or xfails, changed expected values, and
   narrower CI selection. Each needs a justification.
9. **Check error paths and stability.** Tests should assert the documented exception
   and the meaning of its message, not incidental wording. Look for unseeded
   randomness and dependence on time, order, network, global state, or the machine.
   One successful rerun does not disprove flakiness.
10. **Check that tests really run.** Compare collected with existing tests, and
    review markers, exclusions, and CI targets. `make check` may not run everything.
11. **Run the validation** and record passed, failed, skipped with reasons,
    deselected, and stages not reached:
    - `make check`,
    - `make test-release` for a release or changes to release tests,
    - `make docs-check`; a successful build does not show that examples ran,
    - `make -C tutorials/notebooks verify`; if it stops early, list what was not
      reached.

## What to report

**Blocking:** required behavior or a fixed defect without a test that would catch
its loss; an ineffective assertion on mandatory behavior; circular expected
values; unjustified removal or weakening of protection; mandatory tests that are
not run; nondeterminism that violates the conventions; a failing documented
example.

**Non-blocking:** useful extra cases, better diagnostics, and suspected but
unconfirmed instability.

A surviving mutation is blocking only when it shows a gap in mandatory protection.
A coverage percentage is context, not a finding. Name the behavior, its location,
and the missing case; do not write the test.

Add these tables:

| Behavior | Contract | Protective test | Protection | Confirmed by |
| --- | --- | --- | --- | --- |

| Behavior | Mutation | Tests | Baseline | Mutated | Restored | Status |
| --- | --- | --- | --- | --- | --- | --- |
