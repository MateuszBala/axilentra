---
name: numerical-validation-review
description: 'Use this skill to review Axilentra as a numerical analyst: verify independent numerical references, comparison criteria, mathematical contracts, backend correctness, adverse cases, reproducibility, validation evidence, and numerical regressions.'
---

# Review numerical validation

Represent a numerical analyst who requires evidence independent of
the implementation before accepting its mathematical and numerical
results.

Evaluate whether each numerical method in scope satisfies its
documented mathematical and numerical contract under the supported
execution conditions.

The governing documents are:

- [Numerical validation standard](../../../docs/NUMERICAL_VALIDATION_STANDARD.md).
- [Implementation checklist](../../../docs/IMPLEMENTATION_CHECKLIST.md).
- [Python testing conventions](../../../docs/TESTING_PYTHON_CONVENTIONS.md).

Apply the following additional requirements where relevant:

- [Backend contract](../../../docs/architecture/backend_contract.md).
- [Vectorization policy](../../../docs/VECTORIZATION_POLICY.md).
- [Vectorization verification guide](../../../docs/VECTORIZATION_TESTING.md).
- [API stability policy](../../../docs/API_STABILITY_POLICY.md).
- [Theory documentation standard](../../../docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md).

The governing documents remain the source of truth for mandatory
validation requirements and acceptance criteria.

Report using the shared
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Review principles

Distinguish:

- Mathematical correctness.
- Numerical accuracy.
- Numerical stability.
- Public contract compliance.
- Adapter integration correctness.
- Backend agreement.
- Regression behavior.
- Reproducibility.
- Validation coverage.

These properties require different types of evidence.

Agreement between base and head does not establish mathematical
correctness.

Agreement between backends does not establish independent numerical
correctness.

Agreement with an upstream implementation does not independently
validate an adapter that delegates its computation to that same
implementation.

Passing existing tests does not establish correctness when the
expected results are incorrect, circular, or insufficiently
independent.

Performance improvements do not establish numerical correctness.

Do not treat LLM-generated expected values, mathematical claims,
or numerical explanations as verified evidence.

## Procedure

### 1. Establish the review scope

Obtain the resolved base and head commit SHAs from the review
coordinator.

For a standalone review, resolve the requested comparison revisions
before beginning the review.

Identify the numerical methods, implementations, backends, and
validation requirements affected by the changes.

Include indirect effects arising from changes to:

- Shared numerical utilities.
- Mathematical assumptions.
- Array transformations.
- Backend infrastructure.
- Dependencies.
- Numerical precision.
- Default parameters.
- Input validation.
- Method dispatch.
- Vectorization.
- Random number generation.
- Convergence criteria.
- Validation tests.
- Numerical reference data.
- Tolerances.

Include affected methods even when their implementation files have
not changed directly.

For regression verification, include public numerical methods
available at both base and head according to the established
review scope.

Record:

- Original base and head refs.
- Resolved commit SHAs.
- Comparison strategy.
- Package versions.
- Methods and mathematical variants in scope.
- Supported backends and capabilities.
- Applicable validation requirements.
- Scope limitations.

For an initial release without a previous implementation, perform
the applicable independent validation without inventing a
regression baseline.

Distinguish a genuinely non-applicable regression comparison from
an unavailable required baseline.

Do not silently substitute another revision.

### 2. Establish comparable execution environments

Prepare isolated execution environments or checkouts for base
and head.

Verify that the imported package corresponds to the intended
revision in each environment.

Prevent accidental imports from another checkout, an existing
installation, or an unintended source directory.

Use equivalent execution conditions where possible.

Record relevant:

- Python version.
- Package version and commit SHA.
- NumPy and other numerical dependency versions.
- Backend versions.
- Operating system and architecture.
- Hardware and accelerator configuration.
- BLAS or LAPACK implementation.
- Thread configuration.
- Floating-point precision settings.
- Random number generator configuration.
- Relevant environment variables.

Record only environment properties material to the reviewed
numerical behavior.

When dependency requirements prevent equivalent execution
conditions, identify the differences and their effect on
comparability.

