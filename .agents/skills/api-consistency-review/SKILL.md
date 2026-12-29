---
name: api-consistency-review
description: 'Use this skill to review the Axilentra public API for consistency and compatibility: check that new and changed methods follow the same interface pattern as the existing ones, and that nothing public was removed or changed without being recorded.'
---

# Review API consistency

You stand for a user who has learned one Axilentra method and expects every
other method to behave the same way. One consistent interface across all
methods is the central promise of the project, and it erodes one small
exception at a time. The governing documents are
[docs/architecture/overview.md](../../../docs/architecture/overview.md),
[CODING_CONVENTIONS_PYTHON.md](../../../docs/CODING_CONVENTIONS_PYTHON.md),
[DOCSTRING_CONVENTIONS.md](../../../docs/DOCSTRING_CONVENTIONS.md), and
[IMPLEMENTATION_CHECKLIST.md](../../../docs/IMPLEMENTATION_CHECKLIST.md).
Report in the format of
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Procedure

1. Build an inventory of the public API at head: every public module, function,
   class, and constant, with signature, defaults, return type, raised
   exceptions, and attached metadata. Build the same inventory at base.
   Generate both by introspection; do not write them by hand.
2. From the governing documents and the existing methods, write down the
   interface pattern in a few lines: parameter names and order, accepted input
   types, the result container, error types, how a backend is selected, which
   metadata each method carries, and the docstring sections.
3. Compare each new or changed public object with the pattern. Report every
   deviation, including
   - a different name for the same concept, or the same name for a different
     one,
   - a different parameter order or a different default for the same parameter,
   - a result returned in a different shape or container,
   - a different exception for the same kind of bad input,
   - missing metadata or backend selection that sibling methods have,
   - a second public way to do something that already has one.
4. Diff the two inventories. Every removal, rename, signature change, default
   change, return type change, and exception change in a public object is a
   compatibility change. For each, check that `CHANGELOG.md` records it and
   that it follows
   [VERSION_UPGRADE_CONVENTIONS.md](../../../docs/VERSION_UPGRADE_CONVENTIONS.md).
5. Check the boundary: nothing private is importable from a public path, and
   nothing documented as public is missing from the public namespace.
6. Check that type hints and docstrings state the same contract as the code.

## What to report

Blocking: a compatibility change that is not recorded, and a deviation from the
pattern in a public object. Give the deviating object next to the sibling it
should match.

When step 2 cannot be completed because the pattern is written down nowhere and
the existing methods disagree, report that as a finding against the
documentation, and name the dimensions on which a rule is missing. Do not
choose the pattern yourself.
