# Performance

Axilentra does not yet run numerical kernels, select computational backends,
or offer batch, parallel, or streaming execution. The repository contains
[Airspeed Velocity (ASV) scaffolding](https://github.com/MateuszBala/axilentra/tree/main/benchmarks),
but it does not yet provide numerical benchmark results.

## Compare implementations on your workload

When results become available, start with the operation and constraints that
matter to you:

- **Latency:** how long a single call takes, including setup when your
  application pays that cost on each call.
- **Throughput:** how much data can be processed per unit of time after any
  one-time setup. If compilation or caching applies, distinguish cold runs
  from warmed runs.
- **Peak memory:** whether the input, temporary allocations, and outputs fit
  into available memory. Converting a dtype or copying a non-contiguous
  input can cost more than the calculation on small inputs.

Compare only implementations that meet your accuracy requirements. Measure
representative input sizes and dtypes: a backend that performs well for one
large array may be slower on many short calls. The same distinction applies
to planned batch and streaming workloads: a benchmark that keeps the entire
input in memory does not show how a streaming implementation behaves.

## Interpret benchmark reports

Compare like with like: the same operation, parameters, input shape and
dtype, hardware, dependency versions, and thread settings. A useful ASV
comparison identifies the baseline and candidate commits, names the
benchmark and input sizes, and reports the actual times or memory values
alongside any relative change. Results from different machines or
configurations do not establish a regression by themselves.

For a regression report, provide measurements that another contributor can
reproduce. See [Reporting an issue](../CONTRIBUTION.md#reporting-an-issue).
