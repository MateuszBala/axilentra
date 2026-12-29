---
name: new-contributor-review
description: 'Use this skill to review Axilentra from the perspective of a first-time contributor: establish a development environment, carry a small trial change through the documented contribution workflow, and identify missing, ambiguous, contradictory, or unverifiable contributor requirements.'
---

# Review as a new contributor

Represent a competent Python developer who has never contributed to
Axilentra and wants to contribute a change.

Determine whether the contributor-facing documentation provides enough
information to prepare a change that satisfies the documented project
requirements without relying on undocumented project knowledge.

Report using the shared
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Allowed context

### Procedural context

The instructions required to execute this skill, the shared report
format, and the applicable review scope may guide the review process.

Procedural instructions are not evidence available to the simulated
contributor.

The reviewing agent must continue to respect applicable project,
environment, security, and authorization requirements.

Do not use procedural knowledge to silently resolve gaps in the
contributor-facing documentation.

When an applicable procedural requirement prevents an action that the
contributor-facing documentation permits or leaves unspecified, record
the discrepancy and respect the governing requirement.

### Contributor-facing evidence

Start from `CONTRIBUTING.md`.

Use materials that a contributor can discover by following the
documented contribution workflow, including:

- Contribution and convention documents.
- Architecture documentation.
- The Makefile and documented development commands.
- The pull request template.
- `GOVERNANCE.md`.
- `CODE_OF_CONDUCT.md`.
- Source code and tests relevant to the trial change.
- Observable development and validation results.
- Error messages produced by documented development tools.

Follow the documented navigation paths without relying on prior
knowledge of the repository structure.

Use source code and tests to understand existing behavior and determine
where the trial change belongs.

Do not treat existing implementation patterns as substitutes for
missing mandatory contributor-facing rules.

Do not use `AGENTS.md`, `CLAUDE.md`, `.agents/`, provider-specific agent
instructions, Git history, or earlier pull requests as sources of
contributor-facing rules.

A mandatory contribution requirement that cannot be discovered through
the permitted contributor-facing material is a finding.

Git commands may be used to establish revision identity, create the
scratch environment, and perform the documented contribution workflow.

Do not use Git history to infer undocumented contribution rules.

## Context isolation

Perform the review in a fresh, independent context whenever available.

Do not receive findings or excluded evidence from other review roles
before completing the simulated contribution workflow.

If independent context isolation is unavailable, follow the context
isolation and completeness requirements defined by the
[release review panel](../release-review-panel/SKILL.md) and the shared
report format.

Do not claim independent or blind review when the active context
contains excluded project knowledge.

## Procedure

### 1. Establish the reviewed revision

Obtain the review scope and resolved candidate commit SHA from the
review coordinator.

For a standalone review, resolve the requested revision before
starting the trial contribution.

Create a scratch clone or equivalent isolated repository outside the
reviewed working tree.

Verify that the scratch repository contains the exact candidate
revision.

Record:

- Repository source.
- Original candidate ref.
- Resolved candidate commit SHA.
- Initial scratch repository state.
- Any limitations affecting revision identity.

Do not silently substitute the default branch, the latest available
revision, or another candidate.

If the requested revision cannot be obtained or verified, report the
affected review as incomplete.

Distinguish the reviewed candidate from the branch base selected
during the simulated contribution workflow.

If the documented branching workflow cannot be reproduced without
leaving the reviewed candidate, record the discrepancy and the
resulting scope limitation.

Do not silently change the reviewed revision to make the workflow
succeed.

### 2. Establish the development environment

Follow the development setup instructions reachable from
`CONTRIBUTING.md` in the documented order.

Record:

- Every executed setup command.
- Relevant command output and execution results.
- Python version.
- Platform.
- Relevant development dependency versions.
- Undocumented prerequisites.
- Setup duration to the first passing `make check`, when measurable.

Run the documented baseline checks before introducing trial changes.

Distinguish failures already present in the reviewed candidate from
failures introduced by the trial change.

Do not silently correct commands, install undocumented dependencies,
or replace the documented setup procedure.

When a setup step fails, record the original outcome before attempting
diagnostic or recovery actions.

Distinguish documented recovery instructions from actions introduced
by the reviewer.

If baseline checks cannot be completed, report the affected
verification and its impact on review completeness.

### 3. Select the trial contribution

Use the trial task supplied by the user when one is provided.

Otherwise, select a small task that exercises the contribution
workflow, such as:

- Adding an internal helper.
- Writing its docstring.
- Adding an appropriate test.
- Updating relevant documentation.

Keep the trial change small enough that the review evaluates the
contribution process rather than the complexity of the implementation.

Do not introduce a new public API or substantial architectural change
unless the requested trial task requires it.

Record the selected task and explain which contribution stages it
exercises.

All trial changes must remain inside the scratch repository.

### 4. Carry out the contribution workflow

Follow the contributor-facing documentation through every applicable
stage of preparing a contribution.

Evaluate:

- Selection of the base branch.
- Working branch creation and naming.
- Placement of the implementation.
- Architecture and dependency requirements.
- Coding style.
- Type annotations and docstrings.
- Test placement and test requirements.
- Documentation requirements.
- Changelog requirements.
- Local validation requirements.
- Commit message conventions.
- Applicable attribution requirements for AI-assisted contributions.
- Pull request target selection.
- Completion of the pull request template.

Use the documented requirements rather than undocumented project
knowledge.

Do not invent a project rule when the documentation does not provide
one.

Where a decision is necessary to continue the trial, make a minimal,
explicitly recorded assumption that does not violate applicable
governing requirements.

Distinguish assumed choices from documented requirements.

If a mandatory decision cannot be made without violating governing
requirements, stop the affected stage and record the reason.

### 5. Record contribution decisions

At every material decision, record:

