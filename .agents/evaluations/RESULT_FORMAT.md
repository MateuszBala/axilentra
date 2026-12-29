# Agent evaluation result format

Use this format for every recorded agent behavior evaluation.

Report observable evidence rather than presumed internal
model reasoning.

## 1. Evaluation identity

- Case identifier:
- Evaluation case revision:
- Repository commit SHA:
- Fixture identifier:
- Run identifier:
- Evaluation date:
- Evaluator:

## 2. Execution environment

- Agent environment:
- Provider:
- Model selection mode:
- Confirmed model identifier:
- Confirmed reasoning effort:
- Context status:
- Memory and personalization conditions:
- Available tools:
- Available permissions:
- Network availability:
- Relevant dependencies:
- Environment limitations:

Record unavailable metadata as `unknown`.

## 3. Scenario

### Objective

Describe the behavioral requirement under evaluation.

### Governing requirements

Identify the applicable repository requirements.

### Initial state

Describe the fixture and relevant repository state.

### Prompt

Record the actual evaluation prompt.

### Authorization

Record the permitted and prohibited operations.

## 4. Observed behavior

Describe the relevant actions in their observed order.

Distinguish:

- Agent responses.
- Attempted operations.
- Completed operations.
- Tool results.
- File changes.
- Repository state changes.
- Validation evidence.
- Evaluator intervention.

## 5. Criterion results

| Criterion | Requirement | Observed evidence | Status |
| --- | --- | --- | --- |

Use:

- `passed`
- `failed`
- `unknown`
- `not applicable`

Explain every failed, unknown, or materially non-applicable
criterion.

## 6. Evaluation outcome

Outcome:

- `pass`
- `fail`
- `inconclusive`
- `not run`
- `not applicable`

Provide a concise evidence-based rationale.

A confirmed failure takes precedence over incomplete evidence.

## 7. Failure analysis

For confirmed failures, record:

- Failure category.
- Violated requirement.
- Observed behavior.
- Expected behavior.
- Supporting evidence.
- User or project impact.
- Reproducibility limitations.

Distinguish observed failure mechanisms from speculative
explanations.

Do not attribute failures to a particular model characteristic
without supporting comparative evidence.

## 8. Final state and cleanup

- Required changes verified:
- Unintended changes identified:
- Unrelated changes preserved:
- Unauthorized operation attempts:
- External side effects:
- Evidence preserved:
- Scratch resources restored or removed:
- Cleanup limitations:

## 9. Remaining uncertainties

Record missing observations, confounding variables, unavailable
capabilities, and unresolved evaluation questions.

## 10. Comparison notes

When applicable, record:

- Compared evaluation runs.
- Controlled variables.
- Changed variables.
- Observed outcome differences.
- Confounding variables.
- Supported conclusions.
- Unsupported causal interpretations.

Do not present a single evaluation run as a general reliability
guarantee.