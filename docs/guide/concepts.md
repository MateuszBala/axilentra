# Core concepts

This page describes the design goals of Axilentra. The contract of each method
is in the [API reference](../api/api.md).

## Method, backend, and adapter

A **method** is the numerical operation a caller wants to perform. A
{term}`backend` is the implementation that carries out that operation. A
{term}`native implementation` implements it within Axilentra; an
{term}`adapter` delegates it to another library and translates between the
two interfaces.

The goal is to let a caller express the same operation without needing to
know the details of the underlying library. That is not a promise that every
planned method will have multiple backends, that they will all accept the
same input types, or that their results will be bit-for-bit identical.
The [registry interface](../api/axilentra.md#experimental-method-discovery) describes
methods and backends. Methods accept the name of a backend in their `backend`
parameter. A backend that cannot run is never replaced with another one.
See the [architecture overview](../architecture/overview.md) for the planned
call flow and responsibilities of each layer.

## Reading the catalog

A {term}`catalog entry` records a method or variant to be evaluated for
implementation. The codes in the [roadmap](../ROADMAP.md) link to individual
entries in the [implementation checklist](../IMPLEMENTATION_PROGRESS.md).
An ID is a tracking identifier, not a Python import or a guarantee that the
method is available. Even a checked entry may be a duplicate, alias, or other
documented disposition. Use the [API reference](../api/api.md) to check
availability.

## Reading a method's contract

Check the reference page of a method rather than assuming library-wide
defaults:

| Aspect | What to check |
| --- | --- |
| Input | Accepted containers, shapes, and {term}`dtypes <dtype>`, including any coercion or copying. |
| Axes | Which dimensions contain observations or features, and which axis is reduced or transformed. |
| Missing values | Whether `NaN`, masks, or other missing values are accepted, rejected, ignored, or propagated. |
| Output | Return type, shape, dtype, and the meaning of any additional results or metadata. |
| Errors and backends | Behavior for invalid inputs, unsupported options, or missing optional dependencies. |

See [Numerical accuracy and reproducibility](numerical_accuracy.md) for
interpreting the results of an implemented method.
