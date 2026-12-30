# Axilentra benchmarks

This directory contains the [Airspeed Velocity (ASV)](https://asv.readthedocs.io/)
configuration in [`asv.conf.json`](asv.conf.json) and the
[`benchmarks/`](benchmarks/) package.

| File | What it measures |
| --- | --- |
| [`bench_statistics.py`](benchmarks/bench_statistics.py) | Time and peak memory of `axilentra.statistics.mean` for each backend, container and size; time and peak memory of the methods that work along an axis for each size, of the kernel density estimation, of the quantile regression, of the robust and regularized covariance estimates, of the methods based on distances, of the Gaussian mixtures and independent components, and of the covariance, correlation and decomposition methods for each table shape |

## Run the benchmarks

You need [uv](https://docs.astral.sh/uv/) and Git. Commit your changes to the
package first: ASV builds the committed revision, not the working tree. From
this directory:

```bash
uv tool run --from asv --with virtualenv asv machine --yes
uv tool run --from asv --with virtualenv asv run "HEAD^!"
uv tool run --from asv --with virtualenv asv show HEAD
```

ASV creates its environments in `env/` and stores results in `results/`. Both
are local and not tracked in Git. Peak memory includes the input data and
imported packages, so compare it only between runs with the same parameters. A
method that needs less memory than the preparation of its data shows only the
peak of the preparation.

To compare two commits, run ASV for both on the same machine, then use
`asv compare <baseline> <candidate>`. Follow the
[benchmarking conventions](../docs/BENCHMARKING_CONVENTIONS.md) when you add a
benchmark or report results. Benchmarks of methods that a commit does not have
yet fail for that commit; the others run. Versions before 0.3.0 only have `mean`.
