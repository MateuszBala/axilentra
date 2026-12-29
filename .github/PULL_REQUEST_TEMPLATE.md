<!-- Write the PR title, description, test reports, and validation notes in English. -->

## Purpose

<!-- What problem does this PR solve, and why is the change needed? -->

## Related Issues

<!-- Use "Closes #..." only for issues this PR fully resolves. Link related issues, roadmap releases, or catalog IDs when applicable. -->

## Changes

<!-- Summarize the main changes and affected modules. For a new or revised numerical method, cite the reference implementation or publication. -->

## Type of Change
- [ ] Bug fix (non-breaking)
- [ ] New feature (non-breaking)
- [ ] Breaking change
- [ ] Performance improvement
- [ ] Documentation update
- [ ] Tests, build, or CI
- [ ] Refactor (no intended behavior change)

## Compatibility And Risks

<!-- Note changes to the public API, defaults, output shape or dtype, numerical results, or supported backends and dependencies. Explain migration steps for breaking changes. State "Not applicable" if none. -->

## Validation

<!-- List the commands run and their results. Explain relevant checks that were not run. -->
<!-- For numerical changes, describe reference comparisons, tolerances, edge cases, and analysis consistency tests where applicable. -->
<!-- For performance claims, provide before/after ASV results, representative input sizes, and the test environment. -->

## Checklist

<!-- Check only applicable items. For a new or changed numerical method, also use docs/IMPLEMENTATION_CHECKLIST.md. -->

- [ ] `make check` passes.
- [ ] Tests cover the new behavior or reproduce the regression.
- [ ] Documentation, docstrings, and examples are updated where needed; `make docs-check` passes for documentation changes.
- [ ] Affected tutorial notebooks have been rerun.
- [ ] The implementation checklist is updated for any catalog entries delivered by this PR.
- [ ] Commits are focused: code and its tests are together; documentation, tutorials, and benchmarks are separate when applicable.
- [ ] Commit messages follow the project's commit conventions.
- [ ] Each commit containing LLM-assisted code includes an attribution trailer for each assistant that contributed to it.

## Reviewer Notes

<!-- Optional: call out design trade-offs, known limitations, follow-up work, or areas that need closer review. -->
<!-- Follow the code review conventions: docs/CODE_REVIEW_CONVENTIONS.md -->