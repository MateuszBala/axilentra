# Role review report format

Every role review skill uses this shared reporting format.

The comment prefixes and the blocking / non-blocking distinction come from
[CODE_REVIEW_CONVENTIONS.md](../../../docs/CODE_REVIEW_CONVENTIONS.md).
This document defines the additional reporting requirements specific to
role reviews.

Write reports in English, following the
[contribution language rule](../../../docs/CONTRIBUTION.md#language-rule).

## Rules for every role

- A role review is read-only. Do not fix findings, modify the reviewed
  working tree, push changes, or publish review comments as part of the
  review. Perform separately authorized actions only outside the review.
- Perform scratch work, including temporary environments, throwaway
  clones, and trial changes, outside the reviewed working tree.
  Remove task-owned temporary resources after use.
- Respect the context restrictions defined by the role.
- Distinguish procedural instructions from evidence available to the
  simulated role.
- When the permitted evidence does not answer a question, report the gap.
  Do not silently supplement it with knowledge from excluded material.
- Report actual observations and executed checks, not expected outcomes.
- Never imply that an unexecuted check succeeded.
- Distinguish confirmed findings, assumptions, uncertainties, and
  unavailable evidence.
- Do not claim independent or blind review unless the required context
  isolation was established.
- Preserve the applicable scientific, numerical, testing, architectural,
  and documentation requirements.
- Do not weaken review requirements because a tool, dependency, source,
  or execution capability is unavailable.

## Evidence status

Use the following statuses when reporting the verification of individual
requirements or checks:

| Status | Meaning |
| --- | --- |
| `verified` | Sufficient evidence establishes that the requirement is satisfied. |
| `failed` | Sufficient evidence establishes that the requirement is not satisfied. |
| `unknown` | Available evidence is insufficient to establish the outcome. |
| `not applicable` | The requirement does not apply to the established review scope. |

An `unknown` status is not evidence of either correctness or failure.

Explain the reason for every material `unknown` or `not applicable`
status.

An unknown mandatory requirement makes the review incomplete.

A failed requirement must be classified according to the applicable
project standards and code review conventions.

## Review completeness

Report review completeness independently of the verdict.

Use one of:

- `complete`: all mandatory review steps were performed, applicable
  context restrictions were satisfied, and sufficient evidence was
  obtained to establish the required conclusions.
- `incomplete`: at least one mandatory review step, context requirement,
  or required verification could not be satisfied.

A review may contain confirmed blocking findings and still be incomplete.

Optional checks that were not performed do not automatically make a
review incomplete. Report their omission and its effect on coverage.

Do not classify a mandatory check as optional or not applicable merely
because it could not be performed.

## Verdict

Every executed role review must report one of:

- `blocking`: at least one confirmed `blocker:` or `issue:` finding
  exists, regardless of review completeness.
- `incomplete`: no confirmed blocking finding exists, but the review
  is incomplete.
- `non-blocking`: the review is complete and contains findings, none
  of which are blocking.
- `clear`: the review is complete and contains no findings.

Apply verdict precedence in the following order:

1. `blocking`
2. `incomplete`
3. `non-blocking`
4. `clear`

Never report `clear` or `non-blocking` when mandatory review requirements
remain unverified.

An incomplete review may contain valid non-blocking findings. Preserve
those findings even when the overall verdict is `incomplete`.

Do not invent a verdict for a role that was not executed.

## Report structure

### 1. Role and scope

Include:

- Role name.
- Review objective and scope.
- Original base and head refs, when available.
- Resolved base and head commit SHAs.
- Comparison strategy.
- Areas and requirements covered by the review.

If no previous release tag exists, state this explicitly and describe
the alternative comparison strategy.

If a required comparison baseline cannot be established, report the
affected verification as incomplete.

Do not silently substitute another revision or baseline.

### 2. Review metadata

Include:

- Agent environment.
- Model identifier.
- Reasoning effort.
- Context isolation status.
- Relevant execution environment details, where applicable.

Use the following context isolation statuses:

- `isolated`: the review was performed in a fresh, independent context
  without evidence excluded by the role.
- `shared-context`: the review was performed without independent
  context isolation.

Report whether the role's context restrictions were satisfied.

Use `unknown` for metadata that cannot be confirmed by the environment.

Do not infer model identifiers, reasoning effort, execution capabilities,
or isolation status.

Record environment details relevant to reproducibility, such as Python
version, package versions, backend configuration, platform, and numerical
settings, when they affect the review.

### 3. Verdict and completeness

Report:

- **Verdict:** `blocking`, `incomplete`, `non-blocking`, or `clear`.
- **Completeness:** `complete` or `incomplete`.
- **Rationale:** a concise explanation supported by the findings,
  verification results, and review limitations.

When the verdict is `clear`, explicitly state that no findings were
identified within the completed review scope.

Do not present a role verdict as proof of correctness outside its
established scope.

### 4. Findings

Report blocking findings first.

Every finding must include:

- A prefix defined by the code review conventions:
  `blocker:`, `issue:`, `question:`, `suggestion:`, `nit:`,
  `thought:`, or `praise:`.
- A concise description of the finding.
- A location: file and line, or document and section.
- Supporting evidence: a relevant quotation, source reference,
  observation, or executed command and its relevant output.
- The conditions under which the problem appears.
- The impact on the person or perspective represented by the role.
- The missing or incorrect requirement, information, rule, test,
  behavior, or documentation.

Describe what is missing or incorrect without implementing the fix.

Distinguish confirmed problems from questions, assumptions, and
missing evidence.

Use blocking prefixes according to the governing code review
conventions. Do not assign a blocking prefix solely because evidence
is unavailable unless an applicable project standard defines the
missing evidence itself as a blocking problem.

### 5. Performed review and validation

Record the actual review activities:

- Files and documents inspected.
- Sources consulted.
- Commands executed.
- Tests and validation checks performed.
- Relevant execution results.
- Observed behavior and supporting evidence.

For applicable requirements and checks, report their evidence status:

| Requirement or check | Status | Evidence or result |
| --- | --- | --- |

Use the evidence statuses defined in this document.

Distinguish source inspection, static analysis, and executed
validation. One does not automatically substitute for another.

Do not report expected command output as observed output.

Validation evidence applies only to the reviewed revision and the
conditions under which the validation was performed.

### 6. Coverage and limitations

Report:

- Areas not covered by the review.
- Mandatory and optional checks that were not performed.
- Reasons for skipped or incomplete checks.
- Missing dependencies, tools, sources, or reference implementations.
- Unavailable comparison baselines.
- Context isolation and context restriction limitations.
- Environmental differences affecting reproducibility.
- Unresolved questions and uncertainties.
- The effect of these limitations on review completeness and verdict.

Distinguish requirements that are not applicable from requirements
that could not be verified.

Do not omit limitations merely because confirmed findings already
establish a blocking verdict.

### 7. Summary

Provide a concise summary containing:

- Number of confirmed blocking findings.
- Number of non-blocking findings.
- Outstanding mandatory requirements that remain unverified.
- Final verdict and completeness status.
- Material limitations affecting the interpretation of the report.

The summary must be consistent with the detailed findings and
recorded execution evidence.

## Findings that compare two places

Report a contradiction as a pair of locations.

Include:

- Both locations.
- The relevant evidence from each location.
- The conditions under which the contradiction applies.
- An explanation of why the two statements or behaviors cannot both
  satisfy the applicable requirements.

A single unclear statement is not sufficient evidence of a contradiction.

When the relationship between two statements cannot be established,
report the uncertainty instead of claiming a confirmed contradiction.

## Reproducibility and traceability

Every material conclusion must be traceable to its supporting evidence.

Record exact revisions, relevant commands, input conditions, and
environment details when they are necessary to reproduce a finding.

For scientific and numerical findings, distinguish independent
reference evidence from comparisons against the candidate or its
previous implementation.

Do not present agreement between two implementations as independent
proof of mathematical correctness.

For source-based findings, distinguish verified source content from
inferences and unavailable source material.

## Relationship to the panel verdict

Individual role verdicts contribute evidence to the
[release review panel](SKILL.md).

The panel determines its overall verdict using all applicable role
reports, common code review results, mandatory validation checks,
and review completeness.

A role verdict does not independently establish release readiness
or authorize repository changes, merging, tagging, or publication.

Preserve original role findings and limitations when incorporating
them into the panel report.