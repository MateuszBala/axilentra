---
name: conventions-audit
description: 'Use this skill to audit the Axilentra developer rules as a whole: verify consistency, authority, clarity, coverage, executability, agent behavior, enforcement, and traceability across project standards, contributor documentation, agent instructions, skills, tooling, and implementation.'
---

# Audit the developer rules

Represent an editor responsible for the consistency, clarity, and
effectiveness of the project rules.

Determine whether independent contributors and agents, operating under
the same applicable requirements and circumstances, would reach
consistent decisions.

Unlike `new-contributor-review`, which follows a simulated contribution
workflow, this audit examines the project rules as a complete system.

Evaluate both the content of individual rules and the relationships
between rules, instructions, procedures, enforcement mechanisms, and
reported evidence.

Report using the shared
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Material

Discover and inspect all applicable rule-bearing material, including:

### Project standards

- Convention documents, standards, policies, and checklists under
  `docs/`.
- `CONTRIBUTING.md`.
- `GOVERNANCE.md`.
- `CODE_OF_CONDUCT.md`.
- Pull request and issue templates.
- Other repository documents that establish mandatory or recommended
  project practices.

### Agent instructions

- `AGENTS.md` and applicable nested instruction files.
- `CLAUDE.md` and other provider-specific instruction files.
- `.github/copilot-instructions.md`.
- Scoped instructions under `.github/instructions/`, when present.
- Every skill under `.agents/skills/` and its supporting documents.
- Agent configuration files that affect instruction discovery,
  execution, authorization, delegation, or reporting.
- Other agent instruction mechanisms supported by the project.
- Agent behavior evaluation definitions under `.agents/evaluations/`,
  when present.
- Evaluation expectations, governing requirement references,
  and applicable evaluation reporting requirements.

Discover instruction files from the reviewed repository rather than
assuming that this list is exhaustive.

Identify the scope and applicability of each instruction file.

### Enforcement mechanisms

- Tool configuration in `pyproject.toml`.
- `.pre-commit-config.yaml`.
- The Makefile.
- CI workflows.
- Repository validation scripts.
- Documentation build configuration.
- Test and benchmark configuration.
- Other mechanisms that enforce or verify project requirements.

### Implementation evidence

- Source code.
- Tests.
- Documentation.
- Tutorials and examples.
- Benchmarks.
- Packaging and build configuration.

Use implementation evidence to determine whether project requirements
are followed in practice.

Do not treat existing implementation behavior as overriding a governing
project requirement.

## Procedure

### 1. Establish the audit scope

Resolve the reviewed revision and, for a regression audit, the
comparison baseline to exact commit SHAs.

Record the audit scope, comparison strategy, and any limitations.

Discover the rule-bearing files present in the reviewed revision.

Identify applicable file-specific, directory-specific, provider-specific,
and workflow-specific instructions.

Distinguish:

- Repository-wide rules.
- Scoped rules.
- Provider-specific execution instructions.
- Governing project standards.
- Procedural guidance.
- Mandatory requirements.
- Recommended practices.
- Explicit exceptions.

Do not assume that all rules apply to every file, task, contributor,
or execution environment.

If required material or a comparison revision cannot be obtained,
report the affected verification as incomplete.

### 2. Extract and classify the rules

Build a rule inventory from the reviewed material.

For each material rule, record:

- Source document and location.
- Subject.
- Requirement or recommendation.
- Applicable scope.
- Conditions and prerequisites.
- Exceptions.
- Governing authority, when defined.
- Dependent documents, procedures, or enforcement mechanisms.
- Expected compliance evidence.

Distinguish mandatory requirements from recommendations and examples.

Do not interpret an example as a mandatory rule unless the governing
document establishes that interpretation.

Work from the extracted rules rather than from memory or assumed
project practices.

Record the rule inventory as audit evidence.

### 3. Check authority and consistency

Compare rules that apply to the same subject and circumstances.

Identify:

- Rules that cannot both be followed.
- Different requirements for equivalent situations.
- Differences in scope, conditions, exceptions, or terminology.
- Mandatory requirements restated as optional guidance.
- Recommendations restated as mandatory requirements.
- Undefined or contradictory precedence relationships.
- Multiple sources that claim governing authority over the same rule.
- References that point to an incorrect governing standard.

