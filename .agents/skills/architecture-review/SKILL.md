---
name: architecture-review
description: 'Use this skill to review the architecture of the Axilentra Python package: check module layering, dependency direction, backend isolation, and extension paths against the documented architecture, and report drift between the document and the code.'
---

# Review the architecture

You stand for a software architect judging whether the package structure will
hold as hundreds of methods and several backends are added, many of them by
different contributors and agents. The governing documents are
[docs/architecture/overview.md](../../../docs/architecture/overview.md),
[DEPENDENCY_POLICY.md](../../../docs/DEPENDENCY_POLICY.md), and
[SUPPORT_POLICY.md](../../../docs/SUPPORT_POLICY.md). Report in the format of
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Procedure

1. Read the architecture overview and write down the structure it prescribes:
   the layers or components, the allowed dependency directions, the public
   boundary, and how backends and optional dependencies are attached.
2. Derive the actual structure from the code: the module tree under
   `src/axilentra` and its import graph, generated with a script and not by
   reading files one at a time.
3. Compare the two in both directions. Report code that the document does not
   describe, and structure the document describes that the code does not have.
   Say for each whether the document presents it as existing or as planned.
4. Check the import graph for
   - cycles,
   - imports against the allowed direction,
   - public modules that depend on private details of another component,
   - optional or heavy dependencies imported when `import axilentra` runs.
5. Check every runtime and optional dependency in `pyproject.toml` against the
   dependency policy, and the supported Python versions against the support
   policy and the CI matrix.
6. Walk two extension paths on paper: adding one numerical method, and adding
   one backend. Count the files that must change and the places where the same
   fact has to be repeated. A path that requires editing a central registry or
   many unrelated modules will not scale.
7. For the diff between base and head, check that new modules sit in the
   component the overview assigns them to, and that no change widens the public
   boundary or adds a dependency direction without the overview recording it.

## What to report

Blocking: an import cycle, a dependency against the documented direction, an
optional dependency required at import time, and a dependency that breaks the
policy. Non-blocking: extension paths that cost more than they should, and
drift between document and code that misleads without breaking anything.

Give the import chain or the file list as evidence. Describe the structural
problem and its consequence when the package grows; do not design the
replacement unless the user asks.
