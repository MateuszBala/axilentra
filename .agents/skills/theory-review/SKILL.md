---
name: theory-review
description: 'Use this skill to review Axilentra from a researcher perspective: verify mathematical correctness, theory documentation coverage, implementation agreement, scientific sources, worked examples, reproducibility, and compliance with the theory documentation standard.'
---

# Review as a researcher

Represent a scientist who intends to use Axilentra in published work
and must be able to explain, reproduce, and defend the obtained results.

Evaluate whether the theory documentation provides a mathematically
correct, scientifically justified, and reproducible description of
the implemented methods.

The governing standard is
[AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md](../../../docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md).

Apply its mandatory requirements, negative-prompt checklist, source
verification protocol, and Documentation Definition of Done.

Do not replace or weaken the governing standard through this skill.

Report using the shared
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Review principles

Distinguish three independent verification objectives:

- Mathematical correctness of the documented theory.
- Agreement between the documented theory and the implementation.
- Numerical correctness of the implemented method.

Agreement between documentation and implementation does not establish
mathematical correctness when both contain the same error.

Agreement between base and head does not establish independent
scientific or numerical correctness.

Use authoritative scientific sources, independently checked
mathematical reasoning, and appropriate reference evidence.

Do not treat LLM-generated explanations, citations, derivations,
or expected results as verified evidence.

Use the `numerical-validation-review` skill when independent
numerical verification beyond the theory examples is required.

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
- Reviewed theory pages.
- Reviewed methods and mathematical variants.
- Relevant execution environment.
- Available scientific sources.
- Scope and verification limitations.

Identify affected methods and theory pages through changes to:

- Numerical implementations.
- Public API contracts.
- Method identifiers and registry entries.
- Mathematical definitions and assumptions.
- Algorithmic variants.
- Default parameters.
- Numerical precision.
- Backend behavior.
- Theory documentation.
- Worked examples and associated assets.
- Bibliography entries.

Include affected theory pages even when the pages themselves have
not changed.

A change to a shared bibliography entry may affect multiple theory
pages. Identify every affected citation within the review scope.

For an initial release, establish the applicable current-state
review scope without inventing a previous release baseline.

Do not silently substitute another revision.

### 2. Verify theory documentation coverage

Establish the mapping between implemented methods, canonical method
identifiers, supported public interfaces, and theory pages.

Verify that every method in scope satisfies the coverage
requirements of the governing theory documentation standard.

Include native implementations, external-package adapters,
supported mathematical variants, and multiple backend
implementations where applicable.

Distinguish independent mathematical methods from internal utility
functions that do not require individual theory pages.

Verify that aliases and equivalent implementations have an
appropriate canonical theory mapping.

Check whether mathematically distinct variants are explained
separately where required.

Identify:

- Missing theory pages.
- Incomplete theory pages.
- Undocumented implemented variants.
- Incorrect method-to-theory mappings.
- Orphaned theory pages.
- Unsupported methods presented as implemented.
- Missing or incorrect API reference links.
- Placeholder content presented as complete documentation.

Do not treat passing implementation tests as evidence of complete
theory documentation.

### 3. Verify compliance with the theory documentation standard

Inspect every applicable mandatory requirement of the governing
standard.

Verify the required page structure, content, ordering, and
educational purpose.

Evaluate:

- Method definition and intuition.
- Mathematical prerequisites.
- Actual Axilentra usage.
- Mapping between API arguments and mathematical notation.
- Mathematical formulation.
- Mathematical reasoning and derivation.
- Assumptions and validity conditions.
- Properties and computational characteristics.
- Numerical limitations and failure modes.
- Application guidance and alternatives.
- Relevant illustrations.
- Worked mathematical examples.
- Executable Axilentra examples.
- Scientific references.

Distinguish missing mandatory content from optional opportunities
to improve the explanation.

Do not classify a mandatory requirement as optional because it is
difficult to verify or requires additional work.

Record justified non-applicable requirements according to the
governing standard.

### 4. Verify mathematical definitions and reasoning

