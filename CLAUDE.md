# Claude Code instructions for Axilentra

Follow the shared, model-independent repository instructions in `AGENTS.md`.
Load and follow the applicable project skill from `.agents/skills/` for
specialized workflows.

## Delegation to subagents

For substantial work with separable parts, actively consider delegating
independent tasks in parallel. Keep small or tightly coupled tasks in the main
thread when delegation would add more coordination than value.

1. Before delegating implementation work that introduces or changes an API,
   the lead establishes and communicates its contract: module and public
   name, function signature and argument meanings, return values, expected
   behavior, errors, and relevant shapes, dtypes, and assumptions. Follow the
   [implementation checklist](docs/IMPLEMENTATION_CHECKLIST.md) for numerical
   methods. A written contract is sufficient; do not add a nonfunctional
   public stub solely to enable parallel work.
2. Delegate tasks that can proceed independently, for example implementation,
   tests, literature research, theory documentation, tutorials, and other
   documentation. Research may start before the interface is final; writing
   examples and tests against an API requires an agreed contract. Research
   sources must be verified and cited, and expected numerical results must be
   independent of the implementation under test.
3. Give each subagent a bounded objective, the contract and relevant project
   conventions, its owned files, dependencies on other work, and expected
   output and validation. Assign non-overlapping write ownership; coordinate
   shared files through the lead. Do not have two agents edit the same file
   concurrently. Preserve existing user changes.
4. A draft can proceed against the agreed contract, but execution and final
   integration depend on the actual implementation and required data or
   sources. Notify affected agents if the contract changes, and reconcile
   their work before declaring completion.
5. The lead collects and reviews every result, verifies that the combined
   implementation, tests, documentation, and examples agree, and runs the
   applicable integrated checks. Perform the local self-review in the
   [code-review skill](.agents/skills/code-review/SKILL.md). Report unfinished
   work, failures, and skipped checks; delegation does not transfer final
   responsibility.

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
