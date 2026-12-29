---
name: task-orchestration
description: 'Use for substantial Axilentra tasks involving multiple deliverables, separable workstreams, parallel subagents, cross-component changes, or coordinated implementation and validation.'
---

# Task orchestration

Coordinate complex project work while preserving correctness, traceability, and consistency across all deliverables.

Follow the shared repository instructions in [AGENTS.md](../../../AGENTS.md) and load the applicable project skills for each workstream. Governing project standards remain the source of truth.

## When to delegate

- Consider delegation for substantial tasks with independently executable workstreams.
- Keep small, tightly coupled, or sequential tasks in the lead agent's context when delegation would add more overhead than value.
- Delegate only when the expected benefit justifies the coordination cost.
- Do not require delegation when the available environment cannot support it.

## Procedure

### 1. Establish scope and requirements

Before starting implementation:

- Identify the requested outcome, deliverables, acceptance criteria, constraints, and authorization boundaries.
- Inspect the repository state and identify existing user changes.
- Identify applicable project standards, skills, and validation requirements.
- Determine dependencies between deliverables and workstreams.
- Resolve material ambiguities before delegating affected work.

The lead agent remains responsible for the complete task.

### 2. Establish shared contracts

Before delegating implementation that introduces or modifies an API, establish a shared contract covering the applicable elements:

- Module, namespace, and public names.
- Function and class signatures.
- Argument semantics and default values.
- Return values and expected behavior.
- Error conditions and exceptions.
- Array shapes, dtypes, broadcasting rules, and numerical assumptions.
- Backend and dependency constraints.
- Compatibility requirements.
- Acceptance and validation criteria.

For numerical methods, follow the [implementation checklist](../../../docs/IMPLEMENTATION_CHECKLIST.md) and the [numerical validation standard](../../../docs/NUMERICAL_VALIDATION_STANDARD.md).

A documented contract is sufficient for coordination. Do not introduce incomplete public interfaces solely to enable parallel development.

### 3. Decompose the work

Identify workstreams that can proceed independently, such as:

- Architecture and design analysis.
- Implementation.
- Regression and numerical testing.
- Literature research and source verification.
- Theory documentation.
- API documentation and docstrings.
- Tutorials and examples.
- Benchmarks and performance analysis.
- Specialized review and validation.

Determine which tasks can run in parallel and which require results from earlier tasks.

Research may begin before an API contract is finalized. Tests, examples, and documentation that depend on the API require an agreed contract.

Do not parallelize tasks with unresolved dependencies or overlapping write ownership.

### 4. Assign workstream ownership

For every delegated task, provide:

- A bounded objective and expected outcome.
- Relevant requirements and acceptance criteria.
- The agreed contract, where applicable.
- Applicable project standards and skills.
- Authorized files or directories.
- Dependencies and required inputs.
- Expected deliverables and validation.
- Known constraints and authorization limits.

Assign non-overlapping write ownership.

The lead agent coordinates changes to shared files. Concurrent agents must not modify the same file unless the environment provides explicit coordination and conflict-safe integration.

Preserve unrelated user changes. Do not revert, overwrite, or discard work outside the assigned scope.

### 5. Select execution resources

When supported by the environment, select models, reasoning effort, tools, and execution modes according to:

- Task complexity.
- Required expertise.
- Scientific and numerical risk.
- Context requirements.
- Expected execution and coordination cost.

Honor explicit user selections and environment restrictions.

Do not claim that a particular model, reasoning effort, tool, or independent execution environment was used without confirmation.

If a required or explicitly requested capability is unavailable, report the limitation. Do not silently substitute a different capability when doing so would violate the user's requirements.

Do not modify global settings or create persistent agent configurations without authorization.

### 6. Coordinate execution

During execution:

- Respect workstream dependencies and ownership boundaries.
- Communicate contract changes to every affected workstream.
- Reconcile dependent deliverables when assumptions or interfaces change.
- Identify blocked workstreams and their unresolved prerequisites.
- Continue unaffected independent work when appropriate.
- Stop or replan affected work when a material assumption becomes invalid.

Delegated agents must report changes, validation results, limitations, and unresolved issues.

A successful subagent response is not sufficient evidence that its deliverables are correct or complete.

### 7. Preserve independent evidence

Research, numerical validation, and testing must remain evidence-based.

- Verify and cite scientific sources using the applicable project standards.
- Establish expected numerical results independently of the implementation under test.
- Do not derive reference results from the candidate implementation and present them as independent validation.
- Distinguish shared-context execution from genuinely isolated review.
- Do not claim independent verification unless the required independence was established.

Use the applicable specialized review skills when independent scientific, numerical, architectural, or release review is requested.

### 8. Integrate and verify deliverables

The lead agent must:

- Inspect every delegated result before accepting it.
- Reconcile changes with the agreed contract and task requirements.
- Resolve integration conflicts without discarding unrelated user changes.
- Verify consistency between implementation, tests, documentation, tutorials, and benchmarks.
- Check that all required deliverables are present.
- Run the applicable integrated validation checks.

Validation performed by individual workstreams does not replace validation of the integrated result.

Rerun affected checks after integration changes that invalidate earlier validation evidence.

### 9. Perform final review

Before completing an autonomous implementation or fix, follow the [code-review skill](../code-review/SKILL.md) and perform the required local self-review.

Review the complete task-owned diff, including integrated changes from delegated workstreams.

Delegation and subagent reviews do not replace the lead agent's responsibility for final correctness.

Do not claim independent review when only local self-review or shared-context review was performed.

## Fallback execution

When independent subagents or parallel execution are unavailable:

- Preserve the same task decomposition, contracts, dependencies, and acceptance criteria.
- Execute the workstreams sequentially in dependency order.
- Apply the same integration and validation requirements.
- Report material limitations resulting from the unavailable capabilities.

Sequential execution is a valid implementation strategy but is not equivalent to independent context isolation.

## Failure and recovery

When a workstream fails or cannot be completed:

- Identify the affected deliverables and dependencies.
- Inspect partial results before reusing them.
- Reassign, retry, or complete the affected work locally when appropriate and authorized.
- Revalidate affected integrations.
- Report unresolved failures and incomplete requirements.

Do not silently omit failed workstreams or treat incomplete work as successful.

## Authorization boundaries

Delegation does not expand the authorization granted to the lead agent.

Subagents must operate within the same applicable repository, platform, security, and user authorization boundaries.

Do not delegate an operation as a means of avoiding restrictions that apply to the lead agent.

The lead agent coordinates repository-wide changes and authorized remote operations. Follow the shared repository instructions for commits, pushes, pull requests, merges, and releases.

## Completion report

Report the actual outcome of the task, including:

- Completed and incomplete deliverables.
- Execution strategy and material delegation decisions.
- Actual modified files and integrated changes.
- Relevant contract or scope changes.
- Validation checks performed and their results.
- Skipped or invalidated checks.
- Self-review results.
- Unresolved issues, risks, and limitations.

Report model identifiers, reasoning effort, and isolation status only when confirmed by the environment.

Reconcile the final report with the actual task-owned diff and recorded execution evidence.

Write project reports and artifacts in English according to the shared repository language requirements.

The lead agent retains final responsibility for the integrated result. Delegation does not transfer that responsibility.