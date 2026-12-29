---
name: test-adequacy-review
description: 'Use this skill to review whether Axilentra tests protect documented behavior and detect meaningful defects and regressions: verify behavior-to-test traceability, contract coverage, regression tests, controlled mutations, validation strength, determinism, test execution, and documented examples.'
---

# Review test adequacy

Represent a tester whose primary concern is whether future changes
that break supported behavior will be detected by the project tests.

Evaluate whether the test suite provides meaningful protection against
functional defects, contract violations, numerical errors, and
regressions.

A passing test suite does not establish that its tests would detect
incorrect behavior.

The governing documents are:

- [Python testing conventions](../../../docs/TESTING_PYTHON_CONVENTIONS.md).
- [Implementation checklist](../../../docs/IMPLEMENTATION_CHECKLIST.md).

Apply the following additional requirements where relevant:

- [Numerical validation standard](../../../docs/NUMERICAL_VALIDATION_STANDARD.md).
- [API stability policy](../../../docs/API_STABILITY_POLICY.md).
- [Backend contract](../../../docs/architecture/backend_contract.md).
- [Vectorization policy](../../../docs/VECTORIZATION_POLICY.md).
- [Vectorization verification guide](../../../docs/VECTORIZATION_TESTING.md).
- [Tutorial conventions](../../../docs/TUTORIALS_CONVENTIONS.md).
- [Theory documentation standard](../../../docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md).

The governing documents remain the source of truth for mandatory
testing requirements.

General test code style and implementation quality belong primarily
to the `code-review` skill.

Report using the shared
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Review principles

Distinguish:

- Test existence.
- Test execution.
- Behavior coverage.
- Assertion strength.
- Regression protection.
- Contract coverage.
- Numerical reference validity.
- Mutation sensitivity.
- Test determinism.
- Documentation example verification.

These properties require different types of evidence.

A test that exists but is never collected or executed does not provide
effective protection in the intended validation workflow.

A passing test does not necessarily verify the behavior suggested by
its name.

A failing test after a mutation does not establish regression
protection unless the failure is attributable to the intended
behavioral violation.

A coverage percentage does not establish assertion quality or
behavioral completeness.

Agreement between a test and an incorrect implementation does not
establish correctness.

Do not treat LLM-generated expected results or assertions as verified
test evidence.

## Procedure

### 1. Establish the review scope

Obtain the resolved base and head commit SHAs from the review
coordinator.

For a standalone review, resolve the requested comparison revisions
before beginning the review.

Record:

- Original base and head refs.
- Resolved commit SHAs.
- Comparison strategy.
- Package version.
- Changed implementation and test components.
- Applicable testing requirements.
- Relevant execution environment.
- Review limitations.

Inspect the changes under `src/` and `tests/`.

Extend the review scope to other changes affecting behavior or
test effectiveness, including:

- Packaging configuration.
- Dependency declarations.
- Test configuration.
- Test discovery and collection.
- Makefile validation targets.
- CI workflows.
- Test fixtures and reference data.
- Backend configuration.
- Public API contracts.
- Documentation examples.
- Tutorials.

Include indirectly affected behavior even when its implementation
files have not changed.

For an initial release, evaluate the applicable current-state
testing requirements without inventing a regression baseline.

Do not silently substitute another revision.

### 2. Establish the test execution environment

Prepare an isolated environment corresponding to the exact reviewed
candidate.

Verify that the imported package originates from the intended
candidate installation or checkout.

Record relevant:

- Python version.
- Package version and commit SHA.
- Test framework version.
- Dependency versions.
- Backend availability.
- Optional dependency configuration.
- Test selection and configuration.
- Relevant platform and execution conditions.

Prevent accidental imports from another checkout or installation.

Use equivalent execution conditions for comparisons between base
and head where possible.

Record environmental differences that affect comparability.

Perform trial modifications and mutation experiments only in
task-owned scratch copies outside the reviewed working tree.

### 3. Identify changed and affected behavior

Derive the behavior inventory from the implementation changes and
governing contracts.

Do not rely solely on commit messages, pull request descriptions,
or test names.

Identify applicable:

- New public behavior.
- Changed public behavior.
- Changed internal logic.
- Fixed defects.
- New or changed error paths.
- Boundary behavior.
- Changed defaults.
- Numerical behavior.
- Backend-specific behavior.
- Dependency availability behavior.
- Registry behavior.
- Compatibility changes.
- Changes to previously established guarantees.

Include behavior affected by shared utilities, dependencies,
configuration, and indirect execution paths.

For each behavior, identify:

- Implementation location.
- Applicable documented contract.
- Expected observable behavior.
- Conditions under which the behavior applies.
- Relevant mandatory testing requirements.

Do not invent a behavioral contract when the governing documentation
does not establish one.

Report unresolved contract ambiguity and its effect on test adequacy.

### 4. Map behavior to protective tests

Map every material changed or affected behavior to the tests that
should detect a violation of that behavior.

Inspect the actual test inputs, fixtures, execution paths, and
assertions.

Do not infer protection solely from:

- Test names.
- Test file names.
- Coverage reports.
- The presence of a corresponding test module.
- Successful test execution.
- A test invoking the affected function.

For every behavior-to-test mapping, identify:

- Affected behavior.
- Relevant test location.
- Tested input conditions.
- Expected outcome.
- Relevant assertion.
- Defect or regression that the test should detect.
- Applicable test execution conditions.

Classify the mapping as:

- `protected`: sufficient evidence establishes meaningful test
  protection for the identified behavior.
- `partially protected`: some required conditions or outcomes are
  tested, but material coverage remains incomplete.
- `unprotected`: the required behavior is not adequately tested.
- `unknown`: the available evidence is insufficient to establish
  test protection.

Distinguish source-based conclusions from experimentally confirmed
test sensitivity.

A single test may protect multiple behaviors.

A behavior may require multiple tests to establish adequate
protection.

Do not require a separate test function for every individual
behavior when parametrization or a shared contract test provides
appropriate protection.

### 5. Verify mandatory contract coverage

Evaluate test coverage against the governing testing conventions
and applicable project requirements.

Inspect relevant coverage for:

- Valid inputs.
- Invalid inputs.
- Boundary and adverse cases.
- Public API contracts.
- Registry contracts.
- Backend contracts.
- Numerical correctness.
- Vectorization.
- Reproducibility.
- Regression behavior.
- Optional dependency handling.

For public interfaces, verify that tests protect documented
observable behavior rather than unnecessary internal implementation
details.

For registry functionality, verify applicable identity validation,
catalog associations, duplicate handling, empty-state behavior,
and public discovery or lookup contracts.

For backends, verify that shared contract tests cover each supported
implementation and its declared capabilities.

Inspect explicit tests for documented backend differences and
unsupported capabilities.

Do not treat a silently skipped required backend case as verified.

Distinguish controlled fixtures and test doubles from actual product
methods.

Do not treat successful fixture-based contract tests as evidence
that real numerical implementations satisfy those contracts.

Apply the numerical validation standard to new or changed numerical
methods.

Apply the vectorization verification requirements where relevant.

Do not require tests for planned functionality that has not been
implemented and is not required by the current delivery scope.

### 6. Verify test discovery and execution coverage

Inspect the mechanisms responsible for collecting and executing
the project tests.

Evaluate applicable:

- Pytest configuration.
- Test discovery rules.
- Test directory exclusions.
- Marker configuration.
- Parametrization.
- Fixture availability.
- Makefile validation targets.
- CI test commands.
- Supported environment matrices.
- Backend-specific execution.
- Conditional test selection.

Identify tests that exist but are not executed through the intended
validation workflow.

Inspect the reasons for excluded, skipped, deselected, and
expected-failure tests.

Distinguish:

- Intentionally separate test suites.
- Documented unsupported execution conditions.
- Legitimate optional test exclusions.
- Missing execution prerequisites.
- Incorrect test selection.
- Silently omitted mandatory coverage.

Do not assume that `make check` executes every test in the repository.

Verify separately required test targets when applicable.

A successful command does not establish that every mandatory test
was collected and executed.

### 7. Establish the mutation verification scope

