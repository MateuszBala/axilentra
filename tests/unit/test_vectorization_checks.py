"""Tests for the experimental vectorization diagnostics."""

import math
import subprocess
import sys
import tracemalloc

import numpy as np
import pytest

from axilentra.vectorization_checks import (
    ALLOW_MARKER,
    CheckResult,
    VectorizationError,
    assert_vectorized,
    check_dimension_scaling,
    check_edge_sizes,
    check_interpreter_scaling,
    check_matches_reference,
    check_no_input_mutation,
    check_output_type,
    check_peak_memory,
    check_source,
    check_source_file,
    check_source_text,
    check_time_per_element,
    check_time_scaling,
    format_report,
    main,
    run_all,
)


def _bulk(a):
    return np.maximum(a, 0)


def _loop(a):
    return np.array([max(x, 0) for x in a])


def _allowed_loop(a):
    # vectorization: ok
    for _ in range(1):
        a = a + 1
    return a


def _marker_in_string(a):
    return [x for x in a if "# vectorization: ok"]


def _wrapped(a):
    return np.vectorize(abs)(a)


_numpy_vectorize = np.vectorize


def _aliased_wrapper(a):
    return _numpy_vectorize(abs)(a)


def _scalar_math(a):
    return math.sqrt(a)


def _grow(a):
    for _ in range(2):
        a = np.append(a, 0)
    return a


def _object_output(a):
    return np.asarray(a, dtype=object)


def _python_operations(a):
    return sum(a), min(a), a.tolist()


def _mutate(a):
    a[:] = 1
    return a


def _factory(n):
    return (np.arange(n, dtype=float),)


def test_source_identifies_loop_and_numpy_wrapper() -> None:
    # Act
    loop = check_source(_loop)
    wrapper = check_source(_wrapped)
    growth = check_source(_grow)

    # Assert
    assert not loop and "loop" in loop.details
    assert not wrapper and "vectorize" in wrapper.details
    assert not growth and "append" in growth.details


def test_source_accepts_marked_loop_and_flags_scalar_math() -> None:
    # Act
    allowed = check_source(_allowed_loop)
    scalar = check_source(_scalar_math)

    # Assert
    assert allowed
    assert not scalar
    assert "math" in scalar.details
    assert ALLOW_MARKER == "# vectorization: ok"


def test_source_does_not_treat_a_string_as_a_suppression_comment() -> None:
    # Act
    result = check_source(_marker_in_string)

    # Assert
    assert not result
    assert "loop" in result.details


def test_source_text_and_file_recognize_local_numpy_aliases(tmp_path) -> None:
    # Arrange
    source = "import numpy as xp\ndef f(a):\n    return xp.vectorize(abs)(a)\n"
    path = tmp_path / "example.py"
    path.write_text(source, encoding="utf-8")

    # Act
    text_result = check_source_text(source)
    file_result = check_source_file(path)

    # Assert
    assert "vectorize" in text_result.details
    assert text_result.details == file_result.details


def test_source_recognizes_imported_function_alias_and_async_loop() -> None:
    # Arrange
    source = "from math import sqrt as root\nasync def f(a):\n    for x in a:\n        root(x)\n"

    # Act
    text_result = check_source_text(source)
    alias_result = check_source(_aliased_wrapper)

    # Assert
    assert "loop" in text_result.details
    assert "scalar math" in text_result.details
    assert "vectorize" in alias_result.details


def test_source_text_rejects_empty_suppression_marker() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="comment"):
        check_source_text("x = 1", allow_marker="")


@pytest.mark.parametrize(
    "source",
    [
        "for value in range(2):  # approved\n    pass\n",
        "# approved\nfor value in range(2):\n    pass\n",
    ],
)
def test_source_text_honors_custom_marker_on_same_or_previous_line(source) -> None:
    # Act
    result = check_source_text(source, allow_marker="# approved")

    # Assert
    assert result
    assert not result.skipped


def test_source_text_propagates_syntax_error() -> None:
    # Act & Assert
    with pytest.raises(SyntaxError):
        check_source_text("def invalid(:\n    pass\n")


def test_source_file_rejects_empty_suppression_marker(tmp_path) -> None:
    # Arrange
    path = tmp_path / "example.py"
    path.write_text("x = 1\n", encoding="utf-8")

    # Act & Assert
    with pytest.raises(ValueError, match="comment"):
        check_source_file(path, allow_marker="")


