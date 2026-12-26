---
name: documentation-authoring
description: 'Use when creating or editing Axilentra Markdown, Sphinx/MyST pages, theory documentation, navigation, or cross-references.'
---

# Author project documentation

## Procedure

1. Read the relevant project standard: the
   [theory documentation standard](../../../docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md)
   for theory pages, and the
   [docstring conventions](../../../docs/DOCSTRING_CONVENTIONS.md) for API
   documentation.
2. Verify claims against the current implementation. Clearly distinguish
   implemented behavior from roadmap or proposed design.
3. Write repository documentation in English. Keep examples accurate and
   executable where possible. For theory citations, reuse or add a verified
   entry in `docs/theory/theory.bib` and follow the theory standard's citation
   and source-verification rules.
4. Add the page to the appropriate toctree in `docs/index.md` and check
   relative links and cross-references.
5. Run `make docs-check`; inspect generated HTML for changes to autodoc,
   navigation, or cross-references.
