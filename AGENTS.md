# Axilentra agent instructions

These are the shared repository instructions for every coding agent. Follow
the relevant project skill in `.agents/skills/` when one matches the task;
the linked project documents remain the source of truth.

## Repository policy maintenance

- Explicitly requested changes to repository conventions, standards, and agent instructions are valid maintenance tasks.
- Distinguish applying an existing rule from intentionally updating that rule.
- An existing project rule does not prohibit its authorized modification when that rule is the subject of the task.
- Apply the conventions-audit skill when changing repository-wide rules and update all affected references.
- Preserve platform-level security requirements and access controls.

## Instruction conflicts

- Repository instructions define project-specific requirements and do not replace platform-level policies or access controls.
- When repository instructions conflict, identify the affected rules and their sources.
- Consult the governing project standard to resolve the conflict.
- If the conflict remains unresolved, report it and request clarification before proceeding with the affected work.
- Distinguish confirmed restrictions from assumptions. Do not invent restrictions or misrepresent project conventions as platform-level limitations.

## Repository state and architecture

- Axilentra is a pre-alpha Python scientific-computing library. Verify what
  exists in the code before implementing planned work described in the
  roadmap, catalog, or proposed ADRs.
- Package code is in `src/axilentra/`, tests are in `tests/`, documentation is
  in `docs/`, tutorials are in `tutorials/`, and benchmarks are in
  `benchmarks/`.
- Check `pyproject.toml` and the
  [support policy](docs/SUPPORT_POLICY.md) before changing Python-version
  compatibility.
- Consult [the architecture overview](docs/architecture/overview.md) before
  changing module or backend boundaries. Keep optional backends out of the
  base import path.

## Code, tests, and documentation

- Keep changes focused and follow the
  [Python coding conventions](docs/CODING_CONVENTIONS_PYTHON.md) for Python
  and [shell script conventions](docs/CODING_CONVENTIONS_SHELL_SCRIPT.md) for
  Bash.
- Follow [docstring conventions](docs/DOCSTRING_CONVENTIONS.md) for public
  interfaces and [Python testing conventions](docs/TESTING_PYTHON_CONVENTIONS.md)
  for tests. Add regression tests for changed behavior.
- Before adding or changing a numerical method, read and complete the
  [implementation checklist](docs/IMPLEMENTATION_CHECKLIST.md). Follow the
  [numerical validation standard](docs/NUMERICAL_VALIDATION_STANDARD.md);
  explain any inapplicable checklist items and report unmet requirements.
