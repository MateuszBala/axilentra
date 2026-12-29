"""Internal metadata registry for methods provided by Axilentra."""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from types import MappingProxyType

_METHOD_ID_PATTERN = re.compile(r"[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)+\Z")
_CATALOG_ID_PATTERN = re.compile(r"[CE][0-9]{4}\Z")
_IMPLEMENTATION_PATTERN = re.compile(r"[a-z_][a-z0-9_]*(?:\.[a-z_][a-z0-9_]*)*:[a-z_][a-z0-9_]*\Z")


@dataclass(frozen=True, slots=True)
class MethodInfo:
    """Describe one method registered by Axilentra.

    ``supports_vectorization`` describes the referenced implementation, not
    every possible backend of the method. It indicates support for bulk array
    processing without per-element Python calls; accepting arrays alone is not
    sufficient.
    """

    id: str
    catalog_ids: tuple[str, ...]
    summary: str
    implementation: str
    supports_vectorization: bool

    def __post_init__(self) -> None:
        """Validate the metadata of a registered method.

        Parameters
        ----------
        self : MethodInfo
            Metadata instance to validate.
        """
        if not isinstance(self.id, str) or not _METHOD_ID_PATTERN.fullmatch(self.id):
            raise ValueError(f"Invalid canonical method identifier: {self.id!r}")

        if not isinstance(self.catalog_ids, tuple):
            raise TypeError("catalog_ids must be a tuple of catalog identifiers")
        if any(
            not isinstance(catalog_id, str) or not _CATALOG_ID_PATTERN.fullmatch(catalog_id)
            for catalog_id in self.catalog_ids
        ):
            raise ValueError("catalog_ids must contain identifiers such as 'C0001' or 'E0001'")
        if len(self.catalog_ids) != len(set(self.catalog_ids)):
            raise ValueError("catalog_ids must not contain duplicates")

        if not isinstance(self.summary, str) or not self.summary.strip():
            raise ValueError("summary must be a non-empty string")
        if "\n" in self.summary or "\r" in self.summary:
            raise ValueError("summary must be a single line")

        if not isinstance(self.implementation, str) or not _IMPLEMENTATION_PATTERN.fullmatch(
            self.implementation
        ):
            raise ValueError("implementation must use the 'module.path:callable' format")

        if not isinstance(self.supports_vectorization, bool):
            raise TypeError("supports_vectorization must be a bool")


class MethodRegistry:
    """Hold method metadata indexed by canonical and catalog IDs."""

    def __init__(self, methods: Iterable[MethodInfo] = ()) -> None:
        """Create read-only indexes for the supplied method metadata.

        Parameters
        ----------
        self : MethodRegistry
            Registry being initialized.
        methods : iterable of MethodInfo, optional
            Methods to register; their canonical and catalog IDs must be unique.
        """
        by_id: dict[str, MethodInfo] = {}
        by_catalog_id: dict[str, MethodInfo] = {}

        for method in methods:
            if not isinstance(method, MethodInfo):
                raise TypeError("methods must contain only MethodInfo instances")
            if method.id in by_id:
                raise ValueError(f"Duplicate canonical method identifier: {method.id!r}")
            by_id[method.id] = method

            for catalog_id in method.catalog_ids:
                if catalog_id in by_catalog_id:
                    raise ValueError(f"Catalog identifier is already associated: {catalog_id!r}")
                by_catalog_id[catalog_id] = method

        self._by_id: Mapping[str, MethodInfo] = MappingProxyType(by_id)
        self._by_catalog_id: Mapping[str, MethodInfo] = MappingProxyType(by_catalog_id)

    def __iter__(self) -> Iterator[MethodInfo]:
        """Iterate over registered methods in declaration order.

        Parameters
        ----------
        self : MethodRegistry
            Registry to iterate over.
        """
        return iter(self._by_id.values())

    def __len__(self) -> int:
        """Return the number of registered methods.

        Parameters
        ----------
        self : MethodRegistry
            Registry whose methods are counted.
        """
        return len(self._by_id)

    def get(self, method_id: str) -> MethodInfo:
        """Return a method by canonical identifier.

        Parameters
        ----------
        self : MethodRegistry
            Registry to search.
        method_id : str
            Canonical identifier of the method.

        Raises
        ------
        KeyError
            If ``method_id`` is not registered.
        """
        return self._by_id[method_id]

    def get_by_catalog_id(self, catalog_id: str) -> MethodInfo:
        """Return the associated method for a catalog identifier.

        Parameters
        ----------
        self : MethodRegistry
            Registry to search.
        catalog_id : str
            Catalog identifier associated with the method.

        Raises
        ------
        KeyError
            If ``catalog_id`` is not associated with a registered method.
        """
        return self._by_catalog_id[catalog_id]


_METHODS: tuple[MethodInfo, ...] = ()
METHOD_REGISTRY = MethodRegistry(_METHODS)