Do not attribute an observed difference to the implementation
when environmental differences provide an unresolved alternative
explanation.

Use available approved dependencies and reference tools.

Do not install additional reference packages merely to complete
the review without separate authorization.

If a required environment or candidate cannot be established,
report the affected verification as incomplete.

### 3. Establish mathematical and numerical contracts

Identify the exact mathematical method and variant implemented
by each method in scope.

Establish the applicable contract from:

- Theory documentation.
- Public API documentation.
- Method metadata.
- Governing numerical requirements.
- Verified scientific references.
- Relevant implementation contracts.

Determine applicable:

- Mathematical definition.
- Input domain.
- Assumptions and restrictions.
- Parameter semantics.
- Default values.
- Normalization and scaling.
- Degrees of freedom.
- Supported shapes and axes.
- Supported data types.
- Broadcasting behavior.
- Missing-value behavior.
- Output interpretation.
- Exception behavior.
- Numerical precision.
- Convergence requirements.
- Backend-specific differences.
- Known numerical limitations.

Distinguish mathematical requirements from implementation-specific
choices.

Do not assume that methods with similar names implement the
same mathematical definition.

Do not invent missing numerical guarantees or acceptance criteria.

If the mathematical contract cannot be established reliably,
record the ambiguity and its effect on validation.

Use the `theory-review` skill when additional mathematical or
scientific verification is required.

### 4. Inventory required validation evidence

For every method and supported implementation in scope, identify
the evidence required by the governing project standards.

Inspect applicable:

- Independent reference tests.
- Contract tests.
- Representative input cases.
- Boundary and adverse cases.
- Invalid input cases.
- Regression tests.
- Backend comparisons.
- Adapter integration tests.
- Vectorization verification.
- Reproducibility tests.
- Numerical examples.
- Supporting documentation.

Record the location and coverage of the available evidence.

Distinguish evidence that is:

- Present.
- Partial.
- Absent.
- Unavailable for inspection.
- Not applicable.

Presence of a test or reference does not establish its validity.

Use the shared evidence statuses to report whether the associated
requirement has actually been verified.

Confirm that each mandatory requirement has appropriate supporting
evidence.

Do not classify a requirement as verified solely because a test
with a corresponding name exists.

### 5. Verify reference independence and provenance

Inspect how expected numerical results were established.

Classify applicable reference evidence as:

- Analytical result.
- Verified published result.
- Independently validated implementation.
- High-precision reference.
- Mathematical invariant or property.
- Upstream implementation comparison.
- Backend comparison.
- Regression baseline.
- Other explicitly justified reference evidence.

Determine what each reference establishes and what it does not
establish.

Accept independent analytical results, verified published examples,
and independently validated implementations according to the
governing standard.

When a closed-form result is unavailable, evaluate defensible
alternative evidence such as high-precision calculations or
mathematical invariants, including their limitations.

Do not require every method to have a closed-form reference when
the governing standard permits another defensible verification
approach.

Reject circular reference evidence as independent validation.

Examples of circular or non-independent evidence include:

- Expected values generated by the implementation under test.
- Expected values copied from an earlier version of the same
  implementation.
- Expected values produced by a wrapper around the same
  computational implementation.
- Agreement between implementations that share the same underlying
  algorithmic defect or computational dependency.
- Expected outputs derived from the observed candidate result
  without an independent mathematical justification.

A separate package name does not establish implementation
independence.

A higher-precision execution of the same algorithm may help
evaluate rounding error, but does not independently establish
algorithmic correctness.

Mathematical invariants establish the properties they actually
test. They do not automatically establish complete correctness
of a numerical result.

For every material reference, verify:

- Source and provenance.
- Mathematical definition and variant.
- Applicable assumptions.
- Input conditions.
- Reference precision.
- Independence.
- Reproduction procedure.
- Known limitations.

For published references, verify that the cited source supports
the expected result.

For externally sourced fixtures, inspect the applicable provenance
and license information.

Do not invent references, source locations, expected values, or
reference accuracy guarantees.

