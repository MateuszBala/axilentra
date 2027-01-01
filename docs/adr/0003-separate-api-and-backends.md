# ADR-0003: Separate Mathematical Interfaces from Computational Backends

## Status

Accepted.

The decision was validated with the arithmetic mean, which has a native
implementation and a NumPy adapter. Both pass the same contract tests and
independent numerical references, and tests cover unavailable optional
dependencies. See pull requests
[#8](https://github.com/MateuszBala/axilentra/pull/8),
[#9](https://github.com/MateuszBala/axilentra/pull/9), and
[#10](https://github.com/MateuszBala/axilentra/pull/10).

One simple method is limited evidence, so the capability metadata was reviewed
with the first six methods of 0.3.0, which take samples along an axis or a table
of observations. The fields describe all of them, and the decision is unchanged.
These methods have one backend each and no optional dependency.

The review was repeated with the first methods that need an extra, expectiles and
kernel density estimation. The metadata names the extra, both load SciPy only when
they run, and they raise the documented error without it. The decision is
unchanged.

The review was repeated with the first methods that take two data sets, energy
distance and distance correlation. The numbers of dimensions in the metadata apply
to each data set, and dispatch checks both. A condition that links them, such as
equal numbers of observations, is part of the description of the domain and is
checked by the implementation. The decision is unchanged.

The review was repeated with the independent component analysis, whose backends
use different criteria. Both satisfy the same contract, and the
documentation and the tests state the difference. The decision is unchanged. Record a
changed decision in a new ADR.

[ADR-0004](0004-require-numpy.md) later made NumPy a required dependency. Other
libraries remain optional.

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

Use a method registry and a small internal backend contract for both
native implementations and adapters. Select an explicit backend when
requested, otherwise use the method's declared default. Load optional
dependencies on demand, and do not silently substitute a backend when the
selected one cannot run. Use the [backend contract](../architecture/backend_contract.md)
for the behavioral rules and acceptance tests.

Defer public plugin discovery and performance-based routing until there is
evidence that the initial contract works across representative methods.

For 0.1.0, the registry is internal and explicitly records provided methods
rather than discovering plugins or including the full planning catalog. Use
readable canonical identifiers, separate catalog ID associations and a short
English `summary` per method. From 0.2.0, a documented public read-only
interface, `axilentra.registry`, provides discovery and lookup. It is
experimental.

From 0.5.0, the result of a method can remember its backend and use it for later
calculations, as a `Distribution` does.

## Consequences

The public method contract can remain separate from dependency-specific
details, but the project must maintain explicit capability metadata and
test implementations against shared contracts. Conservative dispatch means
users may need to select another backend explicitly when the default is
unavailable.
