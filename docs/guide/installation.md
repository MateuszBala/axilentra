# Installation

Axilentra is pre-alpha. Install a released version from PyPI, or use a source
checkout to try unreleased changes.

## Requirements

- Python 3.13 or newer. Continuous integration tests Python 3.13 and 3.14
  on Ubuntu; other platforms are not currently covered by that matrix.
  Version 0.4.0 is the last one that supports Python 3.12.
- [uv](https://docs.astral.sh/uv/) or pip to install the package into an
  isolated Python environment. Installing from source also needs Git to clone
  the repository.

The installation includes NumPy 2.1 or newer, the only required dependency. The
`numpy` extra of versions 0.2.0 and 0.2.1 is no longer needed.

Some methods need SciPy 1.18 or newer, and others scikit-learn 1.8 or newer. An alternative backend of
the independent component analysis needs python-picard 0.8.1 or newer. The vine copula needs
pyvinecopulib 1.0.1 or newer, which also installs Matplotlib, NetworkX, and pydot. The extras `scipy`,
`scikit-learn`, `picard`, and `pyvinecopulib` install these packages. The API references for
[statistics](../api/statistics.md) and [probability](../api/probability.md) name the methods:

```bash
python -m pip install "axilentra[scipy,scikit-learn,picard,pyvinecopulib]"
```

Three methods learn unknown numbers from data with [PyMC](https://www.pymc.io) 6.5 or newer. It installs
about 30 packages, among them a compiler for numerical code, and it does not work with NumPy 2.6 yet.
Together with this extra, pip or uv therefore installs NumPy 2.5. If you need the newest NumPy for other
work, install the extra in an environment of its own:

```bash
python -m pip install "axilentra[pymc]"
```

In an environment created with uv, use `uv pip install` instead of `python -m pip install`.

Without the extra, these methods raise an error that names it. All other methods work.
The `docs` extra installs tools for building the documentation.
See the [support policy](../SUPPORT_POLICY.md) for how compatibility
requirements are maintained.

## Choosing Python on a computing cluster

Check for a site-provided Python before building your own. If the cluster
uses environment modules, run `module avail python` or consult its software
catalog. Load a module supplying Python 3.13 or newer using the site's
instructions and verify the version before creating a virtual environment.
Use the same module when running the environment in a batch job.

### If the cluster has no suitable Python

If your site permits user-built software, [pyenv](https://github.com/pyenv/pyenv)
can build Python in a directory you own without `sudo`. Install it and build
Python on a node approved for software builds, not inside a scheduled job.
The build needs access to the Python source archive and a toolchain with the
required development libraries, including OpenSSL and zlib. Your site may
provide them through modules or an approved software environment.

In a Bash shell, if pyenv is not already installed:

```bash
export PYENV_ROOT="$HOME/.pyenv"
git clone https://github.com/pyenv/pyenv.git "$PYENV_ROOT"
export PATH="$PYENV_ROOT/bin:$PATH"
```

Then install a specific version; `3.13.12` is an example:

```bash
pyenv install 3.13.12
PYENV_VERSION=3.13.12 pyenv exec python --version
```

See the [developer cheat sheet](../DEVELOPER_CHEAT_SHEET.md#install-a-specific-python-version)
for the build requirements and version selection. If builds or outbound
downloads are restricted, ask the cluster support team about an approved
Python environment or mirror.

### Prepare the environment before submitting a job

From your Axilentra checkout, use a fresh `.venv` with the interpreter you
selected. For the pyenv example:

```bash
PYENV_VERSION=3.13.12 pyenv exec python -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/python -c "import axilentra; print(axilentra.__version__)"
```

If you loaded a Python module instead, use its `python -m venv .venv` for
the first command, or `python3 -m venv .venv` if that is the module's command.
The pip install may still need access to build dependencies. Keep the
interpreter and virtual environment in paths accessible from compute nodes.
In your job script, load the required runtime modules and call the
environment's `.venv/bin/python` by absolute path. This avoids depending on
interactive shell setup, downloads, or builds in the job.

## Install from PyPI

In an activated virtual environment with Python 3.13 or newer, install the
latest release and verify it:

```bash
python -m pip install axilentra
python -c "import axilentra; print(axilentra.__version__)"
```

See [With pip](#with-pip) for how to create and activate the environment.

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

From the repository root, create a virtual environment using Python 3.13 or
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

To add extras, name them after the dot, for example `python -m pip install ".[scipy,scikit-learn]"`
or `python -m pip install ".[pymc]"`.

If you already use Conda, you can create an isolated environment with
`conda create -n axilentra python=3.13 pip`, activate it with
`conda activate axilentra`, and run the same two commands. This installs
Axilentra with pip from the checkout, not from a Conda channel.

## Troubleshooting

- **Package not found on PyPI:** your Python may be older than 3.12, or your package
  index may not mirror PyPI. Check the
  [released versions](https://pypi.org/project/axilentra/), or
  [install from source](#install-from-source).
- **Version 0.4.0 is installed instead of a newer one:** you use Python 3.12. Newer
  versions need Python 3.13 or later.
- **Python version rejected:** check the version used to create the
  environment with `python --version` (or `python3 --version`). Recreate the
  environment with Python 3.13 or later. If the cluster's default Python is
  too old, see [Choosing Python on a computing cluster](#choosing-python-on-a-computing-cluster).
- **`ModuleNotFoundError: No module named 'axilentra'`:** use `uv run` from
  the checkout if you installed with uv. If you used pip, activate the
  environment in which you ran `python -m pip install .` before importing.
- **`ImportError: Numba needs NumPy 2.5 or less`:** NumPy was updated after you installed
  the extra `pymc`, which does not work with NumPy 2.6 yet. Run
  `python -m pip install "axilentra[pymc]" "numpy<2.6"`, or use a separate environment for
  the methods with PyMC.

Once the import works, continue to [Getting started](getting_started.md).
