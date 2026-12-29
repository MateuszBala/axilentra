# Claude Code instructions for Axilentra

Follow the shared, model-independent repository instructions in `AGENTS.md`.
Load and follow the applicable project skill from `.agents/skills/` for
specialized workflows.

## Delegation to subagents

For substantial tasks involving multiple workstreams, follow the shared
[task-orchestration skill](.agents/skills/task-orchestration/SKILL.md).

Use Claude Code's subagent and parallel execution capabilities when appropriate
and available. Apply the shared orchestration procedure regardless of whether
work is executed by subagents or sequentially by the lead agent.

### Model and effort selection

Select a subagent model and reasoning effort appropriate to the task's
complexity, risk, and cost when the active Claude Code version and provider
support them. The lead and subagents may use different models. Honor explicit
user choices and environment restrictions; do not claim a particular model or
effort was used without confirmation.

Claude Code supports `model` and `effort` in custom subagent YAML frontmatter,
for example:

```yaml
---
name: theory-researcher
description: Research and verify sources for an Axilentra theory page.
model: sonnet
effort: high
---
```

These are configuration fields, not guarantees that each invocation exposes
per-call controls. Available models and effort levels depend on the version,
provider, and model; `CLAUDE_CODE_EFFORT_LEVEL` can override a subagent's
`effort`. Do not change global settings or add permanent agent definitions
solely to force a selection without user authorization. If independent
selection is unavailable and the user requested a specific model or effort,
report the limitation and ask before using a different setting. Otherwise use
the permitted default. See the official
[Claude Code subagent documentation](https://code.claude.com/docs/en/sub-agents).

## Claude attribution

When Claude contributes code to a commit, use Claude's official Git
attribution identity if available. Otherwise append `Assisted-by: Claude`.
Use a Copilot trailer only to credit an actual Copilot contribution.
See the [commit conventions](docs/COMMIT_CONVENTIONS.md#llm-attribution).