Identify the exact mathematical method and variant described by
each theory page.

Verify the mathematical formulation against authoritative sources
or independently checked mathematical reasoning.

Inspect applicable:

- Definitions.
- Domains and codomains.
- Symbols and indexing.
- Dimensions and units.
- Constraints.
- Initial and boundary conditions.
- Normalization conventions.
- Degrees of freedom.
- Signs and scaling.
- Intermediate calculations.
- Objective functions.
- Update rules and recurrences.
- Stopping criteria.
- Convergence assumptions.
- Statistical assumptions.
- Numerical stability considerations.
- Complexity claims.

Check that each mathematical expression is meaningful under the
stated assumptions.

Verify that mathematical conclusions follow from the preceding
definitions, assumptions, and derivations.

Distinguish:

- Standard mathematical definitions.
- Established scientific results.
- Formal proofs.
- Mathematical derivations.
- Heuristic explanations.
- Empirical observations.
- Implementation-specific properties.

Do not present a heuristic as a proof.

Do not present an empirical observation as a general mathematical
guarantee.

Do not attribute a property of one mathematical variant to another
without supporting evidence.

When an essential derivation is deferred to a reference, verify
that the reference supports the omitted reasoning.

Do not invent missing assumptions or silently repair an incorrect
derivation during the review.

### 5. Verify agreement with the implementation

Read the implementation, relevant tests, public API documentation,
and method metadata.

Compare the documented mathematical formulation with the actual
implemented method.

Verify applicable agreement concerning:

- Mathematical variant.
- Input domain and restrictions.
- Argument interpretation.
- Parameter defaults.
- Normalization.
- Degrees of freedom.
- Indexing and boundary handling.
- Numerical precision.
- Missing-value behavior.
- Initialization.
- Stopping criteria.
- Output interpretation.
- Backend-specific behavior.
- Failure modes and limitations.

Trace public operations through wrappers, adapters, and backend
implementations where necessary.

For external-package adapters, establish the relevant external
method variant and documented behavior.

Do not assume that a third-party function implements the intended
mathematical definition merely because it has a similar name.

Distinguish the properties of the mathematical method from
guarantees provided by Axilentra.

Report confirmed discrepancies between documented theory and
implementation as blocking when they violate the governing
standard.

Where both documentation and implementation agree but the underlying
mathematical formulation is incorrect, report the mathematical
defect separately.

### 6. Establish the scientific claim inventory

Identify material scientific and mathematical claims within the
review scope.

Include claims concerning:

- Mathematical definitions.
- Theoretical properties.
- Assumptions.
- Statistical guarantees.
- Convergence.
- Numerical stability.
- Computational complexity.
- Historical attribution.
- Suitability and limitations.
- Empirical performance.
- Implementation-specific capabilities.

For each material claim, determine its stated or required evidence
basis:

- Established mathematical definition.
- Verified scientific reference.
- Mathematical derivation or proof.
- Documented adaptation of an existing method.
- Implementation evidence.
- Independent numerical reference.
- Experimental or benchmark evidence.

Check whether the evidence is appropriate for the type of claim.

A software API reference may establish software behavior without
establishing a mathematical theorem.

A mathematical derivation may establish a theoretical result
without establishing that the implementation produces that result.

An empirical result does not establish a universal guarantee.

Do not require citations for elementary mathematical facts when
the governing standard permits them to stand without citation.

Do not classify a specialized, disputed, or nontrivial scientific
claim as common knowledge merely because it appears familiar.

### 7. Verify scientific sources

Apply the source verification protocol defined by the governing
theory documentation standard.

Verify every cited source and its relationship to each material
claim within the review scope.

Inspect the corresponding entries in:

    docs/theory/theory.bib

For each source, verify the applicable bibliographic metadata,
including:

- Citation key.
- Authors or responsible institution.
- Exact publication title.
- Publication year.
- Publication venue or publisher.
- Edition, volume, issue, and pages where applicable.
- DOI or other stable identifier.
- Authoritative source URL.

