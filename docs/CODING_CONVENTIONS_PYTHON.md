# Python coding conventions

This document defines the Python code standard that applies in the project.

## Table Of Contents

- [Language](#language)
- [General rules](#general-rules)
- [Formatting](#formatting)
- [Imports](#imports)
- [Naming](#naming)
- [Typing](#typing)
- [Docstrings and comments](#docstrings-and-comments)
- [Good practices](#good-practices)

## Language

- Write comments, docstrings and messages in English.
- Keep names imposed by APIs, libraries and protocols in their original form.

## General rules

- Keep the style consistent within a file and a module.
- Make minimal changes, without side refactorings.
- Remove unused code and imports.
- Reuse the functions of [`axilentra.array_tools`](api/array_tools.md) to check and
  convert numerical input. Put a new helper that other methods can use there, not in
  the module of one method. Every function in that module is public, has a name
  without a leading underscore, a description in the API reference, and its own tests.

## Formatting

- Indentation: 4 spaces.
- Do not mix tabs and spaces.
- Maximum line length: 100 characters.

## Imports

Import order:
1. standard library,
2. external libraries,
3. local modules.

## Naming

- Modules, functions and variables: snake_case.
- Classes: PascalCase.
- Constants: UPPER_CASE.

## Typing

- Add type annotations to public functions.
- Create readable aliases for complex types.
- Prefer explicitness over brevity.

## Docstrings and comments

- Follow the [docstring conventions](DOCSTRING_CONVENTIONS.md) for public and
  private functions and methods, including their parameters.
- Comments should explain intent, not repeat the code.
- Update comments together with changes in logic.

## Good practices

- Avoid global state unless it is necessary.
- Validate input data and handle errors predictably.
- For behavioral changes, add or update tests.
- For numerical array code, follow the [vectorization policy](VECTORIZATION_POLICY.md).
