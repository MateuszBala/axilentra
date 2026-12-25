---
name: code-review
description: 'Use for an Axilentra code review of a PR, branch, commit, or local diff, and for the local self-review required before an LLM completes an autonomous implementation.'
---

# Review changes

Follow the [code review conventions](../../../docs/CODE_REVIEW_CONVENTIONS.md).
Select the mode based on the request. Both modes require inspecting the
relevant code and evidence; neither replaces human review or required checks.

## Standard review

Use this mode when asked to review a PR, branch, commit, or existing changes.

1. Establish the requested scope and comparison base. Inspect the diff and
   enough surrounding code, tests, and documentation to understand the
   affected behavior. If the base is unclear, obtain clarification rather
   than assuming one.
2. Check applicable items in the project conventions: correctness, public
   contracts, numerical validation, backend behavior, tests, documentation,
   security, and substantiated performance claims.
3. Report actionable findings first, ordered by severity. Use the convention
   prefixes, identify the file and relevant line, and describe conditions and
   impact. Distinguish confirmed problems from questions or missing evidence.
4. Report the scope, checks performed, and any limitations. Explicitly state
   when no findings were identified; do not imply that unrun tests passed.

A review is read-only unless the user also asks for fixes. Do not post
comments, approve, merge, or modify the worktree without authorization.

## Autonomous local self-review

Use this mode before completing an autonomous implementation or fix, even if
no PR exists. This is the implementing agent's own local review, not an
independent review, approval, or a substitute for human review.

1. Identify the task's base and inspect all task-owned changes, including
   staged, unstaged, and newly created files. Do not treat unrelated pre-existing
   changes as your own or modify them.
2. Recheck requirements against the actual changes and surrounding code.
   Look for correctness issues, missed callers, error paths, regressions,
   unintended behavior changes, and missing tests or documentation. Apply the
   relevant project review criteria.
3. Fix confirmed issues caused by the task, add or update regression tests
   where applicable, and rerun the relevant checks. Reinspect the resulting
   changes until the identified issues are resolved or a blocker is reported.
4. Summarize the local self-review, checks run, unresolved risks, and skipped
   checks in the final report. Never claim an independent review occurred
   unless it actually did.

If self-review cannot be completed, report the limitation explicitly rather
than treating it as passed. Do not introduce unrelated fixes or publish
anything as part of this review.