Use targeted mutation experiments or controlled behavioral reversions
to confirm selected behavior-to-test mappings.

Prioritize:

- Fixed defects.
- Changed public behavior.
- Numerical correctness requirements.
- Error handling.
- Boundary behavior.
- Backend selection and isolation.
- Complex conditions.
- High-risk regression paths.
- Weak or ambiguous assertions.

Use the smallest meaningful mutation that violates the intended
behavior or reproduces the relevant defect.

Do not introduce unrelated implementation changes.

Prefer direct behavioral mutations over mutations that merely
prevent the package or test suite from loading.

Do not require exhaustive mutation testing of the entire repository.

Record the mutation selection strategy and its limitations.

Use existing approved tools and simple controlled edits in the
scratch environment.

Do not install additional mutation-testing frameworks without
applicable authorization.

For mappings not verified through mutation, record whether the
conclusion is based on source inspection, existing regression
evidence, or another appropriate verification method.

### 8. Establish a clean mutation baseline

Before applying each mutation, establish an unmodified candidate
state in the scratch environment.

Verify the candidate identity and relevant source files.

Run the selected test or test group against the unmodified
implementation.

Confirm that:

- The intended tests are collected.
- The relevant tests execute.
- The selected tests pass.
- The relevant fixtures initialize successfully.
- The intended package implementation is loaded.
- No unresolved environmental failure prevents the experiment.

Record the executed command and actual result.

A mutation experiment requires a passing and applicable baseline.

If the selected test fails before the mutation, do not classify
its subsequent failure as successful mutation detection.

Record the existing failure separately.

When a reliable baseline cannot be established, classify the
mutation experiment as inconclusive or not run.

### 9. Execute controlled mutation experiments

Apply one controlled mutation at a time in the scratch copy.

Record:

- Mutated file and location.
- Original behavior.
- Intended behavioral violation.
- Exact mutation or reproducible mutation description.
- Selected protective tests.
- Expected test failure mechanism.

Verify that the mutation actually changes the intended behavior.

Run the same selected tests using comparable execution conditions.

Do not change the tests, assertions, fixtures, dependency
configuration, or acceptance criteria merely to make the mutation
experiment succeed.

Inspect the actual test result and relevant failure output.

Determine whether the failure is attributable to the intended
behavioral violation.

A mutation is not successfully detected merely because execution
fails.

Distinguish a meaningful behavioral failure from:

- Syntax errors.
- Unrelated import errors.
- Test collection errors.
- Unrelated fixture initialization failures.
- Environmental failures.
- Timeouts unrelated to the evaluated requirement.
- Failures caused by unrelated assertions.
- Test framework failures.

An error, timeout, or initialization failure may count as detection
only when it directly establishes a violation of the behavior
being evaluated.

For example, failure to import the base package may be meaningful
when the tested contract specifically requires base package import
without optional dependencies.

Do not classify an unrelated execution failure as meaningful
regression protection.

### 10. Classify mutation outcomes

Use the following mutation verification statuses:

- `killed`: the mutation violates the intended behavior, and an
  applicable protective test detects that violation.
- `survived`: the mutation violates the intended behavior, but the
  selected protective tests pass.
- `equivalent`: the mutation does not alter the evaluated observable
  behavior under the applicable contract.
- `invalid`: the mutation prevents a meaningful experiment without
  establishing the intended behavioral violation.
- `inconclusive`: the available evidence does not establish mutation
  sensitivity reliably.
- `not run`: the mutation experiment was not performed.

A `killed` result requires:

- A passing unmodified baseline.
- A meaningful behavioral mutation.
- Execution of the intended protective test.
- Evidence connecting the failure to the intended violation.
- Successful restoration of the candidate state.

A `survived` result requires evidence that the mutation actually
violates the evaluated contract.

Do not classify a mutation as equivalent merely because the tests
continue to pass.

Do not classify a surviving mutation as proof that the entire test
suite lacks protection when only a subset of tests was executed.

Determine whether another applicable test protects the behavior
before establishing a complete protection gap.

An invalid or inconclusive mutation does not establish that the
associated behavior is protected or unprotected.

Record the evidence supporting each classification.

### 11. Restore and verify the scratch environment

