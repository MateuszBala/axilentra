# Developer Cheat Sheet

A collection of quick references to help contributors save time when working on the project.

## Table Of Contents

- [Install pyenv](#install-pyenv)
- [Install a specific Python version](#install-a-specific-python-version)
- [Use that Python for Axilentra](#use-that-python-for-axilentra)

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
