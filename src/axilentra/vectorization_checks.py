"""Experimental, backend-independent vectorization diagnostics.

These checks are heuristics, not proof of vectorization or numerical
correctness. They execute the supplied callable, which may have side effects.
Exceptions raised by supplied callables and argument factories propagate;
they are not converted into diagnostic results or ``VectorizationError``.
"""

from __future__ import annotations

import ast
import builtins
import cmath
import copy
import inspect
import io
import math
import numbers
import pickle
import re
import sys
import textwrap
import time
import tokenize
import tracemalloc
import types
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import FrameType
from typing import Any

__all__ = [
    "ALLOW_MARKER",
    "CheckResult",
    "VectorizationError",
    "assert_vectorized",
    "check_dimension_scaling",
    "check_edge_sizes",
    "check_interpreter_scaling",
    "check_matches_reference",
    "check_no_input_mutation",
    "check_output_type",
    "check_peak_memory",
    "check_source",
    "check_source_file",
    "check_source_text",
    "check_time_per_element",
    "check_time_scaling",
    "format_report",
    "main",
    "run_all",
]

#: Comment used to suppress a source finding on the same or following line.
ALLOW_MARKER = "# vectorization: ok"
ArgsFactory = Callable[[int], Any]
ArrayFunction = Callable[..., Any]


class VectorizationError(AssertionError):
    """Indicate that a vectorization diagnostic failed or was skipped."""


@dataclass(frozen=True, slots=True)
class CheckResult:
    """Describe the outcome of one diagnostic.

    Parameters
    ----------
    name : str
        Diagnostic name.
    passed : bool
        Whether the check passed. A skipped check is not a pass.
    details : str
        Explanation of the outcome.
    skipped : bool
        Whether the check could not be performed.
    """

    name: str
    passed: bool
    details: str = ""
    skipped: bool = False

    def __bool__(self) -> bool:
        """Treat a result as true only when it passed and was not skipped.

        Parameters
        ----------
        self : CheckResult
            Diagnostic result to evaluate.
        """
        return self.passed and not self.skipped


_FORBIDDEN_NUMPY = {"vectorize", "frompyfunc", "apply_along_axis", "apply_over_axes"}
_GROWTH_NUMPY = {"append", "concatenate", "vstack", "hstack", "stack", "insert"}
_FORBIDDEN_BUILTINS = {"sum", "sorted", "map", "filter"}
_LOOPS = (
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.ListComp,
    ast.SetComp,
    ast.DictComp,
    ast.GeneratorExp,
)


class _SourceVisitor(ast.NodeVisitor):
    """Collect potentially non-vectorized constructs in a Python syntax tree."""

    def __init__(self, aliases: dict[str, str], shadowed: set[str]) -> None:
        """Initialize the source scanner's names and findings.

        Parameters
        ----------
        self : _SourceVisitor
            Visitor being initialized.
        aliases : dict of str to str
            Local names mapped to their qualified imported names.
        shadowed : set of str
            Names that should not be interpreted as built-ins.
        """
        self.aliases = dict(aliases)
        self.shadowed = set(shadowed)
        self.findings: list[tuple[int, str]] = []
        self.loop_depth = 0

    def visit_Import(self, node: ast.Import) -> None:
        """Record local names introduced by an import statement.

        Parameters
        ----------
        self : _SourceVisitor
            Visitor collecting import aliases.
        node : ast.Import
            Import statement to inspect.
        """
        for alias in node.names:
            local = alias.asname or alias.name.split(".")[0]
            self.aliases[local] = alias.name if alias.asname else local

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        """Record local names introduced by a from-import statement.

        Parameters
        ----------
        self : _SourceVisitor
            Visitor collecting import aliases.
        node : ast.ImportFrom
            From-import statement to inspect.
        """
        for alias in node.names:
            self.aliases[alias.asname or alias.name] = f"{node.module}.{alias.name}"

    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        """Record a function and its positional and keyword-only parameter names.

        The visitor marks these names as shadowed and inspects child nodes.

        Parameters
        ----------
        self : _SourceVisitor
            Visitor tracking names and findings.
        node : ast.FunctionDef or ast.AsyncFunctionDef
            Function definition to inspect.
        """
        self.shadowed.add(node.name)
        self.shadowed.update(
            arg.arg for arg in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs)
        )
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        """Inspect a synchronous function definition.

        Parameters
        ----------
        self : _SourceVisitor
            Visitor tracking names and findings.
        node : ast.FunctionDef
            Function definition to inspect.
        """
        self._visit_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        """Inspect an asynchronous function definition.

        Parameters
        ----------
        self : _SourceVisitor
            Visitor tracking names and findings.
        node : ast.AsyncFunctionDef
            Function definition to inspect.
        """
        self._visit_function(node)

    def visit(self, node: ast.AST) -> Any:
        """Visit a syntax node, recording and tracking loops and comprehensions.

        Parameters
        ----------
        self : _SourceVisitor
            Visitor tracking loop depth and findings.
        node : ast.AST
            Syntax node to inspect.

        Returns
        -------
        Any
            Result returned by the dispatched node visitor.
        """
        if isinstance(node, _LOOPS):
            self.findings.append((node.lineno, "Python loop or comprehension; review its scope"))
            self.loop_depth += 1
            result = super().visit(node)
            self.loop_depth -= 1
            return result
        return super().visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        """Flag calls and dtype arguments that may warrant vectorization review.

        Parameters
        ----------
        self : _SourceVisitor
            Visitor collecting findings and tracking names.
        node : ast.Call
            Call expression to inspect, including its child nodes.
        """
        parts: list[str] = []
        func = node.func
        while isinstance(func, ast.Attribute):
            parts.append(func.attr)
            func = func.value
        name = func.id if isinstance(func, ast.Name) else ""
        qualified = ".".join([self.aliases.get(name, name), *reversed(parts)])
        module, _, leaf = qualified.rpartition(".")
        if module.split(".")[0] == "numpy" and leaf in _FORBIDDEN_NUMPY:
            self.findings.append((node.lineno, f"numpy.{leaf} may call Python per element"))
        elif module.split(".")[0] == "numpy" and leaf in _GROWTH_NUMPY and self.loop_depth:
            self.findings.append((node.lineno, f"numpy.{leaf} inside a loop"))
        elif module.split(".")[0] == "math":
            self.findings.append((node.lineno, "scalar math function"))
        elif (
            not parts
            and name not in self.aliases
            and name not in self.shadowed
            and name in _FORBIDDEN_BUILTINS
        ):
            self.findings.append((node.lineno, f"built-in {name} may iterate over elements"))
        elif (
            not parts
            and name not in self.aliases
            and name not in self.shadowed
            and name in {"min", "max"}
            and len(node.args) == 1
        ):
            self.findings.append((node.lineno, f"built-in {name} on an iterable"))
        if isinstance(node.func, ast.Attribute) and node.func.attr == "tolist":
            self.findings.append((node.lineno, "tolist() converts an array to a list"))
        for keyword in node.keywords:
            if keyword.arg == "dtype" and (
                isinstance(keyword.value, ast.Name)
                and keyword.value.id == "object"
                or isinstance(keyword.value, ast.Constant)
                and keyword.value.value in ("object", "O")
            ):
                self.findings.append((node.lineno, "dtype=object"))
        self.generic_visit(node)