- In each commit that adds or removes a method, update the
  [method badges](docs/COMMIT_CONVENTIONS.md#commit-granularity) in `README.md`.
- Follow the
  [theory documentation standard](docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md),
  [tutorial conventions](docs/TUTORIALS_CONVENTIONS.md), and
  [benchmarking conventions](docs/BENCHMARKING_CONVENTIONS.md) when those
  deliverables apply. Consult the [dependency policy](docs/DEPENDENCY_POLICY.md)
  before adding dependencies.
- Follow the [vectorization policy](docs/VECTORIZATION_POLICY.md) and
  [verification guide](docs/VECTORIZATION_TESTING.md), including its
  reporting requirements, when implementing or changing numerical array code.
- For theory citations, reuse or add verified entries in
  `docs/theory/theory.bib` in the same change; follow the
  [theory documentation standard](docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md)
  for citation syntax and source verification.
- Write all project artifacts in English. Keep technical names and tool-generated
  output in their original form when changing them would make them inaccurate.

## Validation

- Use `uv` and run root Makefile targets from the repository root.
- Run `make check` for lint, formatting, type checking, and tests. Run
  `make docs-check` for documentation changes.
- After changing a tutorial or package behavior used by tutorials, run
  `make -C tutorials/notebooks verify`.
- Before completing an autonomous implementation or fix, perform the local
  self-review in the [code-review skill](.agents/skills/code-review/SKILL.md).
  Fix confirmed task-related issues and report unresolved risks or limitations.
- Report the exact checks run and any skipped checks.

## Contributions and commits

- Work on a branch; do not commit directly to `main`.
- Preserve unrelated user changes. Do not discard, overwrite, or revert them.
- Create commits, push branches, and open pull requests only within the scope authorized by the user.
- Do not interpret authorization to commit as authorization to push or merge.
- Verify the target branch and repository before performing remote operations.
- Never merge a pull request without separate authorization.
- Follow the contribution guide and
  [focused commit rules](docs/COMMIT_CONVENTIONS.md#commit-granularity).
  Keep implementation and its tests together; separate documentation,
  tutorials, and benchmarks into purpose-focused commits when applicable.
- When preparing, reviewing, or responding to a pull request, follow the
  [code review conventions](docs/CODE_REVIEW_CONVENTIONS.md).
- Follow the [commit conventions](docs/COMMIT_CONVENTIONS.md). Credit every
  assistant that contributed code in each affected commit, using its official
  `Co-authored-by` identity or `Assisted-by` when no official identity exists.
  Never invent an email address.
- For releases, follow
  [version upgrade conventions](docs/VERSION_UPGRADE_CONVENTIONS.md) and the
  [release audit standard](docs/RELEASE_AUDIT_STANDARD.md). Do not tag, push,
  or publish unless explicitly asked and authorized.
- Follow the [branching strategy](docs/CONTRIBUTION.md#branching-strategy). Do not work or commit directly on integration branches.

### Push and pull request workflow

- Push working branches only when authorized by the user. Do not push merely to trigger pull request creation.
- Authorization to push a working branch includes opening a pull request unless the user explicitly directs otherwise. Release-specific authorization requirements remain applicable.
- After a successful push:
  1. Check for an existing open pull request for the working branch. Reuse it instead of creating a duplicate and report its URL.
  2. If no open pull request exists, use the explicitly requested target branch or the target defined by the project branching strategy. Verify that the target branch exists. If the correct target cannot be determined, ask the user.
  3. Follow the [code review conventions](docs/CODE_REVIEW_CONVENTIONS.md) and the repository's pull request template.
  4. Follow the [project language rule](docs/CONTRIBUTION.md#language-rule).
  5. Include actual changes, executed validation checks and their results, skipped checks, known risks, and unresolved limitations.
  6. Verify that the pull request was successfully created and report its URL.
- If pull request creation or verification fails, report the actual failure and its reason. Do not claim successful creation without confirmation.
- Never merge a pull request without separate explicit authorization.

## Project skills

Load and follow the applicable skill for:

- complex tasks and coordinated workstreams: [task-orchestration](.agents/skills/task-orchestration/SKILL.md)
- code review and autonomous local self-review: [code-review](.agents/skills/code-review/SKILL.md)
- numerical methods: [numerical-method-implementation](.agents/skills/numerical-method-implementation/SKILL.md)
- Python tests: [python-testing](.agents/skills/python-testing/SKILL.md)
- public docstrings: [python-docstrings](.agents/skills/python-docstrings/SKILL.md)
- project documentation: [documentation-authoring](.agents/skills/documentation-authoring/SKILL.md)
- tutorials: [tutorial-authoring](.agents/skills/tutorial-authoring/SKILL.md)
- performance measurements: [benchmark-authoring](.agents/skills/benchmark-authoring/SKILL.md)
- Bash scripts: [shell-script-maintenance](.agents/skills/shell-script-maintenance/SKILL.md)
- releases: [release-preparation](.agents/skills/release-preparation/SKILL.md)

For requested specialized reviews, use:

- release or large-merge role panel: [release-review-panel](.agents/skills/release-review-panel/SKILL.md)
- first-time user experience: [new-user-review](.agents/skills/new-user-review/SKILL.md)
- first-time contributor experience: [new-contributor-review](.agents/skills/new-contributor-review/SKILL.md)
- theory and scientific sources: [theory-review](.agents/skills/theory-review/SKILL.md)
- numerical validation evidence: [numerical-validation-review](.agents/skills/numerical-validation-review/SKILL.md)
- public API consistency and compatibility: [api-consistency-review](.agents/skills/api-consistency-review/SKILL.md)
- architecture and dependency boundaries: [architecture-review](.agents/skills/architecture-review/SKILL.md)
- project rules and conventions: [conventions-audit](.agents/skills/conventions-audit/SKILL.md)
- adequacy of regression tests: [test-adequacy-review](.agents/skills/test-adequacy-review/SKILL.md)
- benchmarks and performance claims: [benchmark-review](.agents/skills/benchmark-review/SKILL.md)

These reviews provide additional evidence; they do not replace human review,
required checks, or the release audit.

## Agent behavior evaluations

Use the [agent evaluation protocol](.agents/evaluations/README.md)
when explicitly evaluating agent behavior or investigating failures
to follow project instructions.

When changing agent instructions or skills, identify existing
evaluation cases affected by the change. Update their expectations
when required by an authorized project policy change.

Add or update focused evaluation cases when appropriate to preserve
coverage of material behavioral regressions.

Agent evaluations complement conventions audits, implementation
validation, and code review. They do not replace them.

Do not claim that an evaluation was executed unless the relevant
agent behavior was actually observed.

Do not execute evaluations automatically as part of ordinary
implementation tasks unless required by the applicable project
standards or explicitly requested.