A scoped or provider-specific instruction is not contradictory merely
because it differs from a general instruction.

Determine whether the difference is permitted by the governing
requirements and applicable instruction hierarchy.

Do not infer a precedence relationship solely from document order,
filename, modification date, or perceived importance.

When the governing authority cannot be established reliably, report
the ambiguity.

For every confirmed contradiction, identify both locations and explain
why the requirements cannot both be satisfied under the applicable
conditions.

### 4. Check clarity and decidability

Determine whether a contributor or reviewer can establish compliance
with each material rule using observable evidence.

Identify:

- Undefined terminology.
- Unspecified decision criteria.
- Ambiguous conditions or exceptions.
- Subjective requirements without sufficient guidance.
- Missing acceptance criteria.
- Requirements that rely on undocumented project knowledge.
- Circular references.
- Instructions that prescribe an outcome without defining the
  circumstances under which it is required.

Evaluate expressions such as `where appropriate`, `when reasonable`,
and `if necessary` in their full context.

Do not flag conditional language merely because it permits judgment.

A discretionary requirement is acceptable when its decision criteria,
purpose, examples, or governing standards provide sufficient guidance.

Distinguish ambiguity that prevents a required decision from wording
that merely allows reasonable implementation flexibility.

### 5. Check agent instruction consistency

Compare every applicable agent-facing instruction with the governing
project standards.

Verify that agent instructions:

- Identify or reference the governing requirements.
- Preserve the scope and meaning of those requirements.
- Do not silently introduce conflicting rules.
- Do not omit mandatory requirements when summarizing a standard.
- Distinguish shared project policy from provider-specific execution
  behavior.
- Respect applicable scoped instructions.
- Preserve project authorization boundaries.

Check that every project skill referenced by `AGENTS.md` or another
skill exists.

Check that every existing project skill is discoverable through the
intended skill registration or discovery mechanism.

Where the project requires explicit skill registration in `AGENTS.md`,
verify that all applicable skills are registered.

Check skill metadata, descriptions, references, and applicability
conditions for consistency.

Identify overlapping skills with incompatible procedures or unclear
responsibilities.

Compare shared orchestration requirements with provider-specific
delegation, model selection, effort selection, and execution guidance.

Do not require provider-specific capabilities to be identical across
agent environments.

Require equivalent project obligations to retain their meaning across
supported environments.

### 6. Check instruction executability and fallback behavior

Determine whether mandatory instructions can be executed in their
intended environments.

Inspect requirements involving:

- Tools and command execution.
- Repository and network access.
- Independent agents and context isolation.
- Parallel execution.
- Model and reasoning effort selection.
- Temporary environments.
- External sources and reference implementations.
- Required dependencies.
- Repository operations.
- Validation and reporting.

Identify instructions that assume capabilities without establishing
their availability or applicability.

Verify that material capability limitations have appropriate handling
procedures.

Where a fallback is permitted, verify that it:

- Preserves the governing project requirements.
- Respects authorization and security boundaries.
- Does not silently omit mandatory work.
- Identifies affected deliverables and verification requirements.
- Reports material differences from the intended execution mode.
- Does not misrepresent degraded execution as equivalent execution.

Sequential execution must not be presented as independent context
isolation.

An unavailable mandatory verification must not be presented as a
successful verification.

Do not require a fallback to satisfy a requirement that inherently
depends on an unavailable capability.

In such cases, verify that the instructions require an appropriate
incomplete status or other explicitly defined outcome.

Distinguish a confirmed defect in the instructions from uncertainty
about the capabilities of an untested environment.

Do not invent unsupported provider capabilities.

### 7. Check project rule maintenance and instruction conflicts

Verify that the project instructions distinguish between:

- Applying existing project rules.
- Auditing existing project rules.
- Proposing changes to project rules.
- Implementing explicitly authorized changes to project rules.
- Bypassing applicable requirements without authorization.

Check that authorized rule maintenance is supported without treating
the proposed rule as already effective.

Verify that changes to governing rules include consideration of
dependent documentation, instructions, skills, and enforcement
mechanisms.

Check that instruction conflict handling requires:

- Identifying the conflicting requirements.
- Establishing their applicability and scope.
- Consulting the governing project standard.
- Respecting applicable instruction authority.
- Reporting unresolved material conflicts.
- Avoiding invented restrictions or unsupported interpretations.