def _scan_source(
    source: str,
    *,
    first_line: int = 1,
    aliases: dict[str, str] | None = None,
    shadowed: set[str] | None = None,
    allow_marker: str = ALLOW_MARKER,
) -> CheckResult:
    """Inspect source text and report unsuppressed vectorization findings.

    Parameters
    ----------
    source : str
        Python source text to parse.
    first_line : int, optional
        Line number corresponding to the first line of the source.
    aliases : dict of str to str or None, optional
        Additional local names mapped to qualified imported names.
    shadowed : set of str or None, optional
        Names that should not be interpreted as built-ins.
    allow_marker : str, optional
        Comment suppressing a finding on the same or following line.

    Returns
    -------
    CheckResult
        Source findings with adjusted line numbers, or a passing result.

    Raises
    ------
    ValueError
        If the suppression marker is not a non-empty comment.
    SyntaxError
        If the source text is not valid Python syntax.
    """
    if not allow_marker.startswith("#") or not allow_marker.strip("# "):
        raise ValueError("allow_marker must be a non-empty comment")
    visitor = _SourceVisitor(
        {"np": "numpy", "numpy": "numpy", "math": "math", **(aliases or {})}, shadowed or set()
    )
    visitor.visit(ast.parse(source))
    comments = {
        token.start[0]
        for token in tokenize.generate_tokens(io.StringIO(source).readline)
        if token.type == tokenize.COMMENT and allow_marker in token.string
    }
    findings = [
        f"line {first_line + line - 1}: {message}"
        for line, message in sorted(set(visitor.findings))
        if line not in comments and line - 1 not in comments
    ]
    return CheckResult("source", not findings, "\n".join(findings) if findings else "no findings")


def check_source_text(source: str, *, allow_marker: str = ALLOW_MARKER) -> CheckResult:
    """Inspect Python source text without executing it.

    Parameters
    ----------
    source : str
        Python source text.
    allow_marker : str, optional
        Comment suppressing a finding on the same or following line.

    Returns
    -------
    CheckResult
        Findings requiring review.

    Raises
    ------
    ValueError
        If the suppression marker is not a non-empty comment.
    SyntaxError
        If the source text is not valid Python syntax.
    """
    return _scan_source(textwrap.dedent(source), allow_marker=allow_marker)


def check_source_file(path: str | Path, *, allow_marker: str = ALLOW_MARKER) -> CheckResult:
    """Inspect a UTF-8 Python source file without importing it.

    Parameters
    ----------
    path : str or Path
        File to inspect.
    allow_marker : str, optional
        Comment suppressing a finding on the same or following line.

    Returns
    -------
    CheckResult
        Findings requiring review.

    Raises
    ------
    ValueError
        If the suppression marker is not a non-empty comment.
    SyntaxError
        If the file does not contain valid Python syntax.
    OSError
        If the file cannot be read.
    UnicodeDecodeError
        If the file cannot be decoded as UTF-8.
    """
    return _scan_source(Path(path).read_text(encoding="utf-8"), allow_marker=allow_marker)


