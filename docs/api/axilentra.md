# axilentra

The top-level package exposes version information. Experimental method
discovery, error, result, and vectorization diagnostic APIs are available from
the submodules below. The [input tools](array_tools.md) and the numerical
methods in [axilentra.statistics](statistics.md) and
[axilentra.probability](probability.md) have their own pages.

## Package version

```{eval-rst}
.. autodata:: axilentra.__version__
```

For unreleased code, record the commit as well to identify the exact revision.

(experimental-method-discovery)=
## Experimental method discovery

`axilentra.registry` lists the methods provided by the installed version and
describes their backends. It is read-only: it does not register, import, or run
methods.

```python
from axilentra.registry import list_methods

for method in list_methods():
    print(method.id, "-", method.summary)
    for backend in method.backends:
        extra = backend.dependency.extra if backend.dependency else None
        print("  backend:", backend.name, "extra:", extra)
```

Lookup works without optional dependencies. The metadata names the extra that
a backend needs, but does not say whether it is installed.

The functions, record fields, and error type are experimental and may change
between releases. Published method identifiers are more stable: they follow the
[method identifier policy](../METHOD_IDENTIFIER_POLICY.md). Do not import the
location given in `BackendInfo.implementation`; it can change in any release.

```{eval-rst}
.. autofunction:: axilentra.registry.list_methods

.. autofunction:: axilentra.registry.get_method

.. autoclass:: axilentra.registry.MethodInfo

.. autoclass:: axilentra.registry.BackendInfo

.. autoclass:: axilentra.registry.Capabilities

.. autoclass:: axilentra.registry.Complexity

.. autoclass:: axilentra.registry.OptionalDependency
```

## Experimental exceptions

These public types are experimental and may change between releases. Method
lookup raises `UnknownMethodError`. Iterative methods raise `ConvergenceError`
instead of returning an unfinished result. A few of them add the unreliable result to the error, as its
attribute `result`. If a result is usable but may be inaccurate, they return it and give a
`ConvergenceWarning`. Methods with a `backend` parameter raise the other errors, and so do the three
functions that evaluate a distribution with the backend that was selected earlier.

An unavailable or unsuitable backend is never replaced with another one. To
use a different backend, select it explicitly.

```{eval-rst}
.. autoclass:: axilentra.errors.AxilentraError

.. autoclass:: axilentra.errors.UnknownMethodError

.. autoclass:: axilentra.errors.UnknownBackendError

.. autoclass:: axilentra.errors.UnsupportedCapabilityError

.. autoclass:: axilentra.errors.BackendUnavailableError

.. autoclass:: axilentra.errors.ConvergenceError

.. autoclass:: axilentra.errors.ConvergenceWarning
```

## Experimental optimization result

This public type is experimental and may change between releases. There is no
optimization method yet. It represents successful outcomes only; a future
method must raise `axilentra.errors.ConvergenceError` for lack of convergence.

```{eval-rst}
.. autoclass:: axilentra.results.OptimizationResult
   :members:
```

## Experimental vectorization diagnostics

These standard-library diagnostics use array-like objects supplied by the
caller. They execute the supplied callable repeatedly and are heuristics, not proof
of vectorization or numerical correctness. They can report false positives
and miss loops in native code. Source inspection needs accessible Python
source; the aggregate assertion reports unavailable source as skipped and
raises rather than claiming success. Opcode tracing temporarily replaces the
current thread's trace function, so coverage tools and debuggers do not
observe the traced calls. Timing and traced-memory checks are optional;
they do not establish performance or account for all native or device memory.

For example, in a Python source file:

```python
import numpy as np

from axilentra.vectorization_checks import assert_vectorized


def relu(values):
    return np.maximum(values, 0)


def make_args(n):
    return (np.arange(n, dtype=float),)


def test_relu_vectorization():
    assert_vectorized(relu, make_args)
```

The diagnostic module itself does not import NumPy. By default
the aggregate checks expect supported numeric array output, unchanged
top-level mutable arguments and support for empty and single-element inputs.
Select suitable sizes or individual checks for a different contract. The
argument factory returns a single argument or a tuple of positional arguments
for the requested size. Backend support depends on its array's `shape`,
`dtype`, `tolist`, deep-copy, and snapshot behavior; copying or serialization
can execute backend code or copy data. Use independent numerical references
and backend contract tests as well.

Individual diagnostics report findings and skipped checks as `CheckResult`
values. `assert_vectorized` raises `VectorizationError` if any result fails or
is skipped. Invalid inputs and exceptions from supplied callables or argument
factories propagate instead; they are not converted to `VectorizationError`.
See each function's exception contract below.

For a complete verification workflow, including manual review and reporting,
see the [vectorization verification guide](../VECTORIZATION_TESTING.md).

Static inspection is also available without executing the inspected files:

```bash
python -m axilentra.vectorization_checks path/to/module.py
```

```{eval-rst}
.. autodata:: axilentra.vectorization_checks.ALLOW_MARKER

.. autoclass:: axilentra.vectorization_checks.CheckResult

.. autoexception:: axilentra.vectorization_checks.VectorizationError

.. autofunction:: axilentra.vectorization_checks.check_source

.. autofunction:: axilentra.vectorization_checks.check_source_text

.. autofunction:: axilentra.vectorization_checks.check_source_file

.. autofunction:: axilentra.vectorization_checks.check_interpreter_scaling

.. autofunction:: axilentra.vectorization_checks.check_dimension_scaling

.. autofunction:: axilentra.vectorization_checks.check_output_type

.. autofunction:: axilentra.vectorization_checks.check_no_input_mutation

.. autofunction:: axilentra.vectorization_checks.check_edge_sizes

.. autofunction:: axilentra.vectorization_checks.check_matches_reference

.. autofunction:: axilentra.vectorization_checks.check_time_per_element

.. autofunction:: axilentra.vectorization_checks.check_time_scaling

.. autofunction:: axilentra.vectorization_checks.check_peak_memory

.. autofunction:: axilentra.vectorization_checks.run_all

.. autofunction:: axilentra.vectorization_checks.format_report

.. autofunction:: axilentra.vectorization_checks.assert_vectorized

.. autofunction:: axilentra.vectorization_checks.main
```
