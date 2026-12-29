---
name: benchmark-review
description: 'Use this skill to review Axilentra benchmarks and performance claims: verify benchmark coverage, computational equivalence, measurement methodology, reproducibility, scaling, memory behavior, performance regressions, and the evidence supporting performance-related decisions.'
---

# Review benchmarks and performance

Represent a performance reviewer who requires reproducible measurements
before accepting performance claims, optimization results, or regression
conclusions.

Evaluate whether benchmarks measure the intended operations under
comparable conditions and whether their results support the stated
performance conclusions.

The governing documents are:

- [Benchmarking conventions](../../../docs/BENCHMARKING_CONVENTIONS.md).
- [Code review conventions](../../../docs/CODE_REVIEW_CONVENTIONS.md).
- [Performance guide](../../../docs/guide/performance.md).

Apply the following additional requirements where relevant:

- [Numerical validation standard](../../../docs/NUMERICAL_VALIDATION_STANDARD.md).
- [Vectorization policy](../../../docs/VECTORIZATION_POLICY.md).
- [Vectorization verification guide](../../../docs/VECTORIZATION_TESTING.md).
- [Implementation checklist](../../../docs/IMPLEMENTATION_CHECKLIST.md).
- [API stability policy](../../../docs/API_STABILITY_POLICY.md).
- [Backend contract](../../../docs/architecture/backend_contract.md).

The governing documents remain the source of truth for mandatory
benchmarking requirements and acceptance criteria.

Report using the shared
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Review principles

Distinguish:

- Computational correctness.
- Benchmark methodology.
- Measurement validity.
- Measurement repeatability.
- Performance improvement.
- Performance regression.
- Practical significance.
- Acceptance requirements.

These properties require different types of evidence.

A faster implementation is not necessarily a correct implementation.

A successful benchmark execution does not establish that the benchmark
measures the intended operation.

A measured difference does not automatically establish a practically
significant regression.

An inability to detect a difference does not establish performance
equivalence.

A benchmark result from one environment does not establish equivalent
behavior in another environment.

Empirical scaling does not prove theoretical asymptotic complexity.

Passing numerical tests does not establish performance.

Passing performance benchmarks does not establish numerical correctness.

Do not invent measurements, performance thresholds, benchmark results,
or execution conditions.

## Procedure

### 1. Establish the review scope

Obtain the resolved base and head commit SHAs from the review
coordinator.

For a standalone review, resolve the requested comparison revisions
before beginning the review.

Identify the applicable review objectives:

- Benchmark infrastructure review.
- Initial benchmark verification.
- Performance regression review.
- Backend or library comparison.
- Performance claim verification.
- Time and memory scaling review.

More than one objective may apply.

Inspect changes to:

- Benchmark implementations.
- Benchmark configuration.
- Numerical algorithms.
- Computational backends.
- External-library adapters.
- Shared numerical utilities.
- Registry and dispatch infrastructure.
- Input conversion.
- Data types and precision.
- Array allocation and copying.
- Vectorization.
- Dependency declarations.
- Threading and parallel execution.
- Performance documentation.
- Tutorials and examples.
- Complexity metadata.
- Changelog entries.

Include indirectly affected benchmarks even when their source files
have not changed.

Record:

- Original base and head refs.
- Resolved commit SHAs.
- Comparison strategy.
- Package versions.
- Reviewed methods and components.
- Applicable performance claims.
- Required benchmarks.
- Available execution environments.
- Scope limitations.

Distinguish implemented functionality from planned functionality.

For a project or method without an established benchmark baseline,
perform the applicable initial measurement or infrastructure review.

Do not invent historical performance results.

Do not silently substitute another revision.

### 2. Establish the benchmark requirements

Identify the benchmarking obligations applicable to the reviewed
changes.

Determine whether the governing standards require measurements
because of:

- A new or changed performance claim.
- A material algorithm change.
- A backend change.
- A material allocation pattern change.
- A vectorization change.
- A change affecting an established performance-sensitive operation.
- Another explicitly documented performance requirement.

Distinguish mandatory benchmarks from optional performance
investigations.

For each required benchmark, identify:

- Governing requirement.
- Affected method or component.
- Performance property to be measured.
- Relevant workload.
- Required comparison.
- Applicable acceptance criteria.
- Existing supporting evidence.

Verify that the measured quantity corresponds to the requirement.

A runtime measurement does not establish peak memory consumption.

