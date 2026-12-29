# ADR-0004: Require NumPy

## Status

Accepted. This changes the consequences of
[ADR-0003](0003-separate-api-and-backends.md) for NumPy only. The separation of
methods and backends stays the same.

## Context

Versions 0.2.0 and 0.2.1 had no runtime dependencies, and NumPy was an optional
extra. Shared input checks therefore had to work without NumPy, but still
recognize NumPy scalars, arrays, and masked arrays. They looked for NumPy among
the modules that were already imported. The behavior of a check could depend on
what else the program had imported, and this caused defects that were hard to
test. Most planned methods work on arrays and need NumPy.

## Options Considered

- **Keep NumPy optional:** the base installation stays small, but every shared
  function needs a second path without NumPy, with its own tests.
- **Require NumPy:** one path to write and test, at the cost of a larger
  installation and a compiled dependency.
- **Require NumPy and SciPy:** would help later methods, but nothing uses SciPy
  yet.

## Decision

NumPy is a required runtime dependency. Code may import it at the top of a
module and does not need to support its absence. The minimum version stays 2.1.

Other libraries, including SciPy, stay optional. Their backends still load on
demand and report a missing package, as the
[backend contract](../architecture/backend_contract.md) describes.

The decision does not change the default backend of a method. Native
implementations may use NumPy.

## Consequences

- Input checks are simpler and do not depend on which modules are loaded.
- Every installation includes NumPy, so Axilentra needs a platform on which
  NumPy can be installed.
- Importing `axilentra.statistics` also imports NumPy, which takes longer.
  `import axilentra` and `axilentra.registry` do not import it.
- The `numpy` extra is empty. It stays so that `axilentra[numpy]`, which was
  published with 0.2.0, remains a valid requirement.
- `make test-minimum` tests the package with the oldest supported NumPy, and
  `make check-distribution` checks that an installation brings NumPy.
