# Getting started

After [installing Axilentra](installation.md), open a Python interpreter in
the same environment. If you installed from source with uv, run `uv run --no-dev python`
from the repository root. If you used pip, run `python` in your activated
environment.

## Verify the package

```python
import axilentra

print(axilentra.__version__)
```

The output is the version of the package you imported. If you have multiple
checkouts or environments, `print(axilentra.__file__)` shows which copy Python
loaded. Record the Git commit as well as the package version when reporting a
problem with an unreleased checkout: multiple commits can have the same
version string.

## What you can do now

The top-level package exposes {py:data}`axilentra.__version__`; experimental
method discovery, error and result types, and vectorization diagnostics are
available in submodules.

Calculate an arithmetic mean:

```python
from axilentra.statistics import mean

print(mean([1, 2, 6]))
```

This prints `3.0`. For arrays with several
dimensions, select the `"numpy"` backend:

```python
print(mean([[1, 2], [3, 6]], axis=1, backend="numpy"))
```

This prints `[1.5 4.5]`. The [theory page](../theory/statistics/arithmetic_mean.md)
explains the method and helps you choose a backend. The
[API reference](../api/statistics.md) lists the other statistical methods. The
[notebook tutorials](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/README.md)
solve practical problems step by step. You can read them on GitHub. To run them, you need a
source checkout, because the PyPI package does not contain them: follow the
[notebook setup](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/README.md#quick-start).

Use the
[API reference](../api/api.md) to check what the package actually exposes,
the [implementation checklist](../IMPLEMENTATION_PROGRESS.md) to track
individual methods, and the [roadmap](../ROADMAP.md) to see which releases
are intended to deliver them.