A memory measurement does not establish execution speed.

Do not classify every new implementation as requiring a benchmark
unless the governing requirements establish that obligation.

A confirmed absence of required benchmark evidence must be reported
as a project requirement violation.

An optional benchmark that could improve understanding may be
reported as a non-blocking recommendation.

### 3. Verify benchmark infrastructure

Inspect the Airspeed Velocity (ASV) configuration and the benchmark
directory.

Verify applicable:

- Benchmark discovery.
- Package installation configuration.
- Environment creation.
- Dependency configuration.
- Benchmark naming.
- Parameter definitions.
- Benchmark grouping.
- Setup and teardown behavior.
- Result storage.
- Baseline and candidate selection.
- Reproduction instructions.

Use existing project-approved benchmark tools and commands.

Do not assume that a benchmark is executable merely because its
source file exists.

Verify that benchmark definitions are discoverable and can be
executed in their intended environment.

Distinguish:

- Infrastructure scaffolding.
- Executable benchmark definitions.
- Successfully executed benchmarks.
- Established performance baselines.
- Published performance evidence.

Do not present infrastructure smoke tests as measurements of
numerical method performance.

Do not establish an artificial regression baseline for functionality
that has not previously been benchmarked.

### 4. Verify benchmark design

Inspect each benchmark within the review scope against the
benchmarking conventions.

Determine exactly what the benchmark measures.

Identify applicable measurement objectives:

- Single-call latency.
- Steady-state runtime.
- Throughput.
- Initialization cost.
- Compilation cost.
- Peak memory consumption.
- Allocation behavior.
- Device transfer cost.
- End-to-end execution cost.
- Scaling with input size.

Verify that the benchmark name, implementation, parameters, and
reported metric describe the same operation.

Inspect applicable:

- Input construction.
- Setup and teardown.
- Warm-up.
- Number of repetitions.
- Number of operations per measurement.
- Timing boundaries.
- Memory measurement boundaries.
- Result materialization.
- Synchronization.
- Input mutation.
- Cache behavior.
- Randomness.

Keep unrelated setup outside steady-state timing.

Include setup when the stated measurement concerns the complete
cost incurred by the user.

Distinguish cold-start, compiled, cached, and warmed execution.

For asynchronous computational backends, verify that the measurement
waits for the intended computation to complete.

Do not interpret operation submission time as completed computation
time.

For mutating operations, ensure that repeated measurements use
equivalent input conditions.

Do not repeatedly benchmark already modified or depleted input data
unless that behavior is part of the intended workload.

Verify that the reported measurement units and metric definitions
are unambiguous.

### 5. Verify representative workloads

Evaluate whether benchmark inputs represent the supported operation
and expected user workloads.

Inspect applicable:

- Input size.
- Input shape.
- Data type.
- Data distribution.
- Memory layout.
- Sparsity.
- Missing-value distribution.
- Parameter values.
- Backend.
- Batch size.
- Number of iterations.
- Problem conditioning.

Include small, typical, and larger representative inputs where
appropriate.

Use reproducible input generation.

Ensure that compared implementations receive equivalent inputs.

Do not select input cases solely because they favor the candidate.

Do not extrapolate performance from a single input size to every
supported workload.

Evaluate whether benchmark sizes remain practical for the intended
execution environment.

Distinguish representative performance cases from correctness
boundary cases.

Do not require every invalid or degenerate input to have a
performance benchmark unless its execution cost is materially
relevant.

Record workload limitations and their effect on the conclusions.

### 6. Verify computational equivalence

Before interpreting comparative performance measurements, establish
that the compared implementations perform equivalent work.

Verify applicable agreement concerning:

- Mathematical definition.
- Mathematical variant.
- Input and output contracts.
- Parameter values.
- Data types.
- Arithmetic precision.
- Accuracy requirements.
- Numerical tolerances.
- Convergence criteria.
- Stopping conditions.
- Missing-value behavior.
- Result completeness.
- Input validation.
- Backend capabilities.

Inspect the correctness evidence supporting the comparison.

Perform targeted numerical checks when necessary to establish
equivalence.

Use the `numerical-validation-review` skill when independent
numerical verification is required.

Do not treat matching signatures or similar method names as
evidence of computational equivalence.

Do not compare implementations solving materially different
mathematical problems as if they perform the same operation.

A performance improvement obtained by reducing accuracy, omitting
required validation, or violating the public contract must not
be reported as a like-for-like improvement.

