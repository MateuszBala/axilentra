# Jupyter Notebook Tutorials

Worked Axilentra examples in Jupyter, with tooling and a template.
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
│   ├── simple/            # tutorial-*.ipynb: basic intuition, little data
│   ├── advanced/          # tutorial-*.ipynb: more data, less obvious interpretation
│   ├── template.ipynb     # starting point for new tutorials
│   └── README.md          # the index of tutorials
├── .gitignore
├── Makefile
└── README.md
```

## Quick Start

Use Python 3.12 or later and [uv](https://docs.astral.sh/uv/). The notebooks need a checkout
of the repository, because the PyPI package does not contain them:

```bash
git clone https://github.com/MateuszBala/axilentra.git
cd axilentra
```

From the repository root:

```bash
cd tutorials/notebooks
make init
.venv/bin/python -c "import axilentra; print(axilentra.__version__)"
```

`make init` creates a separate `.venv` for JupyterLab and Matplotlib and
installs Axilentra in editable mode from the repository
root. PyMC 6.5 needs a NumPy version below 2.6, so this environment uses NumPy
2.5.5, even if a newer version exists. The import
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
| `make verify` | execute `tutorial-*.ipynb` in `notebooks/simple/` and `notebooks/advanced/`, stopping on the first error; save executed copies under `notebooks/.tmp/verify/` |
| `make clean` | remove `.venv`, the checkpoints and everything under `.tmp/` |

Run `make verify` before pushing a worked notebook and after applying review
changes. It uses the notebook environment and does not require `make kernel`.
The template is not a worked notebook and is not run by this command.
Verification does not run in CI.

The target fails if it finds no notebook at all. It also removes existing
`notebooks/.tmp/tutorial-*` output directories before execution.

## The Tutorials

See the [notebook index](notebooks/README.md) for available tutorials.

## Writing A Tutorial

Every tutorial has a simple and an advanced variant. Copy `notebooks/template.ipynb`
to `notebooks/simple/tutorial-NN-<name>.ipynb` and to
`notebooks/advanced/tutorial-NN-<name>-advanced.ipynb`, where `NN` is the next number
in order. The template carries every section a tutorial
needs, in the order they belong in, and the conventions behind them are in
[Tutorial conventions](../../docs/TUTORIALS_CONVENTIONS.md).

Then:

1. write both, in English;
2. add a row for each to the index in `notebooks/README.md`, and a page for both to
   [`docs/tutorials/`](../../docs/tutorials/tutorials.md);
3. run `make verify`;
4. leave the outputs in the notebooks - somebody reading it on GitHub has no
   environment, and a notebook without outputs shows them nothing.
