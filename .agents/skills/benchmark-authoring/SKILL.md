---
name: benchmark-authoring
description: 'Use when adding or updating ASV benchmarks, measuring runtime or memory, or making performance claims for Axilentra.'
---

# Measure performance with ASV

## Procedure

1. Read the [benchmarking conventions](../../../docs/BENCHMARKING_CONVENTIONS.md)
   and inspect existing benchmark structure before adding code.
2. Benchmark only when a performance claim or material algorithm, backend,
   or allocation change warrants it.
3. Use reproducible, representative inputs without network access. Keep
   unrelated setup out of timed code; measure runtime and memory separately
   when both claims matter.
4. Compare baseline and candidate on the same environment and verify numerical
   equivalence before claiming a speedup.
5. Report commits, commands, hardware, environment, input parameters,
   measurements, variability, and regressions. Do not invent a baseline.
