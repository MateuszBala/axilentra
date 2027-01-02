# Performance

Axilentra does not offer parallel or streaming execution, and does not choose a
backend by speed. The repository contains
[Airspeed Velocity (ASV) benchmarks](https://github.com/MateuszBala/axilentra/tree/main/benchmarks)
that you can run on your machine.

## Example: arithmetic mean

These times are from one run for `float64` values without an axis. They show
that the better backend depends on the container and the size:

| Values | Container | `"native"` | `"numpy"` |
| --- | --- | --- | --- |
| 10 | list | 2.4 ± 0.2 µs | 5.8 ± 0.1 µs |
| 10 | NumPy array | 3.8 ± 0.3 µs | 5.5 ± 0.2 µs |
| 10,000 | list | 146 ± 7 µs | 236 ± 9 µs |
| 10,000 | NumPy array | 523 ± 10 µs | 8.5 ± 0.3 µs |
| 1,000,000 | list | 15.7 ± 0.1 ms | 20.2 ± 0.4 ms |
| 1,000,000 | NumPy array | 50.9 ± 3 ms | 0.66 ± 0.03 ms |

The `"numpy"` backend also searches lists for masked arrays and times. The table
does not include this search, which makes lists slower than shown. NumPy arrays
are not searched. Both
backends use one thread for this calculation.

Measured with ASV 0.6.6 at commit `f3eccc8`, on Python 3.14 with NumPy 2.6.0
and an Intel Core i7-1355U laptop running Linux. Laptop timings vary with load
and temperature, so measure your own workload before you decide.

## Times on the theory pages

Some theory pages and descriptions of functions of the module `probability` name a time. These times
were measured for version 0.5.0, one after the other, on a computer without other work:

- Intel Core i7-1355U laptop running Linux,
- Python 3.14.5, NumPy 2.6.0, SciPy 1.18.1, and pyvinecopulib 1.0.1,
- one thread for the numerical libraries,
- the median of two or three repeated calls, after one call that was not measured.

The rough times of the three methods with PyMC are not part of this measurement, because PyMC needs an
older NumPy.

On a busy or an older computer, the calculations can take several times as long.

## Compare implementations on your workload

Start with the operation and constraints that matter to you:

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