def check_source(func: ArrayFunction, *, allow_marker: str = ALLOW_MARKER) -> CheckResult:
    """Inspect available Python source for constructs that warrant review.

    Parameters
    ----------
    func : callable
        Function to inspect. Called functions are not inspected.
    allow_marker : str, optional
        Comment text suppressing a finding on the same or following line.
        Suppression does not establish that the code is vectorized.

    Returns
    -------
    CheckResult
        Findings or an explicit skipped result when source is unavailable.

    Raises
    ------
    ValueError
        If the suppression marker is not a non-empty comment or wrapped
        callables contain a cycle.
    """
    if not allow_marker.startswith("#") or not allow_marker.strip("# "):
        raise ValueError("allow_marker must be a non-empty comment")
    target = inspect.unwrap(getattr(func, "__func__", func))
    try:
        lines, first_line = inspect.getsourcelines(target)
        source = textwrap.dedent("".join(lines))
        ast.parse(source)
    except (OSError, TypeError, SyntaxError):
        return CheckResult("source", False, "source code unavailable", skipped=True)
    namespace = dict(getattr(target, "__globals__", {}))
    if inspect.isfunction(target):
        namespace.update(inspect.getclosurevars(target).nonlocals)
    aliases: dict[str, str] = {}
    for local, obj in namespace.items():
        if isinstance(obj, types.ModuleType):
            aliases[local] = obj.__name__
        else:
            module, obj_name = getattr(obj, "__module__", None), getattr(obj, "__name__", None)
            if (
                isinstance(module, str)
                and isinstance(obj_name, str)
                and module.split(".")[0] in {"numpy", "math"}
            ):
                aliases[local] = f"{module.split('.')[0]}.{obj_name}"
    shadowed = {name for name, obj in namespace.items() if getattr(builtins, name, None) is not obj}
    return _scan_source(
        source, first_line=first_line, aliases=aliases, shadowed=shadowed, allow_marker=allow_marker
    )


def _args(make_args: ArgsFactory, n: int) -> tuple[Any, ...]:
    """Normalize factory output to a tuple of positional arguments.

    Parameters
    ----------
    make_args : callable
        Factory returning one argument or a tuple of arguments.
    n : int
        Size passed to the factory.

    Returns
    -------
    tuple
        Positional arguments to pass to the inspected callable.
    """
    args = make_args(n)
    return args if isinstance(args, tuple) else (args,)


def _count_bytecode(func: ArrayFunction, args: tuple[Any, ...]) -> int:
    """Count traced Python opcodes for a call, restoring the previous trace.

    Parameters
    ----------
    func : callable
        Function to warm up on copied arguments and then trace.
    args : tuple
        Positional arguments for the function; must support deep copying.

    Returns
    -------
    int
        Number of traced opcodes during the measured call.
    """
    count = 0

    def trace(frame: FrameType, event: str, arg: Any) -> Any:
        """Enable opcode events on calls and count subsequent opcode events.

        Parameters
        ----------
        frame : FrameType
            Frame associated with the trace event.
        event : str
            Event name reported by the Python tracing machinery.
        arg : Any
            Event-specific argument; not used by this tracer.

        Returns
        -------
        callable
            This trace function, for continued tracing.
        """
        nonlocal count
        if event == "call":
            frame.f_trace_opcodes = True
            frame.f_trace_lines = False
        elif event == "opcode":
            count += 1
        return trace

    previous = sys.gettrace()
    try:
        sys.settrace(trace)
        func(*copy.deepcopy(args))
        count = 0
        func(*args)
    finally:
        sys.settrace(previous)
    return count


def check_interpreter_scaling(
    func: ArrayFunction,
    make_args: ArgsFactory,
    *,
    sizes: tuple[int, int] = (64, 4096),
    max_ops_per_element: float = 0.05,
) -> CheckResult:
    """Compare Python opcode counts at two input sizes.

    This heuristic traces the current thread, temporarily replacing its trace
    function. It cannot observe iteration inside native code. Chunking and
    solver iterations can increase the count without an element-wise loop.
    Arguments must support ``copy.deepcopy``.

    Parameters
    ----------
    func : callable
        Function to execute.
    make_args : callable
        Factory returning positional arguments for a given input size.
    sizes : tuple of int, optional
        Non-negative, strictly increasing input sizes.
    max_ops_per_element : float, optional
        Largest permitted increase in opcodes per additional input element.

    Returns
    -------
    CheckResult
        Observed counts and comparison with the threshold.

    Raises
    ------
    ValueError
        If sizes or the threshold are invalid.
    """
    small, large = sizes
    if small < 0 or small >= large:
        raise ValueError("sizes must be non-negative and increasing")
    if not math.isfinite(max_ops_per_element) or max_ops_per_element < 0:
        raise ValueError("max_ops_per_element must be finite and non-negative")
    small_args, large_args = _args(make_args, small), _args(make_args, large)
    func(*copy.deepcopy(small_args))
    func(*copy.deepcopy(large_args))
    _count_bytecode(func, copy.deepcopy(small_args))
    small_count = _count_bytecode(func, small_args)
    large_count = _count_bytecode(func, large_args)
    growth = (large_count - small_count) / (large - small)
    details = f"{small_count} opcodes at {small}, {large_count} at {large}; growth {growth:.3f}"
    return CheckResult("interpreter scaling", growth <= max_ops_per_element, details)


