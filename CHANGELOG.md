# Changelog

This file records user-facing changes to Axilentra. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/). During the `0.x` development
series, the public API may change between releases.

## [Unreleased]

### Added

- The package includes the `py.typed` marker, so type checkers use its type
  annotations. The `axis` parameter of `axilentra.statistics.mean` is annotated
  to accept NumPy integers, which already worked.

### Changed

- `axilentra.statistics.mean`: the `"numpy"` backend is faster for lists with
  many short rows when `numpy.ma` is loaded.

### Fixed

- `axilentra.statistics.mean`: the `"native"` backend no longer returns `NaN`
  when an input element raises `ValueError`; the error is passed on. It also
  accepts zero-dimensional arrays as elements, like the `"numpy"` backend.
- `axilentra.statistics.mean`: the `"numpy"` backend rejects masked arrays
  and object arrays that an `__array__` method returns, and object arrays inside
  a sequence.

## [0.2.0] - 2026-12-29

First release with a numerical method, the arithmetic mean, and with selectable
backends. The new interfaces are experimental.

### Added

- `axilentra.registry`: experimental, read-only functions `list_methods()` and
  `get_method()` that describe the provided methods and their backends without
  importing optional dependencies (#8).
- `axilentra.errors.UnknownMethodError`: an experimental error raised when no
  available method has the requested identifier (#8).
- `axilentra.errors.UnknownBackendError` and
  `axilentra.errors.UnsupportedCapabilityError`: experimental errors for an
  unknown backend and for a call that the selected backend does not support
  (#9).
- `axilentra.statistics.mean`: the arithmetic mean, the first numerical method
  (experimental). The default `"native"` backend needs no other package and
  avoids the accumulation of rounding errors. The `"numpy"` backend supports
  several dimensions and an `axis` (#10).
- The `numpy` extra, which installs NumPy 2.1 or newer:
  `python -m pip install "axilentra[numpy]"` (#10).

### Changed

- `axilentra.errors.BackendUnavailableError` now means that the optional
  dependency of a backend is not installed (#9).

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