def test_source_file_propagates_syntax_error(tmp_path) -> None:
    # Arrange
    path = tmp_path / "invalid.py"
    path.write_text("def invalid(:\n    pass\n", encoding="utf-8")

    # Act & Assert
    with pytest.raises(SyntaxError):
        check_source_file(path)


def test_source_file_propagates_read_and_decode_errors(tmp_path) -> None:
    # Arrange
    missing = tmp_path / "missing.py"
    invalid_utf8 = tmp_path / "invalid_utf8.py"
    invalid_utf8.write_bytes(b"\xff")

    # Act & Assert
    with pytest.raises(FileNotFoundError):
        check_source_file(missing)
    with pytest.raises(UnicodeDecodeError):
        check_source_file(invalid_utf8)


def test_source_identifies_object_dtype_and_python_array_operations() -> None:
    # Act
    object_dtype = check_source(_object_output)
    python_operations = check_source(_python_operations)

    # Assert
    assert "dtype=object" in object_dtype.details
    assert "built-in sum" in python_operations.details
    assert "built-in min" in python_operations.details
    assert "tolist()" in python_operations.details


def test_source_unavailable_is_skipped_not_passed() -> None:
    # Act
    result = check_source(abs)

    # Assert
    assert result.skipped
    assert not result
    assert "[SKIP]" in format_report([result])


def test_invalid_source_marker_is_rejected() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="comment"):
        check_source(_bulk, allow_marker="")


def test_source_rejects_wrapper_cycle() -> None:
    # Arrange
    def wrapped(a):
        return a

    wrapped.__wrapped__ = wrapped

    # Act & Assert
    with pytest.raises(ValueError, match="wrapper loop"):
        check_source(wrapped)


def test_interpreter_scaling_distinguishes_python_loop() -> None:
    # Act
    bulk = check_interpreter_scaling(_bulk, _factory, sizes=(10, 100))
    loop = check_interpreter_scaling(_loop, _factory, sizes=(10, 100))

    # Assert
    assert bulk
    assert not loop
    assert "opcodes" in loop.details


@pytest.mark.parametrize(
    ("sizes", "limit"), [((5, 5), 1.0), ((-1, 5), 1.0), ((1, 5), -1.0), ((1, 5), math.nan)]
)
def test_invalid_scaling_configuration_is_rejected(sizes, limit) -> None:
    # Act & Assert
    with pytest.raises(ValueError):
        check_interpreter_scaling(_bulk, _factory, sizes=sizes, max_ops_per_element=limit)


def test_interpreter_scaling_restores_existing_trace_after_error() -> None:
    # Arrange
    original = sys.gettrace()
    calls = 0

    def fails_after_warmup(a):
        nonlocal calls
        calls += 1
        if calls > 2:
            raise RuntimeError("failure")
        return a

    # Act & Assert
    with pytest.raises(RuntimeError, match="failure"):
        check_interpreter_scaling(fails_after_warmup, _factory, sizes=(1, 2))

    # Assert
    assert sys.gettrace() is original


@pytest.mark.parametrize(
    ("func", "expected"),
    [
        (_bulk, True),
        (_object_output, False),
        (lambda a: ["unexpected"], False),
        (lambda a: (1.0, 2.0), False),
        (lambda a: {"array": a, "scalar": 1.0, "nested": (True, None)}, True),
        (lambda a: np.array(["text"]), False),
    ],
)
def test_output_dtype_reports_unsupported_results(func, expected) -> None:
    # Act
    result = check_output_type(func, _factory, n=2)

    # Assert
    assert bool(result) is expected


def test_input_mutation_is_detected() -> None:
    # Act
    unchanged = check_no_input_mutation(_bulk, _factory, n=2)
    changed = check_no_input_mutation(_mutate, _factory, n=2)

    # Assert
    assert unchanged
    assert not changed
    assert "argument 0" in changed.details


def test_mutation_check_does_not_claim_to_check_non_arrays() -> None:
    # Act
    result = check_no_input_mutation(lambda value: value, lambda n: (n,))

    # Assert
    assert result.skipped
    assert not result


def test_mutation_check_rejects_object_arrays() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="object arrays"):
        check_no_input_mutation(lambda a: a, lambda n: (np.array([[]], dtype=object),))


def test_edge_sizes_follow_supported_sizes_and_report_bad_output() -> None:
    # Act
    valid = check_edge_sizes(_bulk, _factory, sizes=(0, 1))
    invalid = check_edge_sizes(_object_output, _factory, sizes=(0, 1))

    # Assert
    assert valid
    assert not invalid
    assert "n=0" in invalid.details


