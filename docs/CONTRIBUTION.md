# Contribution guidelines

This document describes how to introduce changes to the project.

## Table Of Contents

- [Language rule](#language-rule)
- [Environment setup](#environment-setup)
- [Branching strategy](#branching-strategy)
- [Rules for working on a change](#rules-for-working-on-a-change)
- [Using LLMs to implement code](#using-llms-to-implement-code)
- [Reporting an issue](#reporting-an-issue)
- [Submitting a PR](#submitting-a-pr)
- [Code review](#code-review)
- [Pre-merge checklist](#pre-merge-checklist)

## Language rule

Write commit messages in English, following the [commit conventions](COMMIT_CONVENTIONS.md).

Use Polish for:
- pull request titles and descriptions,
- descriptions of the tests performed and validation notes in pull requests.

Exception:
- technical names and elements imposed by tools may remain in their original form.

## Environment setup

1. Clone the repository.
2. Read the documents in the docs directory.
3. Verify that the local build and test tools work.

## Branching strategy

1. Do not work directly on the main branch.
2. Create a separate working branch for each change.
3. Keep pull requests small and readable.

## Rules for working on a change

1. Make minimal, targeted modifications.
2. Do not mix in refactoring unrelated to the task.
3. Update the documentation when behavior, an interface or a data format changes.
4. Add or update tests if the change affects the program logic.
5. Follow the [dependency policy](DEPENDENCY_POLICY.md) when adding or changing dependencies.
6. Follow the [benchmarking conventions](BENCHMARKING_CONVENTIONS.md) when making performance claims.

For a new or changed numerical method, use the
[new implementation checklist](IMPLEMENTATION_CHECKLIST.md) before submitting
the pull request.

Break the work into [focused commits](COMMIT_CONVENTIONS.md#commit-granularity).
Keep code and its tests together, and commit documentation, tutorials, and
benchmarks separately when they apply.

## Using LLMs to implement code

If you use a large language model (LLM) to write or modify code, instruct
each assistant that contributed code to add its own attribution trailer to
every commit containing its work. If the assistant cannot create the commit,
ask it for the trailer and add it yourself. Check that the trailers are
present before submitting a pull request.

Follow the [LLM attribution format](COMMIT_CONVENTIONS.md#llm-attribution).
You remain responsible for reviewing and testing the code you commit.

## Reporting an issue

Choose the appropriate [issue template](https://github.com/MateuszBala/axilentra/issues/new/choose).
For numerical bugs or performance regressions, include a small reproducible example
and the versions and backend used. Report security vulnerabilities
[privately](https://github.com/MateuszBala/axilentra/security/advisories/new),
not in a public issue.

## Submitting a PR

A PR submission should include:
- a short description of the purpose of the change,
- a list of the most important modifications,
- information about the validation performed,
- known limitations or risks.

## Code review

1. Respond to review comments substantively and specifically.
2. When something is unclear, add technical context.
3. Record post-review fixes in small, readable commits.

## Pre-merge checklist

- the code builds correctly,
- the required tests pass,
- the documentation is up to date,
- commits are focused, and their messages follow the [commit conventions](COMMIT_CONVENTIONS.md), including required LLM attribution,
- the change does not contain accidental temporary files.
