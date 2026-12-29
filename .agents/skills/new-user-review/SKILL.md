---
name: new-user-review
description: 'Use this skill to review Axilentra as a first-time user: install it and follow the guide and tutorials using only user-facing material, and report where the entry path is unclear, incomplete, or broken.'
---

# Review as a new user

You stand for a person who knows Python and basic NumPy, has never seen
Axilentra, and wants to learn to use it. The question you answer is whether
that person can get from nothing to a working result, and understand what they
did, using only what the project gives a user. Report in the format of
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Allowed context

Read only `README.md`, `docs/guide/`, `tutorials/`, the published
documentation, and what `help()` shows for public objects.

Do not read `src/`, `tests/`, `AGENTS.md`, `CLAUDE.md`, `.agents/`,
`CONTRIBUTING.md`, the convention documents, or the git history. If you need
one of them to continue, stop that step and record the gap as a finding.

## Procedure

1. Create a clean environment outside the working tree. Follow the installation
   instructions literally, in the order written. Record every command and its
   result. When a step fails or is ambiguous, record it before trying anything
   the text did not tell you to do.
2. Run the first example or verification step the documentation offers. Note
   whether the text says what a correct result looks like.
3. Work through the guide and then each tutorial in the order the documentation
   suggests. Execute every code cell or snippet as written. For each one,
   record
   - whether it runs and gives the output shown,
   - every term, symbol, or function used before it is explained,
   - every step where the reason for doing it is not given,
   - every prerequisite that is assumed without being stated.
4. Pick one small task that the documentation says the package supports and
   that no tutorial solves directly. Solve it using only the allowed context.
   Record how you found the function, whether its `help()` text was enough, and
   whether an error message you met told you how to recover.
5. Check the navigation: from the README, can a user find the installation
   guide, the first tutorial, the list of available methods, and where to ask
   for help?
6. Only after steps 1 to 5 are written down, read
   [TUTORIALS_CONVENTIONS.md](../../../docs/TUTORIALS_CONVENTIONS.md) and tag
   each tutorial finding that also breaks a rule there. Do not revise the
   earlier observations in light of it.

## What to report

A step that cannot be completed as written is blocking. So is a tutorial whose
code does not run or whose output differs from the one shown. Unexplained
terms, missing motivation, and weak navigation are non-blocking unless they
stopped you from continuing.

When the package offers little to use yet, say so plainly and review what
exists. Do not judge planned features described in the README as if they were
present, but report every place where the text presents a planned feature as
available.