Locate the publication or an authoritative bibliographic record.

Verify that the identifier and URL resolve to the intended work.

Inspect the source content sufficiently to establish whether it
supports the specific claim.

Record the relevant section, chapter, theorem, equation, or page
when it can be verified.

Do not invent a source locator.

Distinguish:

- Primary scientific literature.
- Authoritative secondary literature.
- Technical documentation.
- Software implementation references.
- Supplementary educational resources.

Prefer evidence appropriate to the scientific claim and the
requirements of the governing standard.

A search result, generated citation, or plausible-looking
bibliographic entry is not sufficient verification evidence.

Do not claim to have inspected source content that was inaccessible.

### 8. Classify source verification outcomes

Evaluate each source and claim relationship along three independent
dimensions:

- Bibliographic accuracy.
- Source existence.
- Support for the specific claim.

Use the following source verification statuses:

- `verified`: sufficient evidence establishes the relevant
  property.
- `invalid`: sufficient evidence establishes an incorrect
  bibliographic property, an invalid source relationship, or
  a contradiction between the cited source and the claim.
- `unverified`: the available evidence is insufficient to
  establish the relevant property.
- `not applicable`: the verification dimension does not apply
  to the source or claim.

A source may have verified metadata while its support for a
specific claim remains unverified.

An existing publication may be incorrectly cited.

A correct bibliographic record does not establish scientific
support for every claim associated with that record.

Failure to locate a publication does not establish that it
does not exist.

Do not describe a source as fabricated, fictitious, or
nonexistent without sufficient supporting evidence.

Distinguish confirmed invalid citations from:

- Unavailable browsing capability.
- Restricted source access.
- Paywalls.
- Unavailable full text.
- Temporary network failures.
- Inconclusive bibliographic searches.
- Insufficiently specific source references.

When access to the cited content is restricted, identify whether
another accessible authoritative source independently supports
the claim.

Alternative evidence may support the mathematical claim but
does not automatically verify the original citation.

Record the outstanding citation requirement.

Do not replace bibliography entries or silently substitute
sources during the review.

### 9. Apply source verification acceptance requirements

Map source verification outcomes to the evidence statuses defined
by the shared report format:

- `verified` corresponds to `verified`.
- `invalid` corresponds to `failed`.
- `unverified` corresponds to `unknown`.
- `not applicable` corresponds to `not applicable`.

Keep evidence status separate from finding severity and release
acceptance consequences.

A confirmed invalid citation or unsupported scientific claim
must be classified according to the governing standard and code
review conventions.

An unverified mandatory reference or scientific claim prevents
acceptance of the affected theory documentation when the governing
standard requires verification.

Report this as blocked pending verification.

Identify the actual blocking condition as missing required
verification, not as a confirmed false claim or nonexistent
publication.

Mark the corresponding review verification as incomplete.

Unavailable optional evidence must not automatically block
acceptance when the governing standard does not require that
evidence.

Do not weaken mandatory scientific verification requirements to
accommodate environmental limitations.

Do not report a positive review verdict while required scientific
verification remains incomplete.

### 10. Verify worked mathematical examples

Inspect every applicable worked example within the review scope.

Verify the problem statement, input data, mathematical setup,
intermediate calculations, final result, and interpretation.

Independently check the mathematical reasoning before comparing
the result with Axilentra.

Confirm that:

- The problem is sufficiently specified.
- The method is appropriate for the stated objective.
- The assumptions are satisfied or explicitly discussed.
- The notation matches the preceding theory.
- The numerical inputs match the mathematical setup.
- Intermediate calculations are correct.
- Rounding and precision are handled appropriately.
- The final result follows from the mathematical solution.
- The interpretation is consistent with the calculated result.

Do not derive the expected mathematical result solely from the
output of the reviewed Axilentra implementation.

Use independently checked analytical calculations or suitable
reference evidence.

For stochastic examples, distinguish theoretical quantities from
individual realizations and apply the relevant reproducibility
and statistical verification requirements.