A project rule must not be treated as immutable merely because it
currently governs project work.

Authorization to modify a project rule does not authorize unrelated
exceptions, unauthorized repository operations, or violations of
platform, environment, security, or higher-priority requirements.

Verify that audit and review procedures remain read-only unless a
separate implementation task is authorized.

Verify that implementation, preparation, publication, and integration
operations retain their applicable authorization boundaries.

### 8. Check review and reporting integrity

Audit the review skills, orchestration procedures, validation
procedures, and reporting requirements.

Verify consistency with the shared report format and applicable
project standards.

Check that instructions distinguish:

- Executed checks from planned or recommended checks.
- Observed results from expected results.
- Confirmed findings from assumptions and uncertainties.
- Failed verification from unavailable verification.
- Mandatory checks from optional checks.
- Incomplete verification from non-applicable requirements.
- Independent review from shared-context review.
- Candidate-specific evidence from evidence obtained on another
  revision.
- Regression comparisons from independent reference evidence.
- Review verdicts from authorization to merge or release.

Verify that review procedures do not permit positive verdicts when
mandatory verification remains incomplete.

Check that confirmed blocking findings retain their meaning even
when review coverage is incomplete.

Verify that instructions require revalidation when subsequent changes
invalidate existing evidence.

Check that reported model identifiers, reasoning effort, execution
environment details, and isolation claims must be supported by
available evidence.

Verify that role-specific context restrictions are compatible with
the instructions needed to perform and report the review.

Check that procedural context is distinguished from evidence available
to simulated users and contributors.

Do not require every skill to duplicate the complete shared reporting
format.

Prefer references to the governing reporting requirements.

### 9. Check rules against enforcement

Trace each material tool-enforceable rule through its enforcement
mechanism.

Where applicable, identify:

- Governing project requirement.
- Tool configuration.
- Validation command or entry point.
- Applicable file or task scope.
- CI or local execution mechanism.
- Expected compliance evidence.

Identify:

- Enforced requirements absent from project documentation.
- Documented requirements contradicted by tool configuration.
- Incorrect thresholds or configuration values.
- Documented commands or Makefile targets that do not exist.
- Commands that behave differently from their documented purpose.
- Configured checks that are not invoked by the intended workflow.
- Unexpected exclusions from validation.
- Checks that omit files or components within their documented scope.
- Required validation steps absent from the applicable workflow.

Distinguish configuration inspection from actual check execution.

Run relevant non-mutating checks when necessary to establish the
enforcement behavior and when their prerequisites are available.

Do not claim that a requirement is enforced solely because a related
tool or configuration entry exists.

Do not assume that every project rule must be automatically enforced.

Identify whether a requirement is intended to be verified through
automated checks, manual review, or another documented mechanism.

When actual enforcement cannot be established, report the affected
verification as unknown.

### 10. Check rules against implementation

Inspect source code, tests, documentation, tutorials, examples, and
benchmarks for compliance with applicable project requirements.

Use targeted inspection and appropriate sampling for requirements
that cannot be verified exhaustively.

Record the inspected scope and sampling strategy.

Identify confirmed deviations from governing requirements.

Distinguish:

- Isolated implementation violations.
- Repeated or systemic violations.
- Explicitly permitted exceptions.
- Rules that may no longer match current project practices.
- Rules whose applicability cannot be established.
- Requirements that lack an effective verification mechanism.

Existing implementation practices do not automatically invalidate
a governing rule.

Do not recommend removing a requirement solely because existing code
does not comply with it.

When a rule appears obsolete or widely ignored, report the evidence
and identify the decision required to reconcile the rule with the
implementation.

Do not extrapolate findings from a limited sample to the entire
repository without sufficient supporting evidence.

### 11. Check rule coverage

Evaluate whether project requirements provide sufficient guidance
for recurring contributor and agent tasks.

Include applicable scenarios such as:

- Adding or changing a module.
- Adding or changing a dependency.
- Introducing or modifying a public API.
- Deprecating or removing functionality.
- Adding a numerical method.
- Adding or changing a backend.
- Adding or modifying tests.
- Adding or modifying benchmarks.
- Writing documentation and tutorials.
- Making scientific or numerical claims.
- Changing project conventions.
- Updating agent instructions or skills.
- Coordinating multiple implementation workstreams.
- Performing code review and role reviews.
- Preparing a contribution.
- Preparing, auditing, and publishing a release.

