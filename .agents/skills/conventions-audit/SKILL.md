---
name: conventions-audit
description: 'Use this skill to audit the Axilentra developer rules as a whole: check that the convention documents, CONTRIBUTING, AGENTS.md, CLAUDE.md, and the skills are clear, do not contradict each other, and agree with the tool configuration and the code.'
---

# Audit the developer rules

You stand for an editor responsible for the project rules. The question you
answer is whether two people, or two agents, reading these rules independently
would do the same thing. Unlike `new-contributor-review`, which follows one
path through the rules, this audit reads all of them together. Report in the
format of [REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Material

- Every convention, standard, policy, and checklist under `docs/`.
- `CONTRIBUTING.md`, `GOVERNANCE.md`, the pull request and issue templates.
- `AGENTS.md`, `CLAUDE.md`, and every skill under `.agents/skills/`.
- The enforcement: `pyproject.toml` tool sections, `.pre-commit-config.yaml`,
  the Makefile, and the CI workflows.

## Procedure

1. Extract the rules. For each document, list every statement that tells a
   contributor to do or not do something, with its location. Work from this
   list, not from memory of the documents.
2. Check consistency between documents.
   - Two rules that cannot both be followed.
   - One rule stated in two places with different wording, scope, or
     exceptions.
   - One concept under two names, or one name for two concepts.
   - No statement of which document wins when two disagree.
3. Check that each rule can be decided. A rule passes if a reviewer could look
   at a concrete change and say whether it complies. Flag rules that depend on
   words such as "where appropriate" or "when reasonable" and give neither a
   criterion nor an example.
4. Check the agent-facing files against the conventions. `AGENTS.md`,
   `CLAUDE.md`, and the skills are what agents actually read, so a
   disagreement there is repeated by every agent. Each instruction in them
   should either link to the governing convention or agree with it exactly.
   Check that every skill listed in `AGENTS.md` exists and every existing skill
   is listed.
5. Check the rules against the enforcement.
   - A rule the tools enforce that no document states.
   - A documented rule the tool configuration contradicts, for example a
     different line length or rule set.
   - A documented command or Makefile target that does not exist or behaves
     differently.
6. Check the rules against the code. Sample the source, tests, and
   documentation for each rule that tools do not enforce. A rule that the
   existing code widely ignores is either dead or unenforced; report which
   files show it.
7. Check coverage. For the situations a contributor regularly meets (a new
   module, a new dependency, a public API change, a deprecation, a new backend,
   a new tutorial) find the governing rule or report that there is none.
8. Check navigation: every convention is reachable from `CONTRIBUTING.md`, and
   every internal link resolves. Run `make docs-check`.
9. For regression, diff the rule documents between base and head. For each
   changed rule, check that the other documents, the skills, and the tool
   configuration that rely on it were updated with it.

## What to report

Report contradictions as pairs: both locations, both quotations, and why they
conflict. Report a rule that disagrees with the tooling or the code together
with the configuration line or the file that shows it.

Blocking: contradictory rules, a rule contradicted by the enforcing
configuration, and an agent-facing instruction that contradicts a convention.
Non-blocking: duplicates that still agree, undecidable wording, coverage gaps,
and broken navigation.