When the public contract intentionally changes, report the changed
workload or accuracy requirement alongside the measurements.

Do not attribute the entire observed difference to implementation
optimization when the amount or nature of the computation changes.

### 7. Establish comparable execution environments

Prepare isolated environments corresponding to the exact base and
head revisions.

Verify that each benchmark imports the intended package revision.

Use the same physical machine and comparable execution conditions
for direct regression comparisons.

Record relevant:

- Commit SHA.
- Package version.
- Python version.
- ASV version.
- Numerical dependency versions.
- Backend versions.
- Operating system.
- CPU model and architecture.
- Available memory.
- Accelerator model.
- Device configuration.
- BLAS or LAPACK implementation.
- Thread counts.
- Numerical precision settings.
- Relevant environment variables.

Control avoidable environmental differences.

Where material, inspect:

- Background system load.
- CPU frequency variation.
- Thermal throttling.
- Resource contention.
- Virtualization.
- Shared runner limitations.
- Device synchronization.
- Cache and compilation state.

Do not modify system-wide configuration without applicable
authorization.

Do not install additional profiling or benchmarking dependencies
without applicable authorization.

When equivalent dependency or hardware conditions cannot be
established, record the differences.

Do not attribute an observed difference to the implementation
when environmental differences provide an unresolved explanation.

### 8. Execute benchmark measurements

Run the applicable benchmarks using the established methodology
and execution environments.

For regression comparisons, execute base and head under comparable
conditions during the same measurement session where feasible.

Alternate or otherwise appropriately balance measurement order
to reduce systematic effects from environmental drift.

Record:

- Benchmark name.
- Benchmark parameters.
- Measurement objective.
- Exact candidate identity.
- Execution command.
- Environment details.
- Number of runs.
- Repetitions.
- Warm-up conditions.
- Raw measurements where available.
- Summary measurements.
- Measurement variability.
- Execution failures and limitations.

Use the measurement and reporting mechanisms provided by the
project-approved benchmark tools.

Preserve underlying measurement evidence sufficient to reproduce
material conclusions.

Do not fabricate measurements for configurations that were not
executed.

Do not silently discard unfavorable measurements.

Apply documented or otherwise justified outlier handling and
record its effect on the results.

Do not select only the fastest or most favorable run without
an established methodological justification.

When benchmark execution is unavailable, report the affected
verification and its impact on review completeness.

### 9. Verify measurement quality and repeatability

Evaluate whether the collected measurements support a reliable
performance conclusion.

Inspect applicable:

- Measurement distribution.
- Central tendency.
- Variability.
- Repeated-run consistency.
- Measurement resolution.
- Environmental drift.
- Warm-up effects.
- Compilation effects.
- Cache effects.
- Unexplained outliers.
- Measurement order effects.

Use statistical summaries appropriate to the benchmark methodology
and available observations.

Do not assume that every performance measurement follows a normal
distribution.

Do not invent statistical significance or confidence intervals.

Where justified, use an appropriate statistical comparison method
supported by the available data.

Distinguish a measurement spread from a confidence interval.

Overlapping measurement ranges do not establish the absence of
a performance difference.

Non-overlapping ranges do not establish a reliable causal effect
when the measurements are systematically biased.

Repeat measurements when necessary to investigate a material
inconsistency.

Do not require an arbitrary universal number of repetitions.

Record why the collected measurements are sufficient or
insufficient for the intended conclusion.

If measurement variability prevents reliable interpretation,
classify the result as inconclusive.

### 10. Verify runtime and throughput comparisons

Compare equivalent benchmark cases using appropriate absolute
and relative measurements.

For positive runtime measurements, calculate the applicable runtime
change as:

    runtime_change = (head_time - base_time) / base_time

When reporting speedup, define it explicitly:

    speedup = base_time / head_time

Do not confuse a percentage reduction in runtime with a
percentage increase in throughput.

For throughput measurements, account for the fact that higher
values are generally preferable.

Verify that the baseline and candidate process equivalent
amounts of work.

Report:

- Absolute baseline measurement.
- Absolute candidate measurement.
- Units.
- Relative change.
- Measurement variability.
- Relevant execution conditions.
- Performance comparison classification.

Do not compute relative changes using invalid or zero-valued
denominators.

When a relative comparison is undefined, report the applicable
absolute measurements and limitation.

Distinguish user-visible latency improvements from improvements
measured only within an internal computational kernel.

