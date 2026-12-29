---
name: code-review
description: 'Use for reviewing Axilentra pull requests, branches, commits, and local changes, and for the mandatory autonomous self-review of implementation tasks, including final change reconciliation and validation evidence verification.'
---

# Review changes

Apply the governing
[code review conventions](../../../docs/CODE_REVIEW_CONVENTIONS.md)
and all project standards relevant to the reviewed changes.

Select the review mode appropriate to the requested task.

Neither review mode substitutes for required validation, independent
review, human approval, or repository authorization requirements.

## Standard review

Use this mode to evaluate an existing pull request, branch, commit,
or local set of changes.

### 1. Establish the review scope

Identify the requested changes, comparison baseline, and affected
revision.

For committed changes, resolve the comparison revisions to exact
commit SHAs.

For local changes, record the base revision and relevant working tree
state.

Do not silently substitute a different comparison baseline.

If the intended scope cannot be established reliably, request
clarification or report the affected review as incomplete.

Inspect the complete relevant diff and sufficient surrounding material
to understand the changes and their consequences.

### 2. Evaluate the changes

Apply the relevant project review criteria, including:

- Functional correctness.
- Public API contracts and compatibility.
- Mathematical and numerical correctness.
- Backend behavior.
- Architecture and dependency boundaries.
- Error handling and edge cases.
- Regression risks.
- Test adequacy.
- Documentation accuracy.
- Security.
- Performance and supporting evidence.
- Compliance with project conventions.

Trace affected callers, dependencies, and behavioral contracts where
necessary to establish the impact of the changes.

Use specialized project skills when additional domain-specific
verification is required.

Do not infer correctness solely from successful execution of
existing tests.

### 3. Verify supporting evidence

Inspect the available validation evidence and perform applicable
non-mutating checks when their prerequisites are satisfied.

Determine whether existing validation results apply to the reviewed
revision and execution conditions.

Distinguish source inspection, static analysis, executed tests,
independent verification, and unverified assumptions.

Record unavailable evidence and checks that could not be performed.

### 4. Report findings

Present actionable findings in severity order using the prefixes
defined by the governing code review conventions.

For each finding, identify:

- Location.
- Confirmed problem or unresolved question.
- Relevant execution conditions.
- Supporting evidence.
- Expected behavior or applicable requirement.
- Impact on the project or its users.

Write review reports and findings in English.

Distinguish confirmed defects from recommendations, uncertainties,
and unavailable verification.

State explicitly when no findings were identified within the
reviewed scope.

Do not interpret the absence of findings as proof that all mandatory
checks were completed successfully.

### 5. Report review coverage

Include:

- Reviewed scope and comparison baseline.
- Findings and their severity.
- Performed checks and actual results.
- Unperformed or unavailable checks.
- Review completeness.
- Remaining risks and limitations.

When operating as part of the release review panel, comply with its
[shared report format](../release-review-panel/REPORT_FORMAT.md)
where applicable.

Standard review is read-only unless implementation is separately
authorized.

Do not modify the reviewed changes, publish comments, approve,
merge, or perform other repository operations without the applicable
authorization.

## Autonomous local self-review

Perform this mode before completing an autonomous implementation or
fix, regardless of whether a pull request exists.

This is the implementing agent's own review of its work.

It does not constitute independent review or approval.

### 1. Establish the task-owned change scope

Identify the task baseline and the changes attributable to the task.

Account for:

- Staged changes.
- Unstaged changes.
- Newly created files.
- Changes already committed during the task.
- Changes introduced by delegated workstreams.
- Relevant generated artifacts.

Inspect the initial repository state and available task history to
distinguish task-owned changes from unrelated pre-existing changes.

Preserve unrelated changes.

Do not revert, overwrite, stage, or claim ownership of unrelated
work.

When change ownership cannot be established reliably, report the
uncertainty and avoid destructive reconciliation.

### 2. Perform a full review round

Inspect the complete task-owned diff and the relevant surrounding
implementation.

Verify:

- Satisfaction of the requested requirements.
- Correctness of the implementation.
- Consistency with governing project standards.
- Public and internal API contracts.
- Affected callers and dependencies.
- Error paths and boundary conditions.
- Regression risks.
- Unintended behavioral changes.
- Numerical and backend behavior, where applicable.
- Adequacy of tests and validation.
- Accuracy and completeness of documentation.
- Consistency between all task deliverables.

Review the integrated implementation rather than evaluating each
changed file or delegated deliverable in isolation.

Record actionable findings and their supporting evidence.

### 3. Evaluate the review round

If the round identifies no actionable task-related issues, conclude
the review process.

One clean full review round is sufficient.

If actionable issues are identified, determine which can be corrected
within the authorized task scope.

Do not expand the task to address unrelated findings.

Record unresolved findings, including the reasons they cannot be
corrected.

### 4. Correct findings and refresh validation

Correct confirmed task-related defects where possible.

Add or update regression tests when applicable.

After corrections, determine which existing validation results have
been invalidated.

Rerun the affected checks against the updated implementation.

If another review round is available, review the complete task-owned
change set again, including all corrections.

Do not limit a subsequent review round to the lines changed by the
previous corrections.

Do not repeat an unchanged review solely to consume the remaining
review rounds.

### 5. Enforce the review round limit

Perform no more than three full self-review rounds for the task,
including the initial round.

Corrections, delegated work, or changes in execution strategy do
not reset the review round counter.

If actionable findings remain after the third round, stop the review
process and report them.

Corrections made after the final permitted round must receive
applicable validation.

However, report those corrections as unreviewed because no further
full review round was performed.

Do not report a clear self-review when task-owned corrections remain
unreviewed.

Do not report completed verification solely because validation checks
passed after the final review round.

