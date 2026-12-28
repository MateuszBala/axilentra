# Verifying Vectorization

This guide helps contributors and coding assistants check numerical
implementations against the [vectorization policy](VECTORIZATION_POLICY.md).
It applies to each supported implementation and backend, including adapters.
Axilentra does not yet provide numerical methods or backends; the example
below illustrates a possible NumPy implementation, not a package API.

## Table Of Contents

- [Evidence and limitations](#evidence-and-limitations)
- [Verification workflow](#verification-workflow)
- [Example diagnostic test](#example-diagnostic-test)
- [Reading and adapting diagnostics](#reading-and-adapting-diagnostics)
- [Review checklist](#review-checklist)
- [Reporting requirements for coding assistants](#reporting-requirements-for-coding-assistants)

## Evidence and limitations

Vectorization means that the implementation performs eligible element-wise
work through backend bulk operations rather than per-element Python calls.
It does not imply a particular runtime, numerical correctness, or support for
every shape or dtype. Other backend-specific work and permitted exceptions
remain subject to the policy.

The experimental [`axilentra.vectorization_checks`](api/axilentra.md#experimental-vectorization-diagnostics)
module provides supporting evidence, **not a proof**. A pass covers only the
tested inputs and what a particular heuristic can observe. A failure is a
finding to investigate, not necessarily a violation: a loop over chunks or
solver iterations can be valid. A skip is not evidence of success. Combine
diagnostics with source and call-path review, independent numerical and
contract tests, and applicable measurements.

The module uses the Python standard library. Its callers provide their own
array backend; the example uses NumPy, which is a development dependency, not
a runtime dependency of the diagnostic module. Backend objects must support
the operations used by the selected checks. Calls can have side effects:
diagnostics execute the function repeatedly, may deep-copy or serialize
arguments, and opcode diagnostics temporarily replace the current thread's
trace function. Coverage and debuggers do not observe traced calls normally.

## Verification workflow

For each new or changed numerical implementation:

1. **Establish the contract.** Identify the method, backend and registry
   `supports_vectorization` value. Record supported shapes, dtypes, devices,
   boundaries, invalid values, mutation and output ownership. Determine
   which paths should use bulk operations and which exceptions apply.
2. **Inspect reachable code.** Review the implementation and relevant
   helpers, conversions, callbacks, backend calls and adapters. A source
   scan can help:

   ```bash
   uv run python -m axilentra.vectorization_checks path/to/numerical_code
   ```

   The command reads files without importing them. It returns 0 for no
   findings, 1 for findings or unreadable files, and 2 for no paths or no
   Python files. Review each finding in context; scanning a directory does
   not prove that uninspected dependencies or native code are vectorized.
3. **Choose representative inputs.** Write a deterministic factory
   `make_args(n)` that returns a fresh single argument or a tuple of
   positional arguments. Let `n` vary a relevant size and choose supported
   values. Exercise applicable branches, dimensions, dtypes, layouts, and
   special values such as `NaN` and infinities; test invalid values separately
   according to the contract. Do not require empty inputs when they are
   intentionally unsupported.
4. **Establish expected behavior independently.** Follow the
   [numerical validation standard](NUMERICAL_VALIDATION_STANDARD.md): use
   analytical or published results, or another independently validated
   reference, and justify tolerances. A small, readable loop reference is
   useful when replacing a loop, but does not by itself replace independent
   validation. Do not silently change a reference to match the implementation.
5. **Run suitable diagnostics.** Add a diagnostic test for each implementation
   in accordance with its declared vectorization status and contract. The
   default `assert_vectorized` checks source, interpreter scaling, output
   type, input mutation and sizes 0 and 1; a reference comparison runs only
   if a reference is supplied. Optional checks require explicit parameters.
   Use individual checks if the aggregate assumptions do not fit. For
   `supports_vectorization=False`, test the documented limitation and actual
   behavior rather than requiring an aggregate assertion to pass or a
   heuristic to fail.
6. **Review and measure.** Complete the checklist below, investigate every
   failure and skip, and record applicable evidence. Investigate scaling and
   memory at representative sizes when relevant. Follow the
   [benchmarking conventions](BENCHMARKING_CONVENTIONS.md) when a change
   requires a benchmark or makes a performance claim.

## Example diagnostic test

The following complete illustrative test module uses the current API. It
assumes a contract accepting one-dimensional `float64` NumPy arrays,
including empty inputs and `NaN`, and returning a new array of the same
shape and dtype. The explicit expected values are an analytical example;
the loop is an additional comparison, not a general independent validation.

```python
import numpy as np
import pytest

from axilentra.vectorization_checks import assert_vectorized


def soft_threshold(values, threshold):
    return np.sign(values) * np.maximum(np.abs(values) - threshold, 0.0)


def soft_threshold_loop(values, threshold):
    result = []
    for value in values:
        if np.isnan(value):
            result.append(float("nan"))
        elif value > threshold:
            result.append(value - threshold)
        elif value < -threshold:
            result.append(value + threshold)
        else:
            result.append(0.0)
    return result


@pytest.mark.parametrize("case", ("ordinary", "nan", "strided"))
def test_soft_threshold_vectorization(case):
    # Arrange
    def make_args(n):
        size = 2 * n if case == "strided" else n
        values = np.arange(size, dtype=np.float64) / 5 - 2
        if case == "strided":
            values = values[::2]
        if case == "nan" and n:
            values[0] = np.nan
        return values, 0.5

    # Act & Assert
    assert_vectorized(soft_threshold, make_args, reference=soft_threshold_loop)


def test_soft_threshold_values_shape_and_dtype():
    # Arrange
    values = np.array([-2.0, -0.25, 2.0], dtype=np.float64)

    # Act
    result = soft_threshold(values, 0.5)

    # Assert
    np.testing.assert_array_equal(result, [-1.5, 0.0, 1.5])
    assert result.shape == values.shape
    assert result.dtype == values.dtype
    assert not np.shares_memory(result, values)
```

In a real test, select cases from the actual contract, include relevant
invalid inputs and additional independently sourced references, and use
justified tolerances where exact equality is inappropriate. The example's
output ownership assertion applies only because its illustrative contract
requires a new array.

## Reading and adapting diagnostics

`run_all(func, make_args, ...)` returns individual `CheckResult` objects;
`format_report(results)` renders `PASS`, `FAIL`, and `SKIP` entries. A skipped
result is false in a Boolean context, and `assert_vectorized` raises
`VectorizationError` for a failed **or skipped** check. Errors from the
function or factory can propagate instead of becoming report entries.

For example, after defining the two `soft_threshold` functions above:

```python
from axilentra.vectorization_checks import format_report, run_all


def make_report_args(n):
    return np.arange(n, dtype=np.float64), 0.5


results = run_all(soft_threshold, make_report_args, reference=soft_threshold_loop)
print(format_report(results))
```

Inspect the individual outcomes rather than assuming that a printed report
is a pass.

| Check | Evidence and limitations |
| --- | --- |
| `source` | Flags patterns worth reviewing. `check_source` inspects the callable's available source, not its helpers. Native code and dynamic dispatch may be opaque. |
| `interpreter scaling` | Compares Python opcode counts at two sizes, including traced Python helper calls. Growth is not necessarily a per-element loop; native loops may not appear. |
| `dimension scaling` | Varies each factory dimension separately when `dimension_args` is supplied. It can flag valid axis, chunk, or solver work and cannot establish behavior for all shapes. |
| `output type` and `edge sizes` | Flag unsupported output types and check selected sizes. They do not prove the documented shape, dtype, numerical behavior, or error contract. |
| `no input mutation` | Compares snapshots of top-level arguments; it does not prove that outputs do not alias inputs or cover every nested/backend state. Uncheckable arguments may produce a skip. |
| `matches reference` | Compares values and, for array results on both sides, shapes. Specify suitable sizes and independently justified tolerances. Test dtype and invalid-value semantics separately. |
| `peak memory` | Optional `tracemalloc` estimate; it does not account for all native or device memory and skips if tracing is already active or measurements are insufficient. |
| `time scaling` / `time per element` | Optional, machine- and workload-dependent heuristics. Neither proves vectorization, identifies a specific loop, or replaces a benchmark. |

For multiple input dimensions, `dimension_args` accepts a factory with one
positional size per dimension. Default bounds can be unsuitable or expensive;
call `check_dimension_scaling` directly with appropriate `small` and `large`
bounds when needed. Likewise, call `check_matches_reference` directly for
explicit `rtol` and `atol`, or `check_peak_memory` for method-specific
limits. `run_all` and `assert_vectorized` enable memory with `memory=True`,
per-element timing with `timing_max_ns`, and timing scaling with
`timing_scaling=(max_exponent, max_loop_ratio)`. Both timing thresholds must
be chosen for the workload; there is no universal safe value.

For example, the following diagnostic varies rows and columns independently;
its bounds are illustrative and must be adapted to a real method:

```python
import numpy as np

from axilentra.vectorization_checks import check_dimension_scaling, format_report


def make_matrix(rows, columns):
    return np.zeros((rows, columns))


result = check_dimension_scaling(
    lambda values: np.maximum(values, 0), make_matrix, small=(2, 2), large=(20, 30)
)
print(format_report([result]))
```

Do not change a threshold, omit a check, narrow the tested sizes, or add a
suppression just to obtain a pass. First understand the finding and document
why an adjustment matches the contract; use separate tests for omitted
behavior where applicable. A comment containing `# vectorization: ok`
suppresses a source finding on that line or the next. Give its reason in the
comment, identify it in the PR, and follow the policy's stricter requirements
for an actual per-element loop. A marker is not a waiver of those requirements.

## Review checklist

For each applicable item, identify the evidence or state why it does not
apply. A missing check remains unverified, not passed.

- [ ] **Declared behavior and call paths:** The registry status matches each
  implementation; reachable helpers, conversions, callbacks and backend
  operations have been reviewed. Document opaque upstream or native paths.
- [ ] **Work and exceptions:** Bulk operations handle the intended elements;
  investigate Python-level loops, scalar operations and array growth.
  Explain valid axis, solver and chunk loops and every exception or marker.
- [ ] **Correctness and edge cases:** Independent references, justified
  tolerances, supported and invalid cases, branches, `NaN` and infinity
  behavior have been checked as applicable. Avoid assuming that a diagnostic
  pass establishes numerical correctness.
- [ ] **Shapes and dtypes:** Check expected output shapes, broadcasting,
  axes, dtypes, promotion, integer overflow and relevant non-contiguous
  layouts. A conversion such as `float64` is not automatically safe or
  contract-compatible.
- [ ] **Masks and conditionals:** Check both branches and masked operations.
  In NumPy, `np.where(condition, a / b, 0)` still evaluates the division;
  guard the operation itself when required by the contract.
- [ ] **Mutation and aliasing:** Check caller-owned inputs, views, output
  ownership and permitted in-place behavior. Test memory sharing only where
  the contract prohibits it; unchanged inputs alone do not rule out aliasing.
- [ ] **Scaling and memory:** Review representative sizes, intermediates and
  allocation behavior, including native or device memory where relevant.
  Use reproducible benchmarks and a comparable baseline when required;
  disclose measurements that could not be made.
- [ ] **Documentation and evidence:** Public documentation states relevant
  shapes, dtypes, behavior and limitations. Tests, diagnostic outcomes,
  references, assumptions and unresolved issues are recorded for review.

## Reporting requirements for coding assistants

For a new or changed numerical implementation, follow this workflow and the
[implementation checklist](IMPLEMENTATION_CHECKLIST.md). Before claiming the
work is complete:

1. Run the applicable tests and diagnostics; report exact commands, backend,
   inputs or test cases, and actual outcomes. Distinguish failures, skips,
   errors and checks not run. Do not invent output or measurements.
2. Report **each** review-checklist item as verified, not applicable with a
   reason, or unverified with the missing evidence and risk. Identify
   relevant source locations and the declared registry status. A clean static
   scan or passing diagnostic is not enough on its own.
3. Explain every threshold adjustment, omitted check, marker, exception and
   reference or implementation disagreement. Resolve disagreements against
   the contract and independent evidence; if the intended behavior remains
   unclear, ask the maintainer instead of guessing. Do not alter tests,
   references or diagnostic logic merely to hide a failure.
4. In the PR when one exists, record the same evidence, limitations and
   rationale according to project review conventions. In the final response,
   summarize what was verified and explicitly identify unresolved or skipped
   work. Human review remains necessary; an LLM does not provide a guarantee.