def check_dimension_scaling(
    func: ArrayFunction,
    make_args: Callable[..., Any],
    *,
    small: Sequence[int] | None = None,
    large: Sequence[int] | None = None,
    max_ops_per_step: float = 0.05,
) -> CheckResult:
    """Compare interpreter work while varying each input dimension.

    Parameters
    ----------
    func : callable
        Function to execute.
    make_args : callable
        Factory taking one positional size per dimension and returning one
        argument or a tuple of arguments.
    small : sequence of int or None, optional
        Non-empty lower bounds for each dimension. When omitted, each lower
        bound defaults to 32.
    large : sequence of int or None, optional
        Non-empty upper bounds for each dimension. When omitted, each upper
        bound defaults to 2048. If both bounds are omitted, positional factory
        parameters determine the number of dimensions.
    max_ops_per_step : float, optional
        Maximum opcode increase per additional unit of a dimension.

    Returns
    -------
    CheckResult
        Per-dimension diagnostic results. Loops over axes or solver steps can
        be valid even when flagged.

    Raises
    ------
    ValueError
        If dimensions, sizes, or the threshold are invalid, or the factory
        signature cannot be determined when both bounds are omitted.
    TypeError
        If the factory signature cannot be inspected when both bounds are
        omitted.
    """
    if small is None and large is None:
        parameters = inspect.signature(make_args).parameters.values()
        if any(p.kind not in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD) for p in parameters):
            raise ValueError("specify sizes for factories with non-positional parameters")
        count = len(inspect.signature(make_args).parameters)
        small, large = (32,) * count, (2048,) * count
    elif small is None:
        assert large is not None
        small = (32,) * len(large)
    elif large is None:
        large = (2048,) * len(small)
    if (
        not small
        or len(small) != len(large)
        or any(s < 0 or s >= b for s, b in zip(small, large, strict=True))
    ):
        raise ValueError("dimensions must have non-negative, increasing bounds")
    results = []
    for axis, (lower, upper) in enumerate(zip(small, large, strict=True)):

        def make_dimension(n: int, axis: int = axis) -> Any:
            """Build arguments with one dimension varied from the lower bounds.

            Parameters
            ----------
            n : int
                Size to use for the selected dimension.
            axis : int, optional
                Dimension to vary; defaults to the current loop dimension.

            Returns
            -------
            Any
                Argument or tuple of arguments returned by the dimension factory.
            """
            sizes = list(small)
            sizes[axis] = n
            return make_args(*sizes)

        result = check_interpreter_scaling(
            func, make_dimension, sizes=(lower, upper), max_ops_per_element=max_ops_per_step
        )
        results.append(result)
    return CheckResult(
        "dimension scaling",
        all(results),
        "\n".join(f"dimension {i}: {result.details}" for i, result in enumerate(results)),
    )


def _input_bytes(args: tuple[Any, ...]) -> int:
    """Estimate the combined size of top-level input arguments in bytes.

    Parameters
    ----------
    args : tuple
        Positional inputs, using each object's ``nbytes`` or its Python size.

    Returns
    -------
    int
        Estimated total input size in bytes.
    """
    return sum(int(getattr(arg, "nbytes", 0)) or sys.getsizeof(arg) for arg in args)


def _peak_bytes(func: ArrayFunction, args: tuple[Any, ...]) -> int:
    """Measure peak traced allocations above the baseline during one call.

    Start and stop ``tracemalloc`` for this measurement; callers must ensure
    that tracing is not already active.

    Parameters
    ----------
    func : callable
        Function to measure.
    args : tuple
        Positional arguments passed to the function.

    Returns
    -------
    int
        Non-negative increase in traced peak bytes.
    """
    tracemalloc.start()
    try:
        before = tracemalloc.get_traced_memory()[0]
        func(*args)
        return max(tracemalloc.get_traced_memory()[1] - before, 0)
    finally:
        tracemalloc.stop()


def check_peak_memory(
    func: ArrayFunction,
    make_args: ArgsFactory,
    *,
    sizes: tuple[int, int] = (500, 4000),
    max_ratio: float = 10.0,
    max_exponent: float = 1.3,
) -> CheckResult:
    """Estimate traced Python allocations at two sizes.

    This does not measure all native or device memory and is not a proof of
    memory complexity. It skips if tracing is already active rather than
    resetting another observer's peak.

    Parameters
    ----------
    func : callable
        Function to execute.
    make_args : callable
        Argument factory for each input size.
    sizes : tuple of int, optional
        Positive, increasing input sizes.
    max_ratio : float, optional
        Maximum ratio of traced peak bytes to input bytes at the larger size.
    max_exponent : float, optional
        Maximum observed growth exponent of traced peak bytes across the sizes.

    Returns
    -------
    CheckResult
        Traced allocations and threshold comparison, or a skipped result.

    Raises
    ------
    ValueError
        If sizes or thresholds are invalid.
    """
    small, large = sizes
    if small <= 0 or small >= large:
        raise ValueError("sizes must be positive and increasing")
    if not all(math.isfinite(x) and x >= 0 for x in (max_ratio, max_exponent)):
        raise ValueError("memory thresholds must be finite and non-negative")
    if tracemalloc.is_tracing():
        return CheckResult("peak memory", False, "tracemalloc is already active", skipped=True)
    func(*_args(make_args, small))
    small_args, large_args = _args(make_args, small), _args(make_args, large)
    peak_small = _peak_bytes(func, small_args)
    peak_large = _peak_bytes(func, large_args)
    if not peak_small or not peak_large:
        return CheckResult("peak memory", False, "insufficient traced allocations", skipped=True)
    ratio = peak_large / max(_input_bytes(large_args), 1)
    exponent = math.log(peak_large / peak_small) / math.log(large / small)
    details = (
        f"{peak_small} B at {small}, {peak_large} B at {large}; "
        f"ratio {ratio:.2f}, exponent {exponent:.2f}"
    )
    return CheckResult("peak memory", ratio <= max_ratio and exponent <= max_exponent, details)


def _is_array(value: Any) -> bool:
    """Recognize array-like values by their shape and dtype attributes.

    Parameters
    ----------
    value : Any
        Object to inspect.

    Returns
    -------
    bool
        Whether both attributes are present.
    """
    return hasattr(value, "shape") and hasattr(value, "dtype")


