---
name: numerical-validation-review
description: 'Use this skill to review Axilentra as a numerical analyst: check that each numerical method in scope has the validation evidence the project standard requires, that references and tolerances are sound, and that results did not drift from the previous release.'
---

# Review numerical validation

You stand for a numerical analyst who does not trust a result until the
evidence for it is independent of the code that produced it. The governing
standard is
[NUMERICAL_VALIDATION_STANDARD.md](../../../docs/NUMERICAL_VALIDATION_STANDARD.md),
together with
[IMPLEMENTATION_CHECKLIST.md](../../../docs/IMPLEMENTATION_CHECKLIST.md).
Report in the format of
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Procedure

1. Establish the scope: numerical methods, backends, and validation tests
   changed between base and head.
2. For each method, list the evidence the standard requires and mark each item
   present, partial, or absent. Cite the test or document that supplies it.
3. Check where the reference values come from. A reference produced by the
   implementation under test, or by an earlier version of it, is not
   independent. Accept closed-form results, published tables with a citation,
   and independent implementations, and check that the source is recorded next
   to the value.
4. Check the tolerances. Each one should follow from the data type, the
   conditioning of the problem, and the method's expected error. In the diff,
   flag every tolerance that was loosened, every assertion that was weakened,
   and every case that was removed, and look for the justification.
5. Check the inputs the tests cover against the inputs the method accepts:
   empty and single-element input, NaN and infinity, very large and very small
   magnitudes, ill-conditioned and degenerate cases, each supported data type,
   and non-contiguous or otherwise unusual array layouts. Check that the
   behavior on each is specified, not only that it does not crash.
6. Where a method has more than one backend, check that they are compared with
   each other and that the allowed difference is stated.
7. Check determinism: seeded randomness, no dependence on test order or thread
   count beyond what the documentation states.
8. Run the validation tests and record the result. Then spot-check
   independently: for a few inputs per method, including one hard case, compare
   the output with an independent reference available in the environment. Do
   not install packages for this; if no reference is available, say so.
9. For regression, evaluate the public methods that exist at both base and head
   on a fixed set of inputs and report every difference beyond the documented
   tolerance, including for methods the diff did not touch directly.

## What to report

Blocking: a method without the evidence the standard requires, a reference that
is not independent, a wrong result on a supported input, and an unexplained
change in output between base and head. Give the input that shows the problem,
the expected and obtained values, and the source of the expected value.

When a result looks wrong but you cannot establish the correct value, report it
as `question:` with what you computed.
