---
name: architecture-review
description: 'Use this skill to review the Axilentra Python package architecture: verify component responsibilities, dependency directions, import behavior, backend isolation, dependency declarations, architectural decisions, extension paths, and structural regressions against the applicable documented architecture.'
---

# Review the architecture

Represent a software architect evaluating whether Axilentra can grow
to support hundreds of mathematical methods, multiple computational
backends, and contributions from different developers and agents
without losing architectural consistency.

Evaluate the actual package structure against the applicable
documented architecture and governing project requirements.

Distinguish architectural correctness, maintainability, extensibility,
runtime isolation, and compliance with dependency policies.

The governing documents are:

- [Architecture overview](../../../docs/architecture/overview.md).
- [Dependency policy](../../../docs/DEPENDENCY_POLICY.md).
- [Support policy](../../../docs/SUPPORT_POLICY.md).
- [API stability policy](../../../docs/API_STABILITY_POLICY.md).

Apply the following documents according to their status and
applicability:

- [Backend contract](../../../docs/architecture/backend_contract.md).
- [Registry relationship design](../../../docs/architecture/registry_relationships.md).
- [Method identifier policy](../../../docs/METHOD_IDENTIFIER_POLICY.md).
- [Roadmap](../../../docs/ROADMAP.md).
- [Milestones](../../../docs/MILESTONES.md).
- Applicable architectural decision records under `docs/adr/`.

Distinguish accepted requirements from proposed designs and future
delivery plans.

Report using the shared
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Review principles

Distinguish:

- Static source dependencies.
- Runtime import dependencies.
- Architectural component dependencies.
- Public API exposure.
- Optional dependency isolation.
- Implementation coupling.
- Packaging and installation requirements.
- Planned and implemented architecture.

The presence of an import statement does not establish that the
import executes during package initialization.

A successful package import does not establish the absence of
architectural dependency violations.

A static dependency graph does not establish complete runtime
behavior.

An importable internal object is not automatically a supported
public interface.

A proposed architectural component is not automatically required
for the current release.

An explicit registry or another central coordination component is
not inherently an architectural defect.

Evaluate architectural decisions against their documented purpose,
applicable constraints, and actual maintenance consequences.

## Procedure

### 1. Establish the review scope

Obtain the resolved base and head commit SHAs from the review
coordinator.

For a standalone review, resolve the requested comparison revisions
before beginning the review.

Record:

- Original base and head refs.
- Resolved commit SHAs.
- Comparison strategy.
- Package version.
- Intended release or milestone scope.
- Reviewed components.
- Applicable architectural requirements.
- Relevant execution environment.
- Review limitations.

Identify direct and indirect structural effects arising from changes
to:

- Package layout.
- Public interfaces.
- Internal modules.
- Shared utilities.
- Registry metadata.
- Backend infrastructure.
- Dependency declarations.
- Import behavior.
- Packaging configuration.
- Architectural documentation.
- Architectural decision records.

Include affected components even when their files have not changed
directly.

For an initial release without a previous implementation, perform
the applicable current-state architecture review without inventing
a regression baseline.

Do not silently substitute another revision.

### 2. Establish the documented architecture

Read the governing architecture documents and applicable
architectural decision records.

Identify:

- Components and layers.
- Component responsibilities.
- Allowed dependency directions.
- Prohibited dependency directions.
- Public interface boundaries.
- Internal implementation boundaries.
- Registry responsibilities.
- Backend responsibilities.
- Optional dependency boundaries.
- Extension mechanisms.
- Packaging requirements.
- Applicable delivery and acceptance criteria.

Determine the status and applicability of each material
architectural requirement.

Distinguish:

- Currently implemented architecture.
- Mandatory requirements applicable to the reviewed candidate.
- Accepted designs awaiting implementation.
- Proposed designs under discussion.
- Future delivery plans.
- Superseded architectural decisions.
- Uncertain or contradictory architectural descriptions.

Verify applicability against the intended release and milestone
scope.

Do not assume that every proposed component must already exist.

Do not treat roadmap delivery intentions as evidence that the
corresponding functionality has been implemented.

Do not invent architectural restrictions that are not established
by the applicable governing requirements.

If the permitted dependency direction or component boundary
cannot be established reliably, report the ambiguity.

### 3. Generate the actual module and dependency inventory

Generate the module tree and dependency graph under:

    src/axilentra/

Use an automated script or suitable static analysis mechanism.

Do not replace automated graph generation with an informal list
assembled from manual inspection alone.

