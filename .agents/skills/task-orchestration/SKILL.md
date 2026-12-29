---
name: task-orchestration
description: 'Use for substantial Axilentra tasks involving multiple deliverables, separable workstreams, parallel subagents, cross-component changes, or coordinated implementation and validation.'
---

# Orchestrate a task

Follow [AGENTS.md](../../../AGENTS.md) and load the project skill for each
workstream. The lead agent stays responsible for the whole result.

Delegate only when workstreams are independent and the benefit exceeds the
coordination cost. Keep small, tightly coupled, or sequential work in the lead
agent's context.

## Procedure

1. **Scope.** Identify the deliverables, acceptance criteria, constraints,
   authorization limits, applicable standards, and existing user changes.
   Resolve material ambiguities before delegating the affected work.
2. **Agree on contracts.** Before parallel work on an API, write down names and
   module, signatures and defaults, return values, errors, shapes, dtypes and
   broadcasting, backend constraints, compatibility, and acceptance criteria.
   For numerical methods, use the
   [implementation checklist](../../../docs/IMPLEMENTATION_CHECKLIST.md) and the
   [numerical validation standard](../../../docs/NUMERICAL_VALIDATION_STANDARD.md).
   A written contract is enough; do not add incomplete public interfaces just to
   enable parallel work.
3. **Decompose** into workstreams such as research, implementation, tests,
   theory, documentation, tutorials, and benchmarks. Research can start before
   the contract; tests, examples, and documentation that use the API cannot.
4. **Assign.** Give each workstream its objective, contract, standards and
   skills, authorized files, inputs, expected deliverables and validation, and
   limits. Two agents must not write the same file; the lead agent handles
   shared files.
5. **Choose resources** (model, effort, tools) to fit complexity and scientific
   risk. Honor explicit user choices. If a requested capability is unavailable,
   report it instead of silently substituting another. Do not change global
   settings or add permanent agent definitions without authorization.
6. **Coordinate.** Send contract changes to every affected workstream. Stop or
   replan work whose assumptions became invalid, and continue the rest.
7. **Integrate.** Inspect every result; a subagent reporting success is not
   evidence. Reconcile deliverables with the contract and with each other, then
   run the validation on the integrated result. Checks run by individual
   workstreams do not replace it.
8. **Self-review** the complete change with the
   [code-review skill](../code-review/SKILL.md), then report.

## Rules that delegation does not change

- **Evidence:** obtain expected numerical results independently of the code
  under test, and verify scientific sources under the project standards. Claim
  independent review only when the context was really isolated.
- **Authorization:** subagents have the lead agent's limits. Do not delegate an
  operation to avoid a restriction. The lead agent performs authorized commits,
  pushes, and other remote operations.
- **User work:** never revert, overwrite, or discard unrelated changes.

## Fallback and failure

Without subagents, run the same workstreams in dependency order with the same
contracts and validation. Sequential work is valid but is not context isolation.

When a workstream fails, inspect partial results before reusing them, then
retry, reassign, or finish the work locally. Never omit a failed workstream from
the report.

## Completion report

Report completed and incomplete deliverables, changed files, material delegation
decisions, contract or scope changes, integrated checks and results, skipped
checks, the self-review outcome, and open risks. State the model, effort, or
isolation only when the environment confirms it.