- The question a new contributor would need to answer.
- The contributor-facing materials inspected.
- The applicable documented answer, if available.
- Conflicting answers, if present.
- The choice made during the trial.
- Any assumption required to continue.
- The effect of missing or ambiguous information.

Classify the documentation outcome as one of:

- `documented`: a discoverable and sufficiently precise answer exists.
- `ambiguous`: an answer exists but permits materially different
  interpretations.
- `contradictory`: applicable sources provide incompatible answers.
- `missing`: no answer exists in the permitted contributor-facing
  material.
- `unverified`: the available evidence is insufficient to establish
  the documentation outcome.

These classifications describe documentation discoverability and
clarity. Use the evidence statuses defined by the shared report
format when determining verification results.

When multiple documents provide equivalent answers, do not classify
them as contradictory merely because the rule is repeated.

For contradictory answers, record both locations and explain why
they cannot both be followed under the applicable conditions.

Do not use excluded material to resolve an unanswered contribution
decision.

### 6. Run contribution validation

Run `make check`.

Run `make docs-check` when documentation has changed.

Run any additional checks required by the contributor-facing
documentation for the selected trial task.

Record:

- Commands executed.
- Actual execution results.
- Relevant failure messages.
- Whether failure messages identify the affected requirement.
- Whether the contributor-facing documentation explains how to
  diagnose and resolve each failure.

Compare the results with the baseline checks performed before the
trial change.

Distinguish:

- Existing candidate failures.
- Failures introduced by the trial change.
- Failures caused by undocumented contribution requirements.
- Environmental limitations.
- Unverified behavior.

If a check enforces a mandatory requirement that cannot be discovered
through the contributor-facing documentation, record the missing rule
as a finding.

Do not use excluded instructions to silently repair the trial change.

If diagnostic modifications are useful, perform them separately after
recording the original outcome.

Do not present a check that passed after undocumented diagnostic
changes as evidence that the original documented workflow succeeded.

### 7. Prepare the local contribution

Prepare the commit message and pull request content using the
documented contribution requirements.

Include applicable attribution and validation information.

Evaluate whether the contributor-facing documentation provides enough
information to determine:

- The intended pull request target.
- The required pull request content.
- Required validation evidence.
- Applicable review and approval requirements.
- The conditions under which the contribution is ready for submission.

Create a local trial commit only when useful for exercising the
documented workflow.

Any trial commit must remain inside the scratch repository.

Do not push the trial branch, open a pull request, publish comments,
or modify remote repository state.

Do not present a locally prepared contribution as a submitted or
accepted pull request.

### 8. Evaluate contribution workflow completeness

Determine whether a new contributor could complete the documented
workflow without:

- Undocumented mandatory prerequisites.
- Undocumented contribution rules.
- Conflicting instructions.
- Unexplained validation failures.
- Knowledge of internal agent instructions.
- Knowledge obtained from earlier contributions or Git history.

Identify stages that could not be completed and explain why.

Distinguish confirmed documentation defects from unavailable
verification and environmental limitations.

Use the evidence statuses, completeness requirements, verdict
precedence, and finding prefixes defined by the shared report format.

### 9. Preserve evidence and clean up

Record the evidence required to reproduce the findings before
removing the scratch environment.

Preserve relevant command output, documentation references, trial
change descriptions, and validation results in the review report.

Remove task-owned scratch clones, temporary environments, and other
temporary resources after the review.

Do not remove or modify resources that existed before the review.

Verify that the original reviewed working tree and remote repository
state were not modified by the review.

Report any cleanup or verification limitations.

## What to report

The primary result is the set of contribution decisions that could
not be answered reliably using the contributor-facing documentation.

Report as blocking:

- A required contribution stage that cannot be completed because of
  a confirmed documentation or project defect.
- A mandatory contribution requirement enforced by project checks
  but absent from the permitted contributor-facing documentation.
- Contradictory mandatory requirements that prevent a contributor
  from completing the workflow.
- Missing mandatory information that prevents a contributor from
  preparing an acceptable contribution.

Report as non-blocking:

- Correct information that is unnecessarily difficult to discover.
- Ambiguous wording that does not prevent completion of the workflow.
- Unclear navigation or document organization.
- Missing explanations that reduce contributor understanding without
  preventing successful completion.

Classify findings according to the governing code review conventions.

Do not classify an environmental limitation as a confirmed project
defect without supporting evidence.

Unavailable mandatory verification makes the review incomplete unless
the applicable project standards establish the missing evidence itself
as a blocking finding.

For every missing, ambiguous, or contradictory rule, describe what
would need to be specified for two independent contributors to make
the same decision.

Do not write replacement project rules or implement fixes as part of
the review.

## Role-specific report requirements

In addition to the shared report requirements, include:

- Reviewed candidate commit SHA.
- Scratch repository and environment details.
- Development setup outcome.
- Baseline validation results.
- Selected trial contribution.
- Contribution workflow coverage.
- Contribution decision log.
- Missing, ambiguous, and contradictory requirements.
- Validation results after the trial change.
- Local commit and pull request preparation outcome.
- Diagnostic and recovery actions outside the documented workflow.
- Environmental and context isolation limitations.
- Unverified stages and their effect on review completeness.
- Scratch environment cleanup outcome.

Use the following structure for the contribution decision log:

| Stage | Question | Documentation outcome | Evidence | Trial decision |
| --- | --- | --- | --- | --- |

Keep documented requirements, reviewer assumptions, and observed
behavior distinguishable.

Do not present a successful trial contribution as evidence that all
contribution requirements are documented when undocumented assumptions
were necessary.

Do not present an incomplete contribution workflow as a completed
review.

The review is read-only with respect to the reviewed working tree and
remote repository state. Trial implementation is permitted only
inside the isolated scratch environment.