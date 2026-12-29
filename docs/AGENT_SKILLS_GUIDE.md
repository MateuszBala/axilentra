# Agent skills guide

This guide explains when to use the project skills for coding agents and in
what order. The skills are stored in the repository under
`.agents/skills/<name>/SKILL.md`.

The guide adds no requirements. If it differs from `AGENTS.md`, a skill, or a
project standard, they take precedence.

## Table Of Contents

- [Quick reference](#quick-reference)
- [When to use each skill](#when-to-use-each-skill)
- [Choosing between similar skills](#choosing-between-similar-skills)
- [Order for common tasks](#order-for-common-tasks)
- [Order within a review panel](#order-within-a-review-panel)
- [Rules that always apply](#rules-that-always-apply)
- [Example requests](#example-requests)

## Quick reference

1. For a large task with separable parts, start with `task-orchestration`.
   Skip it for small tasks.
2. Use the skill that matches what you change.
3. When you change project rules or skills, add `conventions-audit` in
   `targeted` mode.
4. Finish with the `code-review` self-review. It is mandatory whenever an
   agent implements or fixes something autonomously.
5. Run specialized reviews on request. Before a release or a large merge, you
   can run them together through `release-review-panel`.

## When to use each skill

### Coordination

| Skill | Use it when | Skip it when |
| --- | --- | --- |
| `task-orchestration` | The task has several deliverables or independent parts, such as code, theory, and a tutorial | The work is small, tightly coupled, or sequential |

### Making changes

| Skill | Use it when | Main check |
| --- | --- | --- |
| `numerical-method-implementation` | You add, change, debug, or validate a numerical method or backend adapter | `make check`, `make docs-check`, and notebooks when applicable |
| `python-testing` | You add or change tests, or debug a test failure | A narrow pytest selection, then `make check` |
| `python-docstrings` | You write docstrings for the public API | `make test` and `make docs-check` |
| `documentation-authoring` | You change Markdown files, Sphinx pages, theory, standards, or agent instructions | `make docs-check` for published pages |
| `tutorial-authoring` | You add or change a tutorial, its data, or a tutorial index | `make -C tutorials/notebooks verify` |
| `benchmark-authoring` | You make a performance claim or materially change an algorithm, backend, or allocation pattern | Comparison of both versions in the same environment |
| `shell-script-maintenance` | You create, change, or review a Bash script | `bash -n` and the failure paths |

### Checking changes

| Skill and mode | Use it when | Question it answers |
| --- | --- | --- |
| `code-review`, self-review | An agent finishes its own implementation or fix | Is my change correct and complete? |
| `code-review`, standard | You review a pull request, branch, commit, or local changes | Is this change ready to be accepted? |
| `conventions-audit`, `targeted` | You change particular rules | Does the rule agree with everything that depends on it? |
| `conventions-audit`, `full` | For a release, a panel, or an explicit request | Is the whole rule system consistent? |

### Specialized reviews

These reviews are read-only. They report problems and do not fix them.

| Skill | Use it when the change affects |
| --- | --- |
| `new-user-review` | The README, the user guide, tutorials, or the public API |
| `new-contributor-review` | Contributor documentation, conventions, the Makefile, CI, or the pull request template |
| `theory-review` | Theory pages, numerical methods, or citations |
| `numerical-validation-review` | Numerical methods, backends, or tolerances |
| `api-consistency-review` | The public API |
| `architecture-review` | Module layout, dependencies, or backends |
| `test-adequacy-review` | Source code or tests |
| `benchmark-review` | Benchmarks, performance-sensitive code, or performance claims |

### Releases

| Skill and mode | Use it when |
| --- | --- |
| `release-review-panel` | A release or large merge needs review from several perspectives |
| `release-preparation`, `audit` | You want to know whether a candidate is ready |
| `release-preparation`, `prepare` | You explicitly want a release prepared |
| `release-preparation`, `publish` | You explicitly want a release published |

## Choosing between similar skills

| Choice | Guidance |
| --- | --- |
| `python-testing` or `test-adequacy-review` | The first writes tests. The second judges whether they would catch a future regression. |
| `benchmark-authoring` or `benchmark-review` | The first measures. The second judges the measurements and conclusions. |
| `theory-review` or `numerical-validation-review` | The first covers mathematics, sources, and agreement between the page and the code. The second covers the accuracy of results. A new method usually benefits from both. |
| `code-review` or `release-review-panel` | Use `code-review` for an ordinary pull request. The panel is for a release or large merge and runs `code-review` itself. |
| `release-review-panel` or `release-preparation` | The panel collects role reviews and is optional. The formal audit in `release-preparation` is mandatory before a release. |

## Order for common tasks

Steps marked **required** follow from a skill or project standard. Steps marked
**recommended** are advice. Unmarked steps describe the usual workflow; use them
when they apply.

### Small bug fix

1. Use `python-testing` to add a test that reproduces the defect. Writing it
   before the fix is **recommended**.
2. Fix the code.
3. Use `python-docstrings` if the public contract changes.
4. Run `make check`.
5. Finish with the `code-review` self-review (**required**).

If the defect affects a numerical method, start with
`numerical-method-implementation`.

### New or changed numerical method

1. Use `task-orchestration` if the work has independent parts.
2. Use `numerical-method-implementation` to guide the whole change. Start with
   the [implementation checklist](IMPLEMENTATION_CHECKLIST.md), the mathematical
   variant, and the API contract (**required**).
3. Write the code together with its tests, using `python-testing`. Take expected
   values from an independent source, as the
   [numerical validation standard](NUMERICAL_VALIDATION_STANDARD.md) describes
   (**required**).
4. Use `python-docstrings` for the public interface.
5. Use `documentation-authoring` for the theory page and its sources.
6. Use `tutorial-authoring` for a user-facing feature.
7. Use `benchmark-authoring` when the checklist calls for a benchmark.
8. Run `make check` and `make docs-check`, and verify the notebooks when
   applicable.
9. Finish with the `code-review` self-review of the complete change
   (**required**).
10. On request, run `numerical-validation-review`, `theory-review`,
    `api-consistency-review`, and `test-adequacy-review`. Add `benchmark-review`
    if the change includes benchmarks.

When workstreams run in parallel, agree on the API contract before starting
tests, examples, or documentation that use it (**required**). Research can start
earlier. Organize the commits as described in the
[commit conventions](COMMIT_CONVENTIONS.md#commit-granularity).

### Documentation or tutorial

1. Use `documentation-authoring` or `tutorial-authoring`.
2. Run `make docs-check` or verify the notebooks.
3. Finish with the `code-review` self-review.
4. On request, run `theory-review` for theory, or `new-user-review` for the user
   guide and tutorials.

### Project rule, agent instruction, or skill

1. Use `conventions-audit` in `targeted` mode to find everything that depends on
   the rule. Doing this before editing is **recommended**.
2. Use `documentation-authoring` to update the rule and its dependents.
3. Update the affected cases in `.agents/evaluations/` (**required** when the
   expected behavior changes).
4. Check the finished change with `conventions-audit` in `targeted` mode.
5. Finish with the `code-review` self-review. Apply the rules from before the
   change, as described in the
   [code review conventions](CODE_REVIEW_CONVENTIONS.md#use-of-llm-tools)
   (**required**).

### Performance improvement

1. Use `benchmark-authoring` to measure the current version. Doing this before
   changing the code is **recommended**.
2. Change the code. For numerical code, also use
   `numerical-method-implementation`.
3. Use `python-testing` to confirm that the results are still correct.
4. Repeat the same measurement in the same environment, following the
   [benchmarking conventions](BENCHMARKING_CONVENTIONS.md) (**required**).
5. Finish with the `code-review` self-review.
6. On request, run `benchmark-review`.

### Review of an existing change

1. Use `code-review` in standard mode. Establish the comparison base and resolve
   the commits first (**required**).
2. Add a specialized review if the change needs one.
3. Make corrections only after separate authorization (**required**).

### Release

1. Optionally run `release-review-panel`. It runs the applicable roles,
   `code-review`, and a preliminary `release-preparation` audit.
2. Fix blocking problems through the normal branch and pull request workflow.
3. When explicitly asked, use `release-preparation` in `prepare` mode. Follow the
   [version upgrade conventions](VERSION_UPGRADE_CONVENTIONS.md).
4. Run the formal audit of the exact release commit, following the
   [release audit standard](RELEASE_AUDIT_STANDARD.md) (**required**).
5. An authorized administrator records the decision. An agent cannot make it
   (**required**).
6. When explicitly asked, use `release-preparation` in `publish` mode, and only
   for the authorized operations (**required**).

If the candidate changes after the audit, reassess it and obtain a new decision
before tagging (**required**).

## Order within a review panel

Each role should run in a separate agent with a fresh context. The order of the
roles then does not matter.

Without separate agents, start with `new-user-review` and
`new-contributor-review` (**required**). These roles must not rely on internal
project knowledge that the other roles read. Label such reviews
`shared-context`; they are not independent reviews.

## Rules that always apply

- Perform the self-review after all changes. One clean round is enough, and
  three rounds are the limit.
- A later change invalidates the results of the checks that it affects. Rerun
  those checks and leave the others.
- A required check without a result makes a review `incomplete`. It is never
  reported as passed, and it blocks a release.
- Authorization to commit does not include a push. Authorization to push a
  working branch includes opening a pull request, unless you say otherwise.
- Authorization to prepare a release does not include publishing it.
- Merging always needs separate authorization.

## Example requests

| Request | Expected result |
| --- | --- |
| "Fix the error in X." | The agent selects the skills and finishes with a self-review. |
| "Run `theory-review` on page Y without making corrections." | A report only. |
| "Run `release-review-panel` for `develop`." | Role reports and a panel verdict. |
| "Prepare release X.Y.Z without publishing it." | The `prepare` mode of `release-preparation`. |
