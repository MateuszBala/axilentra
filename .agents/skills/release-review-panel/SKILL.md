---
name: release-review-panel
description: 'Use this skill to run the Axilentra role reviews before a release or a large merge: it selects the roles that apply to the change, runs each one in isolation, and combines their reports into one release verdict.'
---

#---
name: release-review-panel
description: 'Use this skill to coordinate Axilentra role reviews before a release or a large merge, select applicable roles, preserve context isolation where available, and establish an evidence-based panel verdict.'
---

# Run the role review panel

The panel evaluates whether the project meets the needs of its intended
audiences and whether the reviewed changes introduce regressions in behavior,
documentation, architecture, numerical correctness, or project conventions.

Each role is a separate skill. Reports follow
[REPORT_FORMAT.md](REPORT_FORMAT.md).

The panel does not replace human review, the `code-review` skill, mandatory
validation checks, or release authorization requirements.

## Roles

| Skill | Stands for | Run when the change touches |
| --- | --- | --- |
| `new-user-review` | A first-time user | README, `docs/guide/`, `tutorials/`, public API |
| `new-contributor-review` | A first-time contributor | CONTRIBUTING, conventions, Makefile, CI, PR template |
| `theory-review` | A researcher citing the package | `docs/theory/`, numerical methods, `CITATION.cff` |
| `numerical-validation-review` | A numerical analyst | Numerical methods, backends, tolerances |
| `api-consistency-review` | A user of many methods | Anything under `src/axilentra` that is public |
| `architecture-review` | A software architect | Module layout, dependencies, backends |
| `conventions-audit` | An editor of the project rules | Any convention, `AGENTS.md`, `CLAUDE.md`, skills, tool config |
| `test-adequacy-review` | A tester | `src/` or `tests/` |
| `benchmark-review` | A performance reviewer | `benchmarks/`, performance-sensitive code, performance claims |

## Procedure

### 1. Establish the review scope

Determine whether the panel is reviewing a release candidate or a large
merge.

Resolve the base and head to exact commit SHAs before starting the reviews.

- For a release review, use the latest applicable release tag preceding
  the candidate as the default base.
- For a large-merge or pull-request review, use the merge base of the
  target and candidate branches unless another comparison base is
  explicitly requested.
- If no previous release tag exists, review the whole tree against the
  empty state for clarity roles. For regression roles, establish an
  appropriate baseline from the project history when available.
- If a reliable regression baseline cannot be established, report the
  affected verification as incomplete.

Record the original refs, resolved commit SHAs, comparison strategy, and
any scope limitations.

Use the same resolved base and head for every applicable role.

Do not silently substitute another revision when the requested revision
is unavailable.

### 2. Select applicable roles

Inspect the changed paths and the semantic impact of the changes between
base and head.

Select the applicable roles using the roles table.

For a release, evaluate every role and skip a role only when its area of
responsibility is unaffected.

Consider indirect effects, including changes to shared dependencies,
public interfaces, numerical assumptions, and project-wide conventions.

Record every selected and skipped role, together with the reason for
its selection or exclusion.

Distinguish roles that are not applicable from required roles that
cannot be executed.

### 3. Execute the role reviews

Run each selected role in a separate agent with a fresh context whenever
the environment supports independent execution.

Provide each role with:

- Its skill and the shared report format.
- The resolved base and head commit SHAs.
- The review scope and applicable execution constraints.
- Only the evidence permitted by that role.

Do not provide findings, conclusions, or excluded evidence from other
roles before the role completes its review.

Record the context isolation status of each selected role:

- `isolated`: the role was executed in a fresh, independent context
  without evidence excluded by its context restrictions.
- `shared-context`: the role was executed without independent context
  isolation.
- `not run`: the role could not be executed.

If independent agents are unavailable, execute the selected roles
sequentially, starting with the context-limited roles
(`new-user-review` and `new-contributor-review`).

Sequential execution is a degraded review mode and is not equivalent
to independent context isolation.

If the active context contains excluded evidence that prevents a
meaningful role review, mark that role as `not run` and report the
limitation.

Do not claim independent or blind review unless the required context
isolation was established.

Use the [task-orchestration skill](../task-orchestration/SKILL.md) for
execution coordination where applicable. The role-specific context
restrictions remain mandatory.

### 4. Perform common review and release checks

