# Architecture Overview

Axilentra is pre-alpha. This page separates the current package from the
proposed numerical architecture. The [roadmap](../ROADMAP.md) and
[milestones](../MILESTONES.md) track when parts of the design are intended
to be delivered.

## What exists today

| Area | Implementation |
| --- | --- |
| Package | `src/axilentra/` exposes version information; see the [API reference](../api/api.md). |
| Build | Hatchling builds the package from `src/`. The base installation has no runtime dependencies. |
| Validation | `tests/` contains version smoke tests and locations reserved for unit, integration, and independent consistency tests. |
| Documentation | Sphinx builds the MyST pages and generates the available API reference. |
| Planning | The [implementation checklist](../IMPLEMENTATION_PROGRESS.md) tracks catalog entries, not importable methods. |

There is no implemented numerical method registry, dispatcher, or backend
at this stage.

## Planned layers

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

The [0.1.0 roadmap](../ROADMAP.md#010-planned-) targets a minimal explicit
internal registry: Axilentra registers its provided methods rather than
discovering plugins automatically. Each method has a readable canonical
identifier, separate associations with catalog IDs and a short English
`summary`. The summary helps readers identify the method; it does not replace
its full contract or documentation. Planned, excluded and unresolved catalog
entries remain in the backlog; the registry is not an inventory of all 1,124
source entries. A registered implementation may still require an optional
dependency.

The registry may initially be empty. Tests can use controlled fixtures without
exposing a fictitious method as product functionality. Its internal
representation is not a public stability promise. Before the 0.2.0 release,
the roadmap adds a documented, read-only public interface to list and inspect
registered methods. Its exact signatures and stability guarantees remain to
be defined.

## How a planned call would flow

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

See the [proposed backend contract](backend_contract.md) for registration,
selection, dependency handling, and the metadata needed to compare
implementations.

## Scope of the foundation milestone

The [M01 milestone](../MILESTONES.md#m01--foundation-and-backend-contracts)
targets a working registry, a native backend protocol, an adapter, and shared
reference tests. Device-aware scheduling, automatic performance tuning,
distributed execution, and third-party plugin discovery are not part of
the proposed first contract. The
[backend separation ADR](../adr/0003-separate-api-and-backends.md) records the
proposal and its trade-offs.