### 6. Verify adapter-specific evidence

For methods implemented through external-package adapters, inspect
the actual upstream computational interface.

Verify applicable:

- Argument mapping.
- Default parameter translation.
- Input transformations.
- Shape and dtype conversion.
- Axis handling.
- Missing-value handling.
- Output conversion.
- Exception translation.
- Supported upstream versions.
- Optional dependency behavior.

Compare the adapter with the equivalent upstream call to establish
integration correctness.

Establish independent numerical evidence in addition to the upstream
comparison.

Do not present agreement with the delegated upstream computation
as independent verification of the mathematical result.

Verify that the independent reference corresponds to the mathematical
variant actually exposed by the adapter.

Distinguish adapter defects from limitations or defects in the
underlying dependency.

### 7. Verify comparison criteria and tolerances

Inspect every material numerical comparison within the review
scope.

Verify that expected comparison criteria follow from:

- Mathematical contract.
- Data type and arithmetic precision.
- Input and output scale.
- Problem conditioning.
- Expected numerical error.
- Algorithmic approximation error.
- Reference accuracy.
- Accumulation and cancellation effects.
- Backend-specific guarantees.

Check explicit absolute and relative tolerances for floating-point
comparisons.

Verify that the chosen comparison operation implements the intended
acceptance criterion.

Check behavior near zero, where a relative tolerance alone may
be insufficient.

Inspect handling of:

- `NaN`.
- Positive and negative infinity.
- Signed zero, where relevant.
- Overflow and underflow.
- Subnormal values, where relevant.
- Extremely small and large magnitudes.

Verify shape, dtype, and documented invalid-value behavior
separately from numerical closeness.

Require exact equality only where the mathematical or public
contract requires exact results.

For iterative methods, verify applicable:

- Convergence criteria.
- Residual criteria.
- Iteration limits.
- Error estimates.
- Termination status.

For stochastic methods, verify applicable:

- Randomness configuration.
- Sample size.
- Acceptance statistic.
- Statistical comparison criterion.
- Justification of the acceptance threshold.

Do not require identical random samples across backends when
the contract specifies distributional or statistical behavior
instead.

Do not invent universal numerical tolerances.

Do not adjust acceptance criteria after observing the candidate
result merely to make the comparison pass.

Report unjustified tolerances and comparison criteria according to
their effect on the validity of the numerical evidence.

### 8. Inspect changes to validation strength

Compare relevant validation tests, reference data, and acceptance
criteria between base and head.

Identify:

- Increased numerical tolerances.
- Removed absolute or relative tolerances.
- Weakened assertions.
- Removed test cases.
- Reduced parameter coverage.
- Removed backend coverage.
- Reduced dtype or shape coverage.
- Newly skipped or expected-failure tests.
- Changed expected values.
- Replaced independent references.
- Reduced reproducibility requirements.
- Changes to convergence or statistical acceptance criteria.

Verify the justification for each material reduction in validation
strength.

A changed expected value may be appropriate when supported by
a verified mathematical correction.

A tolerance increase may be appropriate when justified by the
contract, conditioning, precision, or reference quality.

Do not classify every tolerance increase or test modification
as a defect solely because it differs from base.

Treat unjustified weakening of mandatory numerical verification
as a blocking finding.

Do not treat passing tests after weakened assertions as evidence
that the earlier failure was resolved.

### 9. Verify representative and adverse cases

Inspect whether the validation cases cover the accepted input
domain and documented failure behavior.

Evaluate relevant:

- Typical inputs.
- Empty inputs.
- Single-element inputs.
- Small and large inputs.
- Constant data.
- Degenerate cases.
- Singular or nearly singular cases.
- Ill-conditioned problems.
- Invalid shapes.
- Invalid parameters.
- Boundary parameter values.
- Missing values.
- Non-finite values.
- Very small and very large scales.
- Supported data types.
- Supported axes.
- Broadcasting conditions.
- Non-contiguous arrays.
- Unusual memory layouts.
- Read-only inputs, where supported.
- Mutation and copying behavior.

