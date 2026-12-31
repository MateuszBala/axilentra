# New Implementation Checklist

Use this checklist before submitting a pull request for a new or changed
numerical method, whether native or provided through an adapter. The linked
standards give the details. In the PR, explain why any item does not apply.

## Table Of Contents

- [Scope and contract](#scope-and-contract)
- [Tests and numerical validation](#tests-and-numerical-validation)
- [Documentation and tutorial](#documentation-and-tutorial)
- [Benchmarks](#benchmarks)
- [Before merge and release](#before-merge-and-release)

## Scope and contract

- [ ] Identify the [catalog entry](IMPLEMENTATION_PROGRESS.md), canonical
  method, and mathematical variant. Explain why a native implementation or
  adapter fits the method and cite the definition it implements. Follow the
  [method identifier policy](METHOD_IDENTIFIER_POLICY.md).
- [ ] Define the public import path and typed signature. Specify defaults,
  accepted inputs, shapes, dtypes, axes, missing values, output, exceptions,
  and limitations where relevant. Flag compatibility changes under the
  [API stability policy](API_STABILITY_POLICY.md).
- [ ] For a new dependency or backend, document installation and supported
  capabilities. Check the license and supported versions, keep optional
  imports out of the base import path, and follow the
  [dependency policy](DEPENDENCY_POLICY.md). Record cross-cutting design
  choices in an [ADR](adr/README.md) when appropriate.
- [ ] Follow the [vectorization policy](VECTORIZATION_POLICY.md): use
  backend-appropriate bulk operations where feasible, declare vectorization
  support in the registry, and document exceptions and their rationale.

## Tests and numerical validation

- [ ] Test normal inputs, relevant boundary and invalid inputs, and the
  documented shape, dtype, and behavior. Add a regression case if fixing
  a defect.
- [ ] Compare results with an independent analytical or published result, or
  another independently validated implementation. Justify absolute and
  relative tolerances, and record seeds when randomness is involved.
- [ ] Exercise each supported backend with shared contract tests where
  possible. For an adapter, also check argument and result translation and
  behavior when its optional dependency is absent. Follow the
  [numerical validation standard](NUMERICAL_VALIDATION_STANDARD.md).
- [ ] When changing array computations, cover relevant shape, dtype, mutation,
  masking, and boundary behavior; compare vectorized replacements against a
  small loop reference where applicable, in addition to independent validation.
- [ ] Complete the [vectorization verification guide](VECTORIZATION_TESTING.md)
  for each implementation, recording applicable diagnostic results, manual
  review, exceptions, and unverified items.

## Documentation and tutorial

- [ ] Update the generated API reference through
  [NumPy-style docstrings](DOCSTRING_CONVENTIONS.md). Document parameters,
  results, errors, and a small executable usage example for the public method.
- [ ] Add or update the canonical theory page. Link it to the API reference
  and include the mathematical definition, assumptions, limitations, verified
  sources, and a simple and an advanced problem reproduced with Axilentra,
  each with a plot of its data. Describe time and
  memory complexity with its assumptions when known. Reuse or add verified
  sources in `docs/theory/theory.bib` for theory citations. Complete the
  [theory documentation review](AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md).
- [ ] For a user-facing feature, include a simple and an advanced tutorial in the same
  PR. Follow the [tutorial conventions](TUTORIALS_CONVENTIONS.md), index both, add their page in
  `docs/tutorials/`, link it with the theory page, and run
  `make -C tutorials/notebooks verify` from the repository root. Cite
  external datasets and fetch them at runtime instead of committing them.
  A tutorial does not replace the worked examples on the theory page.

## Benchmarks

- [ ] Add or update an ASV benchmark for a materially changed algorithm,
  backend, or allocation pattern, or when making a performance claim.
  Measure representative sizes and dtypes. Report runtime or peak memory
  as relevant, with the environment and reproduction command. Compare
  against a baseline when one exists; see the
  [benchmarking conventions](BENCHMARKING_CONVENTIONS.md).

## Before merge and release

- [ ] Organize the PR into [focused commits](COMMIT_CONVENTIONS.md#commit-granularity):
  code and tests first, then documentation, tutorial, and benchmark commits
  as applicable.
- [ ] Run `make check` and `make docs-check`. In the PR, record the commands,
  results, numerical references and tolerances, and any skipped checks or
  known risks.
- [ ] Add user-facing changes to the [changelog](RELEASE_NOTES.md). Explain
  breaking changes and how to migrate. Follow the
  [commit conventions](COMMIT_CONVENTIONS.md), including LLM attribution
  where required.
- [ ] Record the mapping from catalog or registry ID to the public callable
  and theory page. Mark the catalog entry as implemented only after the
  implementation, tests, and required documentation meet their acceptance
  criteria. Record aliases, exclusions, or deferrals separately; do not
  count them as implemented methods.
- [ ] Update the [method badges](COMMIT_CONVENTIONS.md#commit-granularity) in
  `README.md` in the same commit that adds the method.