Identify missing governing requirements, unclear responsibilities,
and unresolved decisions.

Do not classify every undocumented implementation choice as a
coverage defect.

A coverage defect exists when missing guidance prevents consistent
decisions about a material project requirement or recurring workflow.

Distinguish mandatory coverage gaps from opportunities to improve
guidance.

### 12. Check navigation and revision consistency

Verify that contributor-facing requirements are discoverable from
`CONTRIBUTING.md` through the intended documentation structure.

Verify that agent-facing requirements are discoverable through the
applicable agent instructions and skill discovery mechanisms.

Do not require internal agent instructions to be part of the public
contributor navigation.

Check applicable internal links, section anchors, skill references,
and documentation navigation.

Identify:

- Broken links.
- Incorrect paths or anchors.
- Circular navigation.
- References to missing or renamed documents.
- References to obsolete skills or commands.
- References to documents outside the intended audience's accessible
  material.
- Hard-coded branch or revision references that may direct readers
  to rules different from those in the reviewed revision.

Distinguish revision-relative references from intentionally pinned
references.

Do not classify an explicit branch, tag, or commit reference as a
defect merely because it is fixed.

Determine whether the reference is appropriate for its intended purpose.

Prefer revision-consistent references for governing repository
instructions where supported by the relevant documentation and
execution environment.

Verify that public documentation links remain compatible with the
documentation build and publication process.

Run `make docs-check` when its prerequisites are available.

Record the actual result and any limitations.

Do not treat a successful documentation build as proof that every
external link or revision-sensitive reference is correct.

### 13. Check rule changes and regressions

For a regression audit, compare the rule-bearing material between the
resolved base and head revisions.

Identify added, modified, removed, and relocated requirements.

For every material rule change, determine:

- What requirement changed.
- Which documents and procedures depend on it.
- Whether related agent instructions remain consistent.
- Whether affected skills were updated.
- Whether enforcement configuration remains correct.
- Whether implementation and documentation remain compliant.
- Whether previously documented exceptions remain applicable.
- Whether references to the changed rule still resolve.

Review semantic changes, not only changed lines.

A relocated rule is not necessarily a changed requirement.

A wording-only change may nevertheless alter scope, applicability,
authority, or required evidence.

Identify dependent material that was not updated where the rule change
requires it.

Distinguish pre-existing inconsistencies from regressions introduced
between base and head.

When no reliable comparison baseline is available, perform the
applicable current-state audit and report the regression verification
as incomplete.

Identify evaluation cases affected by material changes to project
rules, agent instructions, and skills.

Verify that evaluation expectations remain consistent with the
applicable governing requirements.

Distinguish an obsolete evaluation expectation from an actual
agent behavioral regression.

Do not claim behavioral verification solely from inspection of
evaluation case definitions.

### 14. Determine audit coverage and completeness

Review the rule inventory, identified dependencies, performed checks,
and collected evidence.

Record:

- Material inspected.
- Rule categories covered.
- Applicable instruction scopes reviewed.
- Enforcement mechanisms verified.
- Implementation areas sampled.
- Regression coverage.
- Mandatory checks completed.
- Mandatory checks that could not be completed.
- Unresolved authority or applicability questions.

Determine the audit completeness and verdict using the shared report
format.

Do not claim exhaustive coverage when the audit relied on sampling
or when required material was unavailable.

Do not classify an uninspected requirement as verified.

Do not present an incomplete audit as evidence that the project rules
are fully consistent.

## What to report

### Blocking findings

Report as blocking, subject to the governing code review conventions:

- Contradictory mandatory requirements.
- Agent instructions that contradict governing project standards.
- Enforcement configuration that contradicts a mandatory documented
  requirement.
- Missing mandatory contribution rules enforced by project tooling.
- Undefined or contradictory authority that prevents a required
  decision.
- Instructions that require incompatible actions under the same
  applicable conditions.
- Confirmed non-executable mandatory procedures without appropriate
  limitation handling.
- Instructions that permit misleading verification or review claims.
- Instructions that violate applicable project authorization
  boundaries.
