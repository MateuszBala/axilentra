# Local Architecture Decision Records

This directory contains architecture decision records (ADRs) specific to this repository.

When a local ADR depends on a system-wide decision, link to its source rather than duplicating it.

## Table Of Contents

- [Rules](#rules)
- [Index](#index)
- [Related documents](#related-documents)

## Rules

1. Number local ADRs sequentially (`0001`, ...). Never delete an ADR.
2. To change a decision, write a new ADR and mark the previous one as `superseded by ADR-NNNN`.
3. Use the same sections in every ADR: Status, Context, Options Considered, Decision, and Consequences.
4. A local ADR describes **how** Axilentra is built and references any system-wide requirements that apply.

Copy the [ADR template](0000-template.md) to `NNNN-short-title.md` for a new
decision. Start with status **Proposed** and update the status when the
decision is accepted, rejected, or superseded. An accepted ADR may record a
choice already in use; a proposal is not evidence of implementation.

## Index

| ADR | Title | Status |
| --- | --- | --- |
| [ADR-0001](0001-use-sphinx-and-myst.md) | Use Sphinx and MyST for documentation | Accepted |
| [ADR-0002](0002-use-src-layout.md) | Use a `src/` layout for the Python package | Accepted |
| [ADR-0003](0003-separate-api-and-backends.md) | Separate mathematical interfaces from computational backends | Accepted |
| [ADR-0004](0004-require-numpy.md) | Require NumPy | Accepted |

## Related documents

- [architecture/README.md](../architecture/README.md) — component architecture.
- [Axilentra repository](https://github.com/MateuszBala/axilentra) — project overview and scope.

```{toctree}
:maxdepth: 1
:hidden:

0000-template.md
0001-use-sphinx-and-myst.md
0002-use-src-layout.md
0003-separate-api-and-backends.md
0004-require-numpy.md
```