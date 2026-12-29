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
3. Report actionable findings first, ordered by severity. Write all findings
   and review reports in English, use the convention prefixes, identify the
   file and relevant line, and describe conditions and impact. Distinguish
   confirmed problems from questions or missing evidence.
4. Report the scope, checks performed, and any limitations. Explicitly state
   when no findings were identified; do not imply that unrun tests passed.

A review is read-only unless the user also asks for fixes. Do not post
comments, approve, merge, or modify the worktree without authorization.

## Autonomous local self-review

Use this mode before completing an autonomous implementation or fix, even if
no PR exists. This is the implementing agent's own local review, not an
independent review, approval, or a substitute for human review.

1. Identify the task's base and all task-owned changes, including staged,
   unstaged, newly created, and already committed task changes. Do not treat
   unrelated pre-existing changes as your own or modify them.
2. Conduct a review round by inspecting all task-owned changes and relevant
   surrounding code. Recheck requirements, correctness, callers, error paths,
   regressions, unintended behavior changes, and missing tests or
   documentation. Apply the relevant project review criteria.
3. If a round finds no actionable task-related issues, stop reviewing. A clean
   first round is sufficient.
4. Otherwise, fix confirmed task-related issues where possible, add or update
   regression tests as applicable, and rerun relevant checks. If a fix was
   made and a round remains, conduct another full review of the task-owned
   changes, including the fixes, to detect new or previously missed issues.
   If an issue cannot be fixed, report it and the reason; do not repeat an
   unchanged review merely to use the remaining rounds.
5. Conduct at most **three review rounds total**, including the initial
   round. If issues remain after the third round, stop reviewing and report
   them. Any fixes made after that round must be validated with relevant
   checks, but must be reported as not having received another review round.
   Do not claim a clean review or completed verification in that case.
6. Summarize the number of rounds, their outcome, checks run, unresolved
   issues, unreviewed fixes, and skipped checks in the final report. Never
   claim an independent review occurred unless it actually did.

If self-review cannot be completed, report the limitation explicitly rather
than treating it as passed. Do not introduce unrelated fixes or publish
anything as part of this review.