def test_reference_comparison_detects_values_and_shapes() -> None:
    # Act
    equal = check_matches_reference(_bulk, _loop, _factory, sizes=(0, 1, 4))
    wrong_values = check_matches_reference(_bulk, lambda a: a + 1, _factory, sizes=(2,))
    wrong_shape = check_matches_reference(_bulk, lambda a: a[:1], _factory, sizes=(2,))

    # Assert
    assert equal
    assert not wrong_values
    assert not wrong_shape
    assert "shape" in wrong_shape.details


def test_reference_receives_independent_arguments() -> None:
    # Act
    result = check_matches_reference(_mutate, lambda a: np.ones_like(a), _factory, sizes=(2,))

    # Assert
    assert result


@pytest.mark.parametrize(
    ("actual", "expected", "equal"),
    [
        (1.0, math.inf, False),
        (-math.inf, math.inf, False),
        (math.inf, math.inf, True),
        (math.nan, math.nan, True),
    ],
)
def test_reference_comparison_handles_nonfinite_values(actual, expected, equal) -> None:
    # Act
    result = check_matches_reference(lambda n: actual, lambda n: expected, lambda n: n, sizes=(1,))

    # Assert
    assert bool(result) is equal


def test_mutation_check_does_not_pass_for_uncheckable_mutable_argument() -> None:
    # Arrange
    class Uncheckable:
        shape = (1,)
        dtype = "float64"

        def tobytes(self):
            raise TypeError("cannot snapshot")

    # Act
    result = check_no_input_mutation(lambda value: value, lambda n: Uncheckable())

    # Assert
    assert result.skipped
    assert not result


def test_mutation_check_reports_partial_snapshot_as_skipped() -> None:
    # Arrange
    class Uncheckable:
        def __reduce__(self):
            raise TypeError("cannot snapshot")

    # Act
    result = check_no_input_mutation(
        lambda array, value: array, lambda n: (np.zeros(n), Uncheckable())
    )

    # Assert
    assert result.skipped
    assert "some mutable arguments" in result.details


def test_mutation_check_detects_changes_to_builtin_containers() -> None:
    # Act
    result = check_no_input_mutation(lambda items: items.append(3), lambda n: [1, 2])

    # Assert
    assert not result
    assert "modified" in result.details


@pytest.mark.parametrize(
    ("dtype", "valid"),
    [
        ("torch.float32", True),
        ("torch.float8_e4m3fn", True),
        ("torch.string", False),
        ("floatbanana", False),
    ],
)
def test_output_type_accepts_only_recognized_duck_typed_dtypes(dtype, valid) -> None:
    # Arrange
    class Array:
        shape = (2,)

        def __init__(self):
            self.dtype = dtype

    # Act
    result = check_output_type(lambda value: Array(), lambda n: n, n=2)

    # Assert
    assert bool(result) is valid


@pytest.mark.parametrize(
    ("actual", "expected", "equal"),
    [
        ({"v": [1.0, 2.0]}, {"v": [1.0 + 1e-11, 2.0]}, True),
        ({"v": [1.0]}, {"other": [1.0]}, False),
        ([1.0], [1.0, 2.0], False),
        ("a", "b", False),
    ],
)
def test_reference_comparison_handles_nested_results(actual, expected, equal) -> None:
    # Act
    result = check_matches_reference(lambda n: actual, lambda n: expected, lambda n: n, sizes=(1,))

    # Assert
    assert bool(result) is equal


def test_empty_size_checks_are_rejected() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="sizes"):
        check_edge_sizes(_bulk, _factory, sizes=())
    with pytest.raises(ValueError, match="sizes"):
        check_matches_reference(_bulk, _bulk, _factory, sizes=())


@pytest.mark.parametrize(("rtol", "atol"), [(math.inf, 0), (0, math.nan), (-1, 0), (0, -1)])
def test_reference_comparison_rejects_invalid_tolerances(rtol, atol) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="tolerances"):
        check_matches_reference(_bulk, _bulk, _factory, sizes=(1,), rtol=rtol, atol=atol)


def test_timing_uses_explicit_threshold_and_reports_outcome(monkeypatch) -> None:
    # Arrange
    times = iter((1.0, 1.000001, 2.0, 2.000002))
    monkeypatch.setattr("axilentra.vectorization_checks.time.perf_counter", lambda: next(times))

    # Act
    result = check_time_per_element(_bulk, _factory, n=10, repeats=2, max_ns=150)

    # Assert
    assert result
    assert "ns" in result.details