- Material rule regressions that leave dependent requirements or
  enforcement mechanisms inconsistent.

### Non-blocking findings

Report as non-blocking, unless their material impact requires a
blocking classification:

- Redundant rules that remain consistent.
- Unclear terminology.
- Ambiguous discretionary guidance.
- Unnecessary duplication of shared procedures.
- Non-critical coverage gaps.
- Difficult or inefficient navigation.
- Broken references that do not prevent compliance.
- Provider-specific duplication that increases maintenance cost.
- Opportunities to improve traceability or verification guidance.

### Unverified requirements

Report unavailable evidence and unperformed checks using the shared
evidence statuses.

Do not classify an environmental limitation as a confirmed project
defect without supporting evidence.

Unavailable mandatory verification makes the audit incomplete unless
the applicable project standards establish the missing evidence itself
as a blocking finding.

Preserve confirmed blocking findings even when other parts of the
audit remain incomplete.

## Evidence requirements

For every confirmed contradiction, provide:

- Both locations.
- Relevant quotations or configuration evidence.
- Applicable scope and conditions.
- An explanation of why the requirements cannot both be satisfied.
- The affected contributor, agent, or project workflow.
- The governing requirement, when established.

For disagreements with enforcement or implementation, provide the
governing rule together with the relevant configuration, command,
observed result, or implementation evidence.

For executability findings, identify the required capability and the
evidence establishing why the procedure cannot be performed as
specified.

For reporting integrity findings, identify the instruction that
permits an unsupported or misleading claim.

For coverage findings, identify the recurring decision that cannot
be resolved consistently.

Do not report a suspected conflict as a confirmed contradiction when
its applicability or authority remains uncertain.

## Role-specific report requirements

In addition to the shared report requirements, include:

- Reviewed revision and comparison baseline.
- Rule-bearing material inspected.
- Rule inventory and material dependencies.
- Authority and scope findings.
- Clarity and decidability findings.
- Agent instruction consistency findings.
- Executability and fallback findings.
- Rule maintenance and conflict-handling findings.
- Review and reporting integrity findings.
- Enforcement verification results.
- Implementation compliance observations.
- Rule coverage gaps.
- Navigation and revision consistency findings.
- Rule regressions.
- Unverified requirements and audit limitations.

Use the following structure for the rule inventory:

| Rule | Location | Scope | Requirement type | Governing authority | Verification |
| --- | --- | --- | --- | --- | --- |

Use the following structure for enforcement verification:

| Requirement | Configuration | Execution mechanism | Evidence status | Evidence or result |
| --- | --- | --- | --- | --- |

For regression audits, use the following structure:

| Changed rule | Dependent material | Required reconciliation | Verification status |
| --- | --- | --- | --- |

Use the shared evidence statuses wherever verification outcomes are
reported.

Keep confirmed findings, recommendations, assumptions, and unavailable
evidence distinguishable.

## Relationship to other skills

Use complementary skills according to their respective responsibilities:

- `new-contributor-review` evaluates discoverability and usability
  through a simulated contribution workflow.
- `new-user-review` evaluates the user-facing installation and
  learning experience.
- `code-review` evaluates the correctness and quality of a change.
- `task-orchestration` coordinates substantial tasks and workstreams.
- `release-review-panel` coordinates applicable role reviews and
  determines the panel verdict.
- `release-preparation` defines applicable release requirements.

Do not substitute a successful contribution trial for a systematic
conventions audit.

Do not substitute a conventions audit for implementation review,
scientific verification, numerical validation, or release approval.

## Read-only operation

The audit is read-only with respect to the reviewed working tree
and remote repository state.

Use temporary resources outside the reviewed working tree when
necessary to verify a rule or enforcement mechanism.

Preserve the evidence required to reproduce findings before removing
task-owned temporary resources.

Do not modify project rules, instructions, tool configuration, source
code, documentation, or tests as part of the audit.

Do not create commits, push changes, open pull requests, or perform
release operations as part of the audit.

Describe the inconsistencies, missing requirements, and decisions
needed to reconcile the project rules.

Implement corrections only when the user explicitly authorizes a
separate implementation task.

After authorized corrections, re-audit the affected rules and their
dependencies against the updated revision.