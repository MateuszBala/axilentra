# Architecture Overview

Axilentra is pre-alpha. This page separates the current package from the
proposed numerical architecture. The [roadmap](../ROADMAP.md) and
[milestones](../MILESTONES.md) track when parts of the design are intended
to be delivered.

## What exists today

| Area | Implementation |
| --- | --- |
| Package | `src/axilentra/` exposes version information and experimental interfaces, including method discovery; see the [API reference](../api/api.md). |
| Methods | `axilentra.statistics` and `axilentra.probability` provide the methods listed in their API references: [statistics](../api/statistics.md) and [probability](../api/probability.md). |
| Input tools | `axilentra.array_tools` checks and converts numerical input for all methods; see the [API reference](../api/array_tools.md). |
| Build | Hatchling builds the package from `src/`. NumPy is the only required runtime dependency; see [ADR-0004](../adr/0004-require-numpy.md). |
| Validation | `tests/` contains unit, integration, documentation, and smoke tests, and independent consistency tests of numerical methods. |
| Documentation | Sphinx builds the MyST pages and generates the available API reference. |
| Planning | The [implementation checklist](../IMPLEMENTATION_PROGRESS.md) tracks catalog entries, not importable methods. |

The method registry, its public read-only interface, and the internal
dispatcher are implemented. The first method, `statistics.mean`, has a native
backend and a NumPy adapter; the independent
component analysis has a NumPy backend and an adapter for Picard. The other methods have one
backend each.

## Layers

```text
Caller
  |
  v
Public mathematical API  -->  Method registry (identity and capabilities)
  |
  v
Dispatcher (backend selection)
  |
  +-- Native backend   -->  Implementation maintained in Axilentra
  |
  +-- Library adapter  -->  Optional external implementation
```

| Layer | Responsibility |
| --- | --- |
| Public mathematical API | Defines the mathematical operation, user-facing parameters, result contract, and shared validation. |
| Method registry | Associates canonical method identifiers with their contracts and available implementations. It does not perform computation. |
| Dispatcher | Resolves the requested or default implementation and checks that it can satisfy the call. It does not change the mathematical definition. |
| Native backend | Executes an implementation maintained in Axilentra. *Native* does not imply compiled code. |
| Library adapter | Translates arguments and results for an external library and keeps that dependency out of the base import path. |

## Registry delivery

The registry data and validation are in the internal module
`axilentra._registry`. Axilentra lists provided methods directly rather than
discovering plugins automatically. Each `MethodInfo` contains a readable
canonical identifier, separate catalog ID associations, a short English
`summary`, its backends, and the name of the default backend. The default is
always declared; registration order does not choose it.

Each `BackendInfo` contains an implementation locator stored as
`module.path:callable`, a required boolean `supports_vectorization`, and
records of the capabilities, complexity, and optional dependency of that
backend. The vectorization flag describes bulk array support without
per-element Python calls. It does not guarantee batch processing or
performance. The locator is metadata; constructing or inspecting a registry
entry does not import the implementation. The method summary
helps readers identify the method; it does not replace its full contract or
documentation. Planned, excluded and unresolved catalog entries remain in the
backlog; the registry is not an inventory of all 1,194 catalog entries.
Canonical identifiers use lowercase dot-separated components, such as
`statistics.mean`; catalog IDs use the source forms `C0001` and `E0001`.
Each catalog ID can be associated with at most one method, while a method may
have multiple catalog IDs or none.

The registry contains the methods of the [statistics](../api/statistics.md) and
[probability](../api/probability.md) modules. Tests of registry rules use controlled
fixtures without exposing a fictitious method as product functionality.
`axilentra.registry` provides experimental, read-only functions to list and
look up methods; see the
[API reference](../api/axilentra.md#experimental-method-discovery). Published
canonical identifiers follow the
[method identifier policy](../METHOD_IDENTIFIER_POLICY.md). Compatibility
aliases and retired identifiers are supported, but none exist yet. The
[registry relationship design](registry_relationships.md) describes their
validation and the planned representation of variants.

## How a call flows

1. The public API resolves the method and validates the input against its
   documented contract.
2. The dispatcher uses registry metadata to resolve an explicit backend
   choice or the method's declared default.
3. The selected implementation computes the result. An adapter converts
   upstream options and outputs without exposing upstream-specific defaults
   as Axilentra defaults.
4. The API returns the documented result. An implementation that cannot
   satisfy the call reports a clear error; it does not silently substitute a
   different method.

See the [backend contract](backend_contract.md) for registration,
selection, dependency handling, and the metadata needed to compare
implementations.

## Scope of the foundation milestone

The [M01 milestone](../MILESTONES.md#m01--foundation-and-backend-contracts)
targets a working registry, a native backend protocol, an adapter, and shared
reference tests. Device-aware scheduling, automatic performance tuning,
distributed execution, and third-party plugin discovery are not part of
the first contract. The
[backend separation ADR](../adr/0003-separate-api-and-backends.md) records the
decision and its trade-offs.
