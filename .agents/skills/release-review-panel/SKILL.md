---
name: release-review-panel
description: 'Use this skill to coordinate Axilentra role reviews before a release or a large merge, select applicable roles, preserve context isolation where available, and establish an evidence-based panel verdict.'
---

# Run the role review panel

Each role is a separate skill. Roles and the panel follow
[REPORT_FORMAT.md](REPORT_FORMAT.md). The panel does not replace human review,
mandatory checks, the formal release audit, or release authorization.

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

1. **Fix the scope.** State whether this is a release or a large merge. Resolve
   base and head to SHAs and use them for every role. The default base is the
   preceding release tag for a release, and the merge base for a merge. Without
   an earlier tag, review the whole tree.
2. **Select roles** from the changed paths and their indirect effects. For a
   release, consider every role and skip one only when its area is unaffected.
   Record the reason for each selection and exclusion. A role that is not
   applicable differs from a required role that could not run.
3. **Run each role in a separate agent with a fresh context.** Give it its
   skill, the report format, the SHAs, the scope, and only the evidence the role
   permits. Do not pass on findings from other roles.
   - Without independent agents, run the roles in sequence, starting with
     `new-user-review` and `new-contributor-review`, and label them
     `shared-context`. This is a degraded mode, not independent review.
   - If excluded evidence already in the context prevents a meaningful review,
     mark the role `not run`.
4. **Run the common checks.** Use [code-review](../code-review/SKILL.md) in
   standard mode on the same SHAs. For a release, also use
   [release-preparation](../release-preparation/SKILL.md) in audit mode. Run the
   applicable non-mutating validation. Do not change versions, the changelog,
   tags, or branches.
5. **Collect the reports unchanged.** Do not soften, merge, or drop findings.
   Cross-reference findings about the same place. Check that every report covers
   the agreed SHAs, and report disagreements with the evidence on both sides.
6. **Set the verdict.** The first that applies:
   - `blocked`: a confirmed blocking finding exists in a role report, the code
     review, or a mandatory check.
   - `incomplete`: no confirmed blocking finding exists, but a required role,
     check, or independent review is missing or incomplete.
   - `not blocked`: everything required was completed and nothing blocks.

A shared-context review is useful evidence but does not satisfy a requirement
for independent review. `not blocked` does not authorize merging or release.

## Panel report

1. **Scope:** review type, refs, SHAs, comparison strategy, limitations.
2. **Roles:** one row per role, including skipped ones.

   | Role | Execution status | Context isolation | Verdict | Blocking findings | Limitations |
   | --- | --- | --- | --- | --- | --- |

   Execution status is `completed`, `incomplete`, `not run`, or
   `not applicable`.
3. **Common checks:** code review, release mechanics, commands and results,
   and checks not run.
4. **Verdict** with its evidence.
5. **Blocking findings** in full, by role, then **non-blocking findings**.
6. **Limitations:** uncovered areas, isolation, missing evidence, and
   unresolved disagreements.

After later changes, rerun the affected roles and checks.