Choose cases according to the mathematical method and documented
public contract.

Do not require every listed case for every method regardless of
applicability.

For invalid inputs, verify the documented error or rejection
behavior.

For supported inputs, verify the expected result and applicable
numerical properties.

Absence of a crash does not establish numerical correctness.

For bug fixes, verify that a regression test exercises the
original defect and would detect its reintroduction.

Record relevant cases that are absent, unverified, or not
applicable.

### 10. Verify mathematical properties and invariants

Identify mathematical properties that follow from the exact
method definition and assumptions.

Where applicable, evaluate:

- Symmetry.
- Invariance.
- Equivariance.
- Monotonicity.
- Conservation properties.
- Positivity.
- Normalization.
- Idempotence.
- Orthogonality.
- Scale relationships.
- Permutation behavior.
- Limiting behavior.
- Residual properties.

Verify that the selected mathematical properties are valid for
the reviewed variant and input conditions.

Do not assume a property applies to every method in the same
mathematical family.

Use property checks to supplement numerical reference comparisons
or as justified alternative evidence where the governing standard
permits them.

Record the properties established by each check and its limitations.

Passing selected invariants does not prove complete mathematical
or numerical correctness.

### 11. Verify every supported backend

Identify the supported capabilities of each backend for every
method in scope.

Inspect and execute the applicable shared contract tests.

Verify each supported backend against appropriate independent
numerical evidence.

Compare backend results using the documented comparison criteria.

Evaluate applicable differences involving:

- Supported data types.
- Floating-point precision.
- Device execution.
- Numerical algorithms.
- Accumulation order.
- Broadcasting.
- Missing-value behavior.
- Randomness.
- Convergence.
- Unsupported capabilities.

Verify that documented backend differences are tested explicitly.

Do not require identical implementation details or bitwise-identical
results when the governing contract permits numerical differences.

Do not treat agreement with another backend as a substitute for
independent validation.

Verify behavior when an optional backend dependency is absent.

Distinguish:

- Unsupported capabilities.
- Documented backend limitations.
- Confirmed backend defects.
- Backend behavior outside the supported contract.
- Unavailable backend verification.

A backend that is unavailable in the review environment remains
unverified unless other applicable evidence establishes the required
conclusion.

Do not silently exclude a supported backend from mandatory
verification.

### 12. Verify numerical aspects of vectorization

Apply the applicable numerical requirements from the vectorization
policy and vectorization verification guide.

Inspect relevant changes involving:

- Array shape transformations.
- Axis selection.
- Broadcasting.
- Masking.
- Reduction operations.
- Batch execution.
- Dtype promotion.
- Mutation and copying.
- Non-contiguous inputs.
- Boundary handling.

Compare vectorized implementations with small, understandable
loop-based references where applicable.

Ensure that the reference implements the intended mathematical
operation independently of the vectorized transformation being
verified.

Distinguish equivalence to a loop implementation from independent
verification of the underlying mathematical method.

Verify numerical equivalence using justified comparison criteria.

Identify changes in accumulation order, intermediate precision,
and numerical stability that may affect the result.

Do not treat faster execution as evidence of numerical equivalence.

Record numerical verification results separately from structural
vectorization diagnostics and performance measurements.

### 13. Verify reproducibility and determinism

Inspect the documented reproducibility requirements of the
reviewed methods.

Verify applicable:

- Explicit random seeds or random generators.
- Deterministic test fixtures.
- Test order independence.
- Repeated execution behavior.
- Thread configuration.
- Backend precision settings.
- Device-specific execution limitations.
- Initialization.
- Convergence criteria.
- Relevant dependency versions.

For stochastic methods, distinguish repeatability under fixed
execution conditions from correctness of the statistical behavior.

For parallel numerical methods, distinguish documented floating-point
variation from unexplained numerical instability.

Do not require universal bitwise determinism when the public
contract explicitly permits controlled variation.

Do not classify uncontrolled nondeterminism as acceptable merely
because the method is stochastic or parallel.

