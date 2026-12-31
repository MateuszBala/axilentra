"""Select and load the backend that runs a method.

Selection never replaces a backend with another one. The requested or default
backend either satisfies the call or an error explains why it cannot.
"""

from __future__ import annotations

import importlib
from collections.abc import Collection
from typing import Any, Protocol, cast

from axilentra._registry import (
    METHOD_REGISTRY,
    BackendInfo,
    Capabilities,
    MethodInfo,
    OptionalDependency,
)
from axilentra.errors import (
    BackendUnavailableError,
    UnknownBackendError,
    UnsupportedCapabilityError,
)


class BackendCallable(Protocol):
    """Define the entry point of a native implementation or library adapter.

    An implementation receives arguments already validated by the public
    method and must follow the contract of that method for every capability
    it declares. It does not modify caller-owned data.
    """

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        """Run the implementation.

        Parameters
        ----------
        self : BackendCallable
            Implementation to run.
        *args : Any
            Positional arguments defined by the method.
        **kwargs : Any
            Keyword arguments defined by the method.
        """
        ...


def select_backend(method: MethodInfo, name: str | None = None) -> BackendInfo:
    """Return the requested backend of a method, or its declared default.

    Parameters
    ----------
    method : MethodInfo
        Method to run.
    name : str or None, default None
        Requested backend; ``None`` selects the default.

    Returns
    -------
    BackendInfo
        Metadata of the selected backend.

    Raises
    ------
    TypeError
        If ``name`` is neither a string nor ``None``.
    UnknownBackendError
        If the method has no backend with this name.
    """
    if name is not None and not isinstance(name, str):
        raise TypeError("backend must be a string or None")
    selected = method.default_backend if name is None else name
    for backend in method.backends:
        if backend.name == selected:
            return backend
    available = ", ".join(repr(backend.name) for backend in method.backends)
    raise UnknownBackendError(
        f"Unknown backend {selected!r} for method {method.id!r}; available backends: {available}"
    )


def _find_unsupported(
    capabilities: Capabilities,
    dimensions: int | None,
    dtype: str | None,
    parameters: Collection[str],
) -> str | None:
    """Describe the first part of a request that is not supported.

    Parameters
    ----------
    capabilities : Capabilities
        Declared capabilities of a backend.
    dimensions : int or None
        Number of input dimensions, or ``None`` to skip the check.
    dtype : str or None
        Kind of input elements, or ``None`` to skip the check.
    parameters : collection of str
        Optional method parameters set by the caller.

    Returns
    -------
    str or None
        Description of the unsupported part, or ``None`` if there is none.
    """
    if dimensions is not None:
        limit = capabilities.max_dimensions
        if dimensions < capabilities.min_dimensions or (limit is not None and dimensions > limit):
            least = capabilities.min_dimensions
            if limit == least:
                needed = str(least)
            else:
                needed = f"at least {least}" if limit is None else f"{least} to {limit}"
            return f"input with {dimensions} dimension(s), only {needed}"
    if dtype is not None and dtype not in capabilities.dtypes:
        return f"input of type {dtype!r}"
    for parameter in parameters:
        if parameter not in capabilities.parameters:
            return f"parameter {parameter!r}"
    return None


def check_capabilities(
    method: MethodInfo,
    backend: BackendInfo,
    *,
    dimensions: int | None = None,
    dtype: str | None = None,
    parameters: Collection[str] = (),
) -> None:
    """Check a request against the declared capabilities of a backend.

    Parameters
    ----------
    method : MethodInfo
        Method to run.
    backend : BackendInfo
        Selected backend of the method.
    dimensions : int or None, default None
        Number of input dimensions, or ``None`` to skip the check.
    dtype : str or None, default None
        Kind of input elements, or ``None`` to skip the check.
    parameters : collection of str, default ()
        Optional method parameters set by the caller.

    Raises
    ------
    UnsupportedCapabilityError
        If the backend does not support the request. The message names the
        backends of the method that do.
    """
    unsupported = _find_unsupported(backend.capabilities, dimensions, dtype, parameters)
    if unsupported is None:
        return
    message = f"Backend {backend.name!r} of method {method.id!r} does not support {unsupported}"
    alternatives = [
        repr(other.name)
        for other in method.backends
        if _find_unsupported(other.capabilities, dimensions, dtype, parameters) is None
    ]
    if alternatives:
        message += f"; backends that support this call: {', '.join(alternatives)}"
    raise UnsupportedCapabilityError(message)


def _import_dependency(
    method: MethodInfo, backend: BackendInfo, dependency: OptionalDependency
) -> None:
    """Import the external package that a backend needs.

    Only the absence of that package is reported as an unavailable backend.
    Any other import failure, including a package missing inside the
    dependency, propagates unchanged.

    Parameters
    ----------
    method : MethodInfo
        Method to run.
    backend : BackendInfo
        Selected backend of the method.
    dependency : OptionalDependency
        Package to import.

    Raises
    ------
    BackendUnavailableError
        If the package is not installed.
    """
    try:
        importlib.import_module(dependency.import_name)
    except ModuleNotFoundError as error:
        # Importing "a.b" reports "a" when the package itself is absent.
        if error.name is None or not f"{dependency.import_name}.".startswith(f"{error.name}."):
            raise
        raise BackendUnavailableError(
            f"Backend {backend.name!r} of method {method.id!r} needs the package "
            f"{dependency.package!r}, which is not installed. Install it with: "
            f'python -m pip install "axilentra[{dependency.extra}]"'
        ) from error


def load_backend(method: MethodInfo, backend: BackendInfo) -> BackendCallable:
    """Import a backend and return its entry point.

    Parameters
    ----------
    method : MethodInfo
        Method to run.
    backend : BackendInfo
        Selected backend of the method.

    Returns
    -------
    BackendCallable
        Implementation to call.

    Raises
    ------
    BackendUnavailableError
        If the optional dependency of the backend is not installed.
    """
    if backend.dependency is not None:
        _import_dependency(method, backend, backend.dependency)
    module_name, _, attribute = backend.implementation.partition(":")
    return cast(BackendCallable, getattr(importlib.import_module(module_name), attribute))


def resolve_backend(
    method_id: str,
    name: str | None = None,
    *,
    dimensions: int | None = None,
    dtype: str | None = None,
    parameters: Collection[str] = (),
) -> BackendCallable:
    """Select, check and load the backend for one call.

    Capabilities are checked before any optional dependency is imported.

    Parameters
    ----------
    method_id : str
        Canonical identifier of the method.
    name : str or None, default None
        Requested backend; ``None`` selects the default.
    dimensions : int or None, default None
        Number of input dimensions, or ``None`` to skip the check.
    dtype : str or None, default None
        Kind of input elements, or ``None`` to skip the check.
    parameters : collection of str, default ()
        Optional method parameters set by the caller.

    Returns
    -------
    BackendCallable
        Implementation to call.

    Raises
    ------
    TypeError
        If ``name`` is neither a string nor ``None``.
    UnknownMethodError
        If the method is not registered.
    UnknownBackendError
        If the method has no backend with this name.
    UnsupportedCapabilityError
        If the backend does not support the request.
    BackendUnavailableError
        If the optional dependency of the backend is not installed.
    """
    method = METHOD_REGISTRY.get(method_id)
    backend = select_backend(method, name)
    check_capabilities(method, backend, dimensions=dimensions, dtype=dtype, parameters=parameters)
    return load_backend(method, backend)
