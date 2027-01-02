"""Metadata records and the internal registry of methods provided by Axilentra.

``axilentra.registry`` re-exports the public records. Everything else in this
module is private. Nothing here imports an implementation or its dependencies.
"""

from __future__ import annotations

import re
from collections.abc import Collection, Iterable, Iterator, Mapping
from dataclasses import dataclass
from types import MappingProxyType

from axilentra.errors import UnknownMethodError

_METHOD_ID_PATTERN = re.compile(r"[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)+\Z")
_CATALOG_ID_PATTERN = re.compile(r"[CE][0-9]{4}\Z")
_IMPLEMENTATION_PATTERN = re.compile(r"[a-z_][a-z0-9_]*(?:\.[a-z_][a-z0-9_]*)*:[a-z_][a-z0-9_]*\Z")
_LABEL_PATTERN = re.compile(r"[a-z][a-z0-9_]*\Z")
_EXTRA_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_PACKAGE_PATTERN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?\Z")
_IMPORT_NAME_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*\Z")
_VERSION_PATTERN = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z")


def _check_pattern(value: object, pattern: re.Pattern[str], description: str) -> None:
    """Require a string that matches a pattern.

    Parameters
    ----------
    value : object
        Value to check.
    pattern : re.Pattern of str
        Pattern that must match the whole value.
    description : str
        Description of the value used in the error message.

    Raises
    ------
    ValueError
        If ``value`` is not a string or does not match.
    """
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(f"Invalid {description}: {value!r}")


def _check_text(value: object, field_name: str) -> None:
    """Require a non-empty, single-line string.

    Parameters
    ----------
    value : object
        Value to check.
    field_name : str
        Name of the field used in the error message.

    Raises
    ------
    ValueError
        If ``value`` is not a string, is blank or spans multiple lines.
    """
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")
    if "\n" in value or "\r" in value:
        raise ValueError(f"{field_name} must be a single line")


def _check_names(value: object, field_name: str, *, allow_empty: bool = False) -> None:
    """Require a tuple of unique, non-empty strings.

    Parameters
    ----------
    value : object
        Value to check.
    field_name : str
        Name of the field used in the error message.
    allow_empty : bool, default False
        Whether an empty tuple is accepted.

    Raises
    ------
    TypeError
        If ``value`` is not a tuple.
    ValueError
        If the tuple is empty when that is not allowed, or contains blank,
        multi-line or repeated names.
    """
    if not isinstance(value, tuple):
        raise TypeError(f"{field_name} must be a tuple of strings")
    if not value and not allow_empty:
        raise ValueError(f"{field_name} must not be empty")
    for name in value:
        _check_text(name, f"each item of {field_name}")
    if len(value) != len(set(value)):
        raise ValueError(f"{field_name} must not contain duplicates")


def _parse_version(value: object, field_name: str) -> tuple[int, int, int]:
    """Parse a release version in the ``X.Y.Z`` format.

    Parameters
    ----------
    value : object
        Version to parse.
    field_name : str
        Name of the field used in the error message.

    Returns
    -------
    tuple of int
        Major, minor and patch numbers.

    Raises
    ------
    ValueError
        If ``value`` is not a string in the ``X.Y.Z`` format.
    """
    match = _VERSION_PATTERN.fullmatch(value) if isinstance(value, str) else None
    if match is None:
        raise ValueError(f"{field_name} must use the 'X.Y.Z' format: {value!r}")
    major, minor, patch = match.groups()
    return int(major), int(minor), int(patch)


@dataclass(frozen=True, slots=True)
class OptionalDependency:
    """Describe an external package that a backend needs.

    This record is experimental and may change between releases.

    Parameters
    ----------
    package : str
        Name of the distribution, as used by package installers.
    import_name : str
        Name of the module that the backend imports.
    extra : str
        Axilentra extra that installs the package.

    Raises
    ------
    ValueError
        If a field is malformed.
    """

    package: str
    import_name: str
    extra: str

    def __post_init__(self) -> None:
        """Validate the dependency names.

        Parameters
        ----------
        self : OptionalDependency
            Record to validate.
        """
        _check_pattern(self.package, _PACKAGE_PATTERN, "package name")
        _check_pattern(self.import_name, _IMPORT_NAME_PATTERN, "import name")
        _check_pattern(self.extra, _EXTRA_PATTERN, "extra name")


@dataclass(frozen=True, slots=True)
class Capabilities:
    """Describe the verified inputs and execution modes of one backend.

    This record is experimental and may change between releases.

    Parameters
    ----------
    min_dimensions : int
        Smallest supported number of input dimensions.
    max_dimensions : int or None
        Largest supported number of input dimensions; ``None`` means that
        Axilentra sets no limit.
    dtypes : tuple of str
        Supported kinds of input elements.
    parameters : tuple of str
        Optional method parameters that the backend supports. Parameters
        handled before the backend is called, such as ``backend``, are not
        listed.
    devices : tuple of str
        Devices on which the backend runs, such as ``"cpu"``.
    streaming : bool
        Whether the backend can process input in parts, without holding all
        of it in memory.
    domain : str
        Mathematical domain of the input and its restrictions.

    Raises
    ------
    TypeError
        If a field has the wrong type.
    ValueError
        If a field has an unsupported value.
    """

    min_dimensions: int
    max_dimensions: int | None
    dtypes: tuple[str, ...]
    parameters: tuple[str, ...]
    devices: tuple[str, ...]
    streaming: bool
    domain: str

    def __post_init__(self) -> None:
        """Validate the declared capabilities.

        Parameters
        ----------
        self : Capabilities
            Record to validate.
        """
        for field_name, value in (
            ("min_dimensions", self.min_dimensions),
            ("max_dimensions", self.max_dimensions),
        ):
            if value is None and field_name == "max_dimensions":
                continue
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"{field_name} must be an integer")
        if self.min_dimensions < 0:
            raise ValueError("min_dimensions must be non-negative")
        if self.max_dimensions is not None and self.max_dimensions < self.min_dimensions:
            raise ValueError("max_dimensions must not be smaller than min_dimensions")
        _check_names(self.dtypes, "dtypes")
        _check_names(self.parameters, "parameters", allow_empty=True)
        _check_names(self.devices, "devices")
        if not isinstance(self.streaming, bool):
            raise TypeError("streaming must be a bool")
        _check_text(self.domain, "domain")


@dataclass(frozen=True, slots=True)
class Complexity:
    """Describe the asymptotic cost of one backend.

    The bounds are not performance claims. This record is experimental and may
    change between releases.

    Parameters
    ----------
    time : str
        Time bound, or ``"unknown"``.
    auxiliary_space : str
        Bound on memory used in addition to input and output, or ``"unknown"``.
    variables : str
        Definitions of the size variables used in the bounds.
    assumptions : str
        Assumptions under which the bounds hold.

    Raises
    ------
    ValueError
        If a field is blank or spans multiple lines.
    """

    time: str
    auxiliary_space: str
    variables: str
    assumptions: str

    def __post_init__(self) -> None:
        """Validate the complexity description.

        Parameters
        ----------
        self : Complexity
            Record to validate.
        """
        _check_text(self.time, "time")
        _check_text(self.auxiliary_space, "auxiliary_space")
        _check_text(self.variables, "variables")
        _check_text(self.assumptions, "assumptions")