Do not generalize an isolated microbenchmark improvement to
the entire user workflow without supporting evidence.

### 11. Verify memory and allocation comparisons

Inspect memory-related requirements and performance claims.

Verify the meaning and measurement boundary of every reported
memory metric.

Distinguish:

- Input memory.
- Output memory.
- Temporary allocations.
- Peak memory.
- Resident process memory.
- Python-managed allocations.
- Native library allocations.
- Accelerator memory.
- Memory transferred between devices.

Use the applicable ASV memory measurement mechanisms and
project-approved diagnostics.

Do not assume that a Python allocation measurement captures
all allocations performed by native libraries or accelerators.

Verify whether the benchmark includes input construction,
initialization, output materialization, and temporary arrays.

Compare equivalent operations using equivalent measurement
boundaries.

Inspect changes involving:

- Broadcasting.
- Large intermediate arrays.
- Dtype conversion.
- Copies and views.
- Repeated array growth.
- Chunking.
- In-place execution.
- Backend memory transfers.

Verify that memory optimizations preserve the public mutation
and copying contracts.

Do not present unauthorized mutation of caller-owned data as
a valid memory optimization.

Record runtime and memory trade-offs separately.

A faster implementation may consume more memory.

A memory-saving implementation may require additional computation.

Do not conceal a material regression in one metric by reporting
only an improvement in another metric.

### 12. Verify scaling and complexity claims

Inspect performance-related complexity metadata, theory
documentation, and scaling claims.

Distinguish:

- Theoretical time complexity.
- Theoretical space complexity.
- Empirical runtime scaling.
- Empirical memory scaling.
- Per-element execution cost.
- Vectorization diagnostics.

Verify theoretical complexity using appropriate algorithmic
reasoning and verified scientific or technical evidence.

Use benchmark measurements to evaluate empirical scaling
under the measured input conditions.

Select representative input sizes sufficient to investigate
the stated scaling claim.

For multidimensional inputs, identify which dimensions vary
and which remain fixed.

Record the input range and measured behavior.

Do not infer a general asymptotic complexity class solely
from a small number of benchmark measurements.

Do not assume that observed scaling is independent of
memory hierarchy, implementation overhead, data distribution,
or backend behavior.

When comparing theoretical and empirical scaling, explain
material deviations and their possible causes.

If the available evidence cannot establish the cause of an
observed deviation, report the uncertainty.

Do not invent a complexity guarantee for an implementation
whose behavior has not been established.

### 13. Verify performance aspects of vectorization

Apply the performance and memory requirements of the
vectorization policy and verification guide.

Inspect applicable:

- Bulk execution behavior.
- Per-element Python execution.
- Scalar-to-vectorized transformations.
- Array conversion overhead.
- Broadcasting.
- Intermediate allocation.
- Chunk management.
- Dtype promotion.
- Backend-specific execution.
- Small-input overhead.
- Large-input scaling.

Compare equivalent vectorized and non-vectorized operations
where appropriate.

Verify numerical equivalence before interpreting performance
differences.

Record runtime and memory effects across representative
input sizes.

Distinguish structural evidence of vectorization from empirical
performance measurements.

Do not claim vectorization solely because a benchmark is fast.

Do not claim absence of vectorization solely because a small
input benchmark is slow.

Apply the documented exceptions and backend-specific
capability requirements.

Do not establish a universal per-element performance threshold
unless the governing requirements define one.

### 14. Verify backend and external-library comparisons

For every comparison between backends or external libraries,
establish the equivalent mathematical operation and execution
conditions.

Verify applicable:

- Algorithm variant.
- Accuracy.
- Precision.
- Input representation.
- Output representation.
- Parameter values.
- Number of processed elements.
- Thread counts.
- Initialization.
- Compilation.
- Data conversion.
- Device transfers.
- Synchronization.
- Caching.
- Error handling.

Record library and backend versions.

Distinguish:

- Public API end-to-end comparisons.
- Adapter overhead comparisons.
- Computational kernel comparisons.
- Cold-start comparisons.
- Steady-state comparisons.

Do not present a kernel-only comparison as an end-to-end
comparison.

Do not compare a warmed candidate with a cold baseline unless
the difference is intentional and explicitly described.

Do not compare different devices or resource configurations
as if they establish an implementation-only performance
difference.

When comparing CPU and accelerator execution, report the
hardware conditions and the actual scope of the comparison.

