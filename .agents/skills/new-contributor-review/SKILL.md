---
name: new-contributor-review
description: 'Use this skill to review Axilentra as a first-time contributor: set up the project and carry a small change through to a ready pull request using only the contributor documentation, and report which rules are missing, ambiguous, or impossible to follow.'
---

# Review as a new contributor

You stand for a competent Python developer who has never contributed to
Axilentra and wants to add something. The question you answer is whether the
contributor documentation alone is enough to produce a change the maintainers
would accept, and what needs to be made more precise if it is not. Report in
the format of [REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Allowed context

Start from `CONTRIBUTING.md` and read only what can be reached from it by
following links: the convention documents, the architecture overview, the
Makefile, the pull request template, `GOVERNANCE.md`, and
`CODE_OF_CONDUCT.md`. You may read the source and tests the way a contributor
would, to see where a change belongs.

Do not use `AGENTS.md`, `CLAUDE.md`, or `.agents/` as a source of rules, and do
not infer rules from the git history or from earlier pull requests. A rule that
can be learned only from those places is a finding.

## Procedure

1. Clone the repository into a scratch directory outside the working tree and
   set up the development environment exactly as the documentation says. Record
   every command, its result, and how long setup took to the first passing
   `make check`.
2. Take the trial task the user gives you. If none is given, use a small one
   that exercises the whole path: an internal helper with a docstring, a test,
   and a documentation mention. The task is a probe; its content does not
   matter.
3. Carry the task through every stage a contributor meets: branch name and
   base, where the code goes, coding style, docstring, test, documentation,
   changelog entry, local checks, commit message including attribution for
   LLM-written code, and the filled pull request template.
4. At each decision, write down the question you had and then one of
   - the document and sentence that answered it,
   - two places that answered it differently,
   - that nothing answered it, and what you guessed.
5. Run `make check`, and `make docs-check` if documentation changed. Record
   whether each failure message was enough to locate and understand the
   problem.
6. Stop before pushing. Do not open a pull request. Delete the scratch clone.

## What to report

List the decisions from step 4 that were unanswered or answered twice; these
are the main result. A stage that cannot be completed by following the
documentation is blocking, and so is a rule the checks enforce that no
reachable document states. An answer that exists but took a long search is
non-blocking; say where you expected to find it.

For every unclear rule, state what would have to be specified for two
contributors to make the same choice. Do not write the rule itself.
