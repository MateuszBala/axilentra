---
name: release-review-panel
description: 'Use this skill to run the Axilentra role reviews before a release or a large merge: it selects the roles that apply to the change, runs each one in isolation, and combines their reports into one release verdict.'
---

# Run the role review panel

The panel checks two things before a release: that the project is clear to the
people it is written for, and that the change does not regress behavior,
documentation, or rules. Each role is a separate skill. Reports follow
[REPORT_FORMAT.md](REPORT_FORMAT.md). The panel never replaces human review,
the `code-review` skill, or the required checks.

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

1. Establish the scope. The head is the release candidate. The base is the
   latest release tag; if no tag exists, say so and review the whole tree
   against the empty state for clarity roles and against `develop` history for
   regression roles.
2. List the changed paths between base and head and select the roles from the
   table. For a release, run every role unless its column is untouched; record
   each role that was skipped and why.
3. Run each selected role in a separate agent with a fresh context, so that the
   role's context limits hold. Give it the base and head refs and nothing from
   the other roles. If separate agents are unavailable, run the roles one after
   another, the context-limited ones (`new-user-review`,
   `new-contributor-review`) first, and say in the final report that isolation
   was not possible.
4. Run the `code-review` skill in standard mode on the same diff, and the
   `release-preparation` skill for the release mechanics.
5. Collect the reports unchanged. Do not soften, merge, or drop findings. When
   two roles report the same location, keep both and cross-reference them.

## Panel report

1. Scope: base, head, roles run, roles skipped with reasons.
2. A table: role, verdict, number of blocking findings.
3. Release verdict: `blocked` if any role or the code review is `blocking`,
   otherwise `not blocked`. A `not blocked` verdict lists the open non-blocking
   findings.
4. All blocking findings in full, grouped by role.
5. What no role covered, and every check that was skipped.

The panel is read-only. Fix findings only when the user asks, and rerun the
affected roles afterwards.
