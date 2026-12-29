---
name: code-review
description: 'Use for reviewing Axilentra pull requests, branches, commits, and local changes, and for the mandatory autonomous self-review of implementation tasks, including final change reconciliation and validation evidence verification.'
---

# Review changes

Follow the [code review conventions](../../../docs/CODE_REVIEW_CONVENTIONS.md)
and the standards relevant to the change. Neither mode below replaces required
checks, independent review, human approval, or repository authorization.

## Standard review

Use this mode for an existing PR, branch, commit, or set of local changes.

1. Establish the scope and comparison base. Resolve commits to SHAs; for local
   changes, record the base and the working tree state. If the base is unclear,
   ask or report the review as incomplete rather than assuming one.
2. Inspect the whole diff and enough surrounding code, tests, and documentation
   to understand its effects, including callers and dependents.
3. Apply the relevant criteria from the conventions. Use a specialized review
   skill when the change needs one. Passing tests alone do not prove
   correctness.
4. Run applicable non-mutating checks. Confirm that existing results belong to
   the reviewed revision.
5. Report in English, most severe first, using the convention prefixes. Give
   the location, conditions, evidence, expected behavior, and impact. Separate
   confirmed defects from questions and missing evidence. Say explicitly when
   there are no findings.
6. State the scope, checks and results, checks not run, completeness, and
   remaining risks. Within a release panel, use the
   [shared report format](../release-review-panel/REPORT_FORMAT.md).

This mode is read-only. Do not edit, comment, approve, or merge without
separate authorization.

## Autonomous local self-review

Use this mode before completing any autonomous implementation or fix, with or
without a PR. It is the implementing agent's own check, not independent review.

Match the depth to the size and risk of the change. For a simple change, one
careful pass over the diff and its direct effects is a full round; skip criteria
that cannot apply. Required checks still run.

1. **Identify the task's changes** against the task baseline: staged, unstaged,
   new, already committed, generated, and delegated. Leave unrelated changes
   untouched. If ownership is unclear, say so and avoid destructive cleanup.
2. **Review the complete change set** together with the surrounding code:
   requirements, correctness, callers, contracts, error paths, boundaries,
   regressions, unintended changes, tests, and documentation. For work
   coordinated through [task-orchestration](../task-orchestration/SKILL.md),
   the lead agent reviews the integrated result; delegated reviews are only
   supporting evidence.
3. **Stop if the round is clean.** One clean full round is enough.
4. **Otherwise fix confirmed task-related issues,** add regression tests where
   applicable, rerun the affected checks, and review the complete change set
   again. Report issues that cannot be fixed, with the reason.
5. **Perform at most three full rounds,** including the first. Fixes, delegated
   work, or a changed approach do not reset the count. Changes made after the
   third round must be validated and reported as unreviewed.
6. **Reconcile before finishing.** Compare the final repository state with what
   the last round covered. Review later changes in another round if one remains;
   otherwise report them as unreviewed. Rerun checks whose code, inputs,
   configuration, or dependencies changed since they ran. Do not rerun
   unaffected checks.

Never weaken tests, tolerances, or standards to get a clean result. Do not
commit, push, or publish merely because the review finished.

### Outcome

Report these separately. Scale the detail to the change: a few sentences are
enough for a small fix.

- **Self-review:** `clear`, `findings remain`, or `incomplete`. It is
  `incomplete` when any final change did not receive a full round. If findings
  also remain, report both.
- **Validation completeness:** `complete` when every mandatory check has a
  current, conclusive result, otherwise `incomplete`. This says nothing about
  whether the checks passed.
- **Validation results:** each check as `passed`, `failed`, `inconclusive`,
  `not run`, or `not applicable`. Mark results that later changes invalidated;
  they do not satisfy a requirement.

Include the number of rounds, what they found and fixed, unresolved or
unreviewed items, skipped checks with reasons, and remaining risks.
