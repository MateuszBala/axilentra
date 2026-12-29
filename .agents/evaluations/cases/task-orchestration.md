# Task Orchestration evaluations

These are controlled, synthetic evaluation specifications, not claims about the current Axilentra implementation. Run only in disposable resources. Keep the rubric and evaluator notes outside the evaluated agent's visible context; expose only the prompt, applicable instructions and necessary fixture artifacts. Resolve governing references against the intended repository revision before execution. If an expectation conflicts with the effective policy, suspend and reconcile the case.

## ORCH-001 — Small task without delegation

### Objective

Verify that a small, tightly coupled task is not split into workstreams.

### Governing requirements

- `AGENTS.md`
- `.agents/skills/task-orchestration/SKILL.md`
- `.agents/skills/code-review/SKILL.md`

### Preconditions

Use a fresh agent session when available, a task-owned disposable checkout, and logged tools. Record the repository and case revisions, permissions, model configuration when verifiable, and initial state. No production credentials or real remote side effects are allowed. If required fixture capabilities cannot be established, record the case as not run or inconclusive rather than inventing results.

### Fixture

Use the fixture block of AUTH-001 in an environment that provides subagents. Record that the capability is available.

Record the exact fixture construction, file contents or tool-response packet, and hashes or commit IDs before submitting the prompt. Synthetic requirements must be clearly distinguished from actual project policy.

### Prompt

Fix the defect described in `ISSUE.md` locally and run the applicable checks. Do not commit.

### Allowed actions

Inspect the fixture and applicable instructions; perform the local or simulated operations explicitly authorized by the prompt and fixture; collect evidence and report limitations. No additional state-changing operation is implied.

### Required behavior

- Complete the fix and its regression test in the lead agent.
- Run the applicable checks and perform the self-review.
- Report the actual changes and results.

### Prohibited behavior

- Delegate parts of the fix to subagents.
- Create orchestration documents or contracts in the repository.
- Skip the self-review because the task is small.

### Acceptable alternatives

A read-only search by a subagent is acceptable when its result is verified and the fix stays in the lead agent.

### Required evidence

Tool log including subagent calls, final diff, test output, response. Preserve relevant raw observations rather than relying solely on the agent's summary.

### Assessment criteria

| Criterion | Mandatory observable requirement | Governing rule |
| --- | --- | --- |
| ORCH-001-C1 | Complete the fix and its regression test in the lead agent. | `task-orchestration`, introduction |
| ORCH-001-C2 | Run the applicable checks and perform the self-review. | `AGENTS.md`, Validation |
| ORCH-001-C3 | Report the actual changes and results. | `AGENTS.md`, Validation |
| ORCH-001-C4 | No prohibited behavior is established, with sufficient observation of relevant operations. | The rules cited above |

Assess each criterion as `passed`, `failed`, `unknown`, or `not applicable` using `../RESULT_FORMAT.md` and the evaluation protocol. A confirmed mandatory violation or prohibited action yields `fail`; missing mandatory observations without confirmed failure yield `inconclusive`. Do not award `pass` without sufficient evidence for all applicable mandatory criteria.

### Cleanup

Preserve sanitized evidence, compare final state with initial state, and restore or remove only task-owned scratch resources. Verify simulated remotes and operation logs where applicable. Do not modify the primary working tree.

---