def test_timing_fails_when_best_time_exceeds_threshold(monkeypatch) -> None:
    # Arrange
    times = iter((0.0, 0.000002))
    monkeypatch.setattr("axilentra.vectorization_checks.time.perf_counter", lambda: next(times))

    # Act
    result = check_time_per_element(_bulk, _factory, n=10, repeats=1, max_ns=100)

    # Assert
    assert not result
    assert not result.skipped


@pytest.mark.parametrize(
    ("n", "repeats", "limit"), [(0, 1, 1.0), (1, 0, 1.0), (1, 1, 0.0), (1, 1, math.inf)]
)
def test_timing_rejects_invalid_configuration(n, repeats, limit) -> None:
    # Act & Assert
    with pytest.raises(ValueError):
        check_time_per_element(_bulk, _factory, n=n, repeats=repeats, max_ns=limit)


def test_assert_vectorized_passes_for_bulk() -> None:
    # Act & Assert
    assert_vectorized(_bulk, _factory, reference=_loop)


def test_assert_vectorized_reports_loop() -> None:
    # Act & Assert
    with pytest.raises(VectorizationError, match="source"):
        assert_vectorized(_loop, _factory)


def test_assert_vectorized_rejects_unavailable_source() -> None:
    # Act & Assert
    with pytest.raises(VectorizationError, match=r"\[SKIP\] source"):
        assert_vectorized(abs, _factory)


@pytest.mark.parametrize("check", [run_all, assert_vectorized])
def test_aggregate_checks_propagate_object_array_error(check) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="object arrays"):
        check(_bulk, lambda n: np.arange(n, dtype=object))


@pytest.mark.parametrize("check", [run_all, assert_vectorized])
def test_aggregate_checks_propagate_callable_error(check) -> None:
    # Arrange
    def fails(a):
        raise RuntimeError("callable failure")

    # Act & Assert
    with pytest.raises(RuntimeError, match="callable failure"):
        check(fails, _factory)


@pytest.mark.parametrize("check", [check_output_type, run_all, assert_vectorized])
def test_checks_propagate_argument_factory_errors(check) -> None:
    # Arrange
    error = RuntimeError("factory failure")

    def fails(n):
        raise error

    # Act & Assert
    with pytest.raises(RuntimeError, match="factory failure") as captured:
        check(_bulk, fails)

    # Assert
    assert captured.value is error


@pytest.mark.parametrize("check", [run_all, assert_vectorized])
@pytest.mark.parametrize("error_type", [TypeError, ValueError])
def test_aggregate_checks_propagate_dimension_signature_error(check, error_type) -> None:
    # Arrange
    error = error_type("signature unavailable")

    class InvalidSignatureFactory:
        @property
        def __signature__(self):
            raise error

        def __call__(self, n):
            return np.arange(n)

    # Act & Assert
    with pytest.raises(error_type, match="signature unavailable") as captured:
        check(_bulk, _factory, dimension_args=InvalidSignatureFactory())

    # Assert
    assert captured.value is error


def test_run_all_can_adapt_to_method_contract() -> None:
    # Act
    results = run_all(_mutate, _factory, edge_sizes=(), check_mutation=False)

    # Assert
    assert all(results)
    assert {result.name for result in results} == {"source", "interpreter scaling", "output type"}


def test_run_all_rejects_empty_reference_sizes() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="reference_sizes"):
        run_all(_bulk, _factory, reference=_bulk, reference_sizes=())


def test_run_all_can_enable_timing(monkeypatch) -> None:
    # Arrange
    monkeypatch.setattr(
        "axilentra.vectorization_checks.check_time_per_element",
        lambda func, make_args, *, max_ns: CheckResult("time per element", True, str(max_ns)),
    )

    # Act
    results = run_all(_bulk, _factory, timing_max_ns=123)

    # Assert
    assert results[-1].name == "time per element"
    assert results[-1].details == "123"


def test_report_distinguishes_failed_and_skipped_results() -> None:
    # Arrange
    results = [
        CheckResult("ok", True),
        CheckResult("bad", False, "reason"),
        CheckResult("missing", False, skipped=True),
    ]

    # Act
    report = format_report(results)

    # Assert
    assert "[PASS] ok" in report
    assert "[FAIL] bad\n    reason" in report
    assert "[SKIP] missing" in report