def _numeric_dtype(dtype: Any) -> bool:
    """Recognize supported numeric dtype kinds and names.

    Parameters
    ----------
    dtype : Any
        Dtype object or name to inspect.

    Returns
    -------
    bool
        Whether the dtype is recognized as numeric or boolean.
    """
    kind = getattr(dtype, "kind", None)
    if isinstance(kind, str):
        return kind in "biufc" and len(kind) == 1
    name = str(dtype).lower().rsplit(".", 1)[-1]
    return bool(
        re.fullmatch(r"(?:bool_?|(?:u?int|float|bfloat|complex)(?:\d+(?:_[a-z0-9]+)?)?)", name)
    )


def _dtype_problems(value: Any, n: int, path: str = "result") -> list[str]:
    """Find unsupported output types and potentially element-wise sequences.

    Parameters
    ----------
    value : Any
        Output or nested output component to inspect.
    n : int
        Input size used to flag sequences of that many numeric scalars.
    path : str, optional
        Location label for messages about the current component.

    Returns
    -------
    list of str
        Problems found recursively in the output.
    """
    if _is_array(value):
        return (
            [] if _numeric_dtype(value.dtype) else [f"{path} has unsupported dtype {value.dtype}"]
        )
    if isinstance(value, numbers.Number) or value is None:
        return []
    if isinstance(value, dict):
        return [
            p for key, item in value.items() for p in _dtype_problems(item, n, f"{path}[{key!r}]")
        ]
    if isinstance(value, (list, tuple)):
        if n > 1 and len(value) == n and all(isinstance(item, numbers.Number) for item in value):
            return [
                f"{path} is a {type(value).__name__} of {n} scalars; review element-wise output"
            ]
        return [p for i, item in enumerate(value) for p in _dtype_problems(item, n, f"{path}[{i}]")]
    return [f"{path} has unsupported type {type(value).__name__}"]


def check_output_type(func: ArrayFunction, make_args: ArgsFactory, *, n: int = 257) -> CheckResult:
    """Check that the result contains supported numeric arrays or scalars.

    Arrays are recognized by ``shape`` and ``dtype`` attributes. Common
    numeric dtype names and NumPy-style dtype kinds are supported. Lists,
    tuples, dictionaries, and ``None`` are accepted except a list or tuple
    of ``n`` numeric scalars, which is flagged as potentially element-wise.
    Unknown backends and result structures need method-specific checks.

    Parameters
    ----------
    func : callable
        Function to execute.
    make_args : callable
        Factory returning positional arguments.
    n : int, optional
        Size passed to the factory.

    Returns
    -------
    CheckResult
        Unsupported types and non-numeric dtypes, if any.
    """
    problems = _dtype_problems(func(*_args(make_args, n)), n)
    return CheckResult("output type", not problems, "\n".join(problems) or "numeric output")


def _snapshot(value: Any) -> tuple[Any, Any, bytes] | None:
    """Capture a top-level value's shape, dtype and serialized contents.

    Parameters
    ----------
    value : Any
        Value to snapshot using its byte representation, buffer or pickle.

    Returns
    -------
    tuple or None
        Shape, dtype and bytes, or None for selected immutable scalars or
        uncheckable values.
    """
    if isinstance(value, (str, bytes, int, float, complex, bool, type(None))):
        return None
    shape = getattr(value, "shape", None)
    dtype = str(value.dtype) if _is_array(value) else None
    if callable(getattr(value, "tobytes", None)):
        try:
            data = value.tobytes()
            return shape, dtype, data
        except (AttributeError, TypeError, ValueError, BufferError):
            pass
    try:
        return shape, dtype, bytes(memoryview(value))
    except (TypeError, ValueError, BufferError):
        pass
    try:
        return shape, dtype, pickle.dumps(value)
    except (AttributeError, TypeError, ValueError, pickle.PicklingError):
        return None


def check_no_input_mutation(
    func: ArrayFunction, make_args: ArgsFactory, *, n: int = 257
) -> CheckResult:
    """Check snapshots of top-level mutable arguments for changes.

    Parameters
    ----------
    func : callable
        Function to execute.
    make_args : callable
        Factory returning positional arguments.
    n : int, optional
        Size passed to the factory.

    Returns
    -------
    CheckResult
        Modified argument indices, if any. Uncheckable mutable arguments or
        no checkable arguments produce a skipped result. Snapshots can invoke
        ``tobytes`` or pickling; nested array semantics are backend-dependent.

    Raises
    ------
    ValueError
        If a top-level input is an array with object dtype.
    """
    args = _args(make_args, n)
    if any(
        _is_array(a) and (getattr(a.dtype, "kind", None) == "O" or str(a.dtype).lower() == "object")
        for a in args
    ):
        raise ValueError("object arrays cannot be checked for mutation")
    before = [(i, _snapshot(a)) for i, a in enumerate(args)]
    checkable = [(i, state) for i, state in before if state is not None]
    if not checkable:
        return CheckResult("no input mutation", False, "no checkable arguments", skipped=True)
    func(*args)
    changed = [
        f"argument {i} was modified" for i, state in checkable if _snapshot(args[i]) != state
    ]
    unchecked = any(
        state is None
        and not isinstance(args[i], (str, bytes, int, float, complex, bool, type(None)))
        for i, state in before
    )
    if not changed and unchecked:
        return CheckResult(
            "no input mutation", False, "some mutable arguments could not be checked", skipped=True
        )
    return CheckResult("no input mutation", not changed, "\n".join(changed) or "inputs unchanged")


