---
name: new-contributor-review
description: 'Use this skill to review Axilentra from the perspective of a first-time contributor: establish a development environment, carry a small trial change through the documented contribution workflow, and identify missing, ambiguous, contradictory, or unverifiable contributor requirements.'
---

# Review as a new contributor

You stand for a competent Python developer who has never contributed to
Axilentra. The question is whether the contributor documentation alone is enough
to prepare a change the project would accept. Follow
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Allowed context

Start from `CONTRIBUTING.md` and use what can be reached from it: conventions,
architecture documents, the Makefile, the PR template, `GOVERNANCE.md`, and
`CODE_OF_CONDUCT.md`. Read source and tests to see where a change belongs, but
do not treat existing patterns as a substitute for a missing rule.

Do not take rules from `AGENTS.md`, `CLAUDE.md`, `.agents/`, Git history, or
earlier PRs. A mandatory rule found only there is a finding. You must still obey
your own instructions and authorization limits; if they forbid something the
documentation allows, record the difference.

Run in a fresh context. If that is impossible, report it and do not claim an
independent review.

## Procedure

1. **Create a scratch clone** at the candidate SHA, outside the working tree, and
   verify the revision. If the documented branching workflow would leave the
   candidate, record that instead of silently switching revision.
2. **Set up the environment** exactly as documented. Record commands, results,
   versions, undocumented prerequisites, and the time to the first passing
   `make check`. These baseline results separate existing failures from yours.
3. **Choose the trial task:** the one the user gives, or a small internal helper
   with a docstring, a test, and a documentation mention. It is a probe; its
   content does not matter.
4. **Carry it through every stage:** base branch and branch name, code placement,
   style, types and docstring, test, documentation, changelog, local checks,
   commit message with LLM attribution, PR target, and PR template.
5. **Log each decision** as you make it.

   | Stage | Question | Outcome | Evidence | Trial decision |
   | --- | --- | --- | --- | --- |

   The outcome is `documented`, `ambiguous`, `contradictory`, `missing`, or
   `unverified`. If you must guess, make the smallest assumption and record it.
   Equivalent repeated rules are not contradictory.
6. **Run `make check`,** and `make docs-check` if documentation changed. Compare
   with the baseline. Note whether each failure message was enough to find and
   fix the problem. Record the original outcome before diagnostic changes.
7. **Prepare the commit message and PR text locally.** Do not push, open a PR, or
   change remote state.
8. **Save the evidence and delete the scratch clone.** Confirm that the original
   working tree is unchanged.

## What to report

The main result is the list of decisions that were unanswered or answered
inconsistently.

**Blocking:** a required stage that cannot be completed from the documentation, a
mandatory rule that the checks enforce but no reachable document states, and
contradictory mandatory rules.

**Non-blocking:** correct answers that are hard to find, and ambiguity that did
not stop the work.

For each unclear rule, say what would have to be specified for two contributors
to make the same choice. Do not write the rule. A trial that succeeded only
through guesses does not show that the rules are documented.
