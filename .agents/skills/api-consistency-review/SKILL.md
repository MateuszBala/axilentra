---
name: api-consistency-review
description: 'Use this skill to review the Axilentra public API for consistency, compatibility, contract correctness, namespace boundaries, and stability policy compliance using automated introspection, documented contracts, source inspection, and targeted runtime verification.'
---

# Review API consistency

You stand for a user who has learned one Axilentra method and expects equivalent
methods to follow the same principles. Consistency means that the same concept
follows the same contract, not that all signatures or result types are identical.

The governing documents are the
[API stability policy](../../../docs/API_STABILITY_POLICY.md),
[architecture overview](../../../docs/architecture/overview.md),
[coding conventions](../../../docs/CODING_CONVENTIONS_PYTHON.md),
[docstring conventions](../../../docs/DOCSTRING_CONVENTIONS.md),
[implementation checklist](../../../docs/IMPLEMENTATION_CHECKLIST.md),
[version upgrade conventions](../../../docs/VERSION_UPGRADE_CONVENTIONS.md), and,
where relevant, the
[method identifier policy](../../../docs/METHOD_IDENTIFIER_POLICY.md) and
[vectorization policy](../../../docs/VECTORIZATION_POLICY.md). Follow
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Contract properties

Steps 2 to 6 use this list. Apply the items relevant to the object.

- **Name and access:** import path, aliases, exports, stability status, method
  identifier.
- **Call:** parameter names, order, kinds, defaults, accepted types and values.
- **Result:** type, structure, shape, dtype, diagnostics.
- **Behavior:** broadcasting, mutation and copying, missing values, exceptions
  and their conditions, backend selection, optional dependencies, numerical
  guarantees, deprecation warnings.

## Procedure

1. **Set the public boundary** at base and head from the stability policy and the
   API reference. Classify objects as `stable public`, `experimental public`,
   `private/internal`, or `uncertain`. Being importable, having no leading
   underscore, or being in a registry does not make an object public. `stable`
   promises no more than the policy does for the current version.
2. **Generate both inventories by introspection,** in separate environments; do
   not write them by hand. Add what introspection cannot show, such as exceptions
   and actual return values, from the source, documentation, and targeted runs.
   Record a property you cannot establish as `unknown`.
3. **Derive the expected pattern** from the governing documents, using sibling
   methods as supporting evidence. If the documents are silent and the siblings
   disagree, report the missing rule and the dimensions it should cover. Do not
   choose the pattern yourself.
4. **Compare new and changed objects with the pattern and their siblings.** Look
   for different names for one concept, one name for two, different order or
   defaults, different result or error behavior, missing metadata, and a second
   public way to do the same thing. A difference that follows from the mathematics
   or is documented is not a defect.
5. **Compare base with head.** Classify each contract change as a compatible
   addition or change, an incompatible change, a deprecation, an experimental
   change, a correction, or unknown. Judge by whether existing supported use still
   works. Then check:
   - the changelog, migration notes, and version required by the policy,
   - for deprecations: replacement, versions, warning, and test,
   - for experimental objects: the experimental rules; canonical method
     identifiers still follow their own policy.
6. **Run targeted checks** of new, changed, and risky objects with valid, invalid,
   and boundary input. Take expected behavior from the documented contract. Use
   the same conditions at base and head.
7. **Check agreement** between the namespace, API reference, type hints,
   docstrings, examples, and behavior. Documented objects must be importable from
   the documented path, and a missing optional dependency must not break unrelated
   objects. Do not assume that either the code or the text is right; use the
   governing document.

## What to report

**Blocking:** an incompatible change that violates the policy or is not recorded;
a documented object that is missing or inaccessible; an unjustified deviation
from a mandatory convention; documentation that contradicts supported behavior; a
violated deprecation or method identifier rule.

**Non-blocking:** avoidable differences that break no rule, unclear terms, and
weak discoverability.

Show a deviating object next to the sibling or rule it should match. Attach the
inventories as evidence and add these tables:

| Object | Property | Base | Head | Compatibility | Required record | Status |
| --- | --- | --- | --- | --- | --- | --- |

| Object | Requirement | Input | Observed | Status |
| --- | --- | --- | --- | --- |

Use `numerical-validation-review` for the correctness of results.
