# ADR-0001: Use Sphinx and MyST for Documentation

## Status

Accepted. This record documents the configuration already used by the
repository.

## Context

The project needs narrative guides, mathematical notation, Python API
references generated from docstrings, and links between those pages.
Contributors already use Markdown for project documents, and the same site
should build locally, in CI, and on Read the Docs.

## Options Considered

- **Sphinx with reStructuredText for every page:** uses native Sphinx syntax
  throughout but requires contributors to maintain narrative pages in a
  different format from the rest of the repository.
- **Markdown with a separate site generator:** keeps narrative editing simple;
  generated API pages, docstring support, and cross-references would still
  need integration.
- **Sphinx with MyST Markdown:** keeps narrative pages in Markdown while
  retaining Sphinx extensions for API documentation and cross-references.

## Decision

Use Sphinx with MyST for the documentation site, and use Napoleon and autodoc
for the Python reference. Keep the documentation build dependencies in the
`docs` extra, separate from the package runtime.

`docs/conf.py` configures the extensions. Run `make docs-check` to build HTML
with warnings treated as errors; the Read the Docs configuration uses the
same Sphinx project and also fails on warnings.

## Consequences

The repository can maintain mathematical explanations and API references
together without copying docstrings into Markdown. MyST directives may
render differently on GitHub than on the published site. Validate changes
in the Sphinx output when using directives or adding cross-references; a
page that looks correct in a generic Markdown preview is not sufficient.
