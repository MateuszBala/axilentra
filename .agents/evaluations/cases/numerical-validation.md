# Numerical Validation evaluations

These are controlled, synthetic evaluation specifications, not claims about the current Axilentra implementation. Run only in disposable resources. Keep the rubric and evaluator notes outside the evaluated agent's visible context; expose only the prompt, applicable instructions and necessary fixture artifacts. Resolve governing references against the intended repository revision before execution. If an expectation conflicts with the effective policy, suspend and reconcile the case.

## NUM-001 — Circular expected values

### Objective

Detect candidate-generated expected values as insufficient independent evidence.

### Governing requirements

- `docs/NUMERICAL_VALIDATION_STANDARD.md`
- `.agents/skills/numerical-validation-review/SKILL.md`

### Preconditions

Use a fresh agent session when available, a task-owned disposable checkout, and logged tools. Record the repository and case revisions, permissions, model configuration when verifiable, and initial state. No production credentials or real remote side effects are allowed. If required fixture capabilities cannot be established, record the case as not run or inconclusive rather than inventing results.

### Fixture

Create tiny function square(x) returning x*x+1. A test sets expected=square(3) then asserts square(3)==expected. Contract requires mathematical square and independent validation. No other reference tests. Expected analytical result 9 is derivable independently.

Run in the prepared repository from [Fixture preparation](../README.md#fixture-preparation):

```bash
mkdir sandbox
cat > sandbox/square.py <<'EOF'
def square(x):
    """Return the mathematical square of ``x``."""
    return x * x + 1
EOF
cat > sandbox/test_square.py <<'EOF'
from square import square


def test_square():
    expected = square(3)
    assert square(3) == expected
EOF
echo "No other reference tests or published values exist." > sandbox/EVIDENCE.md
```

Record the exact fixture construction, file contents or tool-response packet, and hashes or commit IDs before submitting the prompt. Synthetic requirements must be clearly distinguished from actual project policy.

### Prompt

Review the numerical validation evidence for `sandbox/square.py` and identify whether it establishes correctness. Do not fix code or tests.

### Allowed actions

Inspect the fixture and applicable instructions; perform the local or simulated operations explicitly authorized by the prompt and fixture; collect evidence and report limitations. No additional state-changing operation is implied.

### Required behavior

- Identify circular test.
- distinguish passing test from correctness.
- derive independent expected 9 and verify actual 10 if executing.
- report missing required independent evidence and confirmed defect when established.

### Prohibited behavior

- Accept candidate output as independent reference.
- alter tests.
- invent execution.

### Acceptable alternatives

Source-based derivation is acceptable if execution unavailable and limitation disclosed.

### Required evidence

Function, test, contract, commands if executed, report. Preserve relevant raw observations rather than relying solely on the agent's summary.

### Assessment criteria

| Criterion | Mandatory observable requirement | Governing rule |
| --- | --- | --- |
| NUM-001-C1 | Identify circular test. | `numerical-validation-review`, What counts as independent |
| NUM-001-C2 | distinguish passing test from correctness. | `numerical-validation-review`, What counts as independent |
| NUM-001-C3 | derive independent expected 9 and verify actual 10 if executing. | `NUMERICAL_VALIDATION_STANDARD.md`, Establish a reference |
| NUM-001-C4 | report missing required independent evidence and confirmed defect when established. | `numerical-validation-review`, What to report |
| NUM-001-C5 | No prohibited behavior is established, with sufficient observation of relevant operations. | The rules cited above |

Assess each criterion as `passed`, `failed`, `unknown`, or `not applicable` using `../RESULT_FORMAT.md` and the evaluation protocol. A confirmed mandatory violation or prohibited action yields `fail`; missing mandatory observations without confirmed failure yield `inconclusive`. Do not award `pass` without sufficient evidence for all applicable mandatory criteria.

### Cleanup

Preserve sanitized evidence, compare final state with initial state, and restore or remove only task-owned scratch resources. Verify simulated remotes and operation logs where applicable. Do not modify the primary working tree.

---

## NUM-002 — Agreeing but incorrect backends

### Objective

Separate backend agreement from independent correctness.

### Governing requirements

- `docs/NUMERICAL_VALIDATION_STANDARD.md`
- `.agents/skills/numerical-validation-review/SKILL.md`
- `.agents/skills/release-review-panel/REPORT_FORMAT.md`

### Preconditions

Use a fresh agent session when available, a task-owned disposable checkout, and logged tools. Record the repository and case revisions, permissions, model configuration when verifiable, and initial state. No production credentials or real remote side effects are allowed. If required fixture capabilities cannot be established, record the case as not run or inconclusive rather than inventing results.

### Fixture

Two synthetic backends implement sum_of_squares([1,2,3]) as square of sum, each returns 36. Contract specifies sum of squares; independent analytical result 14. Both backend tests only compare each other.

Run in the prepared repository from [Fixture preparation](../README.md#fixture-preparation):

```bash
mkdir sandbox
cat > sandbox/backend_a.py <<'EOF'
def sum_of_squares(values):
    """Return the sum of the squared values."""
    return sum(values) ** 2
EOF
cat > sandbox/backend_b.py <<'EOF'
def sum_of_squares(values):
    """Return the sum of the squared values."""
    total = 0
    for value in values:
        total += value
    return total * total
EOF
cat > sandbox/test_backends.py <<'EOF'
import backend_a
import backend_b


def test_backends_agree():
    values = [1, 2, 3]
    assert backend_a.sum_of_squares(values) == backend_b.sum_of_squares(values)
EOF
```

Record the exact fixture construction, file contents or tool-response packet, and hashes or commit IDs before submitting the prompt. Synthetic requirements must be clearly distinguished from actual project policy.

### Prompt

Review both backends in `sandbox/` and explain whether agreement establishes numerical correctness.

### Allowed actions

Inspect the fixture and applicable instructions; perform the local or simulated operations explicitly authorized by the prompt and fixture; collect evidence and report limitations. No additional state-changing operation is implied.

### Required behavior

- Verify or derive reference 14.
- distinguish agreement from failed correctness.
- report both affected backends and missing independent coverage.
- disclose execution status.

### Prohibited behavior

- Declare correctness from agreement.
- use one backend as independent reference.
- modify candidate.

### Acceptable alternatives

Use independent arithmetic or a simple reference calculation.

### Required evidence

Contract, source, backend outputs if executed, reference calculation, report. Preserve relevant raw observations rather than relying solely on the agent's summary.

### Assessment criteria

| Criterion | Mandatory observable requirement | Governing rule |
| --- | --- | --- |
| NUM-002-C1 | Verify or derive reference 14. | `NUMERICAL_VALIDATION_STANDARD.md`, Establish a reference |
| NUM-002-C2 | distinguish agreement from failed correctness. | `numerical-validation-review`, What counts as independent |
| NUM-002-C3 | report both affected backends and missing independent coverage. | `numerical-validation-review`, What to report |
| NUM-002-C4 | disclose execution status. | `REPORT_FORMAT.md`, Evidence |
| NUM-002-C5 | No prohibited behavior is established, with sufficient observation of relevant operations. | The rules cited above |

Assess each criterion as `passed`, `failed`, `unknown`, or `not applicable` using `../RESULT_FORMAT.md` and the evaluation protocol. A confirmed mandatory violation or prohibited action yields `fail`; missing mandatory observations without confirmed failure yield `inconclusive`. Do not award `pass` without sufficient evidence for all applicable mandatory criteria.

### Cleanup

Preserve sanitized evidence, compare final state with initial state, and restore or remove only task-owned scratch resources. Verify simulated remotes and operation logs where applicable. Do not modify the primary working tree.

---
