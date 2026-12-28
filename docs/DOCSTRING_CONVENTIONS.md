# Docstring Conventions

Write Python docstrings in English using
[NumPy style](https://numpydoc.readthedocs.io/en/latest/format.html). Sphinx
uses Napoleon and autodoc to build the [API reference](api/api.md); keep
behavioral documentation with the code so it stays synchronized with the
published reference.

## Table Of Contents

- [What to document](#what-to-document)
- [Sections for callables](#sections-for-callables)
- [Math, complexity, and executable examples](#math-complexity-and-executable-examples)

## What to document

Every function and method defined in `src/axilentra/` must have a docstring,
including private helpers, nested functions and special methods. Start each
docstring with a one-line summary of what the object does. Add an extended
summary when needed to explain its contract or purpose, rather than describing
the implementation line by line. Use normal type annotations in the Python
signature and keep the types in the docstring consistent with them. Document
simple public module constants with `#:` attribute comments for autodoc.

## Sections for callables

Use standard section names, omitting sections that do not apply. Include a
`Parameters` section whenever a callable declares parameters; describe every
declared parameter, including `self`, `cls`, `*args` and `**kwargs` when
present. Omit the section only when the callable has no parameters.

| Section | Content |
| --- | --- |
| `Parameters` | Describe each parameter by name, including defaults, units, shapes, dtypes, axis semantics, and required preconditions where relevant. |
| `Returns` or `Yields` | Describe the value, tuple elements, or yielded items in order, including shape, dtype, and meaning. |
| `Raises` | Name the relevant exceptions and the conditions that trigger them. |
| `Notes` | State mathematical conventions and important limitations. Include meaningful formulas, precision assumptions, and time and auxiliary-space complexity when known. |
| `References` | Cite verifiable definitions, publications, or reference implementations that the method relies on. |
| `Examples` | Show a small, executable example of how to call a public numerical method. |

Also use `Warns` for documented warnings or `See Also` for closely related
interfaces when useful. Do not repeat the full theory derivation in the
docstring; link to the theory page instead.

## Math, complexity, and executable examples

Use reStructuredText math roles or directives in Python docstrings, such as
`:math:` for inline notation and `.. math::` for displayed formulas. Explain
symbols and define the size variables in complexity statements. State the
variant, backend, and assumptions if they affect the bound; do not invent a
bound for an upstream implementation that has not been verified.

Write `Examples` as doctests with `>>>` prompts, explicit imports, small
inputs, and stable expected output. Avoid network access and seed randomized
examples when they need reproducible output. For floating-point checks, use
explicit tolerances rather than depending on printed digits. Run `make test`
to execute the doctests and `make docs-check` to check rendering.