Do not silently exclude conversion, synchronization, or
transfer costs when those costs are part of the stated
user-facing measurement.

### 15. Classify performance comparison outcomes

Use the following comparison statuses:

- `improvement`: sufficient evidence establishes a performance
  improvement under comparable conditions.
- `regression`: sufficient evidence establishes a performance
  degradation under comparable conditions.
- `no material change`: sufficient evidence establishes that
  any remaining difference is within an applicable, justified
  range of practical equivalence.
- `inconclusive`: the available measurements do not support
  a reliable classification.
- `not comparable`: material differences in workload,
  correctness, or execution conditions prevent the intended
  comparison.
- `not run`: the benchmark comparison was not executed.
- `not applicable`: the comparison does not apply to the
  established review scope.

Keep performance comparison status separate from finding
severity and review completeness.

For every improvement or regression, report:

- Effect direction.
- Effect magnitude.
- Measurement variability.
- Evidence of repeatability.
- Practical significance.
- Applicable acceptance requirements.
- Remaining uncertainty.

A measurable difference may have little practical importance.

An apparently small change may be important for a frequently
executed operation or a strict resource requirement.

Do not classify a result as `no material change` solely
because a difference was not statistically established.

When no justified equivalence criterion is available and the
measurements cannot resolve the difference, use `inconclusive`.

Do not invent universal performance acceptance thresholds.

### 16. Evaluate performance regression severity

Evaluate confirmed performance regressions against the governing
project requirements and applicable code review conventions.

Consider:

- Documented performance requirements.
- Established performance budgets.
- Explicit benchmark regression criteria.
- Affected user workloads.
- Absolute resource impact.
- Relative resource impact.
- Frequency of the affected operation.
- Supported hardware and backend configurations.
- Required correctness or security improvements.
- Documented trade-offs.

Distinguish:

- A regression that violates a mandatory acceptance requirement.
- A material user-facing regression requiring resolution.
- A measurable but practically minor regression.
- An intentional performance trade-off requiring a maintainer
  decision.
- An unexplained or inconclusive performance difference.

Do not classify every measurable slowdown as blocking.

Do not dismiss a confirmed material regression solely because
no fixed percentage threshold has been defined.

Apply the governing code review conventions to determine
whether the issue must be resolved before integration.

When the required acceptance decision is not established by
project policy, report the measured effect and the decision
required from the maintainer.

Do not accept an intentional performance trade-off on behalf
of the maintainer.

A confirmed correctness improvement may justify a performance
cost, but the cost must still be measured and reported when
required.

### 17. Verify performance claims

Identify performance claims within the established review scope,
including claims in:

- README.
- User-facing documentation.
- Theory documentation.
- API documentation.
- Tutorials.
- Changelog.
- Method metadata.
- Benchmark reports.
- Pull request descriptions, when available.

Include claims expressed through:

- Absolute runtime.
- Speedup.
- Relative performance.
- Throughput.
- Memory consumption.
- Scaling.
- Complexity.
- Backend comparisons.
- Library comparisons.
- Statements such as faster, optimized, efficient, or
  memory-efficient when they imply measurable behavior.

For every material claim, establish:

- Exact claim.
- Claim location.
- Applicable workload.
- Relevant metric.
- Supporting benchmark.
- Supporting measurement result.
- Relevant revision.
- Execution environment.
- Measurement limitations.

Verify that the supporting benchmark measures the property
actually claimed.

Verify that the claim accurately represents the observed
results and their scope.

Do not treat benchmark existence as evidence of a particular
performance result.

Do not treat theoretical complexity analysis as sufficient
evidence of a specific measured speedup.

Do not extrapolate results to unmeasured workloads, hardware,
backends, or dependency versions without appropriate evidence.

Report unsupported published performance claims according
to the governing acceptance requirements.

Distinguish a confirmed absence of supporting evidence from
an inability to access existing evidence.

### 18. Verify benchmark changes and historical comparability

Compare relevant benchmark definitions, parameters, configuration,
and result interpretation between base and head.

Identify:

- Removed benchmarks.
- Added benchmarks.
- Changed input sizes.
- Changed input distributions.
- Changed metric definitions.
- Changed timing boundaries.
- Changed memory measurement boundaries.
- Changed warm-up behavior.
- Changed repetition settings.
- Changed backend configurations.
- Changed accuracy requirements.
- Changed benchmark identifiers.
- Changes to result filtering or aggregation.