Run the [code-review skill](../code-review/SKILL.md) in standard mode
against the same resolved base and head.

For release reviews, inspect the release mechanics against the
[release-preparation skill](../release-preparation/SKILL.md) and its
governing project standards.

Use the release-preparation requirements in read-only audit mode.
Do not execute preparation or publication steps.

Run applicable non-mutating validation checks when their prerequisites
are satisfied.

Record the actual checks performed, their results, and any missing
prerequisites or unavailable evidence.

Do not modify version files, changelogs, tags, branches, or releases as
part of the panel.

### 5. Collect and reconcile reports

Collect the original role reports without altering their findings.

Do not soften, merge, suppress, or discard findings.

When multiple roles report the same location or underlying problem,
retain their findings and cross-reference them.

Verify that every report refers to the established review scope and
candidate revision.

Record missing reports, incomplete reviews, inconsistent scope, and
material execution limitations.

Do not resolve disagreements by silently overriding a role's findings.
Report unresolved disagreements with their supporting evidence.

### 6. Determine review completeness

A required review is complete only when:

- It covers the established review scope.
- Its mandatory steps were performed.
- Its conclusions are supported by sufficient evidence.
- Its applicable context restrictions were satisfied.
- Its report identifies the performed checks and their results.

A shared-context review may contribute useful evidence, but it does not
satisfy an independent review requirement.

Missing mandatory checks, unavailable required evidence, violated
context restrictions, and unexecuted required roles make the panel
incomplete.

A role that is genuinely not applicable does not make the panel
incomplete.

Do not treat an unexecuted check or an absence of findings as evidence
that a requirement was satisfied.

### 7. Determine the panel verdict

The panel verdict must be one of:

- `blocked`: at least one confirmed blocking finding exists in a role
  report, the code review, or an applicable mandatory validation check.
- `incomplete`: no confirmed blocking finding exists, but at least one
  required review, check, or verification remains incomplete.
- `not blocked`: all required reviews and checks were completed, their
  applicable context requirements were satisfied, and no confirmed
  blocking findings remain.

A confirmed blocking finding takes precedence over incomplete review
coverage.

An incomplete panel must not be presented as evidence of release
readiness.

A `not blocked` verdict does not constitute authorization to merge,
tag, publish, or release.

## Panel report

Write the panel report in English according to the project language
requirements.

Include:

1. **Scope**
   - Review type: release or large merge.
   - Original base and head refs.
   - Resolved base and head commit SHAs.
   - Comparison strategy and scope limitations.

2. **Execution summary**

   Report each role using the following columns:

   | Role | Execution status | Context isolation | Verdict | Blocking findings | Limitations |
   | --- | --- | --- | --- | --- | --- |

   Use `completed`, `incomplete`, `not run`, or `not applicable` for
   execution status.

   Use `isolated`, `shared-context`, or `not run` for context isolation.
   Use `not applicable` when the role was excluded as irrelevant.

   Preserve the verdict reported by each role. Do not invent a verdict
   for an unexecuted role.

3. **Common review and validation**
   - Code review outcome.
   - Release mechanics audit outcome, when applicable.
   - Mandatory checks performed and their results.
   - Missing or skipped checks and their reasons.

4. **Panel verdict**
   - `blocked`, `incomplete`, or `not blocked`.
   - Evidence supporting the verdict.
   - Review completeness and material limitations.

5. **Blocking findings**
   - All blocking findings in full, grouped by role.
   - Cross-references between related findings.

6. **Non-blocking findings**
   - Outstanding non-blocking findings grouped by role.

7. **Coverage and limitations**
   - Areas not covered by any role.
   - Required reviews that could not be completed.
   - Context isolation limitations.
   - Missing evidence and unresolved disagreements.

## Read-only operation

The panel is read-only with respect to the reviewed working tree and
remote repository state.

Temporary environments, scratch directories, and throwaway clones may
be used in accordance with the shared report format.

Do not fix findings, modify the reviewed working tree, create commits,
push branches, open pull requests, merge changes, create tags, or
publish releases as part of the panel.

Fix findings only when the user explicitly requests implementation.

After subsequent changes, rerun affected roles and validation checks
against the updated candidate.

Do not reuse earlier validation evidence when the changes invalidate
its applicability.

The panel reports review evidence and limitations. Final acceptance
and release decisions remain subject to the applicable project
authorization and approval requirements.