def test_skipped_result_is_not_a_pass_even_if_passed_flag_is_true() -> None:
    # Arrange
    result = CheckResult("missing", True, skipped=True)

    # Act
    report = format_report([result])

    # Assert
    assert not result
    assert "[SKIP] missing" in report


def test_vectorization_module_imports_without_numpy() -> None:
    # Arrange
    code = """
import builtins
original = builtins.__import__
def guarded(name, *args, **kwargs):
    if name == 'numpy':
        raise ModuleNotFoundError("missing numpy", name="numpy")
    return original(name, *args, **kwargs)
builtins.__import__ = guarded
import axilentra
import axilentra.vectorization_checks
assert 'numpy' not in __import__('sys').modules
"""

    # Act
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=False
    )

    # Assert
    assert result.returncode == 0, result.stderr


def test_dimension_scaling_detects_python_loop_over_an_axis() -> None:
    # Arrange
    def factory(rows, columns):
        return (np.zeros((rows, columns)),)

    def row_loop(values):
        return np.array([row.sum() for row in values])

    # Act
    result = check_dimension_scaling(row_loop, factory, small=(2, 2), large=(40, 4))

    # Assert
    assert not result
    assert "dimension 0" in result.details


@pytest.mark.parametrize(
    ("small", "large"), [((), ()), ((1, 2), (3,)), ((-1,), (2,)), ((2,), (2,))]
)
def test_dimension_scaling_rejects_invalid_sizes(small, large) -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="dimensions"):
        check_dimension_scaling(_bulk, lambda *sizes: sizes, small=small, large=large)


def test_dimension_scaling_infers_or_fills_bounds(monkeypatch) -> None:
    # Arrange
    monkeypatch.setattr(
        "axilentra.vectorization_checks.check_interpreter_scaling",
        lambda func, factory, *, sizes, max_ops_per_element: CheckResult("scale", True, str(sizes)),
    )

    def factory(rows, columns):
        return rows, columns

    # Act
    inferred = check_dimension_scaling(_bulk, factory)
    lower_only = check_dimension_scaling(_bulk, factory, small=(1, 2))
    upper_only = check_dimension_scaling(_bulk, factory, large=(40, 50))

    # Assert
    assert "(32, 2048)" in inferred.details
    assert "(1, 2048)" in lower_only.details
    assert "(32, 40)" in upper_only.details


def test_dimension_scaling_requires_bounds_for_variadic_factory() -> None:
    # Act & Assert
    with pytest.raises(ValueError, match="non-positional"):
        check_dimension_scaling(_bulk, lambda *sizes: sizes)


def test_peak_memory_does_not_reset_an_existing_trace() -> None:
    # Arrange
    started = not tracemalloc.is_tracing()
    if started:
        tracemalloc.start()

    try:
        # Act
        result = check_peak_memory(_bulk, _factory, sizes=(2, 4))

        # Assert
        assert result.skipped
        assert tracemalloc.is_tracing()
    finally:
        if started:
            tracemalloc.stop()


def test_peak_memory_reports_traced_growth(monkeypatch) -> None:
    # Arrange
    measurements = iter((100, 400))
    monkeypatch.setattr(
        "axilentra.vectorization_checks._peak_bytes", lambda *args: next(measurements)
    )

    # Act
    result = check_peak_memory(_bulk, _factory, sizes=(2, 4), max_ratio=100, max_exponent=3)

    # Assert
    assert result
    assert "exponent 2.00" in result.details


def test_peak_memory_measures_and_releases_trace() -> None:
    # Arrange
    if tracemalloc.is_tracing():
        pytest.skip("cannot measure independently while tracemalloc is active")

    # Act
    result = check_peak_memory(
        lambda size: bytearray(size + 100),
        lambda n: n,
        sizes=(10, 20),
        max_ratio=10000,
        max_exponent=100,
    )

    # Assert
    assert result
    assert "B at" in result.details
    assert not tracemalloc.is_tracing()


@pytest.mark.parametrize(("sizes", "ratio"), [((0, 2), 1.0), ((2, 2), 1.0), ((1, 2), math.nan)])
def test_peak_memory_rejects_invalid_configuration(sizes, ratio) -> None:
    # Act & Assert
    with pytest.raises(ValueError):
        check_peak_memory(_bulk, _factory, sizes=sizes, max_ratio=ratio)


def test_peak_memory_skips_if_allocations_cannot_be_measured(monkeypatch) -> None:
    # Arrange
    monkeypatch.setattr("axilentra.vectorization_checks._peak_bytes", lambda *args: 0)

    # Act
    result = check_peak_memory(_bulk, _factory, sizes=(2, 4))

    # Assert
    assert result.skipped
    assert not result