Inspect the generated inventory and supplement it with targeted
source inspection.

Include applicable:

- Packages and modules.
- Public entry points.
- Internal modules.
- Module-level imports.
- Function-local imports.
- Conditional imports.
- Type-checking imports.
- Optional dependency imports.
- Dynamic imports.
- Re-exports.
- Implementation locators.
- Dependencies introduced through registry metadata.
- External runtime dependencies.

Resolve relative imports and relevant import aliases.

Account for package initialization through `__init__.py`.

Identify the importing module, imported module or package,
source location, and applicable activation conditions.

Do not assume that a stored implementation locator immediately
imports its referenced module.

Identify import mechanisms that cannot be resolved reliably
through static analysis.

Record graph generation limitations, unresolved targets, and
dynamic dependency edges requiring runtime verification.

### 4. Classify dependency edges

For each material dependency edge, establish applicable properties.

Classify the dependency by:

- Internal or external target.
- Import mechanism.
- Import location.
- Activation condition.
- Initialization-time or execution-time behavior.
- Runtime or type-checking purpose.
- Required or optional dependency status.
- Architectural component relationship.
- Public or internal exposure.

Use multiple classifications when applicable.

An import may be conditional, function-local, and optional at
the same time.

A module-level import inside a conditional branch is not
necessarily executed during every package import.

A type-checking-only import does not automatically create a
runtime dependency.

A function-local import delays loading but does not automatically
make the architectural dependency acceptable.

A re-export may affect public namespace exposure without
introducing a new computational responsibility.

A dynamic import may create a runtime dependency that is not
visible in a conventional static import graph.

Distinguish confirmed dependency behavior from inferred or
unresolved behavior.

Use source inspection and targeted execution to establish
material activation conditions where necessary.

### 5. Compare documented and actual architecture

Map the discovered modules and components to the documented
architectural responsibilities.

Compare the documented and actual structure in both directions.

Identify:

- Implemented components absent from the architecture description.
- Components documented as implemented but absent from the package.
- Modules assigned to an inappropriate component.
- Responsibilities duplicated across components.
- Responsibilities implemented in the wrong layer.
- Undocumented architectural dependency directions.
- Public interfaces bypassing intended component boundaries.
- Internal implementation details exposed as supported interfaces.
- Documentation that presents planned functionality as available.

Distinguish a missing required component from a component that
is not yet due for delivery.

Distinguish architectural documentation drift from a confirmed
implementation violation.

Do not automatically classify every undocumented internal module
as a defect.

Evaluate whether the architecture documentation provides an
accurate description at its intended level of abstraction.

For each material discrepancy, identify the documented requirement,
actual implementation, applicable status, and architectural impact.

### 6. Verify dependency direction and component boundaries

Inspect the classified dependency graph against the applicable
architectural requirements.

Evaluate:

- Dependencies between architectural layers.
- Dependencies between domain modules.
- Dependencies on private implementation details.
- Shared utility dependencies.
- Registry dependencies.
- Dispatcher dependencies.
- Backend dependencies.
- Adapter dependencies.
- Optional external library dependencies.
- Dependencies between public interfaces and internal components.

Identify dependencies that violate documented component
responsibilities or allowed dependency directions.

Distinguish a permitted dependency on another component's
documented internal contract from an unjustified dependency on
its implementation details.

Do not classify every dependency between private modules as
an architectural violation.

Do not assume that a dependency is acceptable merely because
it does not produce an import error.

For each confirmed violation, provide the dependency chain,
source locations, activation conditions, and governing
architectural requirement.

Explain the resulting effect on coupling, maintainability,
runtime isolation, or extensibility.

### 7. Analyze dependency and import cycles

Identify cyclic structures in the generated dependency graph.

Use an appropriate graph analysis algorithm to identify strongly
connected components or equivalent cycle evidence.

Distinguish:

- Module initialization cycles.
- Runtime execution-time dependency cycles.
- Conditional dependency cycles.
- Type-checking-only cycles.
- Architectural component cycles.
- Potential cycles with unresolved activation conditions.

Inspect the relevant import statements and activation conditions
before classifying a cycle.

Use targeted runtime verification when necessary to determine
whether a suspected cycle affects module initialization or
supported execution paths.

A runtime import cycle may appear to work while relying on
fragile module initialization order.

Do not dismiss such a cycle solely because a smoke test passes.

A type-checking-only cycle is not automatically a runtime
import cycle.

A delayed import does not eliminate an architectural dependency
cycle when the governing architecture prohibits that dependency.

