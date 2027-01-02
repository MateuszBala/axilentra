<p align="center">
  <picture>
    <source
      media="(prefers-color-scheme: dark)"
      srcset="https://raw.githubusercontent.com/MateuszBala/axilentra/main/assets/branding/axilentra-logo-dark.svg">
    <source
      media="(prefers-color-scheme: light)"
      srcset="https://raw.githubusercontent.com/MateuszBala/axilentra/main/assets/branding/axilentra-logo-light.svg">
    <img
      alt="Axilentra"
      src="https://raw.githubusercontent.com/MateuszBala/axilentra/main/assets/branding/axilentra-logo.svg"
      width="500">
  </picture>
</p>

[![CI](https://github.com/MateuszBala/axilentra/actions/workflows/ci.yaml/badge.svg)](https://github.com/MateuszBala/axilentra/actions/workflows/ci.yaml)
[![Version](https://img.shields.io/badge/version-0.5.0-informational)](https://github.com/MateuszBala/axilentra/releases)
[![Implemented methods](https://img.shields.io/badge/methods-75-red)](https://github.com/MateuszBala/axilentra/blob/main/docs/CATALOG_STATUS.md#delivery-status)
[![Implementation progress](https://img.shields.io/badge/progress-6.4%25-red)](https://github.com/MateuszBala/axilentra/blob/main/docs/CATALOG_STATUS.md#delivery-status)
[![Standard Python](https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white)]()
[![Standard Python](https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white)]()
[![Standard Python](https://img.shields.io/badge/Python-3.14-blue?logo=python&logoColor=white)]()
[![Documentation Status](https://readthedocs.org/projects/axilentra/badge/?version=stable)](https://axilentra.readthedocs.io/en/stable/?badge=stable)
[![license](https://img.shields.io/badge/license-MIT-brightgreen)](https://github.com/MateuszBala/axilentra/blob/main/LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Checked with mypy](https://www.mypy-lang.org/static/mypy_badge.svg)](https://mypy-lang.org/)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)

# Axilentra

## Overview

Axilentra is an extensible mathematical and scientific computing framework designed to unify hundreds of mathematical, statistical, and numerical methods within a single, consistent Python API.

Rather than reinventing established algorithms, Axilentra aims to integrate mature scientific libraries, provide native implementations of missing methods, and deliver an intelligent computational layer for efficient, scalable, and hardware-aware data processing.

Axilentra is designed for researchers, scientists, quantitative analysts, data scientists, AI engineers, and software developers working with complex numerical and multidimensional data.

## Table Of Contents

- [Overview](#overview)
- [Quick Start](#quick-start)
  - [Install From PyPI](#install-from-pypi)
  - [Install From Source](#install-from-source)
- [Core Vision](#core-vision)
- [Mathematical Domains](#mathematical-domains)
- [Computational Intelligence](#computational-intelligence)
- [Computational Architecture](#computational-architecture)
- [Applications](#applications)
- [Design Principles](#design-principles)
- [Project Status](#project-status)
- [Mission](#mission)
- [Development](#development)
  - [Pre-commit setup](#pre-commit-setup)
    - [Option A (recommended): use `uv` in this repository](#option-a-recommended-use-uv-in-this-repository)
    - [Option B: install `pre-commit` from Debian packages](#option-b-install-pre-commit-from-debian-packages)
  - [Documentation](#documentation)
- [License](#license)
- [Author](#author)
- [Contribution](#contribution)

## Quick Start

Axilentra is pre-alpha. It provides
[statistical methods](https://github.com/MateuszBala/axilentra/blob/main/docs/api/statistics.md) and its first
[methods for probability and uncertainty](https://github.com/MateuszBala/axilentra/blob/main/docs/api/probability.md):

```python
from axilentra.statistics import mean, quantile

mean([1, 2, 6])  # 3.0
quantile([1, 2, 6], 0.5)  # 2.0, the median
```

The [documentation](https://axilentra.readthedocs.io/en/latest/) contains guides, tutorials, and the theory of
each method.

### Install From PyPI

Released versions are published on [PyPI](https://pypi.org/project/axilentra/).
With Python 3.13 or later:

```bash
python -m pip install axilentra
```

Some methods need SciPy or scikit-learn. To install them too:

```bash
python -m pip install "axilentra[scipy,scikit-learn]"
```

A few methods need other packages, such as PyMC. The
[installation guide](https://axilentra.readthedocs.io/en/latest/guide/installation.html) lists all extras.

To try unreleased changes, install from source.

### Install From Source

From the root of your checkout, with Python 3.13 or later and
[uv](https://docs.astral.sh/uv/) available:

```bash
uv sync --no-dev
uv run --no-dev python -c "import axilentra; print(axilentra.__version__)"
```

See the [installation guide](https://github.com/MateuszBala/axilentra/blob/main/docs/guide/installation.md) for pip and Conda
environments, or the [user guide](https://github.com/MateuszBala/axilentra/blob/main/docs/guide/guide.md) for next steps. The
[notebook tutorials](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/README.md) solve practical problems step by step;
[choose one by your question](https://github.com/MateuszBala/axilentra/blob/main/docs/tutorials/tutorials.md).

## Core Vision

The Axilentra project aims to provide:

- A unified interface targeting 700+ mathematical and statistical methods.
- Integration with established scientific Python libraries.
- Native implementations of missing and emerging mathematical algorithms.
- Standardized input and output structures.
- Computational complexity and memory complexity metadata.
- Intelligent backend selection.
- CPU acceleration where supported.
- Batch, parallel, streaming, and real-time computation.
- Multiscale and multidimensional data analysis.
- Reproducible mathematical and numerical experiments.
- Advanced feature engineering for Data Science, Machine Learning, and Deep Learning.

## Mathematical Domains

The planned mathematical ecosystem encompasses:

- Mathematical Statistics
- Probability Theory
- Numerical Analysis
- Random Matrix Theory
- Free Probability Theory
- Fractal and Multifractal Analysis
- Stochastic Processes
- Time Series Analysis
- Signal Processing
- Spectral Analysis
- Information Theory
- Chaos Theory and Nonlinear Dynamics
- Differential Geometry
- Information Geometry
- Computational Topology
- Topological Data Analysis
- Graph and Network Theory
- Optimal Transport Theory
- Extreme Value Theory
- Survival Analysis
- Functional Data Analysis
- Tensor Analysis
- Differential Equations
- Mathematical Optimization
- Risk Analysis
- Anomaly Detection
- Interpolation and Extrapolation
- Signal Smoothing and Reconstruction
- Synthetic Data Generation
- Numerical and Statistical Validation

## Computational Intelligence

Axilentra is designed to bridge traditional mathematical computing and modern artificial intelligence.

Its mathematical methods can support:

- Deterministic mathematical models
- Probabilistic and stochastic models
- Advanced feature extraction
- Mathematical feature engineering
- Synthetic training data generation
- Machine Learning and Deep Learning pipelines
- Neuro-symbolic systems
- Scientific Machine Learning
- Mathematical knowledge distillation
- Multimodal AI and LLM enrichment
- Automated mathematical discovery

## Computational Architecture

The planned modular architecture separates mathematical interfaces from their underlying computational implementations.

Supported backend development may include:

- NumPy and SciPy
- Established scientific Python libraries
- Native Python implementations
- Numba and Cython
- C++ and Rust
- Multicore CPU computation
- Distributed computing
- Streaming and incremental algorithms

This architecture aims to select suitable implementations based on computational complexity, memory requirements, hardware availability, numerical accuracy, and processing constraints.

See the [architecture overview](https://github.com/MateuszBala/axilentra/blob/main/docs/architecture/overview.md) for the
current package boundaries and the proposed path from the public API to a
computational backend.

## Applications

Axilentra is intended for a broad range of scientific and industrial applications:

- Quantitative Finance and FinTech
- Data Science and Artificial Intelligence
- Scientific Computing
- Computational Physics
- Engineering
- Digital Signal Processing
- Complex Systems
- Real-Time Data Analytics
- Network Science
- Risk Management
- Mathematical Modeling
- Numerical Simulation
- Academic Research

## Design Principles

- Unified and intuitive API
- Mathematical correctness
- Numerical stability
- Computational efficiency
- Hardware-aware execution
- Modular and extensible architecture
- Scientific transparency
- Reproducibility
- Interoperability
- Minimal unnecessary abstraction
- Independent algorithm validation

## Project Status

Axilentra is an evolving research and development project.

The complete mathematical catalog, unified interfaces, native implementations, hardware acceleration, and computational intelligence capabilities represent the project's development roadmap. Individual features will become available progressively as they are implemented, tested, benchmarked, and documented.

## Mission

To make advanced mathematics accessible, interoperable, scalable, and computationally efficient through a unified scientific computing ecosystem.

**Axilentra — The unified engine for mathematical intelligence.**

## Development

Common development commands:

```bash
make lint
make format
make typecheck
make test
make check
```

### Pre-commit setup

You can install and activate `pre-commit` in two supported ways.

#### Option A (recommended): use `uv` in this repository

```bash
uv add --dev pre-commit
uv sync
uv run pre-commit install --hook-type pre-commit
```

Optional one-time verification on all files:

```bash
uv run pre-commit run --all-files
```

#### Option B: install `pre-commit` from Debian packages

```bash
sudo apt update
sudo apt install -y pre-commit
pre-commit --version
pre-commit install --hook-type pre-commit
```

Optional one-time verification on all files:

```bash
pre-commit run --all-files
```

The configured hook runs `make check` before each commit and blocks the commit if validation fails.

### Documentation

The user documentation is built with Sphinx:

```bash
make docs        # build docs/_build/html
make docs-check  # build with warnings treated as errors, as ReadTheDocs does
```

Project conventions and contribution standards:

- [Python coding conventions](https://github.com/MateuszBala/axilentra/blob/main/docs/CODING_CONVENTIONS_PYTHON.md)
- [Shell script coding conventions](https://github.com/MateuszBala/axilentra/blob/main/docs/CODING_CONVENTIONS_SHELL_SCRIPT.md)
- [Docstring conventions](https://github.com/MateuszBala/axilentra/blob/main/docs/DOCSTRING_CONVENTIONS.md)
- [Python testing conventions](https://github.com/MateuszBala/axilentra/blob/main/docs/TESTING_PYTHON_CONVENTIONS.md)
- [Theory documentation standard](https://github.com/MateuszBala/axilentra/blob/main/docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md)
- [Numerical validation standard](https://github.com/MateuszBala/axilentra/blob/main/docs/NUMERICAL_VALIDATION_STANDARD.md)
- [Method identifier policy](https://github.com/MateuszBala/axilentra/blob/main/docs/METHOD_IDENTIFIER_POLICY.md)
- [Vectorization policy](https://github.com/MateuszBala/axilentra/blob/main/docs/VECTORIZATION_POLICY.md)
- [Tutorial conventions](https://github.com/MateuszBala/axilentra/blob/main/docs/TUTORIALS_CONVENTIONS.md)
- [Benchmarking conventions](https://github.com/MateuszBala/axilentra/blob/main/docs/BENCHMARKING_CONVENTIONS.md)
- [Code review conventions](https://github.com/MateuszBala/axilentra/blob/main/docs/CODE_REVIEW_CONVENTIONS.md)
- [Commit conventions](https://github.com/MateuszBala/axilentra/blob/main/docs/COMMIT_CONVENTIONS.md)
- [Release audit standard](https://github.com/MateuszBala/axilentra/blob/main/docs/RELEASE_AUDIT_STANDARD.md)
- [Version upgrade conventions](https://github.com/MateuszBala/axilentra/blob/main/docs/VERSION_UPGRADE_CONVENTIONS.md)
- [Contribution guide](https://github.com/MateuszBala/axilentra/blob/main/CONTRIBUTING.md)
- [Project governance](https://github.com/MateuszBala/axilentra/blob/main/GOVERNANCE.md)
- [Support and reporting](https://github.com/MateuszBala/axilentra/blob/main/SUPPORT.md)
- [Changelog](https://github.com/MateuszBala/axilentra/blob/main/CHANGELOG.md)
- [Security policy](https://github.com/MateuszBala/axilentra/blob/main/SECURITY.md)

## License

MIT License

Contact: [GitHub](https://github.com/MateuszBala)

## Author

The project was designed and implemented by Mateusz Jakub Bała.

GitHub Copilot and Claude assist with development. Commits containing code
written or modified with an LLM must include
[attribution for each contributing assistant](https://github.com/MateuszBala/axilentra/blob/main/docs/COMMIT_CONVENTIONS.md#llm-attribution).
Perplexity is used to find sources for the project's bibliography, including
scientific publications, textbooks, and articles.

For research use, see [CITATION.cff](https://github.com/MateuszBala/axilentra/blob/main/CITATION.cff) and record the release tag or commit used in your work.

Contact: [GitHub](https://github.com/MateuszBala)


## Contribution

To contribute new functionality:

- create a branch from `develop`
- follow the [commit conventions](https://github.com/MateuszBala/axilentra/blob/main/docs/COMMIT_CONVENTIONS.md)
- open a PR using the [PR template](https://github.com/MateuszBala/axilentra/blob/main/.github/PULL_REQUEST_TEMPLATE.md)
- follow the [contribution guide](https://github.com/MateuszBala/axilentra/blob/main/CONTRIBUTING.md) and [Code of Conduct](https://github.com/MateuszBala/axilentra/blob/main/CODE_OF_CONDUCT.md)
