"""Verify an installed Axilentra distribution, whatever methods it provides.

Methods, backends and extras are read from the method registry, so adding one
needs no change here. Numerical results are tested by the test suite.

Usage:
    python -I verify_installation.py --list-extras
    python -I verify_installation.py VERSION [INSTALLED_EXTRA ...]
"""

import argparse
import importlib
import importlib.metadata
import pkgutil
import sys
from pathlib import Path

import axilentra
from axilentra._dispatch import load_backend
from axilentra.errors import BackendUnavailableError
from axilentra.registry import OptionalDependency, list_methods


def require(condition: bool, message: str) -> None:
    """Exit with an error message unless the condition holds."""
    if not condition:
        sys.exit(f"Error: {message}")


def dependencies() -> list[OptionalDependency]:
    """Return the optional dependency of every backend that has one."""
    return [
        backend.dependency
        for method in list_methods()
        for backend in method.backends
        if backend.dependency is not None
    ]


def check_package(version: str) -> None:
    """Check the version, the location and the import of every public module."""
    installed = importlib.metadata.version("axilentra")
    require(installed == version, f"distribution version {installed} != {version}")
    require(
        axilentra.__version__ == version, f"module version {axilentra.__version__} != {version}"
    )
    location = Path(axilentra.__file__).resolve()
    require(
        location.is_relative_to(Path(sys.prefix).resolve()),
        f"package imported from outside the environment: {location}",
    )
    require((location.parent / "py.typed").is_file(), "the type marker py.typed is missing")
    for module in pkgutil.walk_packages(axilentra.__path__, "axilentra."):
        if not any(part.startswith("_") for part in module.name.split(".")):
            importlib.import_module(module.name)


def check_backends(extras: set[str]) -> int:
    """Load each backend, or check the error of one whose extra is missing."""
    methods = list_methods()
    require(bool(methods), "no methods are registered")
    pairs = [(method, backend) for method in methods for backend in method.backends]
    # Backends without a dependency go first, to detect needless imports.
    pairs.sort(key=lambda pair: pair[1].dependency is not None)
    names = {dependency.import_name for dependency in dependencies()}
    for method, backend in pairs:
        label = f"backend {backend.name!r} of {method.id!r}"
        dependency = backend.dependency
        if dependency is None:
            require(callable(load_backend(method, backend)), f"{label} is not callable")
            imported = sorted(names & sys.modules.keys())
            require(not imported, f"{label} or a public module imported {imported}")
        elif dependency.extra in extras:
            require(callable(load_backend(method, backend)), f"{label} is not callable")
        else:
            try:
                load_backend(method, backend)
            except BackendUnavailableError as error:
                hint = f"axilentra[{dependency.extra}]"
                require(hint in str(error), f"{label} does not suggest {hint}: {error}")
            else:
                require(False, f"{label} loaded without the extra {dependency.extra!r}")
    return len(pairs)


def main() -> None:
    """Run the command line interface."""
    parser = argparse.ArgumentParser(description="Verify an installed Axilentra distribution.")
    parser.add_argument("--list-extras", action="store_true", help="print the extras of backends")
    parser.add_argument("version", nargs="?", help="expected version")
    parser.add_argument("extras", nargs="*", help="extras that are installed")
    options = parser.parse_args()
    known = {dependency.extra for dependency in dependencies()}
    if options.list_extras:
        for extra in sorted(known):
            print(extra)
        return
    if options.version is None:
        parser.error("VERSION is required")
    extras = set(options.extras)
    require(extras <= known, f"unknown extras: {sorted(extras - known)}")
    check_package(options.version)
    count = check_backends(extras)
    print(f"Verified axilentra {options.version}: {count} backends, extras: {sorted(extras)}")


if __name__ == "__main__":
    main()
