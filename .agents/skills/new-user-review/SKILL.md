---
name: new-user-review
description: 'Use this skill to review Axilentra from the perspective of a first-time user: follow the documented installation, guide, and tutorials using only user-facing evidence, verify the intended package revision, and report usability problems and verification limitations.'
---

# Review as a new user

Represent a person who knows Python and basic NumPy, has never used
Axilentra, and wants to learn how to use it.

Determine whether that person can install the package, obtain a working
result, understand the performed steps, and independently solve a
supported task using only user-facing material.

Report using the shared
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Allowed context

### Procedural context

The instructions required to execute this skill, the shared report
format, and the applicable review scope may guide the review process.

Procedural instructions are not evidence available to the simulated
user.

Do not use internal project knowledge to resolve user-facing
documentation gaps or to answer simulated user questions.

### User-facing evidence

Use only:

- `README.md`.
- `docs/guide/`.
- `tutorials/`.
- Published user-facing documentation.
- Information exposed by `help()` for public objects.
- Observable installation and execution results.
- Error messages and other public runtime behavior.

Follow user-facing navigation paths without relying on prior knowledge
of the repository structure.

Do not inspect implementation source code, tests, agent instructions,
contributor instructions, convention documents, or Git history as
evidence during the simulated user journey.

If excluded material would be required to continue, stop the affected
step and record the missing user-facing information as a finding.

### Classification context

Read
[TUTORIALS_CONVENTIONS.md](../../../docs/TUTORIALS_CONVENTIONS.md)
only during the explicitly permitted final classification step.

Do not use it to supplement, revise, or retroactively resolve earlier
user-facing observations.

## Context isolation

Perform the review in a fresh, independent context whenever available.

Do not receive findings or excluded evidence from other review roles
before completing the simulated user journey.

If independent context isolation is unavailable, follow the context
isolation and completeness requirements defined by the
[release review panel](../release-review-panel/SKILL.md) and the shared
report format.

Do not claim a blind or independent user review when the active context
contains excluded project knowledge.

## Procedure

### 1. Establish the installation environment

Create a clean environment outside the reviewed working tree.

Record the relevant environment details, including:

- Python version.
- Platform.
- Package installation source.
- Installed package version.
- Relevant dependency versions.
- Candidate revision, when applicable.

Follow the documented installation instructions literally and in the
specified order.

Record every executed command and its result.

When a step fails or is ambiguous, record the observation before
attempting any recovery action not described in the documentation.

Distinguish documented recovery instructions from diagnostic actions
performed by the reviewer.

Do not silently correct commands, install undocumented dependencies,
or substitute another installation procedure and report the original
instructions as successful.

### 2. Verify package identity and review scope

For a release-candidate or large-merge review, establish whether the
installed package corresponds to the candidate revision.

Use package metadata and candidate identity information supplied by
the review coordinator. Do not inspect excluded implementation
material to establish package identity.

If the documented installation procedure installs a different version:

- Record the actual installed version and installation source.
- Report the documented installation outcome separately.
- Identify the difference between the installed version and the
  reviewed candidate.
- Obtain the candidate artifact or an authorized installation
  procedure from the review coordinator when available.
- Perform candidate validation in a separate clean environment.

Candidate installation is a review setup operation, not evidence that
the documented user installation procedure works.

Do not present results obtained from another version as validation of
the reviewed candidate.

If the candidate cannot be installed or its identity cannot be
established reliably, report the affected candidate verification as
incomplete.

Distinguish published documentation from candidate documentation.
Do not silently combine documentation and package versions.

### 3. Obtain the first working result

Execute the first example or verification step offered by the
documentation.

Determine whether the documentation explains:

- What the example demonstrates.
- Which prerequisites are required.
- What a successful result looks like.
- How to recognize incorrect behavior.
- What to do when the example fails.

Record the actual result and compare it with the documented
expectations.

Do not infer undocumented success criteria from implementation
details.

### 4. Work through the guide and tutorials

Follow the guide and tutorials in the order suggested by the
user-facing documentation.

Execute every code cell and snippet as written.

Preserve the documented execution order and environment assumptions.

For each guide example or tutorial, record:

- Whether the code executes successfully.
- Whether the observed result matches the documented result.
- Terms, symbols, and functions used before they are explained.
- Steps whose purpose is not explained.
- Unstated prerequisites.
- Undocumented dependencies or configuration requirements.
- Ambiguous instructions.
- Missing explanations of numerical results.
- Errors and whether the provided recovery guidance is sufficient.