Determine whether changes affect comparability with earlier
benchmark results.

Do not compare historical measurements as if the benchmark
definition remained unchanged when its measurement semantics
have changed.

When appropriate, use an equivalent benchmark definition against
both revisions to investigate implementation differences.

Perform temporary comparison adaptations only in scratch
resources.

Document the exact adaptations and their effect on the scope.

Distinguish results from the repository benchmark as committed
from results produced by temporary diagnostic benchmarks.

Do not silently alter benchmark methodology to obtain a more
favorable comparison.

Identify benchmark changes that unjustifiably weaken required
performance verification.

### 19. Determine review completeness and verdict

Reconcile:

- Applicable benchmark requirements.
- Benchmark infrastructure.
- Workload representativeness.
- Computational equivalence.
- Execution environment comparability.
- Actual measurement results.
- Measurement quality and repeatability.
- Runtime and throughput comparisons.
- Memory and allocation comparisons.
- Scaling and complexity evidence.
- Vectorization evidence.
- Backend and external-library comparisons.
- Performance regression classifications.
- Performance claim verification.
- Historical benchmark comparability.

Distinguish:

- Confirmed performance defects.
- Confirmed methodology defects.
- Confirmed missing mandatory benchmark evidence.
- Unsupported performance claims.
- Confirmed performance regressions.
- Confirmed performance improvements.
- Intentional performance trade-offs.
- Inconclusive measurements.
- Non-comparable measurements.
- Unavailable verification.
- Environmental limitations.

Use the shared report format to determine review completeness
and verdict.

A confirmed absence of mandatory benchmark evidence is a
project requirement violation.

An unavailable benchmark environment does not establish that
the project lacks benchmark evidence.

Unavailable mandatory verification makes the review incomplete
unless the governing project requirements establish the missing
verification itself as a blocking condition.

A confirmed blocking condition takes precedence over incomplete
review coverage.

Do not report a positive performance review verdict when
mandatory performance verification remains incomplete.

## What to report

### Blocking findings

Report as blocking, according to the governing code review
conventions and applicable performance requirements:

- Published performance claims without required supporting
  benchmark evidence.
- Confirmed absence of mandatory benchmarking evidence.
- Performance comparisons presented as equivalent when the
  compared computations are materially different.
- Invalid benchmark methodology that undermines a required
  or published performance conclusion.
- Confirmed regressions violating mandatory acceptance
  requirements.
- Material performance regressions that must be resolved
  under the governing code review conventions.
- Unjustified removal or weakening of mandatory benchmark
  verification.
- Performance claims that materially misrepresent measured
  results.
- Incorrectness introduced to obtain a claimed performance
  improvement.

For every blocking performance regression, identify the
applicable acceptance requirement or explain why its practical
impact requires resolution.

Do not introduce a new mandatory regression threshold as
part of the review.

### Non-blocking findings

Report as non-blocking unless a mandatory requirement or
material impact requires a blocking classification:

- Optional benchmark coverage improvements.
- Methodology improvements that do not invalidate existing
  conclusions.
- Additional representative input sizes.
- Additional memory diagnostics.
- Minor measured regressions without a blocking impact.
- Opportunities to improve benchmark reproducibility.
- Opportunities to clarify measurement boundaries.
- Additional profiling or performance investigation.
- Improvements to performance result presentation.
- Additional verification of documented trade-offs.

Do not classify mandatory benchmark requirements as optional
merely because their verification is expensive or unavailable.

### Unverified requirements

Record unavailable evidence and inconclusive measurements
using the shared evidence statuses.

Include:

- Unavailable candidate or baseline revisions.
- Unavailable benchmark execution environments.
- Missing optional dependencies.
- Non-comparable measurement conditions.
- Excessive measurement variability.
- Unverified computational equivalence.
- Unexecuted mandatory benchmarks.
- Unavailable raw measurement evidence.
- Unresolved performance claim support.

Do not classify an inconclusive performance difference as
a confirmed regression or improvement.

Do not report unavailable measurements as successful
verification.

Preserve confirmed blocking findings even when other parts
of the review remain incomplete.

## Evidence requirements

For every benchmark finding, provide:

- Benchmark name and location.
- Affected method or component.
- Applicable benchmarking requirement.
- Measured operation.
- Metric and units.
- Input conditions.
- Relevant revisions.
- Execution environment.
- Supporting source or execution evidence.
- Effect on the reliability of the performance conclusion.

For every performance comparison, provide:

- Base and head commit SHAs.
- Exact benchmark case.
- Comparable execution conditions.
- Baseline measurement.
- Candidate measurement.
- Absolute and relative difference.
- Measurement variability.
- Repeatability evidence.
- Computational equivalence evidence.
- Performance comparison status.
- Practical impact.
- Applicable acceptance criteria.

For every performance claim finding, provide:

- Exact claim and location.
- Supporting benchmark, when available.
- Relevant measured property.
- Actual supporting result, when verified.
- Claim scope and measurement limitations.
- Explanation of the unsupported or misleading conclusion.

For every scaling or complexity finding, distinguish
mathematical analysis from empirical measurement evidence.

For every missing mandatory benchmark, identify the governing
requirement, affected behavior, missing metric, and required
comparison scope.

Do not invent performance measurements, statistical conclusions,
execution results, hardware specifications, or resource usage.

## Role-specific report requirements

In addition to the shared report requirements, include:

- Reviewed methods and components.
- Applicable benchmarking requirements.
- Benchmark infrastructure findings.
- Reviewed performance claims.
- Benchmark methodology findings.
- Workload and computational equivalence verification.
- Base and head execution environments.
- Executed benchmark commands.
- Measurement results and variability.
- Runtime and throughput comparisons.
- Memory and allocation comparisons.
- Scaling and complexity findings.
- Vectorization performance evidence.
- Backend and library comparisons.
- Performance regression classifications.
- Performance trade-offs.
- Historical benchmark comparability.
- Unverified requirements and review limitations.

Use the following structure for benchmark requirement coverage:

| Requirement | Component | Required metric | Benchmark | Evidence status |
| --- | --- | --- | --- | --- |

Use the following structure for performance measurements:

| Benchmark | Parameters | Metric | Base | Head | Variability | Relative change | Classification |
| --- | --- | --- | --- | --- | --- | --- | --- |

Use the following structure for performance claim verification:

| Claim | Location | Supporting benchmark | Evidence status | Limitations |
| --- | --- | --- | --- | --- |

Use the following structure for regression severity:

| Benchmark | Measured effect | Practical impact | Acceptance requirement | Finding |
| --- | --- | --- | --- | --- |

Use the following structure for scaling verification:

| Method | Input dimension | Input range | Expected scaling | Observed scaling | Evidence status |
| --- | --- | --- | --- | --- | --- |

Keep raw measurements, summary statistics, inferred explanations,
theoretical expectations, and unknown properties distinguishable.

Use the shared evidence statuses, completeness rules, verdict
precedence, and finding prefixes.

## Relationship to other skills

Use complementary skills according to their responsibilities:

- `numerical-validation-review` evaluates independent numerical
  correctness and computational equivalence.
- `theory-review` evaluates mathematical reasoning and theoretical
  complexity claims.
- `api-consistency-review` evaluates public contracts and
  compatibility.
- `architecture-review` evaluates architectural scalability,
  backend boundaries, and dependency isolation.
- `test-adequacy-review` evaluates protection against functional
  and numerical regressions.
- `conventions-audit` evaluates the consistency and executability
  of governing performance requirements.
- `code-review` evaluates the correctness and quality of the
  overall implementation change.

Do not substitute performance benchmarking for numerical
validation.

Do not substitute empirical scaling for theoretical complexity
analysis.

Do not substitute architecture review for measured performance
evidence.

Do not substitute successful benchmark execution for a complete
performance review.

## Read-only operation

The review is read-only with respect to the reviewed working
tree and remote repository state.

Use isolated environments, temporary benchmark configurations,
diagnostic scripts, and measurement artifacts outside the
reviewed working tree.

Preserve reproducible measurement evidence before removing
task-owned temporary resources.

Do not modify implementation code, benchmark definitions,
reference data, tolerances, dependency declarations, performance
documentation, or project requirements as part of the review.

Do not change the mathematical operation, reduce accuracy,
weaken validation, or alter benchmark methodology merely to
obtain a favorable performance result.

Do not publish benchmark results or update project performance
baselines without applicable authorization.

Do not establish new mandatory performance budgets or acceptance
thresholds as part of the review.

Report performance findings, supporting measurements, practical
impact, and outstanding acceptance decisions.

Implement corrections only when the user explicitly authorizes
a separate implementation task.

After subsequent changes, repeat affected benchmark comparisons,
correctness checks, and performance verification against the
updated candidate.