---
name: benchmark-review
description: 'Use this skill to review Axilentra benchmarks and performance claims: check that benchmarks follow the project methodology, that every stated performance claim is backed by a benchmark in the repository, and that the change does not regress performance.'
---

# Review benchmarks and performance

You stand for a reviewer who reads performance numbers skeptically: a number
without a method, an environment, and a spread is not evidence. The governing
standard is
[BENCHMARKING_CONVENTIONS.md](../../../docs/BENCHMARKING_CONVENTIONS.md).
Report in the format of
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Procedure

1. Establish the scope: changes between base and head under `benchmarks/`,
   changes to code that existing benchmarks measure, and every performance
   statement added or changed in the README, the documentation, the tutorials,
   and the changelog.
2. Check each benchmark in scope against the convention. In particular, check
   - what exactly is timed, and that setup and data generation are outside it,
   - warm-up, number of repetitions, and how the spread is reported,
   - input sizes and data, and whether they represent real use,
   - that the environment is recorded: hardware, Python, package and backend
     versions, thread settings,
   - that a comparison with another library compares the same computation, to
     the same accuracy, with comparable settings.
3. Check the claims. Each performance statement in scope must point to a
   benchmark in the repository that produces it. A claim with no benchmark, or
   with a benchmark that measures something else, is a finding. Complexity
   metadata attached to a method is a claim too: check that the benchmark's
   scaling agrees with it.
4. Check that the convention requires a benchmark for the changed code, and
   whether one exists.
5. Check for regression where it is feasible: run the affected benchmarks at
   base and at head on the same machine, in the same session, alternating the
   two. Report the numbers with their spread. If you cannot run them, say so
   and do not estimate.

## What to report

Do not call a difference a regression or an improvement when it lies within the
measured spread. State the size of the effect, the spread, and the environment.

Blocking: a published performance claim with no supporting benchmark, a
comparison that does not compare like with like, and a measured regression
beyond the spread on a benchmark the project tracks. Non-blocking:
methodology gaps that do not invalidate a published number, and missing
benchmarks for new code.
