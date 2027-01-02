# Support Policy

## Table Of Contents

- [Current compatibility](#current-compatibility)
- [Minimum version changes](#minimum-version-changes)
- [Release maintenance](#release-maintenance)

## Current compatibility

| Area | Current status |
| --- | --- |
| Python | The package requires Python 3.13 or newer. CI tests CPython 3.13 and 3.14. Being accepted by the installer does not mean a newer runtime has been tested. |
| Operating systems | CI tests on Ubuntu. Other platforms are not currently covered by the CI matrix. |
| Numerical dependencies | The package requires NumPy 2.1 or newer. CI tests NumPy 2.1.0 on Python 3.13, NumPy 2.3.2 on Python 3.14 (the first release with wheels for it), and a current version on each. The optional `scipy` extra requires SciPy 1.18 or newer, the first release whose expectiles support an axis and are accurate to rounding. CI tests SciPy 1.18.0 and a current version on each Python version. The optional `scikit-learn` extra requires scikit-learn 1.8 or newer. CI tests 1.8.0 and a current version on each Python version. The optional `picard` extra requires python-picard 0.8.1 or newer, the first release with NumPy 2 support that is available as a wheel. CI tests 0.8.1 and a current version on each Python version. The optional `pyvinecopulib` extra requires pyvinecopulib 1.0.1 or newer, the version whose accuracy was checked. CI tests 1.0.1 and a current version on each Python version. The optional `pymc` extra requires PyMC 6.5 or newer, the version with which the methods were developed. CI tests 6.5.0 on Python 3.13 and a current version on Python 3.14, in an environment of their own, because PyMC 6.5 needs NumPy below 2.6. |
| Releases | The project is pre-alpha. Use the latest release; there is no long-term support series. |

CI is configured to build the wheel and source distribution and install each
in a fresh environment for every Python version in the matrix. It checks
imports, version metadata, and loading of every backend outside the checkout.
If a backend has an optional dependency, it checks the backend without and with
the extra.
Successful runs for the relevant commit still need to be verified; they do
not replace the [release audit](RELEASE_AUDIT_STANDARD.md).

See [Installation](guide/installation.md) for source installation and
environments on computing clusters.

## Minimum version changes

Use [Scientific Python SPEC 0](https://scientific-python.org/specs/spec-0000/)
as a review guideline: three years from a Python feature release and two years
from a feature release of a core scientific dependency. These are review
windows, not automatic removal dates or guarantees of upstream fixes. A
version of Python remains in the CI matrix until an explicit change is made.

Version 0.5.0 drops Python 3.12: this Python was released in October 2023 and
has received only security fixes since April 2025.

When raising a minimum, explain the reason, update package metadata and the
relevant test environments, and list the affected configurations and a
migration path in the changelog. Avoid raising compatibility floors in patch
releases unless a security or serious correctness issue requires it. The
[dependency policy](DEPENDENCY_POLICY.md) covers selecting and testing
dependency bounds.

## Release maintenance

There is currently no long-term support branch or commitment to backport fixes
to older releases. Security fixes target the `main` branch as described in the
[Security Policy](https://github.com/MateuszBala/axilentra/blob/main/SECURITY.md).
See [Support](https://github.com/MateuszBala/axilentra/blob/main/SUPPORT.md)
for where to ask for help or report a problem.