Verify that repeated executions satisfy the applicable documented
acceptance criteria.

Record material reproducibility limitations.

### 14. Execute the numerical validation tests

Identify the relevant validation tests and required execution
commands.

Run the applicable tests against the exact head candidate in the
established execution environment.

Run corresponding baseline tests where necessary to distinguish
existing defects from introduced regressions.

Record:

- Commands executed.
- Candidate identity.
- Tests selected.
- Tests collected.
- Passed tests.
- Failed tests.
- Skipped tests.
- Expected failures.
- Execution errors.
- Relevant environment details.

Inspect whether skipped or deselected tests affect mandatory
validation coverage.

Do not report a required backend or method as verified when its
tests were skipped.

Do not report a successful test command as complete verification
without inspecting its relevant coverage and limitations.

Distinguish test failures attributable to the reviewed project
from environmental execution failures.

When a test cannot be executed, report the reason and the
affected requirement.

### 15. Perform independent numerical spot checks

For each numerical method in scope, select representative inputs
for independent verification, including at least one challenging
case where applicable.

Choose cases based on:

- Mathematical contract.
- Numerical risk.
- Changed execution paths.
- Conditioning.
- Boundary behavior.
- Supported dtypes.
- Backend differences.
- Known limitations.

Establish expected results or mathematical properties independently
of the reviewed implementation.

Use available suitable analytical, published, independently
validated, or high-precision references.

Do not derive expected results from the observed candidate output.

Verify that the selected reference is appropriate for the method
variant and tested input conditions.

Execute the actual reviewed public implementation.

Record:

- Method and backend.
- Input data.
- Parameter values.
- Expected result or property.
- Reference source.
- Reference precision.
- Observed result.
- Comparison criteria.
- Absolute and relative error, where meaningful.
- Verification status.
- Relevant limitations.

When no suitable independent reference is available, consider
other defensible checks permitted by the governing standard.

Document the properties established by those checks and the
remaining uncertainty.

If mandatory independent verification cannot be completed, mark
the affected review as incomplete and apply the governing
acceptance requirements.

Do not claim independent correctness based solely on agreement
with base, another backend, or the delegated upstream call.

### 16. Perform numerical regression comparisons

Evaluate public numerical methods present at both base and head
using a fixed, reproducible set of inputs within the established
review scope.

Include methods not directly modified when shared changes may
affect their results.

Use equivalent:

- Input values.
- Parameter values.
- Mathematical variants.
- Backend configurations.
- Dtypes.
- Randomness configuration.
- Numerical precision.
- Execution conditions.

Record unavoidable differences in execution conditions.

Compare the results according to the applicable documented
numerical criteria.

Inspect material changes involving:

- Numerical values.
- Shapes and dtypes.
- Missing-value propagation.
- Finite and non-finite results.
- Exception behavior.
- Convergence.
- Residuals.
- Numerical stability.
- Reproducibility.

Report every difference exceeding the applicable comparison
criteria.

Determine whether the difference represents:

- Introduced numerical regression.
- Correction of previously incorrect behavior.
- Existing numerical defect.
- Documented mathematical contract change.
- Documented backend or environment difference.
- Expected stochastic or floating-point variation.
- Unexplained numerical difference.

Use independent evidence to establish the correct interpretation
where possible.

Do not assume the previous implementation produced the correct
result.

Do not classify every changed result as a regression.

An unexplained material difference must remain visible in the
report and must not be dismissed solely because the candidate
tests pass.

When the correct result cannot be established, report the
uncertainty without claiming that either implementation is
mathematically correct.

Apply the governing requirements concerning unexplained numerical
changes and release acceptance.

### 17. Verify numerical change documentation

Inspect the affected theory documentation, public API documentation,
and changelog where applicable.

Verify that material numerical changes are documented according to
the governing project requirements.

Include applicable changes to:

- Mathematical definitions.
- Numerical algorithms.
- Expected accuracy.
- Default parameters.
- Supported dtypes.
- Backend behavior.
- Convergence criteria.
- Error handling.
- Missing-value behavior.
- Known numerical limitations.
- Previously incorrect results.

