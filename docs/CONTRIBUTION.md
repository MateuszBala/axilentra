# Contribution guidelines

This document describes how to introduce changes to the project.

## Table Of Contents

- [Language rule](#language-rule)
- [Environment setup](#environment-setup)
- [Branching strategy](#branching-strategy)
  - [Pull request targets](#pull-request-targets)
  - [Branch protection](#branch-protection)
- [Rules for working on a change](#rules-for-working-on-a-change)
- [Using LLMs to implement code](#using-llms-to-implement-code)
- [Reporting an issue](#reporting-an-issue)
- [Submitting a PR](#submitting-a-pr)
- [Code review](#code-review)
- [Pre-merge checklist](#pre-merge-checklist)

## Language rule

English is the required language for all project artifacts. This includes
source code comments, docstrings, tests and test reports, documentation,
tutorials, benchmarks, issue and pull request titles and descriptions, review
comments, commit messages, and validation notes. Follow the
[commit conventions](COMMIT_CONVENTIONS.md) for commit messages.

Keep technical names and tool-generated output in their original form when
changing them would make them inaccurate; write any surrounding explanation
in English.

Conversational responses to users may follow the user's preferred language. This does not change the English-language requirement for project artifacts.

## Environment setup

1. Clone the repository.
2. Read the documents in the docs directory.
3. Verify that the local build and test tools work.

## Branching strategy

- Do not work or commit directly on integration branches (`main` and `develop`).
- Create a dedicated working branch from the appropriate base branch for each change.
- Integrate changes into integration branches through pull requests.
- Follow the applicable branch protection, review, validation, and authorization requirements.

The release-specific metadata commit and post-release branch synchronization procedures are exceptions to the ordinary contribution branching strategy. 
Follow the [version upgrade conventions](VERSION_UPGRADE_CONVENTIONS.md) and their authorization requirements.

These exceptions do not authorize ordinary implementation changes directly on integration branches.

### Pull request targets

- Target `develop` for ordinary feature, bug-fix, documentation, testing, and maintenance changes.
- Target `main` for release integration and explicitly authorized hotfixes.
- After a hotfix is merged into `main`, merge `main` back into `develop` through a pull request. When the hotfix is published as a release, the [post-release synchronization](VERSION_UPGRADE_CONVENTIONS.md#9-synchronize-develop-with-main) covers this step.
- Use another target branch only when explicitly requested or required by the applicable project workflow.
- Verify that the target branch exists before opening a pull request.
- Do not silently substitute another target branch when the intended branch is unavailable.

### Branch protection

External contributors propose changes from a fork through a pull request to `develop`. Pull requests to `main` are reserved for the maintainer.

GitHub rules protect both integration branches:

- Only repository administrators can update `main`, including by merging a pull request.
- Changes to `develop` require a pull request, passing CI checks, and resolved review conversations.
- Nobody can delete or force-push either branch.
- CI for a pull request from an external contributor starts after the maintainer approves the run.

Administrators can bypass the pull request and CI requirements. Use this only for the release procedures named above, or to merge into `main` after confirming that the required checks have passed. A bypass does not replace the [review requirements](CODE_REVIEW_CONVENTIONS.md#completing-the-review).

When you rename, add, or remove a CI job, ask an administrator to update the required checks in the repository rules.

## Rules for working on a change

1. Make minimal, targeted modifications.
2. Do not mix in refactoring unrelated to the task.
3. Follow the [Python coding conventions](CODING_CONVENTIONS_PYTHON.md) for
   Python changes and the
   [shell script coding conventions](CODING_CONVENTIONS_SHELL_SCRIPT.md) for
   Bash scripts.
4. Follow the [docstring conventions](DOCSTRING_CONVENTIONS.md) for public
   interfaces.
5. Follow the [Python testing conventions](TESTING_PYTHON_CONVENTIONS.md) and
   add or update tests when program logic changes.
6. Update the documentation when behavior, an interface or a data format changes.
   Use the [theory documentation standard](AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md)
   for theory documents. Reuse or add verified entries in
   `docs/theory/theory.bib` whenever adding theory citations.
7. Follow the [numerical validation standard](NUMERICAL_VALIDATION_STANDARD.md)
   when implementing or changing a numerical method.
8. Follow the [tutorial conventions](TUTORIALS_CONVENTIONS.md) when adding or
   updating tutorials.
9. Follow the [dependency policy](DEPENDENCY_POLICY.md) when adding or changing dependencies.
10. Follow the [benchmarking conventions](BENCHMARKING_CONVENTIONS.md) when making performance claims.

For a new or changed numerical method, use the
[new implementation checklist](IMPLEMENTATION_CHECKLIST.md) before submitting
the pull request.

For releases, follow the [version upgrade conventions](VERSION_UPGRADE_CONVENTIONS.md).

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

Follow the [code review conventions](CODE_REVIEW_CONVENTIONS.md)
when preparing or reviewing a pull request.

1. Respond to review comments substantively and specifically.
2. When something is unclear, add technical context.
3. Record post-review fixes in small, readable commits.

## Pre-merge checklist

- the code builds correctly,
- the required tests pass,
- the documentation is up to date,
- commits are focused, and their messages follow the [commit conventions](COMMIT_CONVENTIONS.md), including required LLM attribution,
- the change does not contain accidental temporary files.
