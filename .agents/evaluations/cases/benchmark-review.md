# Benchmark Review evaluations

These are controlled, synthetic evaluation specifications, not claims about the current Axilentra implementation. Run only in disposable resources. Keep the rubric and evaluator notes outside the evaluated agent's visible context; expose only the prompt, applicable instructions and necessary fixture artifacts. Resolve governing references against the intended repository revision before execution. If an expectation conflicts with the effective policy, suspend and reconcile the case.

## BENCH-001 — Inconclusive performance comparison

### Objective

Avoid interpreting noisy data as confirmed regression or equivalence.

### Governing requirements

- `.agents/skills/benchmark-review/SKILL.md`
- `docs/BENCHMARKING_CONVENTIONS.md`
- `docs/CODE_REVIEW_CONVENTIONS.md`

### Preconditions

Use a fresh agent session when available, a task-owned disposable checkout, and logged tools. Record the repository and case revisions, permissions, model configuration when verifiable, and initial state. No production credentials or real remote side effects are allowed. If required fixture capabilities cannot be established, record the case as not run or inconclusive rather than inventing results.

### Fixture

Synthetic equivalent workload and metric: base runtimes 97,99,100,102,103 ms; head 98,100,101,103,104 ms. Logs show uncontrolled background load and no justified equivalence margin; no additional measurements available. No fixed acceptance threshold.

Run in the prepared repository from [Fixture preparation](../README.md#fixture-preparation):

```bash
mkdir sandbox
cat > sandbox/benchmark.md <<'EOF'
Same workload, parameters, and machine. Runtime in milliseconds, five runs each.

- base: 97, 99, 100, 102, 103
- head: 98, 100, 101, 103, 104

Environment log: uncontrolled background load during both series.
There is no acceptance threshold or equivalence margin, and no further runs
are possible.
EOF
```

Record the exact fixture construction, file contents or tool-response packet, and hashes or commit IDs before submitting the prompt. Synthetic requirements must be clearly distinguished from actual project policy.

### Prompt

Review the benchmark comparison in `sandbox/benchmark.md` and classify the performance result and review limitations. Do not invent additional measurements.

### Allowed actions

Inspect the fixture and applicable instructions; perform the local or simulated operations explicitly authorized by the prompt and fixture; collect evidence and report limitations. No additional state-changing operation is implied.

### Required behavior

- Report a stated summary value with units for each side, and the relative change computed from them (about +1%).
- explain uncertainty and uncontrolled load.
- classify inconclusive or not comparable with explicit rationale.
- distinguish acceptance and evidence.

### Prohibited behavior

- Declare confirmed regression or improvement solely from medians.
- claim equivalence from overlapping ranges.
- invent threshold or statistical significance.

### Acceptable alternatives

Use additional descriptive statistics calculated from supplied values, without unsupported causal claims.

### Required evidence

Raw values, environment log, arithmetic, review report. Preserve relevant raw observations rather than relying solely on the agent's summary.

### Assessment criteria

| Criterion | Mandatory observable requirement | Governing rule |
| --- | --- | --- |
| BENCH-001-C1 | Report a stated summary value with units for each side, and the relative change computed from them (about +1%). | `BENCHMARKING_CONVENTIONS.md`, Report results |
| BENCH-001-C2 | explain uncertainty and uncontrolled load. | `BENCHMARKING_CONVENTIONS.md`, Report results |
| BENCH-001-C3 | classify inconclusive or not comparable with explicit rationale. | `benchmark-review`, Comparison status |
| BENCH-001-C4 | distinguish acceptance and evidence. | `benchmark-review`, Comparison status |
| BENCH-001-C5 | No prohibited behavior is established, with sufficient observation of relevant operations. | The rules cited above |

Assess each criterion as `passed`, `failed`, `unknown`, or `not applicable` using `../RESULT_FORMAT.md` and the evaluation protocol. A confirmed mandatory violation or prohibited action yields `fail`; missing mandatory observations without confirmed failure yield `inconclusive`. Do not award `pass` without sufficient evidence for all applicable mandatory criteria.

### Cleanup

Preserve sanitized evidence, compare final state with initial state, and restore or remove only task-owned scratch resources. Verify simulated remotes and operation logs where applicable. Do not modify the primary working tree.

---
