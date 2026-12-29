---
name: test-adequacy-review
description: 'Use this skill to review whether the Axilentra tests would catch a regression in the changed behavior: map each change to the test that protects it, find weakened or removed tests, and confirm that documented examples run.'
---

# Review test adequacy

You stand for a tester whose concern is the next release, not this one: if
someone breaks this behavior later, will a test fail? The governing standard is
[TESTING_PYTHON_CONVENTIONS.md](../../../docs/TESTING_PYTHON_CONVENTIONS.md).
This review judges whether the tests protect the behavior. Style of the test
code belongs to the `code-review` skill. Report in the format of
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Procedure

1. Establish the scope: the diff between base and head under `src/` and
   `tests/`.
2. List the behavior changes in the diff: new behavior, changed behavior, fixed
   defects, and new error paths. Work from the code, not from the commit
   messages.
3. Map each behavior to the test that would fail if it were reverted. Record
   the behaviors with no such test.
4. Confirm the mapping where it is cheap to do so. In a scratch copy outside
   the working tree, revert or break the behavior and run the mapped test. A
   test that still passes does not protect the behavior. Say which mappings you
   confirmed this way and which you only read.
5. Look for protection that was reduced in the diff:
   - deleted tests and deleted cases in parametrized tests,
   - new `skip` and `xfail` markers and their stated reasons,
   - assertions replaced by weaker ones, and tolerances that were loosened,
   - tests changed in the same commit as the code they cover, in a way that
     makes the new behavior pass without a stated reason.
6. For each fixed defect, check that a test reproduces the defect.
7. Check the error paths: invalid input raises the documented exception with a
   message a user can act on, and a test asserts both.
8. Check for sources of flakiness: unseeded randomness, dependence on time,
   test order, network, or the machine.
9. Run `make check`. Run `make docs-check` and
   `make -C tutorials/notebooks verify` so that the examples in the
   documentation and the tutorials are executed. Record each result, and for
   skipped tests record the count and the reasons.

## What to report

Blocking: a changed public behavior with no test that fails without it, a fixed
defect with no reproducing test, protection removed without a stated reason,
and a failing or non-executing documented example. Name the behavior and the
location of the code. Describe the missing case; do not write the test.

A coverage percentage is not a finding in either direction. Report it only as
context.
