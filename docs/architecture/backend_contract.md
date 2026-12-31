# Backend Contract

**Status: Accepted.** This behavioral contract applies to every method.
The registry records the metadata described below, and the internal module
`axilentra._dispatch` selects and loads backends. The arithmetic mean exercises
the contract with a native implementation and a NumPy adapter. The names below
describe responsibilities, not import paths, field names, or public Python signatures.
See [ADR-0003](../adr/0003-separate-api-and-backends.md) for the design decision.

## Registration and discovery

A method is a public mathematical operation. A backend is one implementation
of that operation. A single canonical method identifier may have multiple
backends; distinct labels within that method identify them. Catalog IDs
track work and do not, on their own, make an entry callable.
Published canonical identifiers follow the
[method identifier policy](../METHOD_IDENTIFIER_POLICY.md), separately from
catalog IDs and backend labels.

The [registry](overview.md#registry-delivery) holds the metadata and provides
public read-only discovery and lookup.
Confirmed relationships used by the API belong in the registry; record their
rationale in tracked documentation, not solely in the local audit. Unresolved
catalog relationships remain in the backlog until verified.

For each implementation, record:

| Information | Purpose |
| --- | --- |
| Method and backend identifiers | Identify the implementation unambiguously. Reject duplicate registrations instead of silently replacing one. |
| Execution entry point | Identifies the native implementation or adapter used after selection. |
| Supported capabilities | Describe relevant input shapes or dtypes, vectorization support, supported parameters, execution mode, and devices. Declare only verified capabilities for each backend. |
| Optional dependencies | Identify any required external package and the extra or other supported way to install it. |
| Complexity and assumptions | Describe time and auxiliary-space bounds by phase and algorithm variant when known. Define the size variables and state the assumptions. Use *unknown* when a bound cannot be established. |

The registry should be deterministic. Listing a method or its capabilities
must not require importing an optional dependency or executing the method.

## Selecting an implementation

1. Validate arguments that apply to every backend against the public
   method contract.
2. If the caller requests a backend, resolve that backend only. Otherwise,
   use the method's declared default. Registration order does not choose the
   default. Initial dispatch does not rank backends by estimated speed or
   memory use.
3. Check that the selected backend supports the requested inputs and options.
   Only then load any dependency needed to execute it.
4. If the selected backend is unknown, incompatible, or unavailable, report
   the reason and any documented remedy. Do not silently pick another
   backend because a dependency is missing or execution failed.

For a missing optional dependency, identify the selected backend and how
to install its extra. Do not treat an unrelated import or runtime error as
a missing dependency; retain its cause.

| Situation | Error |
| --- | --- |
| The method has no backend with the requested name | `UnknownBackendError` |
| The backend does not support the input or parameter | `UnsupportedCapabilityError` |
| The optional dependency is not installed | `BackendUnavailableError` |
| Another import or execution error | The original error, unchanged |

The [API reference](../api/axilentra.md#experimental-exceptions) describes these
experimental exceptions. Methods accept the backend name as a keyword-only
`backend` argument; `None` selects the default.

A method that creates a `Distribution` stores the name of the selected backend
in the returned object. The functions `distribution_density`,
`distribution_cumulative`, and `distribution_quantile` use that backend and have
no `backend` argument. They never replace it: if it is unavailable, they raise
`BackendUnavailableError`. If it cannot compute the requested quantity, they
raise `UnsupportedCapabilityError`. If a calculation fails or its result is not
accurate, they raise `ConvergenceError`. A backend that supports only some valid
parameters checks them when the distribution is created, and raises
`UnsupportedCapabilityError` then.

## Executing the method

Native implementations and adapters must satisfy the same method contract
for the capabilities they advertise. An adapter is responsible for
translating parameters, upstream defaults, errors it can recognize, and
output into Axilentra's documented behavior. A backend must not change
caller-owned data unless the method explicitly documents that behavior.

Validate result structure, shape, dtype, and documented edge cases across
backends. Compare floating-point results using justified tolerances rather
than assuming bit-for-bit equivalence. If an upstream implementation cannot
provide the specified behavior for an option, declare it unsupported rather
than approximating it silently.

## Contract test delivery

Controlled test doubles may exercise test mechanics, but must not be exposed as
product methods or presented as evidence that real backends satisfy the
contract.

Exercise the same applicable contract cases against every backend of a method.
The arithmetic mean is the reference example: its shared cases are in
`tests/consistency/test_mean.py`. Test each declared capability and documented
difference, unsupported requests, dependency failures and the absence of silent
fallback. Check numerical correctness against an independent reference for each backend, with justified
tolerances; agreement between backends alone is insufficient.

## Acceptance evidence

- A clean installation can import the base package and inspect available
  metadata without installing optional extras.
- The same contract tests exercise a native reference implementation and
  an adapter. Numerical tests include an independent reference and relevant
  edge cases, following the
  [numerical validation standard](../NUMERICAL_VALIDATION_STANDARD.md).
- Tests cover duplicate identities, deterministic default selection,
  explicit backend requests, unsupported capabilities, missing dependencies,
  and errors that must not trigger a fallback.
- The method reference documents backend availability, installation
  requirements, and any known limitations. Complexity metadata is not a
  performance claim; claims about speed or memory need
  [measurements](../BENCHMARKING_CONVENTIONS.md).

Use the [dependency policy](../DEPENDENCY_POLICY.md) to review a proposed
adapter's dependency. A public plugin loading mechanism, persisted registry
schema, and automatic selection based on measured performance are outside
this contract.