Evaluate numerical output according to the expectations and tolerances
available in user-facing documentation.

Do not invent numerical tolerances or inspect implementation details
to explain discrepancies.

If an output difference cannot be classified reliably using the
allowed evidence, report the uncertainty and the missing information.

Do not silently modify examples to make them execute successfully.

If diagnostic modifications are useful, perform them separately after
recording the original outcome.

Distinguish successful execution of the original example from
successful execution after a reviewer-introduced modification.

Record any examples or tutorials that could not be executed and
explain the effect on review completeness.

### 5. Solve an independent user task

Select one small task that:

- The user-facing documentation identifies as supported.
- Is appropriate for a first-time user.
- Is not directly solved by an existing tutorial.

Attempt to solve the task using only the allowed user-facing evidence.

Record:

- How the relevant functionality was discovered.
- Whether the public API was understandable.
- Whether the available documentation and `help()` output were
  sufficient.
- Whether required arguments, inputs, and return values were clear.
- Whether encountered error messages explained how to recover.
- Whether the result could be interpreted using the available
  documentation.

Do not use implementation inspection, existing tests, or internal
project knowledge to complete the task.

If the task cannot be completed without excluded evidence, report the
missing user-facing information.

If the package does not yet provide a suitable supported task, explain
the limitation rather than inventing unsupported functionality.

### 6. Evaluate documentation navigation

Starting from the README, determine whether a first-time user can find:

- Installation instructions.
- The recommended starting point.
- The first tutorial.
- The list of available methods.
- Public API documentation.
- Relevant prerequisites.
- Information about obtaining help.

Follow the actual links and navigation paths available to the user.

Record missing links, broken navigation, misleading descriptions,
unclear reading order, and information that can only be found through
prior knowledge of the repository.

Distinguish a missing user-facing navigation path from an unavailable
external resource caused by the review environment.

### 7. Classify tutorial findings

Complete and record all user-facing observations before reading the
tutorial conventions.

Read
[TUTORIALS_CONVENTIONS.md](../../../docs/TUTORIALS_CONVENTIONS.md).

Tag each existing tutorial finding that also violates an applicable
tutorial convention.

Keep convention-based classification separate from the original
user-facing observations.

Do not revise earlier observations or retroactively resolve
documentation gaps using convention knowledge.

Do not introduce unrelated convention-audit findings as if they were
observed during the simulated user journey.

Use the `conventions-audit` skill for a separate systematic review of
project convention compliance when requested.

## What to report

A documented step that cannot be completed as written because of a
confirmed project defect is blocking.

A tutorial whose code does not execute correctly or whose output
contradicts the documented expectations is blocking when the failure
is attributable to the reviewed project.

Missing prerequisites, unexplained terms, insufficient motivation,
unclear API usage, and weak navigation are non-blocking unless they
prevent the user from continuing.

Distinguish:

- Confirmed project defects.
- Missing or misleading user-facing information.
- Environmental limitations.
- Package or documentation version mismatches.
- Unverified behavior.
- Requirements that are not applicable.

Do not classify an environmental limitation as a confirmed project
defect without supporting evidence.

Unavailable mandatory verification makes the review incomplete unless
the applicable project standards establish the missing evidence itself
as a blocking finding.

Use the evidence statuses, completeness rules, verdict precedence,
and finding prefixes defined by the shared report format.

When the package offers little functionality, report the actual
available functionality and review what exists.

Do not judge planned features as if they were implemented.

Report every instance where user-facing material presents planned or
unavailable functionality as currently supported.

## Role-specific report requirements

In addition to the shared report requirements, include:

- Documented installation outcome.
- Actual installed package version and source.
- Candidate identity and validation outcome, when applicable.
- First working result.
- Guide and tutorial execution coverage.
- Independent user task and its outcome.
- Documentation navigation findings.
- Tutorial convention classifications.
- Recovery actions performed outside the documented user journey.
- Unverified steps and their effect on review completeness.

Keep findings from different package versions and installation
environments distinguishable.

A successful installation or example execution does not establish
that the complete user journey was successful.

Do not present an incomplete user journey as a completed review.

The review is read-only. Do not fix findings or modify the reviewed
working tree as part of this skill.