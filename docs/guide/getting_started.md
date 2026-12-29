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

This prints `3.0`. The default backend needs no other package. For NumPy
arrays with several dimensions, [install the `numpy` extra](installation.md#install-optional-backends)
and select its backend:

```python
print(mean([[1, 2], [3, 6]], axis=1, backend="numpy"))
```

This prints `[1.5 4.5]`. The [theory page](../theory/statistics/arithmetic_mean.md)
explains the method and helps you choose a backend. The
[notebook tutorials](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/README.md)
show a longer example.

Use the
[API reference](../api/api.md) to check what the package actually exposes,
the [implementation checklist](../IMPLEMENTATION_PROGRESS.md) to track
individual methods, and the [roadmap](../ROADMAP.md) to see which releases
are intended to deliver them.
