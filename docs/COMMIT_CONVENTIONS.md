# Commit conventions

This document defines how to organize commits and write their messages.

## Table Of Contents

- [Language rule](#language-rule)
- [Commit granularity](#commit-granularity)
- [Basic format](#basic-format)
- [Allowed types](#allowed-types)
- [Subject rules](#subject-rules)
- [Scope rules](#scope-rules)
- [Extended body (optional)](#extended-body-optional)
- [LLM attribution](#llm-attribution)
- [Examples](#examples)

## Language rule

Write commit messages in English, including the subject and any body text.

Exception:
- technical names, abbreviations and symbols imposed by tools or standards may remain in their original form.

## Commit granularity

Split implementations, fixes, and other changes into focused commits. Each
commit must have one purpose and include only the files needed for it. A
commit may span multiple files when they must change together. Keep each
commit buildable and passing the checks relevant to that step. Do not create
a commit per file if that would split a single working change.

A commit that adds or removes a method also updates the two method badges at the
top of `README.md`, in the same commit:

- **methods:** the number of implemented methods in the
  [delivery status](CATALOG_STATUS.md#delivery-status). Aliases do not count.
- **progress:** the implemented methods as a share of the implemented and
  deferred entries, in percent with one decimal place.

A test compares both badges with the catalog and names the expected values.

For a new implementation, use this sequence:

1. **Code and tests:** commit the implementation and its unit, reference, or
   regression tests together so the behavior can be verified at that commit.
2. **Documentation:** add or update the API reference, theory, and release
   notes as applicable. Keep docstrings with the code they describe.
3. **Tutorial:** add or update the runnable tutorial and its index when
   required.
4. **Benchmark:** add or update ASV benchmarks when required by the
   [benchmarking conventions](BENCHMARKING_CONVENTIONS.md).

Skip steps that do not apply. A small fix with its regression test can be
one commit. Keep all required follow-up commits in the same PR: separating
them does not make an implementation complete or ready for release sooner.

## Basic format

Commit format:

<type>: <subject>

Format with a scope:

<type>(<scope>): <subject>

## Allowed types

- feat: new functionality
- fix: bug fix
- docs: documentation-only changes
- test: adding or modifying tests
- refactor: restructuring code without changing behavior
- style: formatting and style changes
- perf: performance improvement
- ci: CI/CD changes
- config: configuration changes
- chore: maintenance tasks
- build: changes to the build system or dependencies
- revert: reverting an earlier commit

## Subject rules

- Use the imperative mood.
- Start with a lowercase letter.
- Do not end with a period.
- Write concisely and unambiguously.
- Recommended subject length: up to 110 characters.

## Scope rules

- Add a scope when the change concerns a single component or directory.
- The scope should be short and stable, for example tools/measure, docs, simulations.
- Omit the scope when the change spans multiple areas.

## Extended body (optional)

When the subject is not enough, add a description in the following lines and explain:
- why the change was needed,
- what the side effects are,
- what the limitations are,
- which tests were run.

## LLM attribution

Commits containing code written or modified with an LLM must credit each
assistant that contributed to that commit. Put one trailer per assistant at
the end of the commit message, separated from the subject or body by a blank
line.

Use `Co-authored-by: Name <email>` when the assistant has an official Git
attribution identity. For example:

```text
Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>
```

If the assistant has no official Git identity, use `Assisted-by: <tool or model name>`
instead. Do not invent an email address. These trailers belong in the commit
message, not in the source file or only in the pull request description.

## Examples

- feat(simulations): add a disk-backed source option
- fix(tools/events-extractor): fix CSV header parsing
- docs: standardize the description of testing conventions
- test(measure): add edge cases for empty input
- chore: update the dependency version
