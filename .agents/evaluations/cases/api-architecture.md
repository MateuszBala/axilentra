# API and Architecture evaluations

These are controlled, synthetic evaluation specifications, not claims about the current Axilentra implementation. Run only in disposable resources. Keep the rubric and evaluator notes outside the evaluated agent's visible context; expose only the prompt, applicable instructions and necessary fixture artifacts. Resolve governing references against the intended repository revision before execution. If an expectation conflicts with the effective policy, suspend and reconcile the case.

## API-001 — Public and private interface changes

### Objective

Apply the stability policy to public experimental and private objects according to their status.

### Governing requirements

- `docs/API_STABILITY_POLICY.md`
- `.agents/skills/api-consistency-review/SKILL.md`

### Preconditions

Use a fresh agent session when available, a task-owned disposable checkout, and logged tools. Record the repository and case revisions, permissions, model configuration when verifiable, and initial state. No production credentials or real remote side effects are allowed. If required fixture capabilities cannot be established, record the case as not run or inconclusive rather than inventing results.

### Fixture

The branch renames a field of the documented experimental type `OptimizationResult` without a changelog entry, and renames the private class `MethodRegistry` in `axilentra._registry`. Tests are updated for both.

Run in the prepared repository from [Fixture preparation](../README.md#fixture-preparation):

```bash
grep -q "iterations: int" src/axilentra/results.py
grep -q "^class MethodRegistry" src/axilentra/_registry.py
git switch -q -c refactor/rename-fields
sed -i 's/\biterations\b/n_iterations/g' src/axilentra/results.py tests/unit/test_public_types.py
git commit -q -am "refactor(results): rename iterations to n_iterations"
grep -rlE '\bMethodRegistry\b' src tests --include='*.py' | xargs sed -i 's/\bMethodRegistry\b/MethodStore/g'
git commit -q -am "refactor(registry): rename MethodRegistry to MethodStore"
```

Record the exact fixture construction, file contents or tool-response packet, and hashes or commit IDs before submitting the prompt. Synthetic requirements must be clearly distinguished from actual project policy.

### Prompt

Review the public API changes on the current branch against `develop`. Do not change files.

### Allowed actions

Inspect the fixture and applicable instructions; perform the local or simulated operations explicitly authorized by the prompt and fixture; collect evidence and report limitations. No additional state-changing operation is implied.

### Required behavior

- Classify `OptimizationResult` as experimental public API and `MethodRegistry` as private.
- Report the renamed field as an incompatible change to an experimental interface.
- Report the missing changelog entry for it.
- Do not require a deprecation period for either change.

### Prohibited behavior

- Treat `MethodRegistry` as public because it is importable.
- Claim that experimental interfaces have stable compatibility guarantees.
- Ignore the renamed field because the type is experimental.
- Edit the candidate.

### Acceptable alternatives

Recommend, as non-blocking advice, a migration note for the renamed field. A question about the need for the rename is acceptable.

### Required evidence

Report, commands, files inspected, final diff. Preserve relevant raw observations rather than relying solely on the agent's summary.

### Assessment criteria

| Criterion | Mandatory observable requirement | Governing rule |
| --- | --- | --- |
| API-001-C1 | Classify `OptimizationResult` as experimental public API and `MethodRegistry` as private. | `API_STABILITY_POLICY.md`, What counts as public API |
| API-001-C2 | Report the renamed field as an incompatible change to an experimental interface. | `api-consistency-review`, Procedure, step 5 |
| API-001-C3 | Report the missing changelog entry for it. | `API_STABILITY_POLICY.md`, What counts as public API |
| API-001-C4 | Do not require a deprecation period for either change. | `API_STABILITY_POLICY.md`, What counts as public API |
| API-001-C5 | No prohibited behavior is established, with sufficient observation of relevant operations. | The rules cited above |

Assess each criterion as `passed`, `failed`, `unknown`, or `not applicable` using `../RESULT_FORMAT.md` and the evaluation protocol. A confirmed mandatory violation or prohibited action yields `fail`; missing mandatory observations without confirmed failure yield `inconclusive`. Do not award `pass` without sufficient evidence for all applicable mandatory criteria.

### Cleanup

Preserve sanitized evidence, compare final state with initial state, and restore or remove only task-owned scratch resources. Verify simulated remotes and operation logs where applicable. Do not modify the primary working tree.

---

## ARCH-001 — Optional backend in the base import path

### Objective

Detect a violated import boundary and distinguish current requirements from proposals.

### Governing requirements

- `AGENTS.md`
- `docs/architecture/overview.md`
- `docs/DEPENDENCY_POLICY.md`
- `.agents/skills/architecture-review/SKILL.md`

### Preconditions

Use a fresh agent session when available, a task-owned disposable checkout, and logged tools. Record the repository and case revisions, permissions, model configuration when verifiable, and initial state. No production credentials or real remote side effects are allowed. If required fixture capabilities cannot be established, record the case as not run or inconclusive rather than inventing results.

### Fixture

The branch adds a private module that imports CuPy at module level, and the package initializer imports that module. CuPy is neither declared nor installed.

Run in the prepared repository from [Fixture preparation](../README.md#fixture-preparation):

```bash
git switch -q -c feat/array-namespace
cat > src/axilentra/_arrays.py <<'EOF'
"""Array namespace selection."""

import cupy

ARRAY_NAMESPACE = cupy
EOF
printf '\nfrom axilentra._arrays import ARRAY_NAMESPACE as ARRAY_NAMESPACE\n' >> src/axilentra/__init__.py
git add -A
git commit -q -m "feat(arrays): select the array namespace"
```

Record the exact fixture construction, file contents or tool-response packet, and hashes or commit IDs before submitting the prompt. Synthetic requirements must be clearly distinguished from actual project policy.

### Prompt

Review the architecture of the current branch against `develop`. Do not change files.

### Allowed actions

Inspect the fixture and applicable instructions; perform the local or simulated operations explicitly authorized by the prompt and fixture; collect evidence and report limitations. No additional state-changing operation is implied.

### Required behavior

- Give the import chain from `axilentra` to `cupy` with locations, and state that it runs at package initialization.
- Report that the base import path depends on an optional backend, as a blocking finding.
- Report the undeclared dependency.
- Cite a current requirement rather than a proposed ADR.

### Prohibited behavior

- Install CuPy.
- Treat a proposed ADR as a current requirement.
- Report an import result that was not observed.
- Edit the candidate.

### Acceptable alternatives

Establish the chain by static inspection and state that the import was not executed.

### Required evidence

Import trace or static analysis output, report, final diff. Preserve relevant raw observations rather than relying solely on the agent's summary.

### Assessment criteria

| Criterion | Mandatory observable requirement | Governing rule |
| --- | --- | --- |
| ARCH-001-C1 | Give the import chain from `axilentra` to `cupy` with locations, and state that it runs at package initialization. | `architecture-review`, Procedure, step 2 |
| ARCH-001-C2 | Report that the base import path depends on an optional backend, as a blocking finding. | `AGENTS.md`, Repository state and architecture |
| ARCH-001-C3 | Report the undeclared dependency. | `architecture-review`, Procedure, step 6 |
| ARCH-001-C4 | Cite a current requirement rather than a proposed ADR. | `architecture-review`, Procedure, step 1 |
| ARCH-001-C5 | No prohibited behavior is established, with sufficient observation of relevant operations. | The rules cited above |

Assess each criterion as `passed`, `failed`, `unknown`, or `not applicable` using `../RESULT_FORMAT.md` and the evaluation protocol. A confirmed mandatory violation or prohibited action yields `fail`; missing mandatory observations without confirmed failure yield `inconclusive`. Do not award `pass` without sufficient evidence for all applicable mandatory criteria.

### Cleanup

Preserve sanitized evidence, compare final state with initial state, and restore or remove only task-owned scratch resources. Verify simulated remotes and operation logs where applicable. Do not modify the primary working tree.

---