def check_edge_sizes(
    func: ArrayFunction, make_args: ArgsFactory, *, sizes: Sequence[int] = (0, 1)
) -> CheckResult:
    """Run the output type check for sizes supported by the method.

    Parameters
    ----------
    func : callable
        Function to execute.
    make_args : callable
        Factory returning positional arguments.
    sizes : sequence of int, optional
        Input sizes to exercise; select only sizes the method supports.

    Returns
    -------
    CheckResult
        Any invalid output and its input size. Callable errors propagate.

    Raises
    ------
    ValueError
        If no sizes are provided.
    """
    if not sizes:
        raise ValueError("sizes must not be empty")
    problems = []
    for n in sizes:
        result = check_output_type(func, make_args, n=n)
        if not result:
            problems.append(f"n={n}: {result.details}")
    return CheckResult("edge sizes", not problems, "\n".join(problems) or f"checked {tuple(sizes)}")


def _compare(
    actual: Any, expected: Any, rtol: float, atol: float, path: str = "result"
) -> str | None:
    """Compare nested outputs and return the first mismatch.

    Parameters
    ----------
    actual : Any
        Output produced by the function under test.
    expected : Any
        Reference output used for comparison.
    rtol : float
        Relative tolerance applied to finite numeric values.
    atol : float
        Absolute tolerance applied to finite numeric values.
    path : str, optional
        Location label for a mismatch in the current component.

    Returns
    -------
    str or None
        Description of the first mismatch, or None if outputs match.
    """
    if _is_array(actual) and _is_array(expected) and tuple(actual.shape) != tuple(expected.shape):
        return f"{path}: shape {tuple(actual.shape)} differs from {tuple(expected.shape)}"
    if _is_array(actual):
        actual = actual.tolist()
    if _is_array(expected):
        expected = expected.tolist()
    if isinstance(actual, dict) and isinstance(expected, dict):
        if actual.keys() != expected.keys():
            return f"{path}: dictionary keys differ"
        pairs = ((f"{path}[{key!r}]", actual[key], expected[key]) for key in expected)
    elif isinstance(actual, (list, tuple)) and isinstance(expected, (list, tuple)):
        if len(actual) != len(expected):
            return f"{path}: length {len(actual)} differs from {len(expected)}"
        pairs = (
            (f"{path}[{i}]", a, e) for i, (a, e) in enumerate(zip(actual, expected, strict=True))
        )
    elif isinstance(actual, (int, float, complex)) and isinstance(expected, (int, float, complex)):
        if actual == expected or (actual != actual and expected != expected):
            return None
        if cmath.isfinite(actual) and cmath.isfinite(expected):
            if abs(actual - expected) <= atol + rtol * abs(expected):
                return None
        return f"{path}: {actual!r} differs from {expected!r}"
    else:
        return None if actual == expected else f"{path}: {actual!r} differs from {expected!r}"
    for sub_path, a, e in pairs:
        difference = _compare(a, e, rtol, atol, sub_path)
        if difference:
            return difference
    return None


def check_matches_reference(
    func: ArrayFunction,
    reference: ArrayFunction,
    make_args: ArgsFactory,
    *,
    sizes: Sequence[int] = (0, 1, 2, 17, 100),
    rtol: float = 1e-10,
    atol: float = 1e-12,
) -> CheckResult:
    """Compare numeric outputs with a reference on independent inputs.

    Arguments must support ``copy.deepcopy``, and array results need a
    ``tolist`` method. Converting device arrays can copy data or synchronize
    execution. Matching NaNs are considered equal.

    Parameters
    ----------
    func : callable
        Function under test.
    reference : callable
        Independent reference function.
    make_args : callable
        Factory returning positional arguments.
    sizes : sequence of int, optional
        Input sizes accepted by both callables.
    rtol : float, optional
        Finite non-negative tolerance relative to the reference magnitude.
    atol : float, optional
        Finite non-negative absolute comparison tolerance.

    Returns
    -------
    CheckResult
        Numerical mismatches. Other callable errors propagate.

    Raises
    ------
    ValueError
        If no sizes are provided or a tolerance is negative or non-finite.
    """
    if not sizes:
        raise ValueError("sizes must not be empty")
    if not all(math.isfinite(tolerance) and tolerance >= 0 for tolerance in (rtol, atol)):
        raise ValueError("tolerances must be finite and non-negative")
    problems = []
    for n in sizes:
        args = _args(make_args, n)
        actual = func(*copy.deepcopy(args))
        expected = reference(*copy.deepcopy(args))
        difference = _compare(actual, expected, rtol, atol)
        if difference:
            problems.append(f"n={n}: {difference}")
    return CheckResult("matches reference", not problems, "\n".join(problems) or "results match")