@dataclass(frozen=True, slots=True)
class BackendInfo:
    """Describe one implementation of a method.

    This record is experimental and may change between releases.

    Parameters
    ----------
    name : str
        Label of the backend, unique within its method.
    implementation : str
        Location of the implementation as ``module.path:callable``. It is
        informational: do not import it directly, because it can change in
        any release.
    supports_vectorization : bool
        Whether this implementation processes arrays in bulk, without
        per-element Python calls. Accepting arrays alone is not sufficient.
    capabilities : Capabilities
        Verified inputs and execution modes.
    complexity : Complexity
        Asymptotic cost.
    dependency : OptionalDependency or None, default None
        External package that the backend needs, if any. It does not say
        whether the package is installed.

    Raises
    ------
    TypeError
        If a field has the wrong type.
    ValueError
        If the name or implementation location is malformed.
    """

    name: str
    implementation: str
    supports_vectorization: bool
    capabilities: Capabilities
    complexity: Complexity
    dependency: OptionalDependency | None = None

    def __post_init__(self) -> None:
        """Validate the metadata of a backend.

        Parameters
        ----------
        self : BackendInfo
            Record to validate.
        """
        _check_pattern(self.name, _LABEL_PATTERN, "backend name")
        if not isinstance(self.implementation, str) or not _IMPLEMENTATION_PATTERN.fullmatch(
            self.implementation
        ):
            raise ValueError("implementation must use the 'module.path:callable' format")
        if not isinstance(self.supports_vectorization, bool):
            raise TypeError("supports_vectorization must be a bool")
        if not isinstance(self.capabilities, Capabilities):
            raise TypeError("capabilities must be a Capabilities instance")
        if not isinstance(self.complexity, Complexity):
            raise TypeError("complexity must be a Complexity instance")
        if self.dependency is not None and not isinstance(self.dependency, OptionalDependency):
            raise TypeError("dependency must be an OptionalDependency instance or None")


@dataclass(frozen=True, slots=True)
class MethodInfo:
    """Describe one method provided by Axilentra.

    This record is experimental and may change between releases. The method
    identifier follows the method identifier policy.

    Parameters
    ----------
    id : str
        Canonical method identifier, such as ``"statistics.mean"``.
    catalog_ids : tuple of str
        Associated entries of the project's source catalog; may be empty.
    summary : str
        One-line description of the method.
    default_backend : str
        Name of the backend used when the caller does not select one.
    backends : tuple of BackendInfo
        Available implementations, with unique names.

    Raises
    ------
    TypeError
        If a field has the wrong type.
    ValueError
        If a field is malformed, backend names repeat, or the default backend
        is not listed.
    """

    id: str
    catalog_ids: tuple[str, ...]
    summary: str
    default_backend: str
    backends: tuple[BackendInfo, ...]

    def __post_init__(self) -> None:
        """Validate the metadata of a registered method.

        Parameters
        ----------
        self : MethodInfo
            Metadata instance to validate.
        """
        _check_pattern(self.id, _METHOD_ID_PATTERN, "canonical method identifier")

        if not isinstance(self.catalog_ids, tuple):
            raise TypeError("catalog_ids must be a tuple of catalog identifiers")
        if any(
            not isinstance(catalog_id, str) or not _CATALOG_ID_PATTERN.fullmatch(catalog_id)
            for catalog_id in self.catalog_ids
        ):
            raise ValueError("catalog_ids must contain identifiers such as 'C0001' or 'E0001'")
        if len(self.catalog_ids) != len(set(self.catalog_ids)):
            raise ValueError("catalog_ids must not contain duplicates")

        _check_text(self.summary, "summary")

        if not isinstance(self.backends, tuple) or any(
            not isinstance(backend, BackendInfo) for backend in self.backends
        ):
            raise TypeError("backends must be a tuple of BackendInfo instances")
        names = [backend.name for backend in self.backends]
        if len(names) != len(set(names)):
            raise ValueError("backends must not contain duplicate names")
        if self.default_backend not in names:
            raise ValueError(
                f"default_backend must name one of the backends: {self.default_backend!r}"
            )


@dataclass(frozen=True, slots=True)
class MethodAlias:
    """Keep a renamed method available under its previous identifier.

    Parameters
    ----------
    id : str
        Previously published canonical identifier.
    target : str
        Current canonical identifier of the same method.
    deprecated_in : str
        Release that deprecated the alias, as ``X.Y.Z``.
    earliest_removal : str
        Earliest release that may remove the alias, as ``X.Y.Z``.
    """

    id: str
    target: str
    deprecated_in: str
    earliest_removal: str

    def __post_init__(self) -> None:
        """Validate the alias and its deprecation period.

        Parameters
        ----------
        self : MethodAlias
            Record to validate.

        Raises
        ------
        ValueError
            If a field is malformed, the alias targets itself, or the removal
            release is too early, including when no other release can be
            published between deprecation and removal.
        """
        _check_pattern(self.id, _METHOD_ID_PATTERN, "alias identifier")
        _check_pattern(self.target, _METHOD_ID_PATTERN, "alias target")
        if self.id == self.target:
            raise ValueError(f"Alias must not target itself: {self.id!r}")
        deprecated = _parse_version(self.deprecated_in, "deprecated_in")
        removal = _parse_version(self.earliest_removal, "earliest_removal")
        if removal <= deprecated:
            raise ValueError("earliest_removal must be later than deprecated_in")
        if deprecated[0] >= 1 and removal[0] == deprecated[0]:
            raise ValueError("From 1.0, earliest_removal must be a later major version")
        if removal == (*deprecated[:2], deprecated[2] + 1):
            raise ValueError("There must be room for a release between the two versions")

    def can_be_removed_in(self, version: str, released: Collection[str]) -> bool:
        """Check whether a release may remove the alias.

        Comparing version numbers is not enough: the deprecation and, for
        ``0.x``, a later release that still had the alias must have been
        published. Exceptional removals for security or serious correctness
        problems are not covered.

        Parameters
        ----------
        self : MethodAlias
            Alias to check.
        version : str
            Release that would remove the alias, as ``X.Y.Z``.
        released : collection of str
            Versions that were actually published.

        Returns
        -------
        bool
            True if the ordinary deprecation period has been completed.

        Raises
        ------
        ValueError
            If a version is malformed.
        """
        candidate = _parse_version(version, "version")
        published = {_parse_version(item, "released version") for item in released}
        deprecated = _parse_version(self.deprecated_in, "deprecated_in")
        if candidate < _parse_version(self.earliest_removal, "earliest_removal"):
            return False
        if deprecated not in published:
            return False
        if deprecated[0] >= 1:
            return True
        return any(deprecated < item < candidate for item in published)


@dataclass(frozen=True, slots=True)
class RetiredMethod:
    """Reserve an identifier that is no longer available.

    Parameters
    ----------
    id : str
        Previously published canonical identifier.
    former_meaning : str
        One-line description of the method it named.
    successor : str or None, default None
        Identifier that replaced it, if any.
    """

    id: str
    former_meaning: str
    successor: str | None = None

    def __post_init__(self) -> None:
        """Validate the historical record.

        Parameters
        ----------
        self : RetiredMethod
            Record to validate.

        Raises
        ------
        ValueError
            If a field is malformed or the successor is the retired identifier.
        """
        _check_pattern(self.id, _METHOD_ID_PATTERN, "retired method identifier")
        _check_text(self.former_meaning, "former_meaning")
        if self.successor is not None:
            _check_pattern(self.successor, _METHOD_ID_PATTERN, "successor identifier")
            if self.successor == self.id:
                raise ValueError(f"Retired method must not succeed itself: {self.id!r}")


