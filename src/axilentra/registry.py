"""Experimental read-only access to the methods provided by Axilentra."""

from __future__ import annotations

import warnings

from axilentra._registry import (
    METHOD_REGISTRY,
    BackendInfo,
    Capabilities,
    Complexity,
    MethodInfo,
    OptionalDependency,
)

__all__ = [
    "BackendInfo",
    "Capabilities",
    "Complexity",
    "MethodInfo",
    "OptionalDependency",
    "get_method",
    "list_methods",
]


def list_methods() -> tuple[MethodInfo, ...]:
    """List the methods provided by the installed version of Axilentra.

    The list does not include planned methods or deprecated aliases. Listing
    does not import any backend or optional dependency, and does not check
    whether optional dependencies are installed. This function is experimental
    and may change between releases.

    Returns
    -------
    tuple of MethodInfo
        Metadata of each method, sorted by canonical identifier; empty if no
        methods are provided.

    Examples
    --------
    >>> from axilentra.registry import list_methods
    >>> "statistics.mean" in [method.id for method in list_methods()]
    True
    """
    return tuple(sorted(METHOD_REGISTRY, key=lambda method: method.id))


def get_method(method_id: str) -> MethodInfo:
    """Return the metadata of a method.

    The lookup is exact and case-sensitive, and does not import any backend or
    optional dependency. This function is experimental and may change between
    releases.

    Parameters
    ----------
    method_id : str
        Canonical identifier, such as ``"statistics.mean"``, or a deprecated
        alias. Source catalog identifiers are not accepted.

    Returns
    -------
    MethodInfo
        Metadata of the method. For an alias, its ``id`` is the current
        canonical identifier.

    Raises
    ------
    TypeError
        If ``method_id`` is not a string.
    axilentra.errors.UnknownMethodError
        If no available method has this identifier.

    Warns
    -----
    DeprecationWarning
        If ``method_id`` is a deprecated alias.

    Examples
    --------
    >>> from axilentra.errors import UnknownMethodError
    >>> from axilentra.registry import get_method
    >>> [backend.name for backend in get_method("statistics.mean").backends]
    ['native', 'numpy']
    >>> try:
    ...     get_method("statistics.unknown")
    ... except UnknownMethodError as error:
    ...     print(error)
    Unknown method: 'statistics.unknown'
    """
    method = METHOD_REGISTRY.get(method_id)
    alias = METHOD_REGISTRY.get_alias(method_id)
    if alias is not None:
        warnings.warn(
            f"Method identifier {alias.id!r} is deprecated since {alias.deprecated_in} and may be "
            f"removed in {alias.earliest_removal} or later; use {alias.target!r} instead",
            DeprecationWarning,
            stacklevel=2,
        )
    return method
