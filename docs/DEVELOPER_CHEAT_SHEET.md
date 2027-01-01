# Developer Cheat Sheet

A collection of quick references to help contributors save time when working on the project.

## Table Of Contents

- [Install pyenv](#install-pyenv)
- [Install a specific Python version](#install-a-specific-python-version)
- [Use that Python for Axilentra](#use-that-python-for-axilentra)
- [Makefile commands](#makefile-commands)
- [Export review threads](#export-review-threads)

## Install pyenv

On Linux or macOS, you can install [pyenv](https://github.com/pyenv/pyenv) in
your home directory without administrator privileges. If `pyenv --version`
already works, skip this step.

```bash
export PYENV_ROOT="$HOME/.pyenv"
git clone https://github.com/pyenv/pyenv.git "$PYENV_ROOT"
export PATH="$PYENV_ROOT/bin:$PATH"
pyenv --version
```

The two `export` lines apply to the current shell. To keep them across
sessions or make plain `python` follow pyenv's version selection, see the
[shell setup instructions](https://github.com/pyenv/pyenv#b-set-up-your-shell-environment-for-pyenv).
The commands below use `pyenv exec` and an explicit interpreter path, so
they do not require shell shims.

## Install a specific Python version

pyenv normally builds CPython from source. Set up a C compiler, `make`, and
the required development libraries for your platform using the
[Python build dependency guide](https://github.com/pyenv/pyenv#d-install-python-build-dependencies).
On a managed system, use the site-provided toolchain or ask the administrator
rather than trying to install system packages.

```bash
pyenv install --list
pyenv install 3.13.12
```

`3.13.12` is an example of an exact version. Use the patch release you need
to reproduce an environment, or a current patch release in one of the
minor series tested by Axilentra (3.12, 3.13, or 3.14).

## Use that Python for Axilentra

From the repository root, select the installed version for this checkout
and pass its executable to `uv`:

```bash
pyenv local 3.13.12
pyenv version
pyenv exec python --version
uv sync --python "$(pyenv which python)"
uv run python --version
make check
```

`pyenv local` writes `.python-version` in the checkout without changing the
system Python. Keep a personal version pin out of commits. If `pyenv version`
reports a `PYENV_VERSION` override, run `unset PYENV_VERSION` in that shell
and check again. `uv sync` creates or updates `.venv` with the selected
interpreter and installs the project and its development dependencies.
Both Python version checks should print the version you selected.

For installation without the development dependencies, especially on an HPC
system, see [Choosing Python on a computing cluster](guide/installation.md#choosing-python-on-a-computing-cluster).

## Makefile commands

Run these targets from the repository root. The development and documentation
targets use `uv` to run tools in the project's local environment.

### Set up the environment

| Command | What it does |
| --- | --- |
| `make init` | Runs `uv sync` to create or update `.venv` and install the project and its development dependencies. |
| `make install` | Runs `make init`, then prints how to use the environment. |
| `make install-user` | Installs the checkout in editable mode into the user site-packages for `python3`, outside `.venv`. Prefer `make init` for an isolated environment. |

### Validate changes and build the docs

| Command | What it does |
| --- | --- |
| `make test` | Runs the standard test suite with pytest, excluding release-procedure tests. |
| `make test-release` | Runs release-procedure tests explicitly when preparing a release. |
| `make test-minimum` | Tests the backends with the oldest supported versions of their dependencies, without changing `.venv`. It leaves out PyMC. |
| `make test-pymc` | Tests the methods that use PyMC in a temporary environment, because PyMC needs an older NumPy than the other tests use. It takes two to three minutes and leaves out the tests marked as slow. To add them, use `make test-pymc PYMC_TEST_OPTIONS=`. |
| `make test-pymc-minimum` | Runs the same tests with the oldest supported version of PyMC. |
| `make check-distribution ARTIFACT=wheel` | Builds the package, installs it in a temporary environment, and verifies that every registered backend loads. Use `ARTIFACT=sdist` for the source distribution. |
| `make lint` | Runs Ruff's lint checks without changing files. |
| `make format` | Reformats files in place with Ruff. |
| `make typecheck` | Runs mypy on `src/`. |
| `make check` | Runs lint, checks formatting without rewriting files, runs mypy, and runs standard tests. Use this before submitting a pull request. |
| `make docs` | Builds the Sphinx HTML documentation. Open `docs/_build/html/index.html` to preview it. |
| `make docs-check` | Builds the same HTML but treats Sphinx warnings as errors. Use this to validate documentation changes. |

### Work on a separate branch

```bash
make worktree BRANCH_NAME=feature/my-change
make switch-to-worktree BRANCH_NAME=feature/my-change
```

`make worktree` creates a separate checkout under `worktrees/` by default.
It uses the named local branch if it exists; otherwise, it creates the branch
from the local `develop` branch, which must already exist.
`make switch-to-worktree` opens an interactive shell in an existing worktree
and locks it for that session. Run `exit` to leave the shell and release the
lock.

## Export review threads

From the repository root, run `bash .github/get_review.sh` to save unresolved
review threads for the current branch's first open pull request under
`.tmp/code-reviews/`. The report includes all retrieved comments, including
replies, and follows pagination for both threads and comments. The helper
requires `gh`, authenticated with access to the repository, and `jq`; API
failures stop the export rather than reporting an empty review.
