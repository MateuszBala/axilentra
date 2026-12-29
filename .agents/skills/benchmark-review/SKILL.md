---
name: benchmark-review
description: 'Use this skill to review Axilentra benchmarks and performance claims: verify benchmark coverage, computational equivalence, measurement methodology, reproducibility, scaling, memory behavior, performance regressions, and the evidence supporting performance-related decisions.'
---

# Review benchmarks and performance

You stand for a reviewer who reads performance numbers skeptically: a number
without a method, an environment, and a spread is not evidence. The governing
documents are the
[benchmarking conventions](../../../docs/BENCHMARKING_CONVENTIONS.md) and, where
relevant, the [vectorization policy](../../../docs/VECTORIZATION_POLICY.md) and the
[performance guide](../../../docs/guide/performance.md). Follow
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Procedure

1. **Scope.** Take changes under `benchmarks/`, changes to code they measure, and
   performance statements in the README, documentation, tutorials, docstrings,
   changelog, and method metadata. Words such as "fast" or "memory-efficient"
   count when they imply something measurable.
2. **Required benchmarks.** Decide from the conventions whether the change needs a
   measurement, and of what. Runtime does not show memory use, and the reverse.
   Not every new implementation needs a benchmark.
3. **Infrastructure.** Check that ASV discovers and runs the benchmarks. A
   scaffold or smoke test is not a performance baseline, and a method that was
   never measured has none.
4. **Design.** For each benchmark, check:
   - what exactly is timed, with setup outside it unless users pay that cost,
   - warm-up, compilation, and caching, reported separately where relevant,
   - fresh equivalent input for operations that modify their input,
   - that asynchronous backends are synchronized before the timer stops,
   - what a memory figure includes; Python-level tracking can miss native and
     accelerator memory,
   - input sizes and data that represent real use and do not favor one side.
5. **Equivalence.** Before comparing, confirm that both sides solve the same
   problem with the same precision, stopping criteria, validation, threads, and
   device. Speed gained by lower accuracy or skipped work is not a like-for-like
   improvement. State whether the comparison covers the public call or only the
   kernel, including conversion and transfer costs.
6. **Measure** where feasible: base and head on the same machine, in the same
   session, alternating the order. Record the command, environment, runs, raw
   values, and spread. Do not drop unfavorable runs without a stated reason. If you
   cannot run a benchmark, say so and do not estimate.
7. **Interpret.** Report absolute values with units, and relative change as
   `(head - base) / base`; if you give a speedup, define it as `base / head`. Do
   not present a spread as a confidence interval. Report runtime and memory
   together when one improves at the other's expense.
8. **Scaling.** Measurements show behavior over the tested range, not an asymptotic
   class. Check complexity metadata against the algorithm, and explain deviations
   or report them as unexplained.
9. **Claims.** Each claim needs a benchmark that measures that property, with a
   result that supports it. Do not extend it to other workloads, hardware, or
   versions.
10. **Changed benchmarks.** If inputs, timing boundaries, or metrics changed,
    earlier results are no longer comparable. Check that required measurement was
    not weakened.

## Comparison status

| Status | Use when |
| --- | --- |
| `improvement`, `regression` | Repeatable evidence under comparable conditions shows the effect |
| `no material change` | Evidence places the difference within a justified equivalence range |
| `inconclusive` | The measurements cannot decide; failing to detect a difference is not equivalence |
| `not comparable` | Workload, correctness, or conditions differ materially |
| `not run`, `not applicable` | No comparison was made, or none applies |

This status is separate from severity. Judge severity by documented budgets, the
affected workload, and practical impact. Do not invent a threshold, and do not
dismiss a material regression because no threshold exists. The maintainer decides
on intentional trade-offs.

## What to report

**Blocking:** a published claim without its required benchmark, or one that
misrepresents the result; a missing mandatory benchmark; an unlike comparison
presented as equivalent; a method flaw that invalidates a required conclusion; a
regression that breaks a requirement or materially affects users; correctness lost
for speed.

**Non-blocking:** optional benchmarks, minor measured slowdowns, and method
improvements that do not change a conclusion.

Add these tables:

| Benchmark | Parameters | Metric | Base | Head | Spread | Change | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |

| Claim | Location | Supporting benchmark | Status | Limits |
| --- | --- | --- | --- | --- |
