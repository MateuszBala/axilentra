# API Stability Policy

## Table Of Contents

- [What counts as public API](#what-counts-as-public-api)
- [API design principles](#api-design-principles)
- [Compatibility before and after 1.0](#compatibility-before-and-after-10)
- [How deprecations work](#how-deprecations-work)

## What counts as public API

The [API reference](api/api.md) identifies supported public interfaces. For a
documented method, the contract includes its import path, accepted arguments
and defaults, return structure, and any documented guarantees about shape,
dtype, exceptions, or numerical behavior. Private implementation details,
undocumented names, and catalog entries are not public interfaces. The
pre-alpha package exposes version information, experimental method discovery,
experimental error and result types, experimental vectorization diagnostics,
experimental [input tools](api/array_tools.md), and its first experimental
numerical methods in the modules [statistics](api/statistics.md) and
[probability](api/probability.md).

An interface explicitly marked **experimental** is exempt from the normal
compatibility and deprecation guarantees. Mark it in its reference page and
note changes to it in the changelog. Published canonical method identifiers
follow the separate [method identifier policy](METHOD_IDENTIFIER_POLICY.md),
including when exposed through an experimental interface; this does not make
the interface itself stable.

## API design principles

These principles guide current and future APIs.

- **Interface:** Prefer functions in domain modules for stateless operations.
  Use classes where persistent state is part of the method's contract. The
  registry describes methods; it does not require users to call methods
  through it.
- **Errors:** Use standard Python exceptions such as `TypeError` and
  `ValueError` where appropriate. Introduce a small set of Axilentra-specific
  exceptions only for distinct cases users need to handle. Document when each
  exception is raised. When translating a recognized upstream error, preserve
  its cause; do not misclassify unrelated failures as missing dependencies.
- **Results:** Return a direct value or array for simple operations. Use a
  named result object when an operation has meaningful additional results or
  diagnostics; document which fields are available and what they mean. Do not
  impose a universal result wrapper on all methods. Specify whether an
  unsuccessful computation raises an error or returns a clearly indicated
  failure, including whether any partial result is valid.
- **Arrays:** Document accepted inputs, output types, shapes, dtypes,
  mutation, and missing-value behavior for each method as applicable. No
  Python Array API standard conformance is currently claimed. Implement numerical array
  work according to the [vectorization policy](VECTORIZATION_POLICY.md).
- **Variances:** Divide by $n - 1$ by default when a function estimates the
  variances and covariances of a population from a sample, such as
  `covariance_matrix`. Divide by $n$ when it describes or standardizes the given
  data, such as `cumulant` and `zscore`, or when the definition of the estimate
  requires it, such as `ledoit_wolf_covariance`. Offer the parameter `ddof` if
  both are common in practice, and state the divisor in the docstring.

The experimental [optimization result](api/axilentra.md#experimental-optimization-result)
is a provisional example, not evidence that optimization methods exist. Apart
from this explicit prototype, select and implement public error and result types
when needed by a delivered feature rather than publishing speculative classes.
Define and test their public contracts before release.

## Compatibility before and after 1.0

During `0.x` development, interfaces may change between releases. Avoid
unnecessary breakage and give advance notice or a migration path when feasible.
Mark incompatible changes as **BREAKING** in the changelog, explain which
users are affected, and show what to use instead.

From `1.0` onward, follow [Semantic Versioning](https://semver.org/) for the
stable public API: patch releases correct defects, minor releases add
compatible functionality, and major releases may introduce incompatible
changes. A numerical bug fix may change previously incorrect results without
changing the method's contract. Explain material changes to results in the
[release notes](RELEASE_NOTES.md) and add regression coverage.

## How deprecations work

1. Document the replacement and how to migrate in the API reference and
   changelog. State the version that introduces the deprecation and the
   earliest planned removal.
2. For a deprecated Python call, emit `DeprecationWarning` where practical,
   pointing to the caller. Test that the documented warning is emitted and
   that the replacement works.
3. From `1.0` onward, introduce deprecations in minor releases and retain the
   deprecated stable interface for the rest of that major version series.
   For example, an interface deprecated in `1.3` may be removed in `2.0`,
   not in `1.4`. Security or serious correctness issues may require earlier
   action; document the reason, impact, and mitigations.

See the [support policy](SUPPORT_POLICY.md) for Python and dependency
compatibility, which is distinct from public API stability.
