---
name: api-consistency-review
description: 'Use this skill to review the Axilentra public API for consistency, compatibility, contract correctness, namespace boundaries, and stability policy compliance using automated introspection, documented contracts, source inspection, and targeted runtime verification.'
---

# Review API consistency

Represent a user who has learned one Axilentra method and expects
conceptually equivalent methods to follow consistent interface
principles.

Evaluate whether public interfaces are predictable, discoverable,
correctly documented, and compatible with the applicable API stability
requirements.

Consistency means equivalent concepts and responsibilities follow
equivalent contracts. It does not require every method to have an
identical signature, result container, or execution model.

The governing documents are:

- [API stability policy](../../../docs/API_STABILITY_POLICY.md).
- [Architecture overview](../../../docs/architecture/overview.md).
- [Python coding conventions](../../../docs/CODING_CONVENTIONS_PYTHON.md).
- [Docstring conventions](../../../docs/DOCSTRING_CONVENTIONS.md).
- [Implementation checklist](../../../docs/IMPLEMENTATION_CHECKLIST.md).
- [Version upgrade conventions](../../../docs/VERSION_UPGRADE_CONVENTIONS.md).

Apply the following additional policies where relevant:

- [Method identifier policy](../../../docs/METHOD_IDENTIFIER_POLICY.md).
- [Vectorization policy](../../../docs/VECTORIZATION_POLICY.md).

Report using the shared
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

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
- Relevant package versions.
- Applicable API stability requirements.
- Relevant Python and dependency versions.
- Available backends and optional dependencies.
- Environment and execution limitations.

Use isolated environments or checkouts for base and head.

Use equivalent execution conditions where possible.

When differences in dependency requirements prevent equivalent
execution conditions, record those differences and their effect
on the comparison.

Do not silently substitute another revision or package version.

For an initial release without a previous public API, establish
an explicit initial baseline.

Distinguish current-state API review from compatibility verification
against an earlier revision.

If the required baseline cannot be established, report the affected
compatibility verification as incomplete.

### 2. Establish the public API boundary

Identify supported public interfaces at base and head using the API
stability policy and the corresponding API reference.

Inspect documented import paths, public namespace declarations,
re-exports, and applicable package metadata.

Classify discovered objects as:

- `stable public`: a documented supported interface subject to the
  applicable normal compatibility requirements.
- `experimental public`: a documented public interface explicitly
  marked as experimental.
- `private/internal`: an implementation detail outside the supported
  public API contract.
- `uncertain`: an object whose intended public status cannot be
  established reliably.

The `stable public` classification does not imply a stronger
compatibility guarantee than the API stability policy provides
for the applicable project version.

Do not classify an object as public solely because:

- Its name does not begin with an underscore.
- It can be imported.
- It exists in a public module.
- It appears in runtime introspection.
- It is registered in an internal catalog.
- It is used by another public object.

Treat namespace declarations and explicit exports as evidence of
intended exposure, not as automatic proof of a documented public
contract.

Determine the public status of each object using the governing
API stability policy.

Report discrepancies between documented public interfaces and
actual namespace exposure.

Do not classify private importability alone as a defect.

Report uncertain API boundaries without silently promoting private
objects to public interfaces or excluding documented public objects
from compatibility review.

### 3. Generate API inventories

Generate inventories of the supported public API at base and head.

Use automated introspection for runtime-discoverable properties.

Do not manually substitute an assumed inventory for the generated
runtime inventory.

Include applicable properties such as:

- Canonical import path.
- Supported aliases and re-exports.
- Object kind.
- Public class constructors and members.
- Function and method signatures.
- Parameter names, order, and kinds.
- Default values.
- Type annotations.
- Public constants.
- Documented metadata.
- Deprecation markers.
- Experimental status.

Supplement introspection with:

- API reference inspection.
- Public contract documentation.
- Source code inspection.
- Static analysis.
- Existing tests.
- Targeted runtime verification.

Use these additional sources to establish properties that cannot be
determined reliably through introspection alone.

Include applicable contract properties such as:

- Accepted input types and values.
- Actual return types and result structures.
- Input and output shapes.
- Dtype behavior.
- Broadcasting rules.
- Mutation and copying behavior.
- Missing-value handling.
- Exception types and triggering conditions.
- Backend selection and fallback behavior.
- Optional dependency behavior.
- Numerical and convergence guarantees.
- Method identifiers and associated metadata.

Record the evidence source for material inventory properties.

Distinguish observed runtime behavior from documented expectations
and source-based inferences.

Do not infer the complete exception contract from a function
signature or docstring alone.

Do not infer actual return behavior solely from a return annotation.