class MethodRegistry:
    """Hold validated method metadata indexed by canonical and catalog IDs."""

    def __init__(
        self,
        methods: Iterable[MethodInfo] = (),
        aliases: Iterable[MethodAlias] = (),
        retired: Iterable[RetiredMethod] = (),
    ) -> None:
        """Create read-only indexes for the supplied metadata.

        Parameters
        ----------
        self : MethodRegistry
            Registry being initialized.
        methods : iterable of MethodInfo, optional
            Methods to register; their canonical and catalog IDs must be unique.
        aliases : iterable of MethodAlias, optional
            Compatibility aliases; each must target a registered method.
        retired : iterable of RetiredMethod, optional
            Reserved identifiers that must not be used by a method or alias.

        Raises
        ------
        TypeError
            If an entry has the wrong type.
        ValueError
            If identifiers collide or an alias target is not registered.
        """
        by_id: dict[str, MethodInfo] = {}
        by_catalog_id: dict[str, MethodInfo] = {}
        alias_by_id: dict[str, MethodAlias] = {}
        retired_by_id: dict[str, RetiredMethod] = {}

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

        for alias in aliases:
            if not isinstance(alias, MethodAlias):
                raise TypeError("aliases must contain only MethodAlias instances")
            if alias.id in by_id:
                raise ValueError(f"Alias collides with a canonical identifier: {alias.id!r}")
            if alias.id in alias_by_id:
                raise ValueError(f"Duplicate alias identifier: {alias.id!r}")
            if alias.target not in by_id:
                raise ValueError(f"Alias target is not a registered method: {alias.target!r}")
            alias_by_id[alias.id] = alias

        for record in retired:
            if not isinstance(record, RetiredMethod):
                raise TypeError("retired must contain only RetiredMethod instances")
            if record.id in retired_by_id:
                raise ValueError(f"Duplicate retired identifier: {record.id!r}")
            if record.id in by_id or record.id in alias_by_id:
                raise ValueError(f"Retired identifier must not be reused: {record.id!r}")
            retired_by_id[record.id] = record

        self._by_id: Mapping[str, MethodInfo] = MappingProxyType(by_id)
        self._by_catalog_id: Mapping[str, MethodInfo] = MappingProxyType(by_catalog_id)
        self._alias_by_id: Mapping[str, MethodAlias] = MappingProxyType(alias_by_id)
        self._retired_by_id: Mapping[str, RetiredMethod] = MappingProxyType(retired_by_id)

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
        """Return a method by canonical identifier or active alias.

        This lookup does not announce deprecated aliases; see `get_alias`.

        Parameters
        ----------
        self : MethodRegistry
            Registry to search.
        method_id : str
            Canonical identifier of the method, or an active alias.

        Raises
        ------
        TypeError
            If ``method_id`` is not a string.
        UnknownMethodError
            If ``method_id`` is not registered or has been retired.
        """
        if not isinstance(method_id, str):
            raise TypeError("method_id must be a string")
        alias = self._alias_by_id.get(method_id)
        method = self._by_id.get(method_id if alias is None else alias.target)
        if method is not None:
            return method

        message = f"Unknown method: {method_id!r}"
        record = self._retired_by_id.get(method_id)
        if record is not None:
            message = f"Method is no longer available: {method_id!r}"
            if record.successor is not None:
                message += f"; use {record.successor!r} instead"
        raise UnknownMethodError(message)

    def get_alias(self, method_id: str) -> MethodAlias | None:
        """Return the active alias with the given identifier, if any.

        Parameters
        ----------
        self : MethodRegistry
            Registry to search.
        method_id : str
            Identifier to look up.
        """
        return self._alias_by_id.get(method_id)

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


_REAL_DTYPES = (
    "bool",
    "int8",
    "int16",
    "int32",
    "int64",
    "uint8",
    "uint16",
    "uint32",
    "uint64",
    "float16",
    "float32",
    "float64",
)