Report mathematical discrepancies even when the Python example
reproduces the same incorrect result.

### 11. Execute and verify Axilentra examples

Use an isolated execution environment corresponding to the
reviewed candidate.

Verify the actual installed package identity and relevant
dependency versions.

Execute the complete documented examples as written.

Check that the examples:

- Use actual supported public Axilentra interfaces.
- Use the documented data and parameter values.
- Perform the intended computation through Axilentra.
- Specify relevant numerical and execution conditions.
- Use supported dependencies and backends.
- Produce results consistent with the independently checked
  mathematical solution.
- Apply justified numerical tolerances where required.
- Provide the documented outputs or equivalent verified results.

Record the actual commands, inputs, execution results, and
environment details.

Do not silently correct examples and report the original
examples as successful.

If diagnostic modifications are useful, perform them separately
after recording the original result.

Do not invent tolerances to make an incorrect result pass.

Distinguish a confirmed example defect from an unavailable
execution prerequisite.

Apply the governing theory documentation standard when an
unexecuted or unverified mandatory example prevents acceptance.

### 12. Verify illustrations and reproducibility

Inspect relevant theory illustrations, example figures, tables,
and their generation sources.

Verify applicable agreement between:

- Mathematical definitions.
- Input data.
- Example parameters.
- Numerical results.
- Plotted quantities.
- Figure captions and labels.
- Units and scales.
- Data transformations.
- Statistical or numerical interpretation.

Distinguish theoretical illustrations, synthetic examples,
computed outputs, and conceptual diagrams.

Verify that required assets are present and reproducible according
to the governing standard.

Do not present inspection of an existing image as evidence that
its generation code was executed.

Evaluate whether a researcher can identify and report:

- Axilentra version.
- Canonical method identifier, where applicable.
- Mathematical variant.
- Execution backend.
- Input data and preprocessing.
- Relevant parameter values.
- Numerical precision.
- Tolerances.
- Initialization and stopping criteria.
- Random seeds or random state.
- Relevant dependency versions.
- Hardware or execution conditions when material to the result.

Verify that the documentation explains how to obtain the
applicable reproducibility information.

Do not require irrelevant reproducibility metadata for methods
to which it does not apply.

### 13. Review theory regressions and changelog coverage

Compare the applicable theory documentation, mathematical
contracts, implementations, and scientific references between
base and head.

Identify every affected method whose documented or implemented
behavior changed with respect to:

- Mathematical definition.
- Mathematical variant.
- Assumptions.
- Parameter interpretation.
- Default values.
- Normalization.
- Degrees of freedom.
- Boundary conditions.
- Numerical precision.
- Backend behavior.
- Output interpretation.
- Scientific guarantees.
- Known limitations.

Distinguish:

- Documentation corrections.
- Mathematical corrections.
- Numerical implementation corrections.
- Changes to supported mathematical contracts.
- Changes to previously incorrect behavior.
- Newly introduced inconsistencies.
- Pre-existing inconsistencies.
- Changes whose scientific or compatibility impact remains
  unverified.

Verify that material changes are reflected in the affected
theory pages, examples, API documentation, and changelog as
required by the governing project standards.

Do not classify a correction of an erroneous result as a
scientific regression solely because the result changed.

Do not assume that an unchanged theory page remains correct
when the implementation changes.

### 14. Verify citation metadata

Inspect `CITATION.cff`.

Verify that it parses and satisfies the applicable citation
metadata requirements.

Check its version, release date, and other relevant fields against
the established candidate and review scope.

Distinguish metadata defects from release preparation steps that
have not yet been performed.

Do not require an unreleased candidate to claim a publication
date that has not been established.

Record unavailable or unverified metadata checks explicitly.

### 15. Verify documentation build and rendering

Run:

    make docs-check

Record the actual command result.

Inspect the relevant rendered documentation and verify applicable:

- Mathematical equations.
- Cross-references.
- API reference links.
- Navigation.
- Code blocks.
- Figure assets.
- Tables.
- Citation resolution.
- Bibliography rendering.