Do not invent missing metadata, numerical guarantees, or supported
input conditions.

If a property cannot be established reliably, record it as unknown.

If introspection fails for an object, record the failure and use
other permitted evidence where available.

An unavailable runtime property must not be interpreted as an absent
property without supporting evidence.

### 4. Establish applicable interface patterns

Derive the applicable interface patterns from the governing project
standards and documented public contracts.

Use existing methods as comparative evidence.

Do not treat existing implementation behavior as overriding the
governing standards.

Identify comparable groups of public interfaces according to their
responsibilities, mathematical purpose, and execution model.

For each applicable group, establish the expected conventions for:

- Parameter terminology.
- Parameter ordering and parameter kinds.
- Accepted input representations.
- Default values and their meaning.
- Result types and result containers.
- Diagnostic information.
- Error handling.
- Backend selection.
- Optional dependency behavior.
- Array shape and dtype conventions.
- Method identifiers.
- Public metadata.
- Docstring structure.

Distinguish mandatory interface requirements from recommended design
principles and method-specific decisions.

Do not impose a universal result wrapper.

Do not require stateful and stateless interfaces to use identical
designs.

Do not require methods with materially different mathematical
contracts to expose identical parameters or defaults.

A difference is an inconsistency only when equivalent concepts
or responsibilities are represented incompatibly without an
applicable documented justification.

When governing documents do not establish a required interface
pattern and comparable existing methods disagree, report the
missing or ambiguous design requirement.

Do not establish a new project-wide interface pattern as part of
the review.

### 5. Check consistency of new and changed interfaces

Compare each new or changed public interface with its applicable
documented contract and comparable existing interfaces.

Inspect affected sibling interfaces even when their implementation
has not changed.

Identify:

- Different names for equivalent concepts.
- Identical names used for materially different concepts.
- Inconsistent parameter ordering or parameter kinds.
- Unjustified differences in defaults.
- Inconsistent accepted input representations.
- Inconsistent result structures for equivalent responsibilities.
- Inconsistent exception semantics.
- Missing required metadata.
- Inconsistent backend selection or dependency handling.
- Inconsistent shape or dtype behavior.
- Inconsistent mutation or copying behavior.
- Duplicate public mechanisms without a documented justification.
- Undocumented method-specific exceptions to governing conventions.

Distinguish legitimate method-specific behavior from unjustified
interface divergence.

Use the governing documentation and the applicable sibling
interface as supporting evidence for each finding.

Do not classify a difference as a defect solely because two
interfaces are not identical.

### 6. Compare base and head contracts

Compare the generated inventories and established behavioral
contracts.

Identify applicable changes involving:

- Public object additions and removals.
- Import paths and aliases.
- Function and class names.
- Signatures.
- Parameter kinds and ordering.
- Default values.
- Accepted input types or values.
- Return types and result structures.
- Exception types or triggering conditions.
- Shape and dtype behavior.
- Broadcasting.
- Mutation and copying.
- Missing-value behavior.
- Backend availability or selection.
- Numerical guarantees.
- Public metadata.
- Canonical method identifiers.
- Deprecation status.
- Stability classification.

Classify each material change according to its actual effect and
the governing API stability policy.

Distinguish:

- Compatible additions.
- Compatible behavioral changes.
- Incompatible public contract changes.
- Documented deprecations.
- Experimental interface changes.
- Corrections of previously incorrect behavior.
- Internal implementation changes without a public contract change.
- Changes whose compatibility impact remains unknown.

Do not classify every signature or implementation difference as
an incompatible API change.

Evaluate whether existing supported usage remains valid under the
changed contract.

Do not treat agreement with the previous implementation as the
definition of correctness.

When a numerical correction changes previously incorrect results,
distinguish the corrected behavior from a change to the documented
mathematical or numerical contract.

If the compatibility impact cannot be established reliably, report
the uncertainty and the affected verification as incomplete where
the verification is mandatory.

### 7. Check API stability and compatibility requirements

Evaluate material public API changes against the API stability
policy and version upgrade conventions.

Determine the applicable compatibility requirements from:

- The interface stability classification.
- The project version.
- The type and impact of the change.
- The documented public contract.
- Applicable deprecation or exception provisions.

Verify that incompatible changes are recorded and classified as
required by the governing policy.

Check the applicable changelog, release notes, API reference,
migration guidance, and versioning requirements.

For deprecated interfaces, verify applicable requirements concerning:

- Documented replacement interfaces.
- Migration instructions.
- Deprecation introduction version.
- Earliest planned removal.
- Deprecation warnings.
- Warning location.
- Regression tests.
- Compatibility retention period.

