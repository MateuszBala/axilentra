# Jupyter Notebook Tutorials

Tooling and a template for worked Axilentra examples in Jupyter.
There are no worked notebooks yet.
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
│   ├── tutorial-*.ipynb   # worked notebooks, when available
│   ├── template.ipynb     # starting point for new tutorials
│   └── README.md          # the index of tutorials
├── .gitignore
├── Makefile
└── README.md
```

## Quick Start

Use Python 3.12 or later and [uv](https://docs.astral.sh/uv/).
From the repository root:

```bash
cd tutorials/notebooks
make init
.venv/bin/python -c "import axilentra; print(axilentra.__version__)"
```

`make init` creates a separate `.venv` for JupyterLab and Matplotlib and
installs Axilentra in editable mode from the repository root. The import
check prints the version from that checkout. If your system Python is too
old, see the [installation guide](../../docs/guide/installation.md).

From the same directory, register the kernel and open JupyterLab:

```bash
make kernel
make lab
```

Select **Python (axilentra tutorials)** when opening a notebook.

## Make Targets

| Target | What it does |
| --- | --- |
| `make init` | create `.venv` and install what the notebooks need |
| `make install` | install the requirements again, into an existing `.venv` |
| `make kernel` | register the environment with Jupyter as `axilentra-tutorials` |
| `make lab` | start JupyterLab in `notebooks/` |
| `make verify` | execute `notebooks/tutorial-*.ipynb`, stopping on the first error; save executed copies under `notebooks/.tmp/verify/` |
| `make clean` | remove `.venv`, the checkpoints and everything under `.tmp/` |

Run `make verify` before pushing a worked notebook and after applying review
changes. It uses the notebook environment and does not require `make kernel`.
The template is not a worked notebook and is not run by this command.
Verification does not run in CI.

When no files match `notebooks/tutorial-*.ipynb`, there are no worked notebooks
to verify. Record the check as not run, not as passed. The current target does
not special-case an empty match: if the environment exists, it passes the
literal pattern to `nbconvert`, which cannot execute a notebook from it.
The target also removes existing `notebooks/.tmp/tutorial-*` output directories
before execution.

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