After each mutation experiment, restore the original candidate
implementation in the scratch copy or discard the mutated copy and
create a fresh one.

Verify that no previous mutation remains.

Account for material generated artifacts, import caches, build
artifacts, and process state that could affect subsequent execution.

Use a fresh execution process where necessary.

Rerun the selected baseline tests after restoration.

Confirm that the restored implementation produces the expected
baseline result.

If restoration fails or the baseline cannot be reproduced, report
the mutation experiment as inconclusive until the discrepancy is
resolved.

Do not continue unrelated mutation experiments using a contaminated
scratch environment.

Preserve reproducible mutation evidence before removing temporary
resources.

Never apply trial mutations to the reviewed working tree.

Do not use destructive repository commands outside task-owned
scratch resources.

### 12. Verify regression tests for fixed defects

For every fixed defect in scope, identify the corresponding
regression test.

Verify that the test exercises the original failure conditions
and asserts the corrected observable behavior.

Where practical, demonstrate that the test fails against the
previously defective implementation and passes against the corrected
implementation.

Use either:

- The exact relevant defective implementation.
- A controlled reintroduction of the original defect.

When testing against base, ensure that the regression test can
execute against the earlier implementation meaningfully.

A failure caused by the absence of a newly introduced interface
does not automatically reproduce the original defect.

Distinguish:

- Reproduction of the original defect.
- Detection of a related contract violation.
- Failure caused by incompatibility with the earlier revision.
- Failure unrelated to the corrected behavior.

If direct defect reproduction is impractical, inspect the regression
test and supporting evidence.

Record why experimental reproduction was not performed.

A regression test must protect the corrected behavior rather than
merely execute the corrected code path.

### 13. Inspect changes to test protection

Compare the relevant tests and validation configuration between
base and head.

Identify:

- Removed tests.
- Removed parametrized cases.
- Reduced input coverage.
- Removed boundary or adverse cases.
- Reduced backend coverage.
- Removed regression assertions.
- Weakened assertions.
- Increased numerical tolerances.
- Changed expected results.
- New skips or expected failures.
- Broadened skip conditions.
- Removed test targets.
- Changes to CI test selection.
- Replacement of independent reference evidence.
- Increased reliance on mocks or test doubles.

Determine whether each material reduction in protection is justified.

A test removal may be appropriate when another test provides
equivalent or stronger protection.

A changed expected result may be appropriate when supported by a
verified correction or an authorized contract change.

A tolerance increase may be appropriate when independently justified
according to the numerical validation standard.

Do not classify every test modification as a defect solely because
implementation and tests changed together.

Verify that changed tests reflect the intended documented contract
rather than merely accepting the current implementation output.

Report unjustified reductions in mandatory test protection as
blocking findings.

### 14. Verify assertion strength and reference quality

Inspect whether assertions would detect relevant incorrect results.

Identify applicable weaknesses such as:

- Assertions that only check for successful execution.
- Assertions that only check object existence.
- Assertions that ignore returned values.
- Assertions that ignore required shapes or dtypes.
- Broad exception assertions that accept unrelated failures.
- Assertions that check the implementation against itself.
- Expected values generated by the implementation under test.
- Tests that mock the behavior they are intended to verify.
- Tests that accept any output satisfying a trivial condition.
- Assertions that permit incorrect missing-value behavior.
- Assertions that ignore required backend-specific differences.

Evaluate each assertion against the behavior it is intended to
protect.

Do not require every test to verify every possible property of
the result.

A focused test may legitimately verify only one contract property
when other tests protect the remaining properties.

For numerical tests, inspect independence and provenance of expected
results and the justification of comparison criteria.

Apply the numerical validation standard.

Use the `numerical-validation-review` skill when detailed independent
mathematical or numerical verification is required.

Do not substitute mutation sensitivity for independent numerical
correctness.

### 15. Verify error and boundary protection

Evaluate tests for documented invalid inputs, boundary conditions,
and failure paths.

Verify applicable:

- Exception types.
- Relevant exception messages.
- Invalid parameter rejection.
- Unsupported capability rejection.
- Invalid shapes and dtypes.
- Missing dependency behavior.
- Numerical failure conditions.
- Empty and degenerate inputs.
- Missing and non-finite values.
- Boundary parameter values.

