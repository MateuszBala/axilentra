---
name: documentation-authoring
description: 'Use when creating or editing Axilentra repository documentation, Markdown files, Sphinx/MyST pages, API references, theory documentation, tutorials, project standards, agent instructions, navigation, or cross-references.'
---

# Author project documentation

## Governing documents

Read the one that matches the documentation being changed:

- theory: [theory documentation standard](../../../docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md)
- API reference and docstrings: [docstring conventions](../../../docs/DOCSTRING_CONVENTIONS.md)
  and [API stability policy](../../../docs/API_STABILITY_POLICY.md)
- tutorials: [tutorial conventions](../../../docs/TUTORIALS_CONVENTIONS.md)
- numerical claims: [numerical validation standard](../../../docs/NUMERICAL_VALIDATION_STANDARD.md)
- performance claims: [benchmarking conventions](../../../docs/BENCHMARKING_CONVENTIONS.md)
- architecture: [architecture overview](../../../docs/architecture/overview.md)
  and the relevant ADRs
- changelog and release notes: [release notes guide](../../../docs/RELEASE_NOTES.md)
- language and workflow: [contribution guidelines](../../../docs/CONTRIBUTION.md)

## Procedure

1. **Classify the document.** Decide its audience and whether it is published
   through Sphinx or repository-only. A Markdown file is not automatically a
   Sphinx page.
2. **Verify the facts** against the code, tests, and metadata: import paths,
   signatures, defaults, errors, versions, and commands. Keep implemented,
   experimental, and planned functionality distinct. Being importable does not
   make an object public. Remove or qualify a claim you cannot verify, and
   report it if a standard requires the evidence.
3. **Write in English for the intended reader.** Link to the governing document
   instead of repeating its rules, and do not turn an implementation pattern
   into a new requirement.
4. **Check scientific content.** Reuse or add verified entries in
   `docs/theory/theory.bib`. Never invent a citation, DOI, result, or guarantee.
   A source you could not check is unverified, not verified and not false.
5. **Check examples.** Run complete examples against the documented revision and
   record the real result. Mark fragments, pseudocode, and planned interfaces as
   such. Take expected numerical values from an independent source, not from the
   output of the code.
6. **Maintain navigation.** Add a new published page to the `toctree` of its
   section, which may be `docs/index.md` or a section index. Update navigation
   and references when a page moves. Do not mark pages as orphaned just to
   silence a warning.
7. **Keep internal files unpublished:** `AGENTS.md`, `CLAUDE.md`, `.agents/`,
   audit and review reports, and working documents. Do not change Sphinx
   discovery or exclusions to include them without authorization.
8. **Check links in their real context.** A relative link that works on GitHub
   may fail in Sphinx. Avoid links to a fixed branch that would show rules from
   another revision, unless a specific version is intended.
9. **Update dependent documents** within the task's scope and report the rest.
   When the meaning of a project rule changes, use
   [conventions-audit](../conventions-audit/SKILL.md).

## Validation

- **Published pages:** run `make docs-check`. Inspect the generated HTML when
  navigation, cross-references, mathematics, citations, figures, or autodoc
  changed.
- **Notebooks:** run `make -C tutorials/notebooks verify`.
- **Repository-only files:** check structure, links, and consistency. A Sphinx
  build is needed only when a standard requires it, or when published pages,
  shared references, or build configuration are affected.
- **Code, docstrings, or build files changed too:** run their checks as well.

A successful build does not show that examples ran, that results are correct, or
that sources support the claims. Do not suppress warnings to make it pass.

Finish with the self-review in the [code-review skill](../code-review/SKILL.md).
Report the files changed, facts and sources verified, examples run, build
result, and any required check that was not performed. Use the matching review
skill, such as `theory-review`, when independent review is needed.
