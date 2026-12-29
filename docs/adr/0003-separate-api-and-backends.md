# ADR-0003: Separate Mathematical Interfaces from Computational Backends

## Status

Proposed.

The method registry and its public read-only interface have been implemented
as part of the staged foundation work. The internal dispatcher and backend
protocol have also been implemented. The arithmetic mean uses them with a
native implementation and a NumPy adapter.

Implementation of the registry alone does not establish acceptance of
the complete architectural decision. Acceptance remains subject to
the validation requirements described in this ADR and the applicable
backend contract.

## Context

Axilentra plans to expose mathematical operations through a consistent API,
using native implementations and adapters to external libraries. Different
implementations can offer different capabilities, numerical limitations,
and dependency requirements. Users should not need to import unrelated
scientific packages just to inspect or import the base package.

## Options Considered

- **Call external libraries directly from public functions:** minimizes
  initial infrastructure, but spreads dependency handling, defaults, and
  error translation across methods.
- **Use a method registry and a small backend contract:** separates the
  operation from how it runs and supports shared tests, at the cost of
  defining and maintaining metadata and an adapter boundary.
- **Introduce a general plugin system and adaptive scheduling immediately:**
  offers more flexibility but adds discovery, versioning, and selection
  rules before the foundation has been tested with real methods.

## Decision

Propose a method registry and a small internal backend contract for both
native implementations and adapters. Select an explicit backend when
requested, otherwise use the method's declared default. Load optional
dependencies on demand, and do not silently substitute a backend when the
selected one cannot run. Use the [backend contract](../architecture/backend_contract.md)
for the proposed behavioral rules and acceptance tests.

Defer public plugin discovery and performance-based routing until there is
evidence that the initial contract works across representative methods.

For 0.1.0, the registry is internal and explicitly records provided methods
rather than discovering plugins or including the full planning catalog. Use
readable canonical identifiers, separate catalog ID associations and a short
English `summary` per method. Before releasing 0.2.0, add a documented public
read-only interface for discovery and lookup. The exact public signatures,
stability guarantees and detailed representation remain to be decided; this
staging decision does not by itself validate the proposed backend contract.

## Consequences

The public method contract can remain separate from dependency-specific
details, but the project must maintain explicit capability metadata and
test implementations against shared contracts. Conservative dispatch means
users may need to select another backend explicitly when the default is
unavailable. Validate the proposal with a native reference implementation,
an adapter, independent numerical results, and tests for unavailable
optional dependencies before marking the decision accepted.
