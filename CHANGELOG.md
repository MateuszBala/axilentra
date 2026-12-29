# Changelog

This file records user-facing changes to Axilentra. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/). During the `0.x` development
series, the public API may change between releases.

## [Unreleased]

### Added

- `axilentra.registry`: experimental, read-only functions `list_methods()` and
  `get_method()` that describe the provided methods and their backends without
  importing optional dependencies. The list is empty until the first method is
  added.
- `axilentra.errors.UnknownMethodError`: an experimental error raised when no
  available method has the requested identifier.
- `axilentra.errors.UnknownBackendError` and
  `axilentra.errors.UnsupportedCapabilityError`: experimental errors for an
  unknown backend and for a call that the selected backend does not support.
  No public method raises them yet.

## [0.1.0] - 2026-12-29

First release of the project foundation. It contains experimental interfaces
only; no numerical methods or computational backends are provided yet.

### Added

- `axilentra.vectorization_checks`: experimental diagnostics that look for
  signs of unvectorized array code. They use only the standard library and are
  heuristics, not proofs of vectorization.
- `axilentra.errors.AxilentraError` and
  `axilentra.errors.BackendUnavailableError`: experimental error types. No
  backend raises them yet.
- `axilentra.results.OptimizationResult`: an experimental type for successful
  optimization results. No optimization method returns it yet.
