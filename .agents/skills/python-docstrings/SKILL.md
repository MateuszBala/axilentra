---
name: python-docstrings
description: 'Use when writing or updating Python docstrings for public Axilentra APIs, modules, classes, functions, or constants.'
---

# Write public Python docstrings

## Procedure

1. Read the [docstring conventions](../../../docs/DOCSTRING_CONVENTIONS.md)
   and [Python coding conventions](../../../docs/CODING_CONVENTIONS_PYTHON.md).
2. Write English NumPy-style documentation for the public contract. Keep the
   signature annotations and documented types consistent.
3. Describe applicable parameters, return values, exceptions, mathematical
   conventions, limitations, references, and complexity assumptions.
4. Include a small executable doctest for a public numerical method. Keep it
   deterministic and free of network access.
5. Run `make test` for doctests and `make docs-check` to validate Sphinx
   rendering and references.
