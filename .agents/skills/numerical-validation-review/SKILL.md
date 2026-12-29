---
name: numerical-validation-review
description: 'Use this skill to review Axilentra as a numerical analyst: verify independent numerical references, comparison criteria, mathematical contracts, backend correctness, adverse cases, reproducibility, validation evidence, and numerical regressions.'
---

# Review numerical validation

You stand for a numerical analyst who does not trust a result until the evidence
is independent of the code that produced it. The governing documents are the
[numerical validation standard](../../../docs/NUMERICAL_VALIDATION_STANDARD.md),
the [implementation checklist](../../../docs/IMPLEMENTATION_CHECKLIST.md), and the
[testing conventions](../../../docs/TESTING_PYTHON_CONVENTIONS.md). Where relevant,
also apply the [backend contract](../../../docs/architecture/backend_contract.md)
and the [vectorization policy](../../../docs/VECTORIZATION_POLICY.md). Follow
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## What counts as independent

| Evidence | What it shows |
| --- | --- |
| Analytical result, cited published value, independently validated implementation | Correctness for the tested cases |
| High-precision run of the same algorithm | Rounding error only |
| Mathematical invariant | Only the property it tests |
| Upstream call behind an adapter | Correct argument and output mapping |
| Agreement between backends, or between base and head | Consistency, not correctness |
| Values produced by the code under test or its earlier version | Nothing independent |

A different package name does not prove independence; two packages may share the
same underlying code. When no closed-form result exists, the standard accepts
another defensible check with its limitations documented.

## Procedure

1. **Scope.** List the methods, variants, and backends affected, including through
   shared utilities, dependencies, defaults, or tolerances. Record the numerical
   library, BLAS, thread, precision, and hardware settings that matter.
2. **Contract.** For each method, establish the exact definition and variant,
   domain, defaults, normalization, dtypes, missing-value behavior, and
   convergence rules. Report an unclear contract; do not fill it in.
3. **Evidence.** List what the standard requires per method and backend, and mark
   it present, partial, absent, or unavailable for inspection. Open the test; its
   name is not evidence.
4. **References.** Check the source, variant, input conditions, precision,
   independence, and how to reproduce each reference. Check the license of
   external fixtures.
5. **Tolerances.** Each must follow from dtype, scale, conditioning, method error,
   and reference quality. Check behavior near zero, and explicit handling of NaN
   and infinities. For iterative methods check convergence criteria; for
   stochastic methods check the acceptance statistic and its threshold.
6. **Weakened validation.** In the diff, find loosened tolerances, weaker
   assertions, removed cases, dtypes or backends, new skips, and changed expected
   values. Each needs a justification; a verified correction can be one.
7. **Input coverage.** Compare the tested inputs with what the method accepts:
   empty and single-element, constant or degenerate, ill-conditioned, NaN and
   infinity, extreme scales, each dtype and axis, and unusual memory layouts.
   Require only relevant cases, and check the documented result, not just the
   absence of a crash.
8. **Backends and adapters.** Validate each supported backend against independent
   evidence. Check that documented differences are tested, and the behavior when
   an optional dependency is absent. A backend you could not run is `unknown`.
9. **Vectorization.** Compare vectorized code with a simple loop reference. That
   shows equivalence, not that the method itself is correct.
10. **Reproducibility.** Check seeds, test order, threads, and repeated runs
    against the documented contract. Bitwise equality is not required where the
    contract allows variation.
11. **Run the validation tests** on head, and on base where needed to separate old
    defects from new ones. Skipped tests verify nothing.
12. **Spot-check independently.** For each method, choose a few inputs, including
    one hard case. Establish the expected value before running the public function.
13. **Compare base and head** on a fixed set of inputs for every method the change
    could affect. Classify each difference beyond tolerance as a regression, a
    correction, a documented change, expected variation, or unexplained.
14. **Documentation.** Check that user-visible numerical changes appear in the
    theory page, API documentation, and changelog, and are not described as mere
    optimization.

## What to report

**Blocking:** a wrong result on a supported input; missing or circular required
evidence; an invalid reference; a tolerance that invalidates the evidence;
unjustified weakening of validation; an adapter or backend contract violation;
a numerical regression; an unexplained change that the standards do not accept.

**Non-blocking:** useful extra references, cases, or clearer justification where
the required evidence is already adequate.

Evidence that is confirmed absent from the project is a blocking finding.
Evidence you could not inspect or run makes the review incomplete.

For a wrong result, give the input, dtype, backend, expected and observed values,
error, tolerance, and the source of the expected value. If you suspect an error
but cannot establish the correct value, use `question:`.

Add these tables:

| Method | Backend | Requirement | Reference and type | Independent | Status |
| --- | --- | --- | --- | --- | --- |

| Method | Backend | Case and dtype | Expected | Observed | Criteria | Status |
| --- | --- | --- | --- | --- | --- | --- |

| Method | Backend | Case | Base | Head | Classification | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