def check_time_per_element(
    func: ArrayFunction,
    make_args: ArgsFactory,
    *,
    n: int = 1_000_000,
    max_ns: float,
    repeats: int = 5,
) -> CheckResult:
    """Compare best observed wall time per element with a caller-set threshold.

    Timing is machine- and workload-dependent and is not proof of vectorization.
    It is not a substitute for reproducible benchmarks.

    Parameters
    ----------
    func : callable
        Function to execute repeatedly on the same inputs.
    make_args : callable
        Factory returning positional arguments.
    n : int, optional
        Positive input size and denominator for the per-element time.
    max_ns : float
        Positive finite threshold in nanoseconds per element.
    repeats : int, optional
        Positive number of measured calls after a warm-up call.

    Returns
    -------
    CheckResult
        Best observed time and threshold comparison.

    Raises
    ------
    ValueError
        If the size, number of repeats, or threshold is invalid.
    """
    if n <= 0 or repeats <= 0 or not math.isfinite(max_ns) or max_ns <= 0:
        raise ValueError("n, repeats, and max_ns must be positive and max_ns finite")
    args = _args(make_args, n)
    func(*args)
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        func(*args)
        samples.append(time.perf_counter() - start)
    per_element = min(samples) / n * 1e9
    return CheckResult("time per element", per_element <= max_ns, f"{per_element:.1f} ns at n={n}")


def _seconds_per_call(func: ArrayFunction, args: tuple[Any, ...], repeats: int) -> float:
    """Estimate the best wall time per call using adaptive batch sizes.

    Parameters
    ----------
    func : callable
        Function to execute repeatedly.
    args : tuple
        Positional arguments reused for each call.
    repeats : int
        Number of measured batches at the chosen batch size, including the
        final calibration batch.

    Returns
    -------
    float
        Best elapsed time per call in seconds.
    """
    calls = 1
    while True:
        start = time.perf_counter()
        for _ in range(calls):
            func(*args)
        elapsed = time.perf_counter() - start
        if elapsed >= 0.01 or calls >= 1_000_000:
            break
        calls *= 4
    best = elapsed
    for _ in range(repeats - 1):
        start = time.perf_counter()
        for _ in range(calls):
            func(*args)
        best = min(best, time.perf_counter() - start)
    return best / calls


def _loop_iteration_seconds() -> float:
    """Estimate the wall time of one iteration of an empty Python loop.

    Returns
    -------
    float
        Elapsed seconds divided by the number of loop iterations.
    """
    iterations = 100_000
    start = time.perf_counter()
    for _ in range(iterations):
        pass
    return (time.perf_counter() - start) / iterations


def check_time_scaling(
    func: ArrayFunction,
    make_args: ArgsFactory,
    *,
    sizes: tuple[int, int] = (1000, 8000),
    max_exponent: float,
    max_loop_ratio: float,
    repeats: int = 5,
) -> CheckResult:
    """Compare timings at two sizes with caller-supplied thresholds.

    The loop ratio uses an empty Python loop for calibration. Timing depends
    on hardware, inputs, and the algorithm and cannot prove vectorization.
    Calls reuse their arguments, so stateful functions need particular care.

    Parameters
    ----------
    func : callable
        Function to execute repeatedly.
    make_args : callable
        Argument factory for each input size.
    sizes : tuple of int, optional
        Positive, increasing input sizes.
    max_exponent : float
        Finite positive limit on the observed time-growth exponent.
    max_loop_ratio : float
        Finite positive limit on the larger input's time per element relative
        to the calibrated time for an empty Python loop iteration.
    repeats : int, optional
        Positive number of timing samples.

    Returns
    -------
    CheckResult
        Observed timing exponent and calibrated loop ratio.

    Raises
    ------
    ValueError
        If sizes, repeats, or thresholds are invalid.
    """
    small, large = sizes
    if small <= 0 or small >= large or repeats <= 0:
        raise ValueError("sizes must be positive and increasing and repeats must be positive")
    if not all(math.isfinite(x) and x > 0 for x in (max_exponent, max_loop_ratio)):
        raise ValueError("timing thresholds must be positive and finite")
    small_time = _seconds_per_call(func, _args(make_args, small), repeats)
    large_time = _seconds_per_call(func, _args(make_args, large), repeats)
    loop_time = _loop_iteration_seconds()
    if min(small_time, large_time, loop_time) <= 0:
        return CheckResult("time scaling", False, "clock resolution is insufficient", skipped=True)
    exponent = math.log(large_time / small_time) / math.log(large / small)
    ratio = large_time / large / loop_time
    return CheckResult(
        "time scaling",
        exponent <= max_exponent and ratio <= max_loop_ratio,
        f"{small_time:.6g}s at {small}, {large_time:.6g}s at {large}; "
        f"exponent {exponent:.2f}, loop ratio {ratio:.2f}",
    )


