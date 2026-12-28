# axilentra

The top-level package exposes version information. Experimental error and
result types are available from the submodules below; no numerical methods or
backends are provided yet.

## Package version

```{eval-rst}
.. autodata:: axilentra.__version__
```

For unreleased code, record the commit as well to identify the exact revision.

## Experimental exceptions

These public types are experimental and may change between releases. No
backend currently raises them.

```{eval-rst}
.. autoclass:: axilentra.errors.AxilentraError

.. autoclass:: axilentra.errors.BackendUnavailableError
```

## Experimental optimization result

This public type is experimental and may change between releases. There is no
optimization method yet. It represents successful outcomes only; a future
method must raise an exception for lack of convergence. The particular
exception remains to be defined.

```{eval-rst}
.. autoclass:: axilentra.results.OptimizationResult
   :members:
```