_METHODS: tuple[MethodInfo, ...] = (
    MethodInfo(
        id="statistics.mean",
        catalog_ids=("E0273",),
        summary="Computes the arithmetic mean of real numbers.",
        default_backend="native",
        backends=(
            BackendInfo(
                name="native",
                implementation="axilentra.statistics._mean_native:mean",
                supports_vectorization=False,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one real number; infinities and NaN propagate.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(1)",
                    variables="n is the number of values.",
                    assumptions=(
                        "Values fit in 64 bits; finite values do not overflow. The number of "
                        "partial sums is bounded by the exponent range of double precision."
                    ),
                ),
            ),
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._mean_numpy:mean",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one real number per mean; infinities and NaN propagate.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(1) for arrays with finite means, otherwise O(n)",
                    variables="n is the total number of values.",
                    assumptions=(
                        "Excludes the output. Input other than NumPy arrays is first converted "
                        "to an array of n values."
                    ),
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.quantile",
        catalog_ids=("C0172", "E0279"),
        summary="Computes empirical quantiles with linear interpolation.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._quantile_numpy:quantile",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one real number per sample; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the total number of values.",
                    assumptions="The number of probabilities is fixed. Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.interquartile_range",
        catalog_ids=("C0292",),
        summary="Computes the difference between the third and first quartiles.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._interquartile_range_numpy:interquartile_range",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one real number per sample; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the total number of values.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.median_absolute_deviation",
        catalog_ids=("C0351",),
        summary="Computes the median absolute deviation from the median.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._median_absolute_deviation_numpy:median_absolute_deviation",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one real number per sample; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the total number of values.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.trimmed_mean",
        catalog_ids=("E0283",),
        summary="Computes the mean without the smallest and largest values.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._trimmed_mean_numpy:trimmed_mean",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one real number per sample; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the total number of values.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.rolling_median_absolute_deviation",
        catalog_ids=("C0575",),
        summary="Computes the median absolute deviation of each window of values.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._rolling_median_absolute_deviation_numpy:rolling_median_absolute_deviation",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one real number per sample; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n w)",
                    auxiliary_space="O(n + w)",
                    variables="n is the total number of values and w the length of a window.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.zscore",
        catalog_ids=("C0763",),
        summary="Computes deviations from the mean in standard deviations.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._zscore_numpy:zscore",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis", "ddof"),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least two different finite numbers per sample; otherwise NaN.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the total number of values.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.covariance_matrix",
        catalog_ids=("C0348",),
        summary="Computes the covariance matrix of the columns of a table.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._covariance_matrix_numpy:covariance_matrix",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("ddof",),
                    devices=("cpu",),
                    streaming=False,
                    domain="More observations than ddof; NaN affects only its own variable.",
                ),
                complexity=Complexity(
                    time="O(n d^2)",
                    auxiliary_space="O(n d + d^2)",
                    variables="n is the number of observations and d the number of variables.",
                    assumptions="Matrix products take cubic time. Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.ledoit_wolf_covariance",
        catalog_ids=("C0319",),
        summary="Computes the covariance estimate of Ledoit and Wolf.",
        default_backend="sklearn",
        backends=(
            BackendInfo(
                name="sklearn",
                implementation=(
                    "axilentra.statistics._ledoit_wolf_covariance_sklearn:ledoit_wolf_covariance"
                ),
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; at least two observations.",
                ),
                complexity=Complexity(
                    time="O(n d^2)",
                    auxiliary_space="O(n d + d^2)",
                    variables="n is the number of observations and d the number of variables.",
                    assumptions="None.",
                ),
                dependency=OptionalDependency(
                    package="scikit-learn", import_name="sklearn", extra="scikit-learn"
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.minimum_covariance_determinant",
        catalog_ids=("C0391",),
        summary="Estimates a center and a covariance matrix that resist outliers.",
        default_backend="scipy",
        backends=(
            BackendInfo(
                name="scipy",
                implementation=(
                    "axilentra.statistics._minimum_covariance_determinant_scipy:minimum_covariance_determinant"
                ),
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("seed",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; most observations vary in every direction.",
                ),
                complexity=Complexity(
                    time="O(s n p^2)",
                    auxiliary_space="O(n p)",
                    variables="n is the number of observations, p of variables and s of steps.",
                    assumptions="The number of steps depends on the data.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.graphical_lasso",
        catalog_ids=("C0243",),
        summary="Estimates a covariance matrix whose inverse contains zeros.",
        default_backend="sklearn",
        backends=(
            BackendInfo(
                name="sklearn",
                implementation=("axilentra.statistics._graphical_lasso_sklearn:graphical_lasso"),
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; no constant variable.",
                ),
                complexity=Complexity(
                    time="O(n d^2 + s d^3)",
                    auxiliary_space="O(n d + d^2)",
                    variables="n is the number of observations, d of variables and s of steps.",
                    assumptions="The number of steps depends on the data and the penalty.",
                ),
                dependency=OptionalDependency(
                    package="scikit-learn", import_name="sklearn", extra="scikit-learn"
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.gaussian_mixture",
        catalog_ids=("C0228",),
        summary="Fits a mixture of normal distributions with diagonal covariances.",
        default_backend="sklearn",
        backends=(
            BackendInfo(
                name="sklearn",
                implementation=("axilentra.statistics._gaussian_mixture_sklearn:gaussian_mixture"),
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("seed",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; no constant variable; no group of equal values.",
                ),
                complexity=Complexity(
                    time="O(s n k d)",
                    auxiliary_space="O(n (k + d))",
                    variables=(
                        "n is the number of observations, d of variables, k of components "
                        "and s of steps."
                    ),
                    assumptions="The number of steps depends on the data.",
                ),
                dependency=OptionalDependency(
                    package="scikit-learn", import_name="sklearn", extra="scikit-learn"
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.independent_component_analysis",
        catalog_ids=("C0279",),
        summary="Separates a table into sources that are as independent as possible.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation=(
                    "axilentra.statistics._independent_component_analysis_numpy:independent_component_analysis"
                ),
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("seed",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite, linearly independent variables; at most one normal source.",
                ),
                complexity=Complexity(
                    time="O(s (n d^2 + d^3))",
                    auxiliary_space="O(n d)",
                    variables="n is the number of observations, d of variables and s of steps.",
                    assumptions="The number of steps depends on the data.",
                ),
            ),
            BackendInfo(
                name="picard",
                implementation=(
                    "axilentra.statistics._independent_component_analysis_picard:independent_component_analysis"
                ),
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("seed",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite, linearly independent variables; at most one normal source.",
                ),
                complexity=Complexity(
                    time="O(s (n d^2 + d^3))",
                    auxiliary_space="O(n d)",
                    variables="n is the number of observations, d of variables and s of steps.",
                    assumptions="The number of steps depends on the data.",
                ),
                dependency=OptionalDependency(
                    package="python-picard", import_name="picard", extra="picard"
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.correlation_matrix",
        catalog_ids=("C0344",),
        summary="Computes the Pearson correlation matrix of the columns of a table.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._correlation_matrix_numpy:correlation_matrix",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Variables that are not constant; otherwise NaN for that variable.",
                ),
                complexity=Complexity(
                    time="O(n d^2)",
                    auxiliary_space="O(n d + d^2)",
                    variables="n is the number of observations and d the number of variables.",
                    assumptions="Matrix products take cubic time. Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.cross_correlation_matrix",
        catalog_ids=("C0345",),
        summary="Computes the correlations between the columns of two tables.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._cross_correlation_matrix_numpy:cross_correlation_matrix",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Variables that are not constant; otherwise NaN for that variable.",
                ),
                complexity=Complexity(
                    time="O(n p q)",
                    auxiliary_space="O(n (p + q))",
                    variables="n observations; x has p variables and y has q variables.",
                    assumptions="Matrix products take cubic time. Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.lagged_correlation_matrix",
        catalog_ids=("C0316", "C0349"),
        summary="Computes correlations between the columns of a table with a time lag.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._lagged_correlation_matrix_numpy:lagged_correlation_matrix",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Variables that are not constant; otherwise NaN for that variable.",
                ),
                complexity=Complexity(
                    time="O(k n p^2)",
                    auxiliary_space="O(n p + p^2)",
                    variables="n is the number of times, p of variables and k of lags.",
                    assumptions="Matrix products take cubic time. Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.hotelling_t_squared",
        catalog_ids=("C0275",),
        summary="Computes Hotelling's T-squared statistic of one sample.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._hotelling_t_squared_numpy:hotelling_t_squared",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values that vary in every direction; more rows than columns.",
                ),
                complexity=Complexity(
                    time="O(n p^2)",
                    auxiliary_space="O(n p)",
                    variables="n is the number of observations and p the number of variables.",
                    assumptions="Dense singular value decomposition.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.singular_value_decomposition",
        catalog_ids=("C0659", "E0284"),
        summary="Computes the reduced singular value decomposition of a matrix.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._singular_value_decomposition_numpy:singular_value_decomposition",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values.",
                ),
                complexity=Complexity(
                    time="O(n d min(n, d))",
                    auxiliary_space="O(n d)",
                    variables="n is the number of rows and d the number of columns.",
                    assumptions="The number of iterations per singular value is bounded.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.principal_component_analysis",
        catalog_ids=("C0466", "E0281"),
        summary="Finds the directions of the largest variance in a table.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._principal_component_analysis_numpy:principal_component_analysis",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values and at least two observations.",
                ),
                complexity=Complexity(
                    time="O(n d min(n, d))",
                    auxiliary_space="O(n d)",
                    variables="n is the number of observations and d the number of variables.",
                    assumptions="The number of iterations per singular value is bounded.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.low_rank_approximation",
        catalog_ids=("E0278",),
        summary="Computes the closest matrix of a given rank.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._low_rank_approximation_numpy:low_rank_approximation",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values.",
                ),
                complexity=Complexity(
                    time="O(n d min(n, d))",
                    auxiliary_space="O(n d)",
                    variables="n is the number of rows and d the number of columns.",
                    assumptions="The number of iterations per singular value is bounded.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.optimal_singular_value_threshold",
        catalog_ids=("E0280",),
        summary="Computes the limit between singular values of a signal and of noise.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._optimal_singular_value_threshold_numpy:optimal_singular_value_threshold",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("noise_level",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; not one row or column if the noise is estimated.",
                ),
                complexity=Complexity(
                    time="O(n d min(n, d))",
                    auxiliary_space="O(n d)",
                    variables="n is the number of rows and d the number of columns.",
                    assumptions="The number of iterations per singular value is bounded.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.singular_value_shrinkage",
        catalog_ids=("E0282",),
        summary="Removes noise from a matrix by reducing its singular values.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._singular_value_shrinkage_numpy:singular_value_shrinkage",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("noise_level",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; not one row or column if the noise is estimated.",
                ),
                complexity=Complexity(
                    time="O(n d min(n, d))",
                    auxiliary_space="O(n d)",
                    variables="n is the number of rows and d the number of columns.",
                    assumptions="The number of iterations per singular value is bounded.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.robust_principal_component_analysis",
        catalog_ids=("C0573",),
        summary="Splits a matrix into a part of low rank and a few large errors.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._robust_principal_component_analysis_numpy:robust_principal_component_analysis",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("penalty",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values.",
                ),
                complexity=Complexity(
                    time="O(s n d min(n, d))",
                    auxiliary_space="O(n d)",
                    variables="n is the number of rows, d of columns and s of steps.",
                    assumptions="The number of steps depends on the data.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.nonnegative_matrix_factorization",
        catalog_ids=("C0427",),
        summary="Describes a table as a sum of parts without negative numbers.",
        default_backend="sklearn",
        backends=(
            BackendInfo(
                name="sklearn",
                implementation="axilentra.statistics._nonnegative_matrix_factorization_sklearn:nonnegative_matrix_factorization",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("seed",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values that are at least 0.",
                ),
                complexity=Complexity(
                    time="O(s n k d)",
                    auxiliary_space="O(n d + (n + d) k)",
                    variables=(
                        "n is the number of rows, d of columns, k of components and s of steps."
                    ),
                    assumptions="The number of steps depends on the data.",
                ),
                dependency=OptionalDependency(
                    package="scikit-learn", import_name="sklearn", extra="scikit-learn"
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.cumulant",
        catalog_ids=("C0313",),
        summary="Computes a cumulant of any order from the central moments.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._cumulant_numpy:cumulant",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one value; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n k + k^2)",
                    auxiliary_space="O(n)",
                    variables="n is the number of values and k the order.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.skewness",
        catalog_ids=("E0359",),
        summary="Computes the skewness, the normalized cumulant of order 3.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._normalized_cumulant_numpy:skewness",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one value; NaN for equal values; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of values.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.kurtosis",
        catalog_ids=("E0360",),
        summary="Computes the excess kurtosis, the normalized cumulant of order 4.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._normalized_cumulant_numpy:kurtosis",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one value; NaN for equal values; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of values.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.pentosis",
        catalog_ids=("E0361",),
        summary="Computes the pentosis, the normalized cumulant of order 5.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._normalized_cumulant_numpy:pentosis",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one value; NaN for equal values; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of values.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.hexosis",
        catalog_ids=("E0362",),
        summary="Computes the hexosis, the normalized cumulant of order 6.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._normalized_cumulant_numpy:hexosis",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one value; NaN for equal values; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of values.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.heptosis",
        catalog_ids=("E0363",),
        summary="Computes the heptosis, the normalized cumulant of order 7.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._normalized_cumulant_numpy:heptosis",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one value; NaN for equal values; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of values.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.octosis",
        catalog_ids=("E0364",),
        summary="Computes the octosis, the normalized cumulant of order 8.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._normalized_cumulant_numpy:octosis",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one value; NaN for equal values; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of values.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.moment_cumulant_conversion",
        catalog_ids=("E0365",),
        summary="Converts moments into cumulants and cumulants into moments.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._moment_cumulant_conversion_numpy:moment_cumulant_conversion",
                supports_vectorization=False,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one finite value; order 0 is not included.",
                ),
                complexity=Complexity(
                    time="O(n^2)",
                    auxiliary_space="O(n)",
                    variables="n is the number of orders.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.expectile",
        catalog_ids=("C0191",),
        summary="Computes an expectile, a generalization of the mean.",
        default_backend="scipy",
        backends=(
            BackendInfo(
                name="scipy",
                implementation="axilentra.statistics._expectile_scipy:expectile",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least one value; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n k)",
                    auxiliary_space="O(n)",
                    variables="n is the number of values and k the number of solver steps.",
                    assumptions="k does not grow with n. Excludes the output.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.kernel_density",
        catalog_ids=("C0301", "C0303"),
        summary="Estimates a probability density with Gaussian kernels.",
        default_backend="scipy",
        backends=(
            BackendInfo(
                name="scipy",
                implementation="axilentra.statistics._kernel_density_scipy:kernel_density",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("bandwidth_factor",),
                    devices=("cpu",),
                    streaming=False,
                    domain=(
                        "Finite values that vary in every direction, "
                        "and finite points with the same variables."
                    ),
                ),
                complexity=Complexity(
                    time="O(n m d + n d^2)",
                    auxiliary_space="O((n + m) d)",
                    variables="n is the number of observations, m of points and d of variables.",
                    assumptions="Excludes the output.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.isotonic_regression",
        catalog_ids=("E0275",),
        summary="Fits values that never decrease when x increases.",
        default_backend="scipy",
        backends=(
            BackendInfo(
                name="scipy",
                implementation="axilentra.statistics._shape_regression_scipy:isotonic_regression",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=("increasing",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values of x and y.",
                ),
                complexity=Complexity(
                    time="O(n log n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of observations.",
                    assumptions="A comparison sort orders x.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.convex_regression",
        catalog_ids=("E0274",),
        summary="Fits values on a curve whose slope never decreases.",
        default_backend="scipy",
        backends=(
            BackendInfo(
                name="scipy",
                implementation="axilentra.statistics._shape_regression_scipy:convex_regression",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=("convex",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values of x and y.",
                ),
                complexity=Complexity(
                    time="O(n log n + s n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of observations and s of steps.",
                    assumptions="The data determine the steps. Excludes the knots of all steps.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.lepski_selection",
        catalog_ids=("E0276",),
        summary="Selects the widest window up to which all estimates agree.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._lepski_selection_numpy:lepski_selection",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; standard errors are not negative.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of estimates.",
                    assumptions="None.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.local_polynomial_bandwidth",
        catalog_ids=("E0277",),
        summary="Selects the bandwidth that best predicts observations from their neighbors.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._local_polynomial_bandwidth_numpy:local_polynomial_bandwidth",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=("degree",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; a bandwidth gives every observation enough neighbors.",
                ),
                complexity=Complexity(
                    time="O(k n m (p + 1)^2)",
                    auxiliary_space="O(k n + m p)",
                    variables="n observations, m in the largest window, k bandwidths, degree p.",
                    assumptions="Excludes blocks of a limited size.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.quantile_regression",
        catalog_ids=("C0536", "C0502"),
        summary="Fits a linear model for a quantile of the response.",
        default_backend="scipy",
        backends=(
            BackendInfo(
                name="scipy",
                implementation="axilentra.statistics._quantile_regression_scipy:quantile_regression",
                supports_vectorization=False,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain=(
                        "Finite values; the variables vary in every direction. "
                        "The response has one dimension."
                    ),
                ),
                complexity=Complexity(
                    time="O(s n p^2)",
                    auxiliary_space="O(n p)",
                    variables="n is the number of observations, p of variables and s of steps.",
                    assumptions="The number of steps depends on the data; p is less than n.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.conditional_distribution",
        catalog_ids=("C0088",),
        summary="Computes the distribution of y for observations with a similar x.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._conditional_numpy:conditional_distribution",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="x is finite, and each point has an observation; NaN in y propagates.",
                ),
                complexity=Complexity(
                    time="O((n + m) log n + k (n + m))",
                    auxiliary_space="O(n + m)",
                    variables="n is the number of observations, m of points and k of thresholds.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.conditional_quantile",
        catalog_ids=("C0092",),
        summary="Computes quantiles of y for observations with a similar x.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._conditional_numpy:conditional_quantile",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="x is finite, and each point has an observation; NaN in y propagates.",
                ),
                complexity=Complexity(
                    time="O((n + m) log(n + m) + s)",
                    auxiliary_space="O(n + m)",
                    variables="n observations, m points and s observations of all points together.",
                    assumptions="The number of probabilities is fixed. Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.energy_distance",
        catalog_ids=("C0173", "C0174"),
        summary="Computes the energy distance between the distributions of two samples.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._energy_distance_numpy:energy_distance",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; otherwise NaN. Both samples have the same variables.",
                ),
                complexity=Complexity(
                    time="O(n^2 d)",
                    auxiliary_space="O(n d)",
                    variables="n is the number of all observations and d the number of variables.",
                    assumptions="O(n log n) time for one variable.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.kolmogorov_smirnov_distance",
        catalog_ids=("E0366",),
        summary="Computes the largest difference between two empirical distribution functions.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._distribution_comparison_numpy:kolmogorov_smirnov_distance",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Infinite values count as extreme ones; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n log n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of all observations.",
                    assumptions="Sorts all values.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.cramer_distance",
        catalog_ids=("E0367",),
        summary="Computes the root of the integrated squared difference of two distributions.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._distribution_comparison_numpy:cramer_distance",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; otherwise NaN.",
                ),
                complexity=Complexity(
                    time="O(n log n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of all observations.",
                    assumptions="Sorts all values.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.levy_distance",
        catalog_ids=("E0368",),
        summary="Computes the Lévy distance between the distributions of two samples.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._distribution_comparison_numpy:levy_distance",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; otherwise NaN.",
                ),
                complexity=Complexity(
                    time="O(n log n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of all observations.",
                    assumptions="Sorts all values.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.cramer_von_mises_criterion",
        catalog_ids=("E0369",),
        summary="Computes the two-sample Cramér-von Mises criterion.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._distribution_comparison_numpy:cramer_von_mises_criterion",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Infinite values count as extreme ones; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n log n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of all observations.",
                    assumptions="Sorts all values.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.anderson_darling_criterion",
        catalog_ids=("E0370",),
        summary="Computes the two-sample Anderson-Darling criterion.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._distribution_comparison_numpy:anderson_darling_criterion",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Infinite values count as extreme ones; NaN propagates.",
                ),
                complexity=Complexity(
                    time="O(n log n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of all observations.",
                    assumptions="Sorts all values.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.empirical_characteristic_function",
        catalog_ids=("C0169",),
        summary="Computes the characteristic function of a sample.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._empirical_characteristic_function_numpy:empirical_characteristic_function",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; otherwise NaN.",
                ),
                complexity=Complexity(
                    time="O(n m d)",
                    auxiliary_space="O((n + m) d)",
                    variables="n is the number of observations, m of points and d of variables.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.kernel_mean_embedding",
        catalog_ids=("C0305",),
        summary="Computes the mean similarity between a sample and each point.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._kernel_mean_embedding_numpy:kernel_mean_embedding",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("kernel",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; otherwise NaN.",
                ),
                complexity=Complexity(
                    time="O(n m d)",
                    auxiliary_space="O((n + m) d)",
                    variables="n is the number of observations, m of points and d of variables.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.distance_correlation",
        catalog_ids=("C0126",),
        summary="Computes the distance correlation of two data sets.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._distance_correlation_numpy:distance_correlation",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; otherwise NaN. Both have equally many observations.",
                ),
                complexity=Complexity(
                    time="O(n^2 d)",
                    auxiliary_space="O(n d)",
                    variables="n is the number of observations and d the number of all variables.",
                    assumptions="All pairs of observations are compared.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="statistics.distance_correlation_matrix",
        catalog_ids=("C0127",),
        summary="Computes the distance correlation matrix of the columns of a table.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.statistics._distance_correlation_matrix_numpy:distance_correlation_matrix",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values; otherwise NaN for that variable.",
                ),
                complexity=Complexity(
                    time="O(n^2 d^2)",
                    auxiliary_space="O(n d + d^2)",
                    variables="n is the number of observations and d the number of variables.",
                    assumptions="Matrix products take cubic time. Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.edgeworth_expansion",
        catalog_ids=("E0371",),
        summary="Approximates a density from its cumulants, with the terms ordered by size.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._cumulant_expansions_numpy:edgeworth_expansion",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite points, and finite cumulants with a positive variance.",
                ),
                complexity=Complexity(
                    time="O(K^3 + m K)",
                    auxiliary_space="O(K^2 + m)",
                    variables="K is the number of cumulants and m of points.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.gram_charlier_expansion",
        catalog_ids=("E0372",),
        summary="Approximates a density from its cumulants, with the terms ordered by degree.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._cumulant_expansions_numpy:gram_charlier_expansion",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite points, and finite cumulants with a positive variance.",
                ),
                complexity=Complexity(
                    time="O(K^2 + m K)",
                    auxiliary_space="O(K + m)",
                    variables="K is the number of cumulants and m of points.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.gauss_hermite_series",
        catalog_ids=("E0373",),
        summary="Estimates a density from data by a sum of Hermite functions.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._gauss_hermite_series_numpy:gauss_hermite_series",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite values that are not all equal, and finite points.",
                ),
                complexity=Complexity(
                    time="O((n + m) (d + 1))",
                    auxiliary_space="O(n + m)",
                    variables="n is the number of values, m of points, and d is the degree.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.hellinger_distance",
        catalog_ids=("C0258",),
        summary="Measures how much two discrete distributions differ.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._hellinger_distance_numpy:hellinger_distance",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=tuple(name for name in _REAL_DTYPES if name != "bool"),
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Probabilities of the same cells, each with the sum 1.",
                ),
                complexity=Complexity(
                    time="O(k)",
                    auxiliary_space="O(k)",
                    variables="k is the number of cells.",
                    assumptions="None.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.total_variation_distance",
        catalog_ids=("E0374",),
        summary="Measures the share of probability that differs between two distributions.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._total_variation_distance_numpy:total_variation_distance",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=tuple(name for name in _REAL_DTYPES if name != "bool"),
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Probabilities of the same cells, each with the sum 1.",
                ),
                complexity=Complexity(
                    time="O(k)",
                    auxiliary_space="O(k)",
                    variables="k is the number of cells.",
                    assumptions="None.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.bhattacharyya_distance",
        catalog_ids=("E0375",),
        summary="Measures how little two discrete distributions overlap.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._bhattacharyya_distance_numpy:bhattacharyya_distance",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=tuple(name for name in _REAL_DTYPES if name != "bool"),
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Probabilities of the same cells, each with the sum 1.",
                ),
                complexity=Complexity(
                    time="O(k)",
                    auxiliary_space="O(k)",
                    variables="k is the number of cells.",
                    assumptions="None.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.minkowski_distance",
        catalog_ids=("E0376",),
        summary="Measures how much two distributions differ, with a chosen power.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._minkowski_distance_numpy:minkowski_distance",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=tuple(name for name in _REAL_DTYPES if name != "bool"),
                    parameters=("widths",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Probabilities of the same cells, each with the sum 1; positive widths.",
                ),
                complexity=Complexity(
                    time="O(k)",
                    auxiliary_space="O(k)",
                    variables="k is the number of cells.",
                    assumptions="None.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.akaike_weights",
        catalog_ids=("E0142",),
        summary="Computes weights of models from an information criterion.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._model_combination_numpy:akaike_weights",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Values without NaN and minus infinity, at least one of them finite.",
                ),
                complexity=Complexity(
                    time="O(k)",
                    auxiliary_space="O(k)",
                    variables="k is the number of models.",
                    assumptions="None.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.inverse_error_weighting",
        catalog_ids=("E0145",),
        summary="Weights models in inverse proportion to their mean square errors.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._model_combination_numpy:inverse_error_weighting",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite errors; each model has at least one error other than 0.",
                ),
                complexity=Complexity(
                    time="O(n k)",
                    auxiliary_space="O(n k)",
                    variables="n is the number of observations and k of models.",
                    assumptions="None.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.bates_granger_combination",
        catalog_ids=("E0143",),
        summary="Finds the weights of models with the smallest mean square error together.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._model_combination_numpy:bates_granger_combination",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite, linearly independent errors of fewer models than observations.",
                ),
                complexity=Complexity(
                    time="O(n k^2)",
                    auxiliary_space="O(n k)",
                    variables="n is the number of observations and k of models.",
                    assumptions="None.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.bayesian_model_averaging",
        catalog_ids=("C0049", "C0050"),
        summary="Combines the predictions of models by their probabilities.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._model_combination_numpy:bayesian_model_averaging",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("prior",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite means and variances, and at least one possible model.",
                ),
                complexity=Complexity(
                    time="O(m k)",
                    auxiliary_space="O(m k)",
                    variables="m is the number of predicted points and k of models.",
                    assumptions="The evidence of each model is known.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.interval_intersection",
        catalog_ids=("E0144",),
        summary="Finds the numbers that belong to all given intervals.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._interval_intersection_numpy:interval_intersection",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("axis",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Lower ends that do not exceed the upper ends.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of intervals.",
                    assumptions="None.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.dempster_shafer_combination",
        catalog_ids=("C0117",),
        summary="Combines the evidence of independent sources with Dempster's rule.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._dempster_shafer_combination_numpy:dempster_shafer_combination",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=tuple(name for name in _REAL_DTYPES if name != "bool"),
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Masses of 2^d subsets, with the sum 1 for each source.",
                ),
                complexity=Complexity(
                    time="O(n * 3^d)",
                    auxiliary_space="O(n * 2^d)",
                    variables="n is the number of sources, d the number of possible outcomes.",
                    assumptions="None.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.interval_probability_expectation",
        catalog_ids=("C0282",),
        summary="Finds the limits of an expected value for intervals of probabilities.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._interval_probability_expectation_numpy:interval_probability_expectation",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="Intervals of probabilities that at least one distribution fits.",
                ),
                complexity=Complexity(
                    time="O(n log n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of outcomes.",
                    assumptions="None.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.polynomial_chaos_basis",
        catalog_ids=("C0485",),
        summary="Computes the polynomials of a polynomial chaos expansion.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._polynomial_chaos_basis_numpy:polynomial_chaos_basis",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("polynomials",),
                    devices=("cpu",),
                    streaming=False,
                    domain="Finite points; from -1 to 1 for Legendre polynomials.",
                ),
                complexity=Complexity(
                    time="O(n d p)",
                    auxiliary_space="O(n p)",
                    variables="n is the number of points, d of variables, and p of polynomials.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.student_t_distribution",
        catalog_ids=("C0648",),
        summary="Creates Student's t-distribution.",
        default_backend="scipy",
        backends=(
            BackendInfo(
                name="scipy",
                implementation="axilentra.probability._classical_distributions_scipy:student_t_distribution",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=0,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("location", "scale"),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least 0.1 degrees of freedom.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of points.",
                    assumptions="Excludes the output.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="probability.skewed_student_t_distribution",
        catalog_ids=("C0616",),
        summary="Creates the skewed t-distribution of Hansen.",
        default_backend="scipy",
        backends=(
            BackendInfo(
                name="scipy",
                implementation="axilentra.probability._classical_distributions_scipy:skewed_student_t_distribution",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=0,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("location", "scale"),
                    devices=("cpu",),
                    streaming=False,
                    domain="More than 2 degrees of freedom.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of points.",
                    assumptions="Excludes the output.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="probability.generalized_error_distribution",
        catalog_ids=("C0230",),
        summary="Creates the generalized error distribution.",
        default_backend="scipy",
        backends=(
            BackendInfo(
                name="scipy",
                implementation="axilentra.probability._classical_distributions_scipy:generalized_error_distribution",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=0,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("location", "scale"),
                    devices=("cpu",),
                    streaming=False,
                    domain="A shape up to 20.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of points.",
                    assumptions="Excludes the output.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="probability.johnson_su_distribution",
        catalog_ids=("C0295",),
        summary="Creates the Johnson SU distribution.",
        default_backend="scipy",
        backends=(
            BackendInfo(
                name="scipy",
                implementation="axilentra.probability._classical_distributions_scipy:johnson_su_distribution",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=0,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("location", "scale"),
                    devices=("cpu",),
                    streaming=False,
                    domain="A positive tail parameter.",
                ),
                complexity=Complexity(
                    time="O(n)",
                    auxiliary_space="O(n)",
                    variables="n is the number of points.",
                    assumptions="Excludes the output.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="probability.generalized_hyperbolic_distribution",
        catalog_ids=("C0234",),
        summary="Creates the generalized hyperbolic distribution.",
        default_backend="scipy",
        backends=(
            BackendInfo(
                name="scipy",
                implementation="axilentra.probability._hyperbolic_distributions_scipy:generalized_hyperbolic_distribution",
                supports_vectorization=False,
                capabilities=Capabilities(
                    min_dimensions=0,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("location", "scale"),
                    devices=("cpu",),
                    streaming=False,
                    domain=(
                        "Orders from -10 to 10, tail parameters from 0.01 to 10,000, a skewness "
                        "up to 99% of the tail parameter, and a standard deviation up to 5,000 "
                        "times the scale."
                    ),
                ),
                complexity=Complexity(
                    time="O(n k)",
                    auxiliary_space="O(n)",
                    variables="n is the number of points and k of density evaluations for each.",
                    assumptions="k does not grow with n. Excludes the output.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="probability.normal_inverse_gaussian_distribution",
        catalog_ids=("C0431",),
        summary="Creates the normal inverse Gaussian distribution.",
        default_backend="scipy",
        backends=(
            BackendInfo(
                name="scipy",
                implementation="axilentra.probability._hyperbolic_distributions_scipy:generalized_hyperbolic_distribution",
                supports_vectorization=False,
                capabilities=Capabilities(
                    min_dimensions=0,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("location", "scale"),
                    devices=("cpu",),
                    streaming=False,
                    domain=(
                        "Tail parameters from 0.01 to 10,000, a skewness up to 99% of the tail "
                        "parameter, and a standard deviation up to 5,000 times the scale."
                    ),
                ),
                complexity=Complexity(
                    time="O(n k)",
                    auxiliary_space="O(n)",
                    variables="n is the number of points and k of density evaluations for each.",
                    assumptions="k does not grow with n. Excludes the output.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="probability.stable_distribution",
        catalog_ids=("C0014", "C0581"),
        summary="Creates a stable distribution, also called alpha-stable or Lévy stable.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._stable_distribution_numpy:stable_distribution",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=0,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("location", "scale", "parameterization"),
                    devices=("cpu",),
                    streaming=False,
                    domain="A stability from 0.1 to 2.",
                ),
                complexity=Complexity(
                    time="O(n k)",
                    auxiliary_space="O(n)",
                    variables="n is the number of points and k of nodes for each.",
                    assumptions="k does not grow with n. Excludes the output.",
                ),
            ),
            BackendInfo(
                name="scipy",
                implementation="axilentra.probability._stable_distribution_scipy:stable_distribution",
                supports_vectorization=False,
                capabilities=Capabilities(
                    min_dimensions=0,
                    max_dimensions=None,
                    dtypes=_REAL_DTYPES,
                    parameters=("location", "scale", "parameterization"),
                    devices=("cpu",),
                    streaming=False,
                    domain="A stability of 1, or from 0.1 to 2 and at least 0.007 away from 1.",
                ),
                complexity=Complexity(
                    time="O(n k)",
                    auxiliary_space="O(n)",
                    variables="n is the number of points and k of density evaluations for each.",
                    assumptions="k does not grow with n. Excludes the output.",
                ),
                dependency=OptionalDependency(package="scipy", import_name="scipy", extra="scipy"),
            ),
        ),
    ),
    MethodInfo(
        id="probability.empirical_copula",
        catalog_ids=("C0170", "C0096"),
        summary="Computes how often several variables are low at the same time.",
        default_backend="numpy",
        backends=(
            BackendInfo(
                name="numpy",
                implementation="axilentra.probability._empirical_copula_numpy:empirical_copula",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=(),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least two variables, and points from 0 to 1.",
                ),
                complexity=Complexity(
                    time="O(d n log n + m n d)",
                    auxiliary_space="O(n d + m d)",
                    variables="n is the number of observations, d of variables, and m of points.",
                    assumptions="Excludes the output.",
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.vine_copula",
        catalog_ids=("C0715",),
        summary="Describes the dependence of several variables by a copula for each pair.",
        default_backend="pyvinecopulib",
        backends=(
            BackendInfo(
                name="pyvinecopulib",
                implementation="axilentra.probability._vine_copula_pyvinecopulib:vine_copula",
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=2,
                    max_dimensions=2,
                    dtypes=_REAL_DTYPES,
                    parameters=("structure", "criterion"),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least 10 rows, and points from 0 to 1.",
                ),
                complexity=Complexity(
                    time="O(s n d^2 + m d^2)",
                    auxiliary_space="O(n d + m d + d^2)",
                    variables=(
                        "n is the number of observations, d of variables, m of points, and s of "
                        "steps of the optimization."
                    ),
                    assumptions="The number of steps depends on the data.",
                ),
                dependency=OptionalDependency(
                    package="pyvinecopulib", import_name="pyvinecopulib", extra="pyvinecopulib"
                ),
            ),
        ),
    ),
    MethodInfo(
        id="probability.no_u_turn_sampling",
        catalog_ids=("C0380",),
        summary="Draws from the posterior distribution of a PyMC model.",
        default_backend="pymc",
        backends=(
            BackendInfo(
                name="pymc",
                implementation=(
                    "axilentra.probability._no_u_turn_sampling_pymc:no_u_turn_sampling"
                ),
                supports_vectorization=False,
                capabilities=Capabilities(
                    min_dimensions=0,
                    max_dimensions=0,
                    dtypes=("model",),
                    parameters=("warmup", "chains", "target_accept", "seed"),
                    devices=("cpu",),
                    streaming=False,
                    domain="A PyMC model with continuous unknown variables.",
                ),
                complexity=Complexity(
                    time="O(c (w + n) L g)",
                    auxiliary_space="O(c (w + n) d)",
                    variables=(
                        "c is the number of chains, w of steps of warmup, n of draws, L of steps "
                        "per path, at most 1023, and d of variables; g is the time for one "
                        "derivative of the density."
                    ),
                    assumptions="The number of steps per path depends on the model.",
                ),
                dependency=OptionalDependency(package="pymc", import_name="pymc", extra="pymc"),
            ),
        ),
    ),
    MethodInfo(
        id="probability.hierarchical_normal_model",
        catalog_ids=("C0263",),
        summary="Combines estimates of similar groups with a hierarchical normal model.",
        default_backend="pymc",
        backends=(
            BackendInfo(
                name="pymc",
                implementation=(
                    "axilentra.probability._hierarchical_normal_model_pymc:hierarchical_normal_model"
                ),
                supports_vectorization=True,
                capabilities=Capabilities(
                    min_dimensions=1,
                    max_dimensions=1,
                    dtypes=_REAL_DTYPES,
                    parameters=("spread_scale", "seed"),
                    devices=("cpu",),
                    streaming=False,
                    domain="At least two groups, and positive standard errors.",
                ),
                complexity=Complexity(
                    time="O(S J + n J)",
                    auxiliary_space="O(S + n J)",
                    variables=(
                        "J is the number of groups, n of draws, and S of steps of the sampler."
                    ),
                    assumptions="The number of steps depends on the data.",
                ),
                dependency=OptionalDependency(package="pymc", import_name="pymc", extra="pymc"),
            ),
        ),
    ),
    MethodInfo(
        id="probability.gaussian_variational_inference",
        catalog_ids=("C0710",),
        summary="Approximates the posterior distribution of a PyMC model by normal ones.",
        default_backend="pymc",
        backends=(
            BackendInfo(
                name="pymc",
                implementation=(
                    "axilentra.probability._gaussian_variational_inference_pymc:gaussian_variational_inference"
                ),
                supports_vectorization=False,
                capabilities=Capabilities(
                    min_dimensions=0,
                    max_dimensions=0,
                    dtypes=("model",),
                    parameters=("iterations", "draws", "seed"),
                    devices=("cpu",),
                    streaming=False,
                    domain="A PyMC model with continuous unknown variables.",
                ),
                complexity=Complexity(
                    time="O((10 I + S) g)",
                    auxiliary_space="O(I + S d)",
                    variables=(
                        "I is the number of iterations, S of draws for the diagnostics, at least "
                        "50000, and d of variables; g is the time for one derivative of the "
                        "density."
                    ),
                    assumptions="The number of iterations is fixed by the caller.",
                ),
                dependency=OptionalDependency(package="pymc", import_name="pymc", extra="pymc"),
            ),
        ),
    ),
)
_ALIASES: tuple[MethodAlias, ...] = ()
_RETIRED: tuple[RetiredMethod, ...] = ()
METHOD_REGISTRY = MethodRegistry(_METHODS, _ALIASES, _RETIRED)