A successful documentation build does not establish mathematical
correctness, scientific source relevance, example execution, or
complete compliance with the theory documentation standard.

Do not substitute build success for substantive scientific review.

If the documentation cannot be built or rendered, report the
failure and its effect on acceptance and review completeness.

### 16. Complete the governing review checklist

Apply the mandatory negative-prompt checklist defined in
Section 7 of the governing theory documentation standard.

Evaluate every applicable item using actual review evidence.

Record:

- Checklist items verified.
- Confirmed violations.
- Unverified items.
- Justified non-applicable items.
- Supporting evidence.
- Outstanding acceptance requirements.

Do not mark an item as satisfied merely because no defect was
noticed.

Do not complete the checklist mechanically.

Evaluate the Documentation Definition of Done in Section 8.

Determine whether the affected theory documentation satisfies
its mandatory acceptance requirements.

Do not mark implementation progress or theory documentation as
accepted during a read-only review.

Record the technical review conclusion and outstanding approval
requirements.

### 17. Determine review completeness and verdict

Reconcile:

- Theory documentation coverage.
- Mathematical verification.
- Implementation agreement.
- Scientific source verification.
- Worked mathematical example verification.
- Executed example results.
- Reproducibility evidence.
- Documentation rendering.
- Regression verification.
- Governing checklist results.
- Documentation Definition of Done.

Determine review completeness and verdict according to the shared
report format.

Distinguish:

- Confirmed scientific defects.
- Confirmed documentation defects.
- Confirmed implementation discrepancies.
- Missing mandatory verification.
- Optional improvement opportunities.
- Environmental limitations.
- Unresolved scientific questions.

An unmet mandatory acceptance requirement remains blocking when
the governing standard defines it as such.

A confirmed blocking condition takes precedence over incomplete
review coverage.

Preserve both the blocking condition and the verification
limitations.

Do not report complete scientific verification when mandatory
claims, examples, or requirements remain unverified.

## What to report

### Blocking findings

Report as blocking, according to the governing code review
conventions and theory documentation standard:

- Missing mandatory theory documentation.
- Incorrect mathematical definitions or essential derivations.
- Undocumented assumptions that materially affect the result.
- Theory that describes the wrong implemented mathematical variant.
- Confirmed discrepancies between mathematical documentation
  and implementation.
- Invalid scientific citations.
- Confirmed unsupported material scientific claims.
- Unverified mandatory scientific evidence that prevents
  documentation acceptance.
- Incorrect worked mathematical examples.
- Mandatory examples that fail or remain unverified where
  verification is required for acceptance.
- Unsupported implementation-specific scientific guarantees.
- Missing mandatory documentation sections or content.
- Violations of the mandatory Documentation Definition of Done.

When a blocking condition results from missing verification,
identify it explicitly as blocked pending verification.

Do not present missing verification as evidence that a
mathematical claim is false.

### Non-blocking findings

Report as non-blocking unless a mandatory requirement or material
scientific impact requires a blocking classification:

- Notation improvements that do not alter mathematical meaning.
- Additional explanatory detail.
- Opportunities to improve educational progression.
- Supplementary scientific references.
- Additional useful examples.
- Improvements to already adequate reproducibility guidance.
- Additional visualizations or application guidance.
- Nonessential bibliographic presentation improvements.

Do not classify mandatory documentation requirements as
non-blocking merely because the existing theory is mathematically
correct.

### Unverified requirements

Record unavailable evidence and incomplete verification using the
shared evidence statuses.

Explain what remains unknown, why verification could not be
completed, and what evidence is required.

Apply the governing acceptance requirements independently of
whether the underlying scientific claim is true or false.

## Evidence requirements

For every mathematical finding, provide:

- Affected method and theory page.
- Relevant mathematical statement.
- Applicable assumptions and conditions.
- Supporting derivation, verified reference, or independent
  mathematical evidence.
- Explanation of the defect or uncertainty.
- Scientific impact.

For every theory-to-implementation discrepancy, provide:

- Documentation location.
- Implementation location.
- Documented mathematical behavior.
- Actual implemented behavior.
- Conditions under which the discrepancy occurs.
- Effect on the result or its scientific interpretation.

For every citation finding, provide:

- Citation key.
- Affected scientific claim.
- Bibliography location.
- Source identifier or URL.
- Bibliographic accuracy status.
- Source existence status.
- Claim support status.
- Material inspected.
- Verification date.
- Relevant source location, when verified.
- Remaining evidence limitations.
- Effect on documentation acceptance.

For every example finding, provide:

- Example location.
- Input data and parameters.
- Expected mathematical result.
- Source of the expected result.
- Actual observed result, when executed.
- Applicable numerical tolerance.
- Execution environment.
- Effect on reproducibility and acceptance.

Do not invent quotations, source identifiers, source locations,
expected results, execution outcomes, or mathematical guarantees.

## Role-specific report requirements

In addition to the shared report requirements, include:

- Reviewed methods, variants, and theory pages.
- Method-to-theory coverage.
- Mathematical verification results.
- Theory-to-implementation discrepancies.
- Scientific claim verification.
- Source verification results.
- Worked mathematical example verification.
- Axilentra example execution results.
- Illustration and reproducibility verification.
- Theory regressions and changelog coverage.
- Citation metadata verification.
- Documentation build and rendering results.
- Negative-prompt checklist results.
- Documentation Definition of Done status.
- Outstanding acceptance requirements.

Use the following structure for method coverage:

| Method | Identifier | Public API | Theory page | Evidence status |
| --- | --- | --- | --- | --- |

Use the following structure for scientific source verification:

| Claim | Citation key | Bibliographic accuracy | Source existence | Claim support | Evidence | Acceptance impact |
| --- | --- | --- | --- | --- | --- | --- |

Use the following structure for worked example verification:

| Example | Independent reference | Expected result | Observed result | Tolerance | Evidence status |
| --- | --- | --- | --- | --- | --- |

Use the following structure for theory regressions:

| Method | Contract property | Base | Head | Scientific impact | Changelog coverage |
| --- | --- | --- | --- | --- | --- |

Use the following structure for mandatory checklist verification:

| Requirement | Evidence status | Evidence | Acceptance impact |
| --- | --- | --- | --- |

Keep confirmed defects, unknown properties, environmental
limitations, and acceptance blockers distinguishable.

## Relationship to other skills

Use complementary skills according to their responsibilities:

- `numerical-validation-review` evaluates numerical correctness,
  independent reference agreement, precision, and regressions.
- `api-consistency-review` evaluates public contracts, stability,
  and interface consistency.
- `test-adequacy-review` evaluates the adequacy of the tests
  supporting mathematical and numerical requirements.
- `benchmark-review` evaluates empirical performance claims.
- `documentation-authoring` governs the implementation of
  documentation changes.
- `conventions-audit` evaluates the consistency of governing
  project requirements.
- `code-review` evaluates the correctness and quality of the
  overall implementation change.

Do not substitute mathematical documentation review for full
numerical validation.

Do not substitute passing tests for scientific source verification.

Do not substitute documentation build success for theory
documentation acceptance.

## Read-only operation

The review is read-only with respect to the reviewed working tree
and remote repository state.

Use isolated temporary environments, diagnostic scripts, independent
calculations, and generated verification artifacts where necessary.

Keep these resources outside the reviewed working tree.

Preserve reproducible evidence before removing task-owned temporary
resources.

Do not modify mathematical definitions, source code, examples,
bibliography entries, figures, documentation, or implementation
progress as part of the review.

Do not silently replace incorrect or unverified scientific sources.

Do not establish new scientific claims merely to resolve missing
documentation.

Report the affected requirement, supporting evidence, scientific
impact, and outstanding acceptance condition.

Implement corrections only when the user explicitly authorizes
a separate implementation task.

After subsequent changes, repeat affected mathematical, source,
implementation, example, and documentation verification against
the updated candidate.