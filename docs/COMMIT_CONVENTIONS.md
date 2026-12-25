# Commit conventions

This document defines the required format and style of commit messages in the repository.

## Table Of Contents

- [Language rule](#language-rule)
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