Check that error assertions verify the intended failure rather than
accepting an unrelated exception.

When the public contract requires an actionable error message,
verify that the test protects its relevant meaning.

Do not require brittle exact message matching when the governing
contract does not guarantee exact wording.

Distinguish meaningful error message verification from unnecessary
coupling to incidental implementation text.

Confirm that boundary tests establish the expected observable
behavior rather than merely demonstrating absence of a crash.

### 16. Verify determinism and test isolation

Inspect sources of potential test instability, including:

- Uncontrolled randomness.
- Dependence on wall-clock time.
- Dependence on execution order.
- Shared mutable fixtures.
- Persistent global state.
- Uncontrolled environment variables.
- Network access.
- Machine-specific paths.
- Installed optional dependencies.
- Hardware-dependent behavior.
- Uncontrolled thread configuration.
- Temporary files left by other tests.
- External services.
- Test execution timing.

Verify that randomness is controlled appropriately for the tested
behavior.

For stochastic methods, distinguish deterministic execution of the
test from the statistical acceptance criterion used to evaluate the
method.

Use repeated execution or isolated execution when necessary to
investigate a suspected flaky test.

Do not treat one successful rerun as proof that a test is
deterministic.

Distinguish:

- Confirmed flaky behavior.
- Confirmed test order dependence.
- Confirmed environment dependence.
- Potential instability identified through source inspection.
- Documented and justified execution requirements.
- Unavailable verification.

Do not require an arbitrary universal repetition count.

Record the actual repetition count, execution conditions, and
observed outcomes when repeated testing is performed.

### 17. Execute the applicable validation targets

Run the standard project validation:

    make check

Record the actual command result and relevant test execution
summary.

For release preparation or changes affecting release tests, run
the separately required release validation:

    make test-release

Run other applicable mandatory validation targets according to
the governing project requirements.

Inspect the actual test execution coverage.

Record:

- Commands executed.
- Candidate identity.
- Tests collected.
- Tests executed.
- Passed tests.
- Failed tests.
- Skipped tests and their reasons.
- Expected failures and unexpected passes.
- Deselected tests.
- Collection errors.
- Environmental failures.
- Relevant execution limitations.

Do not claim that a required test passed when it was skipped,
deselected, or not collected.

Distinguish a test failure from a preceding static analysis failure
that prevented the test suite from executing.

If a compound validation command stops before reaching the tests,
record which stages executed and which did not.

When required validation cannot be completed, report the reason
and its effect on review completeness.

### 18. Verify documented examples and tutorials

Run:

    make docs-check

Run:

    make -C tutorials/notebooks verify

Perform additional example execution required by the applicable
documentation standards.

Distinguish:

- Documentation build success.
- Notebook execution success.
- Docstring example execution.
- Execution of guide examples.
- Execution of theory documentation examples.
- Verification of documented example outputs.

Inspect what each validation target actually executes.

Do not treat a successful documentation build as proof that every
documented Python example ran.

Establish that the tutorial or example environment uses the
intended candidate package.

Do not report results from another installed version as validation
of the reviewed candidate.

When an execution command stops after the first failure, identify
which examples completed, which failed, and which were not reached.

Do not report examples not reached by the command as executed.

Use additional targeted execution where practical and required.

Do not silently repair examples or substitute different code and
report the original examples as successful.

Distinguish confirmed example defects from unavailable execution
prerequisites.

Use the applicable documentation standards to determine whether
missing example verification prevents acceptance.

### 19. Evaluate coverage metrics

Inspect available coverage information when useful for identifying
potentially untested behavior.

Distinguish:

- Statement coverage.
- Branch coverage.
- Function or method coverage.
- Input coverage.
- Contract coverage.
- Mutation sensitivity.

Use coverage reports as supporting context and investigation aids.

Do not report a coverage percentage alone as evidence of test
adequacy or inadequacy.

Do not establish an arbitrary coverage threshold not defined by
the governing project requirements.

A fully covered statement may still be protected by ineffective
assertions.

