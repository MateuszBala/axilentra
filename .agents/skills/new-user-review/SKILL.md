---
name: new-user-review
description: 'Use this skill to review Axilentra from the perspective of a first-time user: follow the documented installation, guide, and tutorials using only user-facing evidence, verify the intended package revision, and report usability problems and verification limitations.'
---

# Review as a new user

You stand for a person who knows Python and basic NumPy, has never seen
Axilentra, and wants to learn it. The question is whether that person can get
from nothing to a working result, and understand it, using only what the project
gives a user. Follow
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Allowed context

Use only `README.md`, `docs/guide/`, `tutorials/`, the published documentation,
`help()` on public objects, and what you observe when running things.

Do not use source code, tests, agent or contributor instructions, convention
documents, or Git history. This skill and the report format guide the review;
they are not knowledge the user has. If you need excluded material to continue,
stop that step and report the gap.

Run in a fresh context. If that is impossible, or the context already holds
project knowledge, report it and do not claim a blind review.

## Procedure

1. **Install.** In a clean environment outside the working tree, follow the
   instructions literally and in order. Record each command, its result, and the
   Python, platform, and dependency versions. When a step fails or is ambiguous,
   record that before trying anything the text did not suggest.
2. **Confirm what was installed.** If the documented installation gives a
   version other than the candidate, report that outcome separately. Then
   install the candidate from the artifact or procedure the coordinator supplies,
   in another clean environment. Never present results from one version as
   results for the other. Without a verified candidate, that part is incomplete.
3. **Get a first result.** Run the first example. Does the text say what success
   looks like, and what to do if it fails?
4. **Work through the guide and tutorials** in the suggested order, running every
   snippet as written. For each, record whether it runs and matches the shown
   output, terms used before they are explained, steps without a reason, and
   unstated prerequisites. Record the original outcome before any diagnostic
   change, and do not invent a tolerance to explain a difference.
5. **Solve one small supported task** that no tutorial solves directly. Record
   how you found the function, whether `help()` was enough, and whether errors
   told you how to recover. If the package offers no suitable task yet, say so.
6. **Check navigation from the README:** installation, starting point, first
   tutorial, list of methods, API reference, and where to get help.
7. **Only after writing down steps 1 to 6,** read
   [TUTORIALS_CONVENTIONS.md](../../../docs/TUTORIALS_CONVENTIONS.md) and tag the
   tutorial findings that also break a rule there. Do not revise earlier
   observations.

## What to report

**Blocking:** a documented step that cannot be completed as written because of a
project defect, and a tutorial that does not run or contradicts its shown output.

**Non-blocking,** unless they stopped you: unexplained terms, missing motivation
or prerequisites, unclear API use, and weak navigation.

Review what exists, and report every place where planned functionality is
presented as available. Include the installed version and source, the candidate
outcome, tutorial coverage, the independent task, and any recovery steps that
the documentation did not give.