### 6. Reconcile the final task-owned changes

Before completing the task, inspect the current repository state
and reconcile it with the task baseline and the changes inspected
during the last review round.

Account for all task-owned changes, including changes introduced
during review, validation, and delegated execution.

Verify that:

- All intended task deliverables are present.
- The final change scope matches the reported implementation.
- Task-owned files are not omitted from the final report.
- Unintended changes have been identified.
- Unrelated pre-existing changes have been preserved.
- Any changes introduced after the final review round are identified.
- Generated artifacts are consistent with their inputs, where
  applicable.

Distinguish final state reconciliation from another full review round.

Final reconciliation must not be used to circumvent the three-round
review limit.

If reconciliation identifies task-owned changes that have not been
reviewed, use another full review round only when the round limit
has not been reached.

Otherwise, report the affected changes as unreviewed.

### 7. Reconcile final validation evidence

Determine the applicable validation requirements from the governing
project standards and the final task-owned change scope.

For each material check, establish:

- Whether it was required.
- Whether it was performed.
- Its actual result.
- The implementation state against which it was performed.
- Whether subsequent changes affect its applicability.
- Whether the result remains valid for the final implementation.

Validation evidence remains applicable only when the relevant
implementation, inputs, configuration, dependencies, and execution
conditions have not changed in a way that invalidates the result.

Rerun checks affected by changes made after their previous execution.

Do not rerun unaffected checks solely because an unrelated change
was made.

When the applicability of an earlier result cannot be established
reliably, rerun the check when possible or report its verification
as incomplete.

Do not treat results obtained from an earlier implementation state
as evidence for the final implementation when relevant changes
have invalidated those results.

If a mandatory check cannot be performed, record the reason and
its effect on validation completeness.

### 8. Determine the self-review outcome

Report the self-review outcome independently of validation
completeness.

Use one of:

- `clear`: a completed full review round identified no remaining
  actionable task-related findings, and no subsequent task-owned
  changes invalidate that review.
- `findings remain`: confirmed actionable task-related findings
  remain unresolved.
- `incomplete`: the required review could not be completed, or the
  final implementation contains changes that have not received a
  full review round.

Confirmed unresolved findings take precedence over an incomplete
review outcome.

When findings remain and review coverage is also incomplete,
report both conditions.

A clear self-review does not establish that all mandatory validation
checks passed.

Report validation completeness independently using:

- `complete`: all applicable mandatory validation checks have
  current and conclusive results.
- `incomplete`: at least one mandatory validation check was not
  performed, could not produce a conclusive result, or has
  invalidated evidence that has not been refreshed.

Validation completeness describes verification coverage, not
whether the implementation passed validation.

Report the actual validation outcome separately.

A completed validation process may contain failed checks.

Do not present failed or incomplete validation as successful
verification.

### 9. Prepare the final self-review summary

Include the following information in the task completion report:

- Task baseline.
- Final task-owned change scope.
- Number of completed review rounds.
- Findings identified in each round.
- Corrections performed.
- Remaining actionable findings.
- Changes that did not receive a full review round.
- Validation checks performed and their actual results.
- Validation evidence invalidated by subsequent changes.
- Checks rerun after corrections or integration.
- Mandatory and optional checks not performed.
- Self-review outcome.
- Validation completeness and outcome.
- Material limitations and remaining risks.

Ensure the summary agrees with the actual final repository state
and available validation evidence.

Do not report planned work as completed work.

Do not report unexecuted tests as passing tests.

Do not claim that independent review occurred unless it was
actually performed with the required independence.

If the review or mandatory validation remains incomplete, identify
the affected scope and explain why.

## Validation evidence

Apply the governing project validation requirements rather than
assuming that a fixed set of commands is sufficient for every
change.

Record executed checks using the following structure when useful:

| Check | Requirement | Result | Evidence applicability | Limitations |
| --- | --- | --- | --- | --- |

Use the following result values:

- `passed`: the executed check completed successfully.
- `failed`: the executed check established a failure.
- `inconclusive`: execution did not establish a reliable outcome.
- `not run`: the check was not executed.
- `not applicable`: the check does not apply to the change.

Use the following evidence applicability values:

- `current`: the result remains applicable to the final change state.
- `invalidated`: subsequent changes invalidate the result.
- `unknown`: continued applicability cannot be established.
- `not applicable`: no applicable validation evidence exists.

Explain material exclusions and unavailable results.

A previously successful check with invalidated evidence does not
satisfy a current validation requirement.

Distinguish confirmed project failures from environmental limitations
and missing verification prerequisites.

Use the applicable project standards to determine whether a failure,
missing check, or unavailable result prevents task completion.

## Delegated implementation and review

For tasks coordinated through the
[task-orchestration skill](../task-orchestration/SKILL.md),
the lead agent remains responsible for the final integrated
self-review.

Collect and inspect relevant implementation and validation evidence
from delegated workstreams.

A successful delegated review or validation result may contribute
evidence but does not replace the required integrated self-review.

Verify compatibility between delegated deliverables, including shared
contracts, dependencies, tests, documentation, and configuration.

Rerun affected integration checks when combining independently
developed changes invalidates earlier evidence.

Do not claim independent review when delegated reviews used shared
context or did not satisfy the applicable independence requirements.

## Authorization boundaries

Standard review must not alter the reviewed implementation without
separate implementation authorization.

Autonomous self-review may correct task-related issues within the
authorized implementation scope.

Do not introduce unrelated corrections.

Do not weaken tests, validation requirements, numerical tolerances,
or governing project standards merely to obtain a successful review
or passing check.

Do not publish findings, push changes, open pull requests, approve,
merge, tag, or release solely because a review was completed.

Follow the applicable project workflow and authorization requirements
for subsequent repository operations.