For every material cycle, identify:

- Participating modules.
- Dependency chain.
- Import mechanisms.
- Activation conditions.
- Runtime or structural effect.
- Applicable architectural restriction.
- Supporting evidence.

Report confirmed prohibited cycles as blocking according to the
governing requirements.

Report unresolved potential cycles as unverified rather than
claiming a confirmed runtime failure.

### 8. Verify public and internal boundaries

Determine the intended public API using the API stability policy
and corresponding API reference.

Inspect relevant package initializers, public export declarations,
documented import paths, and re-exports.

Verify that:

- Public mathematical interfaces expose their documented contracts.
- Internal implementation components retain their intended
  responsibilities.
- Private implementation details are not incorrectly advertised
  as supported public interfaces.
- Public interfaces do not depend on prohibited backend-specific
  implementation details.
- Changes to public exposure are reflected in the applicable
  documentation and architectural requirements.

Distinguish intentional public exposure from incidental
importability.

Do not require private Python objects to be impossible to import.

Do not classify an object as public solely because it can be
accessed through a module.

Use the `api-consistency-review` skill when detailed public
contract or compatibility verification is required.

### 9. Verify registry architecture

Apply the registry requirements relevant to the reviewed release
and milestone.

Evaluate the responsibilities of the implemented registry.

Verify applicable:

- Explicit method registration.
- Canonical method identities.
- Catalog associations.
- Duplicate identity handling.
- Metadata consistency.
- Implementation locators.
- Declared capabilities.
- Deterministic discovery behavior.
- Registry relationship handling.
- Public or internal visibility.
- Empty-state behavior.

Verify that metadata inspection does not execute numerical
methods or unnecessarily import computational implementations.

Distinguish the method planning catalog from implemented product
functionality.

Do not require planned, excluded, or unresolved catalog entries
to appear as executable product methods.

Verify that controlled test fixtures are not incorrectly exposed
as implemented product functionality.

Apply the registry relationship design only to the extent required
by the established delivery scope.

Do not require a future public registry interface before its
applicable delivery milestone.

Do not classify explicit central registration as a scalability
defect solely because it requires editing a registry.

Evaluate whether registration responsibilities are clearly defined
and whether metadata must be maintained unnecessarily in multiple
independent locations.

### 10. Verify backend and dispatcher separation

Apply the backend contract and associated architectural decisions
according to their documented status and delivery scope.

Where the relevant components are implemented or required,
verify separation between:

- Public mathematical contracts.
- Shared input validation.
- Registry metadata.
- Backend selection.
- Native computational implementations.
- External-library adapters.
- Optional dependency loading.
- Result and error translation.

Verify that the registry does not assume computational
responsibilities.

Verify that the dispatcher does not silently alter the
mathematical operation.

Verify that backend selection follows the applicable documented
selection rules.

Check applicable requirements concerning:

- Explicit backend selection.
- Declared default selection.
- Capability compatibility.
- Deterministic selection.
- Optional dependency availability.
- Unsupported requests.
- Dependency failure reporting.
- Preservation of underlying error causes.
- Absence of unauthorized backend substitution.

Verify that adapters isolate dependency-specific argument
translation, defaults, errors, and result conversion.

Do not treat upstream implementation details as Axilentra
public contracts unless they are intentionally documented.

Do not require implementation of planned plugin discovery,
automatic performance-based routing, distributed execution,
or other deferred architectural features.

Use the `numerical-validation-review` skill to establish
independent numerical correctness of computational backends.

Architectural separation does not establish numerical correctness.

### 11. Verify dependency declarations and support policy

Inspect the dependency declarations in `pyproject.toml` and
other applicable packaging configuration.

Classify dependencies according to their intended purpose:

- Base runtime dependencies.
- Optional feature or backend dependencies.
- Development and test dependencies.
- Build dependencies.

Compare declared dependencies with actual import and execution
requirements.

Verify that dependencies are declared in the appropriate
configuration sections.

Identify:

- Undeclared runtime dependencies.
- Required dependencies incorrectly classified as optional.
- Optional dependencies required by the base package.
- Development dependencies used by runtime functionality.
- Unnecessary base runtime dependencies.
- Inconsistent optional extra declarations.
- Unjustified dependency version bounds.
- Dependency declarations inconsistent with documented support.

For newly added or materially changed dependencies, inspect
the evidence required by the dependency policy.

Evaluate applicable:

- Dependency purpose and necessity.
- Existing alternatives.
- Mathematical contract suitability.
- Maintenance and release activity.
- Supported Python versions and platforms.
- Security maintenance.
- Installation footprint.
- Transitive dependencies.
- License compatibility.
- Minimum supported versions.
- Known incompatibilities.
- Reproducibility implications.

Verify that supported Python versions, dependency versions,
package metadata, documentation, and CI configuration agree.

Distinguish declared compatibility from tested compatibility.

Do not infer that a runtime or platform has been tested merely
because the package installer accepts it.

Do not claim dependency compliance solely because a package
is declared in `pyproject.toml`.

When required dependency evidence cannot be established, report
the affected verification as incomplete.

### 12. Verify base package runtime isolation

Prepare an isolated environment corresponding to the exact
reviewed candidate.

Verify that the imported package originates from the intended
installation or checkout.

Use a clean base installation without optional extras.

Where applicable, verify that development dependencies and
optional computational dependencies are absent.

Do not rely on an existing development environment to prove
base package isolation.

Execute the applicable base package import and metadata
inspection operations.

Verify that:

- The base package imports successfully.
- Version information is accessible.
- Currently delivered public interfaces are accessible.
- Available metadata can be inspected without unnecessary
  optional dependency imports.
- Registry metadata inspection does not load computational
  implementations when the applicable contract prohibits it.
- Unrelated optional libraries are not required to access
  base functionality.

Inspect loaded modules or equivalent runtime import evidence
when necessary.

Verify that the test environment does not accidentally expose
dependencies through another installation, source directory,
or inherited environment configuration.

Use installed distribution artifacts where required by the
support policy.

Distinguish source checkout imports from installed-package
verification.

Record commands, package identity, environment conditions,
dependency availability, loaded modules where relevant, and
actual results.

A successful import in an environment containing optional
dependencies does not establish isolation from those
dependencies.

### 13. Verify optional feature and dependency behavior

For each implemented optional feature or backend within scope,
establish the relevant dependency configuration.

Where required and executable, verify both:

- The feature with its required optional dependencies installed.
- The documented behavior when those dependencies are absent.

Use separate isolated environments or another reliable
mechanism that establishes the intended dependency conditions.

Distinguish genuinely missing dependencies from simulated
dependency failures.

Controlled test doubles or import interception may verify
specific error-handling logic but do not independently establish
clean-installation behavior.

Verify applicable:

- Deferred dependency loading.
- Successful execution with the documented extra.
- Actionable missing-dependency errors.
- Correct identification of the affected feature or backend.
- Documented installation guidance.
- Preservation of unrelated import and runtime failures.
- Absence of silent fallback.
- Continued availability of unrelated supported functionality.

Do not treat an unrelated internal import error as evidence
that an optional dependency is missing.

Do not claim complete optional dependency isolation when
mandatory runtime verification could not be performed.

Do not require optional feature execution for features that
have not been implemented and are not required by the current
delivery scope.

Report unavailable mandatory verification according to the
shared report format and governing acceptance requirements.

### 14. Evaluate architectural extension paths

Walk through two representative extension scenarios:

- Adding a numerical method.
- Adding a computational backend.

Use the documented architecture and the actual available
extension mechanisms.

For components not yet implemented, distinguish a design-level
extension analysis from verification of an existing implementation.

Identify the files, components, contracts, metadata, tests,
and documentation that would require changes.

Evaluate:

- Number of unrelated components affected.
- Duplication of mathematical or capability metadata.
- Repeated dependency-handling logic.
- Coupling to concrete backend implementations.
- Required changes to shared contracts.
- Registry maintenance.
- Public interface impact.
- Test reuse.
- Documentation synchronization.
- Risk of inconsistent extension behavior.

Distinguish necessary delivery artifacts from avoidable
architectural coupling.

A numerical method may legitimately require implementation,
registry metadata, theory documentation, API documentation,
and tests.

The number of files alone does not establish poor scalability.

An explicit central registration step may be appropriate when
it supports deterministic discovery and avoids uncontrolled
plugin loading.

Identify unnecessary changes to unrelated modules and
responsibilities.

Evaluate whether contributors can extend the package without
duplicating decisions that should be represented by an
existing shared contract.

Do not invent a replacement architecture as part of the review.

### 15. Verify architectural decision consistency

Inspect applicable architectural decision records and their
relationships to:

- Architecture overview.
- Component contracts.
- Dependency policy.
- API stability policy.
- Roadmap.
- Milestones.
- Actual implementation.
- Relevant validation evidence.

