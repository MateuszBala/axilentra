# Axilentra benchmarks

This directory contains the [Airspeed Velocity (ASV)](https://asv.readthedocs.io/)
configuration in [`asv.conf.json`](asv.conf.json) and the
[`benchmarks/`](benchmarks/) package.

| File | What it measures |
| --- | --- |
| [`bench_probability.py`](benchmarks/bench_probability.py) | Time and peak memory of the methods in `axilentra.probability` |
| [`bench_statistics.py`](benchmarks/bench_statistics.py) | Time, and in most cases peak memory, of the methods in `axilentra.statistics` |

Each class in these files covers one group of methods, for several sizes of the data. Its
docstring says what it measures. `mean` is measured for each backend and container.
Methods that share their code with another one, such as `kurtosis` with `skewness`, have
no benchmark of their own.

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
yet fail for that commit; the others run. Versions before 0.5.0 have no
`axilentra.probability`, and versions before 0.3.0 only have `mean`.

## Benchmarks with PyMC

PyMC needs an older NumPy than the other methods, so the environments of ASV do not
contain it, and ASV skips `BayesianMethods` and `HierarchicalNormalModel`. Measure them
in an environment of their own. These commands measure the working tree and do not store
the results:

```bash
UV_PROJECT_ENVIRONMENT=.venv-pymc uv sync --no-default-groups --extra pymc
uv pip install --python ../.venv-pymc asv virtualenv
../.venv-pymc/bin/asv machine --yes
../.venv-pymc/bin/asv run --python=same --quick --show-stderr --bench "Bayesian|HierarchicalNormal"
```
