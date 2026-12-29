---
name: conventions-audit
description: 'Use this skill to audit the Axilentra developer rules: verify consistency, authority, clarity, coverage, executability, and enforcement across project standards, contributor documentation, agent instructions, skills, tooling, and implementation, for one rule change or for the whole system.'
---

# Audit the developer rules

You stand for an editor responsible for the project rules. The question is
whether two people or agents, working under the same rules and circumstances,
would reach the same decision. Follow
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Modes

- **Targeted:** for a change to particular rules. Cover the changed rules and
  everything that depends on them: steps 1 to 5 for those rules, then step 9.
- **Full:** for a release, a panel, or an explicit request. Cover all material
  and all steps.

State the mode in the report. A targeted audit does not support a claim that the
whole rule system is consistent.

## Material

Discover the files; do not assume this list is complete.

- **Standards:** conventions, policies, and checklists under `docs/`,
  `CONTRIBUTING.md`, `GOVERNANCE.md`, `CODE_OF_CONDUCT.md`, PR and issue
  templates.
- **Agent instructions:** `AGENTS.md`, `CLAUDE.md`,
  `.github/copilot-instructions.md`, scoped or nested instruction files, every
  skill, and `.agents/evaluations/`.
- **Enforcement:** `pyproject.toml`, `.pre-commit-config.yaml`, the Makefile, CI
  workflows, and validation scripts.

## Procedure

1. **Extract the rules** with location, scope, conditions, exceptions, and
   whether each is mandatory, recommended, or an example. Work from this list,
   not from memory.
2. **Check consistency and authority.** Look for rules that cannot both be
   followed, one rule stated with different scope or force, one term with two
   meanings, and disagreements with no stated governing source. A scoped or
   provider-specific rule is not a contradiction just because it differs. Do not
   infer precedence from file order, name, or date.
3. **Check decidability.** Could a reviewer look at a concrete change and say
   whether it complies? Wording that allows judgment is fine when the purpose or
   criteria are clear.
4. **Check agent instructions.** Each should link to the governing rule or agree
   with it exactly. Every skill named in `AGENTS.md` must exist, and every
   skill must be registered there with correct metadata. Check that skills do
   not overlap with incompatible procedures.
5. **Check executability and honesty.**
   - Mandatory steps can run in the intended environments, or a fallback states
     what is lost and how to report it.
   - Unavailable verification cannot become a pass, and sequential work cannot
     be presented as independent review.
   - Rules can be changed when the user authorizes it, but a proposed rule is
     not applied as if it were already accepted.
   - Reviews stay read-only, and preparing, publishing, and merging keep their
     separate authorization.
6. **Check enforcement.** Find rules that tools enforce but no document states,
   documented rules the configuration contradicts, and documented commands or
   targets that do not exist or behave differently. Confirm that configured
   checks are actually invoked. Not every rule needs automation.
7. **Check against the code.** Sample source, tests, and documentation for rules
   that tools do not enforce, and record the sample. Widespread violation does
   not cancel a rule; report the decision that is needed.
8. **Check coverage and navigation.** Look for recurring tasks without a
   governing rule: a new module, dependency, public API change, deprecation,
   method, backend, tutorial, rule change, or release. Contributor rules must be
   reachable from `CONTRIBUTING.md`, and links must resolve in the reviewed
   revision. Run `make docs-check`.
9. **Check changes.** Compare rules by meaning between base and head, including
   moved and removed ones. For each changed rule, check the dependent documents,
   skills, tool configuration, and evaluation cases. An outdated evaluation case
   is not an agent regression, and reading a case does not verify behavior.

## What to report

**Blocking:** contradictory mandatory rules; an agent instruction or tool
configuration that contradicts a governing standard; an enforced rule that is
documented nowhere; undefined authority that prevents a required decision; a
mandatory procedure that cannot be executed and has no fallback; an instruction
that permits misleading verification claims or exceeds authorization; a rule
change that leaves dependents inconsistent.

**Non-blocking:** duplicates that still agree, unclear wording, coverage gaps,
and weak navigation.

Add these tables:

| Rule | Location | Scope | Type | Governing source | Status |
| --- | --- | --- | --- | --- | --- |

| Changed rule | Dependent material | Required update | Status |
| --- | --- | --- | --- |

In a full audit, include only material rules in the first table. Describe the
decision that is needed; do not write the new rule.
