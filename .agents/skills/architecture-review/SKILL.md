---
name: architecture-review
description: 'Use this skill to review the Axilentra Python package architecture: verify component responsibilities, dependency directions, import behavior, backend isolation, dependency declarations, architectural decisions, extension paths, and structural regressions against the applicable documented architecture.'
---

# Review the architecture

You stand for a software architect judging whether the package structure will hold
as many methods and several backends are added by different contributors and
agents.

The governing documents are the
[architecture overview](../../../docs/architecture/overview.md),
[dependency policy](../../../docs/DEPENDENCY_POLICY.md),
[support policy](../../../docs/SUPPORT_POLICY.md), and
[API stability policy](../../../docs/API_STABILITY_POLICY.md). Apply these according
to their status: the
[backend contract](../../../docs/architecture/backend_contract.md),
[registry design](../../../docs/architecture/registry_relationships.md),
[method identifier policy](../../../docs/METHOD_IDENTIFIER_POLICY.md),
[roadmap](../../../docs/ROADMAP.md), [milestones](../../../docs/MILESTONES.md), and
the ADRs under `docs/adr/`. Follow
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Procedure

1. **Write down the documented structure:** components, responsibilities, allowed
   dependency directions, public boundary, and how backends and optional
   dependencies attach. Mark each part as implemented, required now, accepted but
   not built, proposed, or superseded. A proposed ADR is not a current
   requirement.
2. **Generate the module tree and import graph** of `src/axilentra` with a script.
   For each relevant edge, record whether the import runs at package
   initialization, inside a function, conditionally, only for type checking, or
   dynamically. List targets that static analysis cannot resolve.
3. **Compare both directions:** code the documents do not describe, and structure
   the documents present as existing but the code lacks. Look for misplaced or
   duplicated responsibilities. An undocumented internal module is not
   automatically a defect.
4. **Check dependencies and cycles.** Find imports against the allowed direction,
   dependence on another component's private details, and cycles. Separate cycles
   at import time from type-checking-only ones. A delayed import can hide a
   prohibited dependency, and a passing import does not disprove a fragile cycle.
5. **Check the boundaries that exist.**
   - Public interfaces do not expose or depend on backend details.
   - The registry holds metadata, handles duplicate identities, and does not
     import or run computational code when it is inspected.
   - The dispatcher selects a backend by the documented rules, without silent
     substitution, and preserves the original error.
   - Adapters contain the translation of arguments, defaults, errors, and results.
6. **Check dependencies in `pyproject.toml`** against real imports and the
   dependency policy: undeclared, misclassified, or unnecessary ones, version
   bounds, and the evidence required for new ones. Check that supported Python
   versions agree between metadata, documentation, and CI. Declared support is not
   tested support.
7. **Check isolation by running it.** Install the candidate in a clean environment
   without extras, then import it and inspect its metadata. For each implemented
   optional feature, test with the dependency installed and absent: the error must
   name what is missing, and unrelated functions must keep working. An environment
   that already contains the optional packages proves nothing, and a simulated
   import failure is weaker evidence than a clean installation.
8. **Walk two extension paths:** adding a method and adding a backend. List the
   files to change and the facts to repeat. Code, metadata, tests, and theory are
   expected work; edits to unrelated modules are not. An explicit central registry
   is not a defect by itself.
9. **Check changes between base and head:** new modules, dependency edges, imports
   that moved to initialization, wider public exposure, and changed dependencies.
   Architecture documents and ADR statuses must reflect them. Implementing part of
   a proposal does not make its ADR accepted.

## What to report

**Blocking:** a dependency or cycle that a current requirement prohibits; an
optional dependency needed by the base package; an undeclared runtime dependency
or other policy violation; a broken backend, dispatcher, or registry requirement;
a component that is required now but missing.

**Non-blocking:** avoidable coupling, repeated metadata, costly extension paths,
and documentation drift that does not mislead users.

For each dependency finding, give the import chain with locations, when the import
runs, the requirement it breaks, and the consequence. Do not infer runtime
behavior from a static edge alone, and do not design a replacement.

Attach the graph as evidence and add these tables:

| Component | Documented status | Requirement | Actual implementation | Status |
| --- | --- | --- | --- | --- |

| Operation | Environment and dependencies | Observed result | Status |
| --- | --- | --- | --- |

| Extension path | Files to change | Repeated facts | Consequence |
| --- | --- | --- | --- |
