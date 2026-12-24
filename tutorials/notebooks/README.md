# Jupyter Notebook Tutorials

Worked examples of what `axilentra` does, written as Jupyter notebooks.
For command-line examples, see the [Python script tutorials](../scripts/README.md).

They are documentation meant to be read by a person,
and the last check that a feature works: a tutorial that stops running is a bug
report.

## Table Of Contents

- [What Is Here](#what-is-here)
- [Quick Start](#quick-start)
- [Make Targets](#make-targets)
- [The Tutorials](#the-tutorials)
- [Writing A Tutorial](#writing-a-tutorial)

## What Is Here

```text
notebooks/
├── notebooks/
│   ├── .tmp/              # what a notebook writes; not carried in the repository
│   ├── tools/             # helpers the notebooks import instead of repeating
│   ├── <section>/         # notebooks with examples from specific package section
│   ├── template.ipynb     # starting point for new tutorials
│   └── README.md          # the index of tutorials
├── .gitignore
├── Makefile
└── README.md
```

## Quick Start

From this directory:

```bash
make init      # an environment of its own, with this package installed from the repository
make kernel    # register that environment with Jupyter
make lab       # open JupyterLab in notebooks/
```

`make init` needs [uv](https://github.com/astral-sh/uv), which this repository
already builds on. The environment is separate from the one at the root of the
repository, because notebooks pull in JupyterLab and matplotlib and the package
itself pulls in neither.

The package is installed from the working tree, not from PyPI, so a notebook
run after a change to `src/` sees that change. This is what makes a tutorial a
test of the package rather than a description of it.

## Make Targets

| Target | What it does |
| --- | --- |
| `make init` | create `.venv` and install what the notebooks need |
| `make install` | install the requirements again, into an existing `.venv` |
| `make kernel` | register the environment with Jupyter as `axilentra-tutorials` |
| `make lab` | start JupyterLab in `notebooks/` |
| `make verify` | run every tutorial start to finish, each from an empty output directory, and fail on the first error |
| `make clean` | remove `.venv`, the checkpoints and everything under `.tmp/` |

`make verify` is the author's job before pushing, and again after every change
made in answer to a review. It runs the notebooks with the kernel of `.venv`
itself, so it needs no `make kernel` and always checks the code of this clone. It does not run in CI: executing a notebook needs
data that CI does not have, and a green build that skipped the notebooks would
say more than it knows.

## The Tutorials

See the [notebook index](notebooks/README.md) for available tutorials.

## Writing A Tutorial

Copy `notebooks/template.ipynb` to `notebooks/tutorial-NN-<name>.ipynb`, where
`NN` is the next number in order. The template carries every section a tutorial
needs, in the order they belong in, and the conventions behind them are in
[Tutorial conventions](../../docs/TUTORIALS_CONVENTIONS.md).

Then:

1. write it, in English;
2. add a row to the index in `notebooks/README.md`;
3. run `make verify`;
4. leave the outputs in the notebook - somebody reading it on GitHub has no
   environment, and a notebook without outputs shows them nothing.