Verify that decision statuses accurately describe the current
state.

Distinguish:

- Proposed decisions.
- Accepted decisions.
- Partially implemented decisions.
- Fully implemented decisions.
- Superseded decisions.
- Decisions awaiting required validation.

A partially implemented design does not automatically become
an accepted architectural decision.

Do not require an ADR status change solely because one
component of the proposed design has been implemented.

Identify stale implementation-status statements, contradictory
descriptions, missing decision rationale, and architectural
changes not reflected in the applicable documentation.

Do not treat a proposed architectural decision as a mandatory
current requirement unless the governing project requirements
establish its applicability.

For conflicting documents, provide both locations and explain
the inconsistency.

### 16. Verify structural regressions

Compare the module inventories, classified dependency graphs,
architectural boundaries, and dependency declarations between
base and head.

Use equivalent analysis methods and comparable execution
conditions.

Identify:

- Added or removed modules.
- Relocated components.
- New dependency edges.
- Removed dependency edges.
- Changed dependency activation conditions.
- Introduced import cycles.
- Newly introduced initialization-time imports.
- Broadened public exposure.
- New optional dependencies.
- Changes to base runtime dependencies.
- Changes to component responsibilities.
- Changes to registry or backend boundaries.
- Changes to extension paths.
- Changes to supported environments.

Distinguish existing architectural problems from regressions
introduced by the reviewed changes.

Verify that architectural changes are reflected in the applicable
architecture documentation and decision records.

Do not classify every newly introduced dependency as a
regression.

Determine whether the dependency complies with the governing
architecture and preserves the intended component boundaries.

When a dependency changes from deferred loading to initialization-
time loading, evaluate its effect on base package isolation.

When the regression baseline cannot be established, perform the
applicable current-state review and report the regression
verification as incomplete.

### 17. Determine review completeness and verdict

Reconcile:

- Documented architecture and applicable requirements.
- Module and dependency inventories.
- Dependency edge classifications.
- Component mapping.
- Dependency direction verification.
- Import cycle analysis.
- Public and internal boundaries.
- Registry architecture.
- Backend separation.
- Dependency policy compliance.
- Support policy compliance.
- Base package runtime isolation.
- Optional dependency behavior.
- Extension path analysis.
- Architectural decision consistency.
- Structural regression verification.

Record the inspected scope, generated evidence, executed
checks, and material limitations.

Distinguish confirmed structural violations from potential
problems, proposed design limitations, and unavailable
verification.

Do not report exhaustive dependency coverage when dynamic
import targets remain unresolved.

Do not report complete runtime isolation based solely on a
static import graph.

Do not report a positive review verdict when mandatory
architectural verification remains incomplete.

Determine the review completeness and verdict using the
shared report format.

## What to report

### Blocking findings

Report as blocking, according to the governing code review
conventions and applicable architectural requirements:

- Confirmed dependencies against mandatory documented directions.
- Confirmed prohibited import or architectural dependency cycles.
- Optional dependencies required by the base package in violation
  of the applicable dependency policy.
- Confirmed violations of mandatory component responsibilities.
- Dependency declarations that violate governing requirements.
- Required runtime dependencies missing from package metadata.
- Confirmed violations of backend isolation.
- Unsupported or unauthorized backend substitution.
- Confirmed violations of mandatory registry requirements.
- Missing architectural components required by the current
  delivery scope.
- Structural regressions violating applicable project requirements.

Do not classify a dependency or cycle as blocking solely
because it appears in a static graph.

Establish the applicable architectural requirement, actual
dependency behavior, and relevant conditions.

### Non-blocking findings

Report as non-blocking unless a mandatory requirement or
material architectural impact requires a blocking classification:

- Avoidable coupling.
- Unnecessary repetition of metadata.
- Excessively complicated extension paths.
- Fragile implementation relationships.
- Unclear component responsibilities.
- Documentation drift that does not prevent correct usage
  or compliance.
- Stale implementation-status statements in architectural
  decision records.
- Opportunities to simplify dependency handling.
- Maintainability concerns supported by concrete evidence.
- Unnecessary central coordination responsibilities.

Do not classify a central registry, conditional import, or
type-checking dependency as a defect without establishing
its actual architectural impact.

### Unverified requirements

Record unavailable evidence and inconclusive checks using the
shared evidence statuses.

Include:

- Unresolved dynamic imports.
- Uncertain import activation conditions.
- Unavailable optional dependencies.
- Missing execution environments.
- Unverified installation behavior.
- Unavailable comparison revisions.
- Unclear architectural authority or applicability.