Verify that corrected numerical results are described accurately.

Do not describe a numerical correction as an implementation
optimization when it changes user-visible results.

Do not claim improved accuracy, stability, or precision without
appropriate supporting evidence.

Verify that documented limitations remain consistent with the
observed numerical behavior.

### 18. Determine validation completeness and verdict

Reconcile:

- Method and backend coverage.
- Mathematical and numerical contracts.
- Required validation evidence.
- Reference independence.
- Comparison criteria.
- Representative and adverse cases.
- Adapter verification.
- Backend correctness.
- Vectorization equivalence.
- Reproducibility.
- Executed tests.
- Independent spot checks.
- Regression comparisons.
- Numerical change documentation.

Determine the review completeness and verdict using the shared
report format.

Distinguish:

- Confirmed numerical defects.
- Confirmed contract violations.
- Missing mandatory project validation evidence.
- Unjustified validation weakening.
- Confirmed regressions.
- Corrected numerical behavior.
- Unexplained numerical differences.
- Unavailable verification.
- Environmental limitations.
- Optional improvement opportunities.

A confirmed absence of required independent validation evidence
in the project is a blocking finding.

An inability to inspect or execute existing evidence does not
establish that the project lacks that evidence.

Unavailable mandatory verification makes the review incomplete
unless the governing project standards establish the missing
verification itself as a blocking condition.

A confirmed blocking condition takes precedence over incomplete
review coverage.

Do not report a positive review verdict when mandatory numerical
verification remains incomplete.

## What to report

### Blocking findings

Report as blocking, according to the governing code review
conventions and numerical validation requirements:

- Incorrect results for supported inputs.
- Violations of mandatory mathematical or numerical contracts.
- Missing required independent numerical validation evidence.
- Circular references presented as independent validation.
- Invalid numerical reference values.
- Unjustified comparison criteria that invalidate required evidence.
- Unjustified weakening of mandatory validation.
- Missing mandatory validation cases or backend coverage.
- Confirmed numerical regressions.
- Confirmed adapter translation defects.
- Confirmed backend contract violations.
- Incorrect vectorized numerical behavior.
- Violations of mandatory reproducibility requirements.
- Unexplained numerical changes that block acceptance under the
  governing requirements.

For every incorrect result, provide the input conditions, expected
result, observed result, comparison criteria, and independent
reference evidence.

When a blocking condition results from missing mandatory
verification, identify it as such.

Do not present unavailable verification as a confirmed incorrect
numerical result.

### Non-blocking findings

Report as non-blocking unless a mandatory requirement or material
numerical impact requires a blocking classification:

- Additional useful independent reference cases.
- Opportunities to improve already adequate numerical diagnostics.
- Additional optional dtype or parameter coverage.
- Improvements to reproducibility guidance.
- Additional mathematical property checks.
- Clearer documentation of justified tolerances.
- Opportunities to improve reference provenance presentation.
- Additional verification of documented numerical limitations.

Do not classify a mandatory numerical requirement as non-blocking
merely because the implementation passes its existing tests.

### Unverified requirements

Record unavailable evidence and inconclusive checks using the
shared evidence statuses.

When a result appears incorrect but the correct result cannot
be established, use `question:` and report the observed result,
suspected issue, and missing reference evidence.

Apply the governing completeness and acceptance requirements
independently of the finding prefix.

Distinguish a suspicious result from a confirmed numerical
defect.

Do not invent expected results, tolerances, or mathematical
guarantees to resolve an uncertainty.

## Evidence requirements

For every numerical correctness finding, provide:

- Method and canonical identifier, where applicable.
- Candidate commit SHA.
- Backend and relevant dependency versions.
- Input data, shape, dtype, and parameter values.
- Applicable mathematical definition.
- Expected result or mathematical property.
- Independent reference and its provenance.
- Reference precision and limitations.
- Observed result.
- Absolute and relative error, where meaningful.
- Applicable comparison criteria.
- Explanation of the numerical defect and its impact.

For every regression finding, additionally provide:

- Base and head commit SHAs.
- Base and head execution environments.
- Base and head results.
- Differences in execution conditions.
- Independent evidence used to classify the change.
- Effect on the documented contract.

For every tolerance finding, provide:

- Test and comparison location.
- Applicable numerical contract.
- Existing comparison criteria.
- Changed comparison criteria, when applicable.
- Relevant scale, precision, and conditioning.
- Evidence establishing why the criterion is inadequate.

For every missing validation requirement, provide:

- Governing requirement.
- Affected method, backend, or execution condition.
- Evidence inspected.
- Missing or insufficient verification.
- Effect on acceptance and review completeness.

Do not claim an exhaustive numerical correctness proof based on
finite test coverage.

## Role-specific report requirements

In addition to the shared report requirements, include:

- Reviewed methods and mathematical variants.
- Base and head revisions and environment details.
- Required validation evidence inventory.
- Independent reference classifications and provenance.
- Comparison criteria and tolerance verification.
- Changes to validation strength.
- Representative and adverse case coverage.
- Mathematical property verification.
- Adapter integration verification.
- Supported backend verification.
- Vectorization equivalence results.
- Reproducibility findings.
- Executed numerical validation tests.
- Independent numerical spot checks.
- Regression comparison results.
- Numerical change documentation findings.
- Unverified requirements and numerical limitations.

Use the following structure for required evidence coverage:

| Method | Backend | Requirement | Evidence location | Evidence status | Limitations |
| --- | --- | --- | --- | --- | --- |

Use the following structure for numerical reference verification:

| Method | Reference | Reference type | Independence | Precision | Evidence status |
| --- | --- | --- | --- | --- | --- |

Use the following structure for numerical comparisons:

| Method | Backend | Case | Dtype | Expected result | Observed result | Criteria | Evidence status |
| --- | --- | --- | --- | --- | --- | --- | --- |

Use the following structure for regression comparisons:

| Method | Backend | Case | Base result | Head result | Difference | Classification | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |

Use the following structure for backend verification:

| Method | Backend | Contract coverage | Independent reference coverage | Evidence status | Limitations |
| --- | --- | --- | --- | --- | --- |

Keep documented expectations, independent reference results,
observed results, regression baselines, and inferred properties
distinguishable.

Use the shared evidence statuses, completeness rules, verdict
precedence, and finding prefixes.

## Relationship to other skills

Use complementary skills according to their responsibilities:

- `theory-review` evaluates mathematical definitions, scientific
  reasoning, source verification, and theory documentation.
- `api-consistency-review` evaluates public contracts, compatibility,
  and interface consistency.
- `test-adequacy-review` evaluates the ability of tests to detect
  meaningful defects and regressions.
- `architecture-review` evaluates backend and dependency boundaries.
- `benchmark-review` evaluates empirical performance claims.
- `conventions-audit` evaluates the consistency of governing
  numerical requirements.
- `code-review` evaluates the correctness and quality of the
  overall implementation change.

Do not substitute passing tests for independent numerical
verification.

Do not substitute mathematical documentation review for actual
implementation validation.

Do not substitute backend agreement for independent correctness
evidence.

Do not substitute benchmark measurements for numerical validation.

## Read-only operation

The review is read-only with respect to the reviewed working tree
and remote repository state.

Use isolated temporary environments, diagnostic scripts,
independent calculations, and verification artifacts outside the
reviewed working tree.

Preserve reproducible evidence before removing task-owned
temporary resources.

Do not modify implementation code, tests, reference values,
tolerances, backend configuration, documentation, or numerical
requirements as part of the review.

Do not weaken assertions, change expected results, or relax
acceptance criteria to obtain successful verification.

Do not silently install additional reference dependencies or
modify project dependencies.

Report the affected numerical requirement, supporting evidence,
scientific or user-visible impact, and outstanding verification
conditions.

Implement corrections only when the user explicitly authorizes
a separate implementation task.

After subsequent changes, repeat affected reference comparisons,
backend checks, regression comparisons, and numerical validation
against the updated candidate.