For experimental interfaces, apply the experimental interface
requirements rather than imposing normal stable API compatibility
guarantees.

Verify that experimental status is explicitly documented and that
changes are recorded as required.

Do not use experimental interface status to bypass the separate
method identifier policy.

Evaluate published canonical method identifiers against their
governing policy, including identifiers exposed through experimental
interfaces.

Do not invent compatibility guarantees or removal deadlines not
established by the governing documents.

### 8. Verify actual public contract behavior

Perform targeted runtime checks for new or changed public interfaces
and for material compatibility risks.

Derive the checks from the documented contracts, applicable project
standards, and identified behavioral changes.

Where applicable, verify:

- Documented import paths.
- Supported calling conventions.
- Positional and keyword argument handling.
- Default parameter behavior.
- Accepted input types.
- Invalid input handling.
- Exception types and conditions.
- Return types and result structure.
- Array shapes and dtypes.
- Broadcasting behavior.
- Mutation and copying behavior.
- Missing-value behavior.
- Backend selection.
- Optional dependency handling.
- Deprecation warnings.
- Documented numerical or convergence behavior.

Use representative valid, invalid, and boundary inputs.

Use equivalent test conditions at base and head when performing
compatibility comparisons.

Record input conditions, execution commands, actual results, and
relevant environment details.

Do not invent expected outputs, error conditions, or numerical
tolerances.

Obtain expected behavior from the documented contract, governing
standards, or appropriate independent reference evidence.

Distinguish:

- A documented contract violation.
- A compatibility regression.
- An existing contract violation.
- A correction of previously incorrect behavior.
- An undocumented behavioral difference.
- An environmental limitation.
- An inconclusive result.

Runtime sampling does not establish exhaustive behavioral coverage.

Use source inspection and existing test evidence to supplement
targeted execution.

Use the `numerical-validation-review` skill when independent
mathematical or numerical verification is required.

Do not substitute API compatibility comparisons for independent
numerical correctness verification.

### 9. Verify namespace and export consistency

Check that every documented supported interface is accessible
through its documented public import path.

Inspect public export declarations, re-exports, and supported
aliases where applicable.

Verify:

- Documented public objects exist.
- Documented import paths resolve.
- Public aliases behave according to their documented contracts.
- Export declarations match the intended public API.
- Optional dependencies do not unexpectedly prevent access to
  unrelated public functionality.
- Internal implementation objects are not incorrectly documented
  or explicitly advertised as supported public interfaces.

Distinguish intentional public exposure from incidental
importability.

Do not require private implementation objects to be impossible
to import in Python.

A private object that can be imported is not a defect solely
because it is accessible.

Report confirmed accidental public exposure when it contradicts
the intended namespace, explicit export requirements, or governing
API policy.

Report inconsistencies between documented public interfaces and
their actual accessibility.

### 10. Verify documentation and implementation agreement

Compare the public contract described by:

- API reference documentation.
- Type annotations.
- Docstrings.
- User-facing guides and examples.
- Public metadata.
- Implementation behavior.
- Relevant tests.

Verify applicable agreement concerning:

- Parameters and default values.
- Accepted input conditions.
- Return types and result fields.
- Shapes and dtypes.
- Mutation behavior.
- Error conditions.
- Backend behavior.
- Missing-value handling.
- Numerical assumptions and guarantees.
- Deprecation status.
- Experimental status.

Check docstring structure against the governing docstring
conventions.

Distinguish incomplete documentation from confirmed contradictions.

When two sources disagree, identify both locations and explain
which documented or implemented contract property is inconsistent.

Do not silently resolve a discrepancy by assuming that the code
or documentation must be correct.

Use the governing standard and supporting evidence to establish
the expected contract.

### 11. Determine review completeness

Review the generated inventories, contract comparisons, runtime
checks, documentation inspection, and identified limitations.

Record:

- Public interfaces inspected.
- Comparable interface groups evaluated.
- Automatically discovered properties.
- Properties established through supplementary evidence.
- Runtime verification coverage.
- Compatibility changes identified.
- Applicable stability requirements evaluated.
- Unavailable optional dependencies or backends.
- Unverified contract properties.
- Missing documentation or governing requirements.
- Comparison baseline limitations.

Distinguish incomplete inventory coverage from incomplete
behavioral verification.

Do not classify an unknown mandatory property as verified.

Do not claim complete public API compatibility when mandatory
compatibility verification remains incomplete.

Determine the review verdict and completeness using the shared
report format.

## What to report

### Blocking findings

Report as blocking, according to the governing code review
conventions:

- Confirmed violations of mandatory public API requirements.
- Incompatible public contract changes that violate the applicable
  stability or versioning policy.
- Public API changes lacking required changelog or migration
  documentation.
- Missing or inaccessible documented public interfaces.
- Unjustified deviations from mandatory interface conventions.
- Confirmed contradictions between public documentation and
  implementation behavior that violate the supported contract.
- Violations of applicable deprecation requirements.
- Violations of canonical method identifier requirements.
- Confirmed regressions affecting supported public usage.

### Non-blocking findings

Report as non-blocking unless their material impact requires a
blocking classification:

- Unnecessary interface differences that do not violate a
  mandatory contract.
- Unclear parameter terminology.
- Weak documentation of legitimate interface differences.
- Discoverability problems that do not prevent supported usage.
- Opportunities to improve consistency or simplify equivalent
  public interfaces.
- Missing recommended metadata or documentation.

### Unverified requirements

Report unavailable evidence, failed introspection, missing
dependencies, unavailable backends, and inconclusive runtime
checks using the shared evidence statuses.

Do not classify unavailable verification as a confirmed API
defect without supporting evidence.

Unavailable mandatory verification makes the review incomplete
unless the applicable project standards establish the missing
evidence itself as a blocking finding.

Preserve confirmed blocking findings even when other parts of
the review remain incomplete.

## Evidence requirements

For every interface consistency finding, provide:

- Affected public object and import path.
- Relevant stability classification.
- Comparable public object or governing interface requirement.
- Applicable contract property.
- Supporting documentation, introspection, source, or runtime
  evidence.
- Explanation of the user-visible difference and its impact.

For every compatibility finding, provide:

- Base and head commit SHAs.
- Previous and current contracts.
- Affected supported usage.
- Stability and versioning requirements.
- Applicable changelog or migration documentation.
- Supporting evidence for the compatibility classification.

For every runtime finding, include relevant input conditions,
observed results, expected behavior, and environment details.

When the governing interface pattern is missing or ambiguous,
identify the dimensions on which the rule is absent or
insufficient.

Do not choose a new project-wide interface pattern as part of
the review.

## Role-specific report requirements

In addition to the shared report requirements, include:

- Base and head API inventories.
- Public API boundary classifications.
- Comparable interface groups and governing patterns.
- Interface consistency findings.
- Public contract changes.
- Compatibility classifications.
- Stability policy compliance.
- Deprecation and migration findings.
- Method identifier compliance, where applicable.
- Namespace and export verification.
- Documentation and implementation consistency findings.
- Runtime contract verification results.
- Unverified API properties and review limitations.

Use the following structure for the public API inventory:

| Public object | Import path | Stability | Contract property | Value | Evidence |
| --- | --- | --- | --- | --- | --- |

Use the following structure for compatibility changes:

| Public object | Contract property | Base | Head | Compatibility impact | Required documentation | Verification |
| --- | --- | --- | --- | --- | --- | --- |

Use the following structure for runtime contract verification:

| Public object | Requirement | Input conditions | Observed result | Evidence status |
| --- | --- | --- | --- | --- |

Keep documented expectations, observed behavior, inferred properties,
and unknown properties distinguishable.

Use the shared report format for evidence statuses, completeness,
verdict precedence, and finding classification.

## Relationship to other skills

Use complementary skills according to their responsibilities:

- `architecture-review` evaluates structural and dependency
  boundaries.
- `numerical-validation-review` evaluates mathematical and
  numerical correctness using appropriate reference evidence.
- `test-adequacy-review` evaluates the adequacy of regression and
  contract tests.
- `new-user-review` evaluates public API discoverability and
  usability through the user-facing workflow.
- `conventions-audit` evaluates the consistency and completeness
  of governing API requirements.
- `code-review` evaluates the correctness and quality of the
  overall implementation change.

Do not substitute API consistency review for independent numerical
validation, architectural review, or complete implementation review.

## Read-only operation

The review is read-only with respect to the reviewed working tree
and remote repository state.

Generate API inventories, temporary environments, diagnostic
scripts, and runtime verification artifacts outside the reviewed
working tree.

Preserve evidence required to reproduce findings before removing
task-owned temporary resources.

Do not modify public interfaces, export declarations, implementation
code, tests, documentation, or project policies as part of the review.

Do not introduce compatibility wrappers or deprecation mechanisms
without separate implementation authorization.

Do not establish new API requirements merely to resolve a finding.

Report the affected contract, supporting evidence, and decision
required to reconcile the inconsistency.

Implement corrections only when the user explicitly authorizes
a separate implementation task.

After subsequent changes, repeat affected contract comparisons
and validation checks against the updated candidate.