An unavailable runtime check does not establish an architectural
violation.

Unavailable mandatory verification makes the review incomplete
unless the governing project standards establish the missing
verification itself as a blocking condition.

Preserve confirmed blocking findings even when other parts of
the review remain incomplete.

## Evidence requirements

For every dependency finding, provide:

- Importing component and module.
- Imported component or external dependency.
- Source locations.
- Dependency classification.
- Activation conditions.
- Applicable architectural requirement.
- Actual or inferred behavior.
- Supporting evidence.
- Architectural impact.

For every cycle finding, provide the complete relevant
dependency chain and distinguish structural dependency cycles
from runtime initialization cycles.

For every runtime isolation finding, provide:

- Candidate commit SHA.
- Package installation identity.
- Execution environment.
- Relevant installed and absent dependencies.
- Executed command.
- Actual observed result.
- Applicable dependency or backend requirement.

For every documentation drift finding, provide the relevant
documentation and implementation locations together with the
applicable delivery status.

For every extension concern, provide the affected extension
scenario, required changes, repeated responsibilities, and
specific maintenance consequences.

Do not claim runtime behavior solely from a static dependency
edge.

Do not claim architectural compliance solely because package
imports or existing tests succeed.

## Role-specific report requirements

In addition to the shared report requirements, include:

- Reviewed components and applicable architectural requirements.
- Current, required, and proposed architecture distinctions.
- Generated module inventory.
- Classified dependency graph.
- Documented-to-implemented component mapping.
- Dependency direction findings.
- Import and architectural dependency cycles.
- Public and internal boundary findings.
- Registry architecture findings.
- Backend and dispatcher findings.
- Dependency declaration and support policy verification.
- Base package runtime isolation results.
- Optional dependency verification results.
- Extension path analysis.
- Architectural decision consistency findings.
- Structural regression findings.
- Unresolved dependency edges and review limitations.

Use the following structure for architectural component coverage:

| Component | Documented status | Applicable requirement | Actual implementation | Evidence status |
| --- | --- | --- | --- | --- |

Use the following structure for material dependency edges:

| Source module | Target | Dependency type | Activation condition | Architectural requirement | Evidence status |
| --- | --- | --- | --- | --- | --- |

Use the following structure for runtime isolation verification:

| Operation | Environment | Dependency condition | Observed result | Evidence status |
| --- | --- | --- | --- | --- |

Use the following structure for extension path analysis:

| Extension scenario | Affected components | Required changes | Repeated responsibilities | Architectural impact |
| --- | --- | --- | --- | --- |

Use the following structure for structural regressions:

| Component | Base | Head | Architectural impact | Evidence status |
| --- | --- | --- | --- | --- |

Preserve generated graph evidence when it is necessary to
reproduce findings.

Summarize large inventories in the report while retaining
references to the underlying generated evidence.

Use the shared evidence statuses, completeness rules,
verdict precedence, and finding prefixes.

## Relationship to other skills

Use complementary skills according to their responsibilities:

- `api-consistency-review` evaluates public contracts,
  compatibility, and namespace exposure.
- `numerical-validation-review` evaluates numerical correctness
  and independent backend reference evidence.
- `test-adequacy-review` evaluates the adequacy of architectural,
  contract, and regression tests.
- `conventions-audit` evaluates the consistency and applicability
  of governing architectural requirements.
- `benchmark-review` evaluates empirical scalability and
  performance claims.
- `theory-review` evaluates mathematical and scientific
  correctness.
- `code-review` evaluates the correctness and quality of the
  overall implementation change.

Do not substitute architectural inspection for numerical
validation, API compatibility verification, or performance
measurement.

## Read-only operation

The review is read-only with respect to the reviewed working
tree and remote repository state.

Generate dependency graphs, analysis scripts, isolated
environments, and verification artifacts outside the reviewed
working tree.

Preserve evidence required to reproduce findings before
removing task-owned temporary resources.

Do not modify module structure, dependency declarations,
registry metadata, backend implementation, tests, architectural
documentation, or architectural decision records as part of
the review.

Do not introduce a replacement architecture to resolve a
finding.

Do not change project dependencies or install additional
analysis tools without applicable authorization.

Report structural problems, supporting evidence, and
consequences for maintainability, correctness, and future
extension.

Implement corrections only when the user explicitly authorizes
a separate implementation task.

After subsequent changes, repeat affected dependency analysis,
runtime isolation checks, and structural regression verification
against the updated candidate.