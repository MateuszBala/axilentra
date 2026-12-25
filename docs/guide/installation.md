# Installation

Axilentra is not currently published on PyPI. Install it from a source
checkout to try the pre-alpha package.

## Requirements

- Python 3.12 or newer. Continuous integration tests Python 3.12, 3.13, and
  3.14 on Ubuntu; other platforms are not currently covered by that matrix.
- Git to clone the source; [uv](https://docs.astral.sh/uv/) or pip to install
  it into an isolated Python environment.

The package has no runtime dependencies at this stage. The `docs` extra
installs tools for building the documentation, not numerical backends.

## Install from source

Clone the repository if you do not already have a checkout:

```bash
git clone https://github.com/MateuszBala/axilentra.git
cd axilentra
```

### With uv

From the repository root, create a project environment without the development
dependencies and verify the import:

```bash
uv sync --no-dev
uv run --no-dev python -c "import axilentra; print(axilentra.__version__)"
```

For development, run `uv sync` without `--no-dev`. To build the documentation
as well, run `uv sync --extra docs`.

### With pip

From the repository root, create a virtual environment using Python 3.12 or
newer and activate it. On Linux or macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Then install the local checkout and verify it with the same interpreter:

```bash
python -m pip install .
python -c "import axilentra; print(axilentra.__version__)"
```

If you already use Conda, you can create an isolated environment with
`conda create -n axilentra python=3.12 pip`, activate it with
`conda activate axilentra`, and run the same two commands. This installs
Axilentra with pip from the checkout, not from a Conda channel.

## Troubleshooting

- **Package not found on PyPI:** install from the repository root using one of
  the commands above rather than running `pip install axilentra`.
- **Python version rejected:** check the version used to create the
  environment with `python --version` (or `python3 --version`). Recreate the
  environment with Python 3.12 or later.
- **`ModuleNotFoundError: No module named 'axilentra'`:** use `uv run` from
  the checkout if you installed with uv. If you used pip, activate the
  environment in which you ran `python -m pip install .` before importing.

Once the import works, continue to [Getting started](getting_started.md).
