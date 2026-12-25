# Axilentra benchmarks

Benchmarking Axilentra with Airspeed Velocity. See the
[benchmarking conventions](../docs/BENCHMARKING_CONVENTIONS.md) for what to
measure and how to report results in a pull request.


## Usage

Airspeed Velocity manages building and Python virtualenvs by itself,
unless told otherwise. To run the benchmarks, you do not need to install a
development version of Axilentra to your current Python environment.

Before beginning, ensure that *airspeed velocity* is installed.
By default, `asv` ships with support for anaconda and virtualenv:

```bash
pip install asv
pip install virtualenv
```

After contributing new benchmarks, you should test them locally before
submitting a pull request.

To run all benchmarks, navigate to the root Axilentra directory at
the command line and execute:

```bash
spin bench
```

This builds Axilentra and runs all available benchmarks
defined in `benchmarks/`. (Note: this could take a while. Each
benchmark is run multiple times to measure the distribution in
execution times.)

For **testing** benchmarks locally, it may be better to run these without
replications:

```bash
cd benchmarks/
export REGEXP="bench.*Ufunc"
asv run --dry-run --show-stderr --python=same --quick -b $REGEXP
```

Where the regular expression used to match benchmarks is stored in `$REGEXP`,
and `--quick` is used to avoid repetitions.

To run benchmarks from a particular benchmark module, such as
`bench_core.py`, simply append the filename without the extension:

```bash
spin bench -t bench_core
```

To run a benchmark defined in a class, such as `MeshGrid`
from `bench_creation.py`:

```bash
spin bench -t bench_creation.MeshGrid
```

Compare changes in benchmark results to another version/commit/branch, use the
`--compare` option (or the equivalent `-c`):

```bash
spin bench --compare <version> -t bench_core
spin bench --compare <commit-hash> -t bench_core
spin bench --compare <branch> -t bench_core
```

All of the commands above display the results in plain text in
the console, and the results are not saved for comparison with
future commits. For greater control, a graphical view, and to
have results saved for future comparison you can run ASV commands
(record results and generate HTML):

```bash
cd benchmarks
asv run -n -e --python=same
asv publish
asv preview
```

See the [ASV documentation](https://asv.readthedocs.io/) for more on how to use `asv`.
Command-line help is available via `asv --help` and `asv run --help`.

## Benchmarking versions

To benchmark or visualize only releases on different machines locally, generate a list of tagged commits before running `asv`:

```bash
cd benchmarks
# Get commits for tags
# delete tag_commits.txt before re-runs
for gtag in $(git tag --list --sort taggerdate | grep "^v"); do
    git log $gtag --oneline -n1 --decorate=no | awk '{print $1;}' >> tag_commits.txt
done
# Use the last 20
tail --lines=20 tag_commits.txt > 20_vers.txt
asv run HASHFILE:20_vers.txt
# Publish and view
asv publish
asv preview
```

For details on contributing these, see the [benchmark results repository](https://github.com/HaoZeke/asv-numpy).

## Writing benchmarks

See the [ASV documentation](https://asv.readthedocs.io/) for the basics of writing benchmarks.

Some things to consider:

- The benchmark suite should be importable with any Axilentra version.

- The benchmark parameters etc. should not depend on which Axilentra version
  is installed.

- Try to keep the runtime of the benchmark reasonable.

- Prefer ASV's `time_` methods for benchmarking times rather than cooking up
  time measurements via `time.clock`, even if it requires some juggling when
  writing the benchmark.

- Preparing arrays etc. should generally be put in the `setup` method rather
  than the `time_` methods, to avoid counting preparation time together with
  the time of the benchmarked operation.

- Be mindful that large arrays created with `np.empty` or `np.zeros` might
  not be allocated in physical memory until the memory is accessed. If this is
  desired behaviour, make sure to comment it in your setup function. If
  you are benchmarking an algorithm, it is unlikely that a user will be
  executing said algorithm on a newly created empty/zero array. One can force
  pagefaults to occur in the setup phase either by calling `np.ones` or
  `arr.fill(value)` after creating the array.