def run_all(
    func: ArrayFunction,
    make_args: ArgsFactory,
    *,
    reference: ArrayFunction | None = None,
    edge_sizes: Sequence[int] = (0, 1),
    reference_sizes: Sequence[int] = (0, 1, 2, 17, 100),
    check_mutation: bool = True,
    dimension_args: Callable[..., Any] | None = None,
    memory: bool = False,
    timing_max_ns: float | None = None,
    timing_scaling: tuple[float, float] | None = None,
) -> list[CheckResult]:
    """Run applicable diagnostics and return their individual outcomes.

    Parameters
    ----------
    func : callable
        Function to inspect and execute repeatedly.
    make_args : callable
        Factory returning positional arguments.
    reference : callable or None, optional
        Reference function; omit to skip comparison.
    edge_sizes : sequence of int, optional
        Supported edge sizes; pass an empty sequence to omit the check.
    reference_sizes : sequence of int, optional
        Sizes accepted by both callables for reference comparison.
    check_mutation : bool, optional
        Check snapshots of top-level mutable arguments.
    dimension_args : callable or None, optional
        Factory enabling per-dimension opcode diagnostics.
    memory : bool, optional
        Enable traced-memory diagnostics; this cannot observe all allocations.
    timing_max_ns : float or None, optional
        Enable timing with this nanoseconds-per-element threshold.
    timing_scaling : tuple of float or None, optional
        Enable time scaling with ``(max_exponent, max_loop_ratio)`` thresholds.

    Returns
    -------
    list of CheckResult
        Outcomes including any explicitly skipped source check. Errors from
        the callable or invalid configuration propagate to the caller.

    Raises
    ------
    ValueError
        If a reference is provided without comparison sizes, or a selected
        check receives invalid configuration or an unsupported object array.
    TypeError
        If the dimension factory signature cannot be inspected when its
        bounds are inferred.
    """
    if reference is not None and not reference_sizes:
        raise ValueError("reference_sizes must not be empty when a reference is provided")
    results = [
        check_source(func),
        check_interpreter_scaling(func, make_args),
        check_output_type(func, make_args),
    ]
    if check_mutation:
        results.append(check_no_input_mutation(func, make_args))
    if edge_sizes:
        results.append(check_edge_sizes(func, make_args, sizes=edge_sizes))
    if reference is not None:
        results.append(check_matches_reference(func, reference, make_args, sizes=reference_sizes))
    if dimension_args is not None:
        results.append(check_dimension_scaling(func, dimension_args))
    if memory:
        results.append(check_peak_memory(func, make_args))
    if timing_max_ns is not None:
        results.append(check_time_per_element(func, make_args, max_ns=timing_max_ns))
    if timing_scaling is not None:
        results.append(
            check_time_scaling(
                func, make_args, max_exponent=timing_scaling[0], max_loop_ratio=timing_scaling[1]
            )
        )
    return results


def format_report(results: Iterable[CheckResult]) -> str:
    """Format diagnostic results with PASS, FAIL, or SKIP labels.

    Parameters
    ----------
    results : iterable of CheckResult
        Outcomes to format.

    Returns
    -------
    str
        Multi-line human-readable report.
    """
    lines = []
    for result in results:
        status = "SKIP" if result.skipped else ("PASS" if result.passed else "FAIL")
        lines.append(f"[{status}] {result.name}")
        lines.extend(f"    {line}" for line in result.details.splitlines())
    return "\n".join(lines)


def assert_vectorized(
    func: ArrayFunction,
    make_args: ArgsFactory,
    *,
    reference: ArrayFunction | None = None,
    edge_sizes: Sequence[int] = (0, 1),
    reference_sizes: Sequence[int] = (0, 1, 2, 17, 100),
    check_mutation: bool = True,
    dimension_args: Callable[..., Any] | None = None,
    memory: bool = False,
    timing_max_ns: float | None = None,
    timing_scaling: tuple[float, float] | None = None,
) -> None:
    """Run diagnostics and raise if a check fails or cannot be performed.

    Parameters
    ----------
    func : callable
        Function to inspect and execute repeatedly.
    make_args : callable
        Factory returning positional arguments.
    reference : callable or None, optional
        Reference function for numerical comparison.
    edge_sizes : sequence of int, optional
        Supported edge sizes; an empty sequence omits the edge check.
    reference_sizes : sequence of int, optional
        Sizes accepted by both callables for reference comparison.
    check_mutation : bool, optional
        Whether to check for input mutation.
    dimension_args : callable or None, optional
        Factory enabling per-dimension opcode diagnostics.
    memory : bool, optional
        Whether to enable traced-memory diagnostics.
    timing_max_ns : float or None, optional
        Optional timing threshold in nanoseconds per element.
    timing_scaling : tuple of float or None, optional
        Optional ``(max_exponent, max_loop_ratio)`` time scaling thresholds.

    Raises
    ------
    VectorizationError
        If a diagnostic returns a failed or skipped result. Exceptions raised
        by a check or supplied callable propagate instead.
    ValueError
        If the diagnostic configuration is invalid or the mutation check
        receives an unsupported object array.
    TypeError
        If the dimension factory signature cannot be inspected when its
        bounds are inferred.
    """
    results = run_all(
        func,
        make_args,
        reference=reference,
        edge_sizes=edge_sizes,
        reference_sizes=reference_sizes,
        check_mutation=check_mutation,
        dimension_args=dimension_args,
        memory=memory,
        timing_max_ns=timing_max_ns,
        timing_scaling=timing_scaling,
    )
    if not all(results):
        raise VectorizationError(
            f"{getattr(func, '__qualname__', repr(func))}:\n{format_report(results)}"
        )


def main(argv: Sequence[str] | None = None) -> int:
    """Inspect Python files and directories without importing them.

    Parameters
    ----------
    argv : sequence of str or None, optional
        Paths to inspect. Defaults to command-line arguments.

    Returns
    -------
    int
        Zero for no findings, one for findings or unreadable files, and two
        when no paths or Python files are supplied.
    """
    paths = list(sys.argv[1:] if argv is None else argv)
    if not paths:
        print("usage: python -m axilentra.vectorization_checks PATH [PATH ...]", file=sys.stderr)
        return 2
    files: list[Path] = []
    for raw in paths:
        path = Path(raw)
        files.extend(sorted(path.rglob("*.py")) if path.is_dir() else [path])
    if not files:
        print("no Python files found", file=sys.stderr)
        return 2
    failed = False
    for file in files:
        try:
            result = check_source_file(file)
        except (OSError, SyntaxError, UnicodeDecodeError) as exc:
            print(f"{file}: cannot be scanned: {exc}", file=sys.stderr)
            failed = True
            continue
        if not result:
            print(f"{file}: {result.details}")
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
