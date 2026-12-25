# Shell Script Conventions

These conventions apply to Bash scripts that automate development, release,
repository maintenance, or tutorial tasks in Axilentra.

## When to Use a Shell Script

Use a shell script when the task coordinates command-line tools or performs
straightforward environment and repository automation. Prefer Python for
substantial data processing, complex logic, or behavior that needs portable
unit tests.

Keep scripts focused on one task. Before adding one, check whether an existing
Makefile target, CI workflow, or script already provides the needed behavior.
Document any required external tools and permissions.

## Script Structure and Safety

- Use Bash explicitly with `#!/usr/bin/env bash` and `set -euo pipefail`.
- Immediately after the shebang, add a short comment header with these fields
  in this order: the task the script performs, its arguments (or `None`), the
  last-edited date, and the script version.
- Write dates as `YYYY-MM-DD`. Version the script independently of the
  package, starting at `1.0.0`; increment the patch for fixes, the minor
  version for backward-compatible behavior or interface additions, and the
  major version for incompatible changes. Update the date whenever the script
  is edited.
- Keep control flow straightforward and deterministic; avoid hidden
  dependencies on the caller's current directory or shell state.
- Quote variable expansions and command substitutions unless word splitting or
  glob expansion is explicitly intended.
- Validate arguments, required files, and required commands before changing
  files or invoking actions with external effects.
- Report errors to standard error and exit non-zero. Do not turn command
  failures into success-shaped fallbacks, such as reporting that no pull
  request exists when the GitHub CLI failed.
- Prefer explicit, narrow file updates. Avoid destructive operations and
  changes outside the paths the script is responsible for.
- Keep scripts safe to rerun when practical. Make side effects and any
  irreversible actions clear to the caller.
- Resolve paths relative to the script when the script must work from any
  current directory; use `BASH_SOURCE[0]` rather than assuming where it was
  invoked from.
- Do not use `eval` to construct or execute commands. Pass arguments as
  separate quoted values.

## Usage and Comments

Add a short usage message when a script takes arguments or has meaningful
prerequisites. Use the header to state the script's task and arguments;
document non-obvious behavior where a future maintainer would otherwise have
to infer it from the implementation. Keep comments concise and avoid
narrating obvious commands.

For example:

```bash
#!/usr/bin/env bash
# Task: Process an input file and write the result to an output file.
# Arguments: <input_file> <output_file>
# Last edited: 2026-12-25
# Script version: 1.0.0

set -euo pipefail

usage() {
  echo "Usage: $0 <input> <output>" >&2
}

if [[ $# -ne 2 ]]; then
  usage
  exit 2
fi

input_file="$1"
output_file="$2"

if [[ ! -f "$input_file" ]]; then
  echo "Error: input file not found: $input_file" >&2
  exit 1
fi

printf 'Processing %s -> %s\n' "$input_file" "$output_file"
```

## Validation

Before committing a shell script:

- Run `bash -n path/to/script.sh` to check its syntax.
- Exercise the relevant behavior, including invalid input and command
  failures, using temporary files or a controlled test environment where
  practical.
- Review the script's file operations and external commands to confirm that
  validation happens before side effects and failures remain visible.

When a change affects a documented workflow, update that workflow's
documentation as well.