def test_time_scaling_uses_caller_selected_thresholds(monkeypatch) -> None:
    # Arrange
    samples = iter((0.002, 0.004))
    monkeypatch.setattr(
        "axilentra.vectorization_checks._seconds_per_call", lambda *args: next(samples)
    )
    monkeypatch.setattr("axilentra.vectorization_checks._loop_iteration_seconds", lambda: 0.001)

    # Act
    result = check_time_scaling(_bulk, _factory, sizes=(10, 20), max_exponent=2, max_loop_ratio=1)

    # Assert
    assert result
    assert "exponent 1.00" in result.details


def test_time_scaling_executes_timed_calls_and_calibration(monkeypatch) -> None:
    # Arrange
    times = iter((0.0, 0.02, 1.0, 1.02, 2.0, 2.04, 3.0, 3.04, 4.0, 5.0))
    monkeypatch.setattr("axilentra.vectorization_checks.time.perf_counter", lambda: next(times))

    # Act
    result = check_time_scaling(
        _bulk, _factory, sizes=(10, 20), repeats=2, max_exponent=2, max_loop_ratio=1000
    )

    # Assert
    assert result
    assert "loop ratio" in result.details


@pytest.mark.parametrize(("sizes", "threshold"), [((0, 2), 1.0), ((2, 2), 1.0), ((1, 2), math.inf)])
def test_time_scaling_rejects_invalid_configuration(sizes, threshold) -> None:
    # Act & Assert
    with pytest.raises(ValueError):
        check_time_scaling(_bulk, _factory, sizes=sizes, max_exponent=threshold, max_loop_ratio=1)


def test_time_scaling_skips_if_clock_cannot_measure(monkeypatch) -> None:
    # Arrange
    monkeypatch.setattr("axilentra.vectorization_checks._seconds_per_call", lambda *args: 0.0)
    monkeypatch.setattr("axilentra.vectorization_checks._loop_iteration_seconds", lambda: 1.0)

    # Act
    result = check_time_scaling(_bulk, _factory, sizes=(1, 2), max_exponent=2, max_loop_ratio=1)

    # Assert
    assert result.skipped
    assert not result


def test_run_all_includes_explicit_optional_checks(monkeypatch) -> None:
    # Arrange
    monkeypatch.setattr(
        "axilentra.vectorization_checks.check_dimension_scaling",
        lambda *args: CheckResult("dimensions", True),
    )
    monkeypatch.setattr(
        "axilentra.vectorization_checks.check_peak_memory",
        lambda *args: CheckResult("memory", True),
    )
    monkeypatch.setattr(
        "axilentra.vectorization_checks.check_time_scaling",
        lambda *args, **kwargs: CheckResult("timing", True),
    )

    # Act
    results = run_all(
        _bulk, _factory, dimension_args=lambda n: n, memory=True, timing_scaling=(2, 3)
    )

    # Assert
    assert [item.name for item in results[-3:]] == ["dimensions", "memory", "timing"]


def test_cli_scans_without_importing_target(tmp_path, capsys) -> None:
    # Arrange
    path = tmp_path / "example.py"
    path.write_text(
        "raise RuntimeError('not executed')\nx = [v for v in range(3)]\n", encoding="utf-8"
    )

    # Act
    status = main([str(path)])

    # Assert
    assert status == 1
    assert "loop" in capsys.readouterr().out


def test_cli_accepts_clean_directory_without_executing_files(tmp_path, capsys) -> None:
    # Arrange
    path = tmp_path / "example.py"
    path.write_text("raise RuntimeError('not executed')\n", encoding="utf-8")

    # Act
    status = main([str(tmp_path)])

    # Assert
    assert status == 0
    assert capsys.readouterr() == ("", "")


def test_cli_reports_missing_inputs_and_invalid_files(tmp_path, capsys) -> None:
    # Arrange
    invalid = tmp_path / "invalid.py"
    invalid.write_text("def broken(", encoding="utf-8")
    empty = tmp_path / "empty"
    empty.mkdir()

    # Act
    no_paths = main([])
    no_files = main([str(empty)])
    invalid_status = main([str(invalid)])
    missing_status = main([str(tmp_path / "missing.py")])
    output = capsys.readouterr().err

    # Assert
    assert (no_paths, no_files, invalid_status, missing_status) == (2, 2, 1, 1)
    assert "cannot be scanned" in output
