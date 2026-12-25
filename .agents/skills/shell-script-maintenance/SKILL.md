---
name: shell-script-maintenance
description: 'Use when creating, changing, reviewing, or validating Bash automation scripts in the Axilentra repository.'
---

# Maintain Bash scripts

## Procedure

1. Read the [shell script conventions](../../../docs/CODING_CONVENTIONS_SHELL_SCRIPT.md)
   and inspect existing scripts and Makefile targets before adding automation.
2. Keep the script focused, deterministic, and safe to rerun. Quote
   expansions; validate inputs, dependencies, and files before side effects.
3. Add the required header immediately after the shebang: task, arguments,
   last-edited date, and script version. Follow the documented date and
   versioning rules.
4. Report errors to standard error and exit non-zero. Never disguise command
   failures as successful empty results.
5. Run `bash -n path/to/script.sh` and exercise success, invalid-input, and
   command-failure paths in a controlled environment where practical.
