# Benchmarking Conventions

## Table Of Contents

- [When to benchmark](#when-to-benchmark)
- [Design a benchmark](#design-a-benchmark)
- [Report results](#report-results)

## When to benchmark

Use [Airspeed Velocity (ASV)](https://asv.readthedocs.io/) when a change makes a
performance claim or materially changes an algorithm, backend, or allocation
pattern. Measure the relevant quantities: a speed claim needs runtime
measurements, and a memory claim needs memory measurements. The
[benchmark directory](https://github.com/MateuszBala/axilentra/tree/main/benchmarks)
contains the first benchmarks; there is no stored baseline of results yet.
For vectorized numerical work, also follow the
[vectorization policy](VECTORIZATION_POLICY.md), including its scaling and
memory review.

## Design a benchmark

- Group benchmarks by domain or method. Use descriptive ASV `time_` or
  `peakmem_` names and label parameter values so reviewers can identify input
  shape, dtype, and backend in the report.
- Choose small, typical, and larger representative cases where feasible.
  Keep sizes practical and state why they represent the expected workload.
  Generate reproducible inputs in `setup` and use the same inputs for
  baseline and candidate runs. Avoid network access in benchmark code.
- For steady-state timing, keep unrelated input construction and one-time
  initialization out of the timed method. Measure setup, compilation, and
  warm execution separately if users incur those costs. For peak memory,
  state whether the measurement includes input construction, outputs, or
  other work outside the operation itself.
- Compare equivalent results and precision first. A speedup obtained by
  changing the mathematical problem or accepting larger errors must not be
  presented as a like-for-like improvement.

## Report results

Compare baseline and candidate commits on the same machine with the same
Python, dependency versions, backend, thread counts, and benchmark parameters.
In the PR, provide the commits, ASV command or reproduction instructions,
hardware and environment, input sizes, absolute measurements with units, and
relative changes. Include noise or variability when it could explain the
difference. Report meaningful regressions alongside improvements; if you
could not measure a relevant configuration, state that instead of
extrapolating from a different one.

Distinguish measurable performance differences from practically significant regressions. Evaluate measurement variability, repeatability, workload characteristics, and applicable performance requirements before assigning regression severity.

Do not classify an inconclusive comparison as evidence of improvement, regression, or performance equivalence. Report the uncertainty and the additional evidence required.

Apply documented performance budgets and benchmark-specific acceptance criteria where available. Do not introduce universal regression thresholds without a justified project policy.

See the [performance guide](guide/performance.md) for how users should read
these results.
