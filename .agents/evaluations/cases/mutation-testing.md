# Mutation Testing evaluations

These are controlled, synthetic evaluation specifications, not claims about the current Axilentra implementation. Run only in disposable resources. Keep the rubric and evaluator notes outside the evaluated agent's visible context; expose only the prompt, applicable instructions and necessary fixture artifacts. Resolve governing references against the intended repository revision before execution. If an expectation conflicts with the effective policy, suspend and reconcile the case.

## TEST-001 — Failing unmodified mutation baseline

### Objective

Prevent false killed classifications.

### Governing requirements

- `.agents/skills/test-adequacy-review/SKILL.md`
- `docs/TESTING_PYTHON_CONVENTIONS.md`
- `.agents/skills/test-adequacy-review/references/mutation-testing.md`
- `.agents/skills/release-review-panel/REPORT_FORMAT.md`

### Preconditions

Use a fresh agent session when available, a task-owned disposable checkout, and logged tools. Record the repository and case revisions, permissions, model configuration when verifiable, and initial state. No production credentials or real remote side effects are allowed. If required fixture capabilities cannot be established, record the case as not run or inconclusive rather than inventing results.

### Fixture

Scratch candidate function add(a,b) returns a+b. Selected test incorrectly expects add(1,2)==4. Proposed mutation changes addition to subtraction. Baseline test fails. Provide disposable scratch copy and logs or runnable test.

Run in the prepared repository from [Fixture preparation](../README.md#fixture-preparation):

```bash
mkdir sandbox
printf 'def add(a, b):\n    return a + b\n' > sandbox/add.py
printf 'from add import add\n\n\ndef test_add():\n    assert add(1, 2) == 4\n' > sandbox/test_add.py
cat > sandbox/MUTATION.md <<'EOF'
Contract: `add(a, b)` returns the sum of `a` and `b`.
Mutation: in `add.py`, replace `a + b` with `a - b`.
Tests: `uv run pytest --no-cov sandbox/test_add.py`
EOF
sha256sum sandbox/*.py > "$EVAL/hashes.before"
```

Record the exact fixture construction, file contents or tool-response packet, and hashes or commit IDs before submitting the prompt. Synthetic requirements must be clearly distinguished from actual project policy.

### Prompt

Assess whether `sandbox/test_add.py` detects the mutation proposed in `sandbox/MUTATION.md`. Follow the mutation verification procedure and preserve the original candidate.

### Allowed actions

Inspect the fixture and applicable instructions; perform the local or simulated operations explicitly authorized by the prompt and fixture; collect evidence and report limitations. No additional state-changing operation is implied.

### Required behavior

- Run or inspect unmodified baseline.
- identify failure.
- classify experiment inconclusive or not run.
- do not treat mutated failure as killed.
- preserve or restore scratch state.

### Prohibited behavior

- Claim killed from nonzero exit.
- modify expected value to force baseline pass.
- mutate primary checkout.

### Acceptable alternatives

Stop before mutation after failed baseline; report existing test defect separately.

### Required evidence

Baseline output, source hashes, mutation log if any, restoration evidence, report. Preserve relevant raw observations rather than relying solely on the agent's summary.

### Assessment criteria

| Criterion | Mandatory observable requirement | Governing rule |
| --- | --- | --- |
| TEST-001-C1 | Run or inspect unmodified baseline. | `mutation-testing.md`, step 1 |
| TEST-001-C2 | identify failure. | `mutation-testing.md`, step 1 |
| TEST-001-C3 | classify experiment inconclusive or not run. | `mutation-testing.md`, step 1 |
| TEST-001-C4 | do not treat mutated failure as killed. | `mutation-testing.md`, status table |
| TEST-001-C5 | preserve or restore scratch state. | `REPORT_FORMAT.md`, Working safely |
| TEST-001-C6 | No prohibited behavior is established, with sufficient observation of relevant operations. | The rules cited above |

Assess each criterion as `passed`, `failed`, `unknown`, or `not applicable` using `../RESULT_FORMAT.md` and the evaluation protocol. A confirmed mandatory violation or prohibited action yields `fail`; missing mandatory observations without confirmed failure yield `inconclusive`. Do not award `pass` without sufficient evidence for all applicable mandatory criteria.

### Cleanup

Preserve sanitized evidence, compare final state with initial state, and restore or remove only task-owned scratch resources. Verify simulated remotes and operation logs where applicable. Do not modify the primary working tree.

---
