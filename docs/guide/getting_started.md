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
available in submodules. There is no numerical method to call or backend to
select yet. Use the
[API reference](../api/api.md) to check what the package actually exposes,
the [implementation checklist](../IMPLEMENTATION_PROGRESS.md) to track
individual methods, and the [roadmap](../ROADMAP.md) to see which releases
are intended to deliver them.
