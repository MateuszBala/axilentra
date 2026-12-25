# Numerical Validation Standard

Apply this standard when adding or changing a numerical method, whether it
is implemented directly or delegated through an adapter. It complements the
[Python testing conventions](TESTING_PYTHON_CONVENTIONS.md) and the
[theory documentation standard](AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md).

## Table Of Contents

- [Establish a reference](#establish-a-reference)
- [Define comparison criteria](#define-comparison-criteria)
- [Test representative and adverse cases](#test-representative-and-adverse-cases)
- [Record the evidence](#record-the-evidence)

## Establish a reference

Confirm the mathematical definition and conventions first. Use a known
analytical result, a published worked example, or an independently validated
implementation. Cite the source and explain how to reproduce the reference.
Do not generate expected results by running the code under test.

For an adapter, compare with the upstream call to check argument mapping and
output conversion. That comparison alone does not verify correctness: use
an independent result as well. If no closed-form result is available, use
another defensible check, such as a high-precision reference or invariants
that follow from the method's definition, and document its limitations.

## Define comparison criteria

- Check shape, dtype, and documented invalid-value behavior separately from
  numerical closeness. Compare exact values only where the contract requires
  them, such as integer counts or categorical labels.
- Set explicit absolute and relative tolerances for floating-point values.
  Justify them using the dtype, input scale, conditioning, and reference
  quality. Absolute tolerance matters near zero. State how `NaN` and
  infinities are handled rather than allowing a comparison default to decide.
- For stochastic or iterative methods, specify the seed or random generator,
  convergence criteria, and acceptance statistic as applicable. Test documented
  properties rather than requiring identical random samples across backends.

## Test representative and adverse cases

Cover typical inputs and relevant boundaries: small or empty inputs, invalid
shapes or parameters, constant or degenerate data, missing values, and extreme
scales. Include supported dtypes and axes when they change the execution path.
Test mathematical properties such as symmetry or invariance only where the
method's assumptions imply them. For a bug fix, add a regression case that
would have failed before the fix.

Each supported backend must meet the documented contract. Where backends
differ, test the documented differences and the behavior when an optional
dependency is absent. Keep test fixtures small and deterministic; record
the source and license when including externally sourced fixtures.

## Record the evidence

In the pull request, report the reference, test cases, comparison criteria,
tested backends and dtypes, and any known limitations. Separate correctness
claims from performance claims: faster execution is not evidence of
numerical agreement. See [Benchmarking conventions](BENCHMARKING_CONVENTIONS.md)
for measurements and [Numerical accuracy and reproducibility](guide/numerical_accuracy.md)
for the user-facing guidance.