An uncovered statement is not automatically a defect when it is
outside the supported behavior or applicable testing requirements.

When coverage identifies an untested mandatory behavior, report
the behavior and missing protection rather than merely reporting
the percentage.

### 20. Determine review completeness and verdict

Reconcile:

- Changed and affected behavior inventory.
- Behavior-to-test mappings.
- Mandatory contract coverage.
- Test discovery and execution coverage.
- Mutation verification results.
- Scratch restoration results.
- Regression test evidence.
- Changes to test protection.
- Assertion strength.
- Numerical reference quality.
- Error and boundary protection.
- Determinism and test isolation.
- Executed validation targets.
- Documentation and tutorial execution.
- Unverified requirements.

Determine the review completeness and verdict using the shared
report format.

Distinguish:

- Confirmed missing mandatory tests.
- Confirmed insufficient assertions.
- Confirmed regression protection gaps.
- Confirmed test execution failures.
- Confirmed unjustified reductions in protection.
- Optional test improvement opportunities.
- Unavailable verification.
- Inconclusive mutation experiments.
- Environmental limitations.

An unperformed optional mutation experiment does not automatically
make the review incomplete.

Unavailable mandatory verification makes the review incomplete
unless the governing project standards establish the missing
verification itself as a blocking condition.

A confirmed blocking condition takes precedence over incomplete
review coverage.

Do not claim complete protection when mandatory behavioral or
contract coverage remains unverified.

## What to report

### Blocking findings

Report as blocking, according to the governing code review
conventions and applicable testing requirements:

- Changed behavior lacking required protective tests.
- Fixed defects lacking required regression tests.
- Confirmed ineffective assertions for mandatory behavior.
- Confirmed missing mandatory contract coverage.
- Missing required numerical reference tests.
- Circular expected results presented as independent validation.
- Missing mandatory backend verification.
- Unjustified removal or weakening of required test protection.
- Confirmed mandatory tests omitted from their intended validation
  workflow.
- Confirmed nondeterminism or execution order dependence that
  violates the governing testing conventions.
- Confirmed failing documented examples.
- Missing mandatory example verification when the applicable
  standard makes it a blocking condition.

For a missing or ineffective test, identify the affected behavior,
implementation location, required contract, missing test case,
and supporting evidence.

Describe the test that is needed without implementing it.

Do not classify a surviving mutation as blocking without
establishing a relevant mandatory protection gap.

### Non-blocking findings

Report as non-blocking unless a mandatory requirement or material
impact requires a blocking classification:

- Additional useful test cases.
- Improvements to already adequate assertion diagnostics.
- Additional optional parametrization.
- Opportunities to simplify redundant tests.
- Potential test instability requiring further investigation.
- Improvements to test readability that affect reviewability.
- Additional mutation verification opportunities.
- Improvements to optional test coverage.
- Opportunities to improve reproducibility documentation.

General test style findings belong primarily to `code-review`.

Do not classify missing mandatory test protection as non-blocking
merely because the existing test suite passes.

### Unverified requirements

Record unavailable evidence and inconclusive checks using the
shared evidence statuses.

Include:

- Unavailable candidate revisions.
- Missing execution environments.
- Failed mutation baselines.
- Invalid or inconclusive mutation experiments.
- Unavailable optional dependencies.
- Unexecuted mandatory tests.
- Unverified example execution.
- Incomplete test collection evidence.

Do not classify an environmental limitation as a confirmed project
defect without supporting evidence.

Do not report an invalid mutation as a successfully detected defect.

Preserve confirmed blocking findings even when other parts of
the review remain incomplete.

## Evidence requirements

For every test protection finding, provide:

- Affected behavior.
- Implementation location.
- Applicable documented contract.
- Relevant testing requirement.
- Existing protective tests, if any.
- Relevant input and execution conditions.
- Actual assertions or missing assertions.
- Explanation of the protection gap.
- Supporting source or execution evidence.

For every mutation experiment, provide:

- Candidate commit SHA.
- Mutation location.
- Original and mutated behavior.
- Exact mutation or reproducible description.
- Selected test or test group.
- Baseline command and result.
- Mutated command and result.
- Relevant failure output, when applicable.
- Explanation connecting the failure to the intended violation.
- Restoration result.
- Restored baseline result.
- Mutation classification.
- Experiment limitations.

For every fixed defect, identify the original failure conditions
and the evidence that the regression test protects the corrected
behavior.

For every reduced protection finding, provide the base and head
test behavior, the applicable requirement, and the justification
or missing justification for the change.

For every test execution coverage finding, provide the relevant
collection rules, configuration, selected tests, and observed
execution evidence.

Do not claim test effectiveness solely from successful execution,
coverage metrics, test names, or an unexplained non-zero exit code.

## Role-specific report requirements

In addition to the shared report requirements, include:

- Reviewed behavior inventory.
- Applicable mandatory testing requirements.
- Behavior-to-test mappings.
- Contract coverage.
- Test discovery and execution coverage.
- Mutation selection strategy.
- Mutation baseline results.
- Mutation verification results.
- Scratch restoration verification.
- Regression test findings.
- Changes to test protection.
- Assertion and reference quality findings.
- Error and boundary coverage.
- Determinism and test isolation findings.
- Executed validation targets.
- Documentation example and tutorial execution results.
- Coverage metrics, when relevant.
- Unverified requirements and review limitations.

Use the following structure for behavior-to-test mappings:

| Behavior | Contract | Protective test | Protection status | Evidence | Limitations |
| --- | --- | --- | --- | --- | --- |

Use the following structure for mutation experiments:

| Behavior | Mutation | Selected tests | Baseline | Mutated result | Restored baseline | Classification |
| --- | --- | --- | --- | --- | --- | --- |

Use the following structure for mandatory test coverage:

| Requirement | Method or component | Applicable tests | Execution status | Evidence status |
| --- | --- | --- | --- | --- |

Use the following structure for changes to test protection:

| Test or behavior | Base protection | Head protection | Justification | Finding |
| --- | --- | --- | --- | --- |

Use the following structure for example execution:

| Example or tutorial | Candidate identity | Execution command | Actual result | Evidence status |
| --- | --- | --- | --- | --- |

Keep source-based assessments, experimentally confirmed protection,
executed validation, and unverified assumptions distinguishable.

Use the shared evidence statuses, completeness rules, verdict
precedence, and finding prefixes.

## Relationship to other skills

Use complementary skills according to their responsibilities:

- `code-review` evaluates implementation correctness and general
  test code quality.
- `numerical-validation-review` evaluates independent numerical
  correctness and reference quality.
- `api-consistency-review` evaluates public contracts and
  compatibility.
- `architecture-review` evaluates structural and dependency
  boundaries.
- `theory-review` evaluates mathematical and scientific correctness.
- `new-user-review` evaluates documented examples through the
  first-time user journey.
- `benchmark-review` evaluates performance measurements and
  performance regression evidence.
- `conventions-audit` evaluates the consistency and executability
  of governing testing requirements.

Do not substitute passing tests for independent numerical
verification.

Do not substitute test adequacy review for implementation review.

Do not substitute mutation sensitivity for complete behavioral
coverage.

## Read-only operation

The review is read-only with respect to the reviewed working tree
and remote repository state.

Controlled mutations, behavioral reversions, diagnostic scripts,
temporary environments, and generated verification artifacts are
permitted only inside task-owned scratch resources outside the
reviewed working tree.

Preserve evidence required to reproduce findings before removing
temporary resources.

Restore or discard every mutated scratch copy.

Remove task-owned temporary resources after verification.

Do not remove or modify resources that existed before the review.

Do not modify the reviewed implementation, tests, fixtures,
reference values, tolerances, configuration, or documentation as
part of the review.

Do not introduce permanent mutation-testing dependencies or
configuration without separate implementation authorization.

Do not weaken assertions, change expected results, or skip mandatory
tests to obtain successful verification.

Describe missing test cases and protection gaps without
implementing corrections.

Implement corrections only when the user explicitly authorizes a
separate implementation task.

After subsequent changes, repeat affected behavior-to-test mappings,
regression checks, mutation experiments, and mandatory validation
against the updated candidate.