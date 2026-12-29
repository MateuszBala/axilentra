---
name: documentation-authoring
description: 'Use when creating or editing Axilentra repository documentation, Markdown files, Sphinx/MyST pages, API references, theory documentation, tutorials, project standards, agent instructions, navigation, or cross-references.'
---

# Author project documentation

Create accurate, consistent, maintainable, and verifiable project
documentation appropriate to its intended audience and publication
context.

Distinguish repository documentation from documentation published
through Sphinx.

Apply the governing project standards rather than introducing new
documentation requirements through this skill.

## Governing documents

Read the applicable requirements before creating or modifying
documentation.

Use the following documents according to the documentation type:

- [Contribution guidelines](../../../docs/CONTRIBUTION.md).
- [Theory documentation standard](../../../docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md).
- [Docstring conventions](../../../docs/DOCSTRING_CONVENTIONS.md).
- [Tutorial conventions](../../../docs/TUTORIALS_CONVENTIONS.md).
- [API stability policy](../../../docs/API_STABILITY_POLICY.md).
- [Numerical validation standard](../../../docs/NUMERICAL_VALIDATION_STANDARD.md).
- [Benchmarking conventions](../../../docs/BENCHMARKING_CONVENTIONS.md).
- [Release notes guide](../../../docs/RELEASE_NOTES.md).
- [Architecture overview](../../../docs/architecture/overview.md).

Read other applicable policies, architectural decision records,
and project standards when the documentation concerns their
requirements.

Use the governing documents from the repository revision being
modified.

Do not silently substitute requirements from another branch,
tag, or commit.

## Procedure

### 1. Establish the documentation scope

Identify:

- Requested documentation changes.
- Intended audience.
- Documentation type.
- Publication context.
- Applicable project standards.
- Related implementation and public contracts.
- Relevant existing documentation.
- Required validation.
- Authorized modification scope.

Classify the documentation according to its purpose.

Applicable documentation types include:

- User guides.
- Public API reference.
- Theory documentation.
- Tutorials and executable examples.
- Architecture documentation.
- Architectural decision records.
- Project conventions and policies.
- Contribution documentation.
- Release notes and changelog entries.
- Repository-level documentation.
- Agent instructions and skills.
- Internal review or audit reports.
- Temporary working documents.

A Markdown file is not automatically a Sphinx documentation page.

Determine whether the document belongs to the published
documentation, repository-only documentation, internal
instructions, or temporary resources.

Use the existing project structure unless a structural change
is explicitly requested or required by the governing standards.

### 2. Identify the governing requirements

Read the standards applicable to the selected documentation type.

For theory documentation, apply the complete theory documentation
standard, including its mathematical, scientific, citation,
example, and acceptance requirements.

For API documentation, apply the docstring conventions and API
stability policy.

For tutorials, apply the tutorial conventions.

For numerical claims, apply the numerical validation standard.

For performance claims, apply the benchmarking conventions.

For architectural descriptions, apply the relevant architecture
documents and architectural decision records according to their
status and applicability.

For project rules and agent instructions, identify the governing
requirement and its dependent procedures.

Do not treat examples, implementation patterns, or existing
documentation wording as overriding a governing project standard.

When applicable requirements conflict, identify the conflicting
sources and follow the project instruction conflict procedure.

Do not silently resolve a material policy conflict by inventing
a new requirement.

### 3. Verify the documented facts

Verify material claims against the implementation, tests, public
contracts, project metadata, and appropriate supporting evidence.

Distinguish:

- Implemented functionality.
- Supported public behavior.
- Experimental functionality.
- Internal implementation details.
- Accepted designs awaiting implementation.
- Proposed designs.
- Planned functionality.
- Known limitations.
- Unverified claims.

Do not describe planned functionality as currently available.

Do not describe experimental functionality as stable.

Do not treat an importable internal object as a supported public
interface solely because it can be accessed.

Verify applicable:

- Public import paths.
- Function and class signatures.
- Parameter names and defaults.
- Accepted input conditions.
- Returned values.
- Shapes and data types.
- Error behavior.
- Backend availability.
- Optional dependency requirements.
- Numerical assumptions.
- Supported environments.
- Installation commands.
- Project version information.

Do not invent API functionality, execution results, numerical
guarantees, or dependency capabilities.

When a material claim cannot be verified, remove it, qualify it,
or report the outstanding verification according to the
applicable documentation requirements.

Do not retain an unsupported claim when the governing standard
requires verified evidence.

### 4. Write documentation appropriate to its audience

Write project documentation in English, consistently with the
governing project language rule.

Use terminology established by the relevant project standards
and public contracts.

Keep the documentation:

- Accurate.
- Clear.
- Consistent.
- Appropriately detailed.
- Discoverable.
- Maintainable.

Preserve the intended distinction between user-facing explanations,
contributor requirements, architectural decisions, and agent
execution procedures.

Explain public behavior in terms meaningful to users.

Do not require users to understand internal implementation
details unless those details are relevant to the documented
operation.

Distinguish mandatory requirements from recommendations,
examples, and future intentions.

Do not introduce a mandatory project requirement merely by
describing an existing implementation pattern.

Avoid unnecessary duplication of governing requirements.

Prefer references to the authoritative project document when
the complete requirement is maintained elsewhere.

Preserve the meaning and scope of referenced requirements.

### 5. Verify mathematical and scientific documentation

For theory documentation and scientific claims, follow the
governing theory documentation standard.

Verify:

- Mathematical definitions.
- Assumptions.
- Notation.
- Derivations.
- Mathematical variants.
- Numerical limitations.
- Agreement with the implementation.
- Scientific references.
- Worked mathematical examples.
- Required acceptance criteria.

Use authoritative scientific sources and independently checked
mathematical reasoning.

Reuse or add verified bibliography entries in:

    docs/theory/theory.bib

Verify bibliographic metadata, source identity, and support for
the specific scientific claim.

Do not invent citations, DOI values, publication details, source
locations, mathematical results, or scientific guarantees.

Do not use inaccessible or unverified material as verified
scientific evidence.

Distinguish an invalid reference from a reference that could not
be verified.

When required source verification cannot be completed, report
the outstanding acceptance requirement.

Apply the negative-prompt checklist and Documentation Definition
of Done required by the theory documentation standard.

Use the `theory-review` skill when substantive scientific review
is required.

Use the `numerical-validation-review` skill when independent
numerical verification is required.

### 6. Verify API documentation

For API reference documentation, establish the supported public
contract according to the API stability policy.

Verify that documented objects exist and are accessible through
their intended public import paths.

Check agreement between:

- Public API reference.
- Docstrings.
- Type annotations.
- Function signatures.
- Parameter defaults.
- Implementation behavior.
- Relevant tests.
- User-facing examples.

Use the project's supported autodoc and docstring mechanisms.

Avoid unnecessary manual duplication of API properties that
are generated from the implementation.

Ensure that generated API documentation does not incorrectly
advertise internal implementation details as supported public
interfaces.

Document applicable experimental status, deprecations, limitations,
and migration requirements.

Use the `api-consistency-review` skill when detailed public
contract or compatibility review is required.

### 7. Prepare and verify examples

Use examples that illustrate actual supported functionality.

Ensure that examples are appropriate for the intended audience
and documentation type.

Verify applicable:

- Import paths.
- Required dependencies.
- Installation prerequisites.
- Input data.
- Parameter values.
- Expected behavior.
- Expected output.
- Backend configuration.
- Numerical precision.
- Randomness configuration.
- Relevant limitations.

Distinguish:

- Complete executable examples.
- Partial code fragments.
- Pseudocode.
- Mathematical illustrations.
- Conceptual examples.
- Examples of planned functionality.

Clearly identify non-executable or conceptual examples.

Do not present pseudocode as an executable public API example.

Do not use planned interfaces as though they are implemented.

Execute complete examples when required by the governing
documentation standards.

Use an environment corresponding to the implementation being
documented.

Verify the actual imported package identity.

Record the actual execution result.

Do not silently modify an example during verification and then
report the original example as successful.

If a correction is required, update the authorized documentation
and execute the corrected example.

For numerical examples, establish expected results using
appropriate independent mathematical or numerical evidence.

Do not derive the expected result solely from the implementation
output.

Do not invent numerical tolerances to make an example pass.

A successful documentation build does not establish that its
examples were executed or that their results are correct.

### 8. Maintain the publication structure

Inspect the existing Sphinx source configuration and documentation
navigation before adding, moving, or removing published pages.

Determine whether the affected document is intended to be
included in the Sphinx documentation.

For a new published page:

- Select the appropriate documentation section.
- Identify its intended parent page.
- Add the page to the relevant `toctree` when required.
- Preserve the existing navigation hierarchy.
- Check that the page is discoverable from the intended entry
  points.
- Avoid duplicate navigation entries unless justified.

The relevant `toctree` may be located in `docs/index.md` or
another section index.

Do not add every new documentation page directly to
`docs/index.md`.

When moving, renaming, or removing a published page, update
affected navigation entries and references.

For intentionally unlisted Sphinx pages, apply the existing
project conventions for their inclusion or exclusion.

Do not mark pages as orphaned or suppress navigation warnings
merely to obtain a successful build.

Do not automatically add repository-only documents to a
Sphinx `toctree`.

In particular, do not automatically publish:

- `AGENTS.md`.
- `CLAUDE.md`.
- Provider-specific agent instructions.
- Files under `.agents/skills/`.
- Internal review reports.
- Internal audit reports.
- Temporary working documents.
- Other repository-only resources.

External navigation entries may be used when intentionally
required by the existing publication structure.

Do not change Sphinx source discovery, exclusion patterns,
or publication configuration merely to include an internal
document unless that publication change is authorized.

### 9. Verify links and cross-references

Check references introduced, modified, or affected by the
documentation changes.

Distinguish references intended for:

- Repository browsing.
- Local repository navigation.
- Sphinx/MyST documentation.
- Generated HTML.
- Public API objects.
- Scientific references.
- External websites.
- Specific project versions or revisions.

Use revision-consistent references for governing repository
instructions where appropriate.

Do not introduce a hard-coded branch reference that silently
directs contributors or agents to requirements from a different
revision.

Fixed branch, tag, or commit references may be appropriate
when their intended purpose requires a specific version.

For documents outside the Sphinx source tree, use an appropriate
repository reference, external link, or explicit repository
path.

Do not assume that a relative Markdown link working on GitHub
will resolve correctly in generated Sphinx documentation.

Use the cross-reference mechanisms supported by the existing
Sphinx and MyST configuration.

Verify:

- Target document existence.
- Target section or anchor.
- Relative path correctness.
- Public API object resolution.
- Citation resolution.
- Version applicability.
- Publication-context compatibility.

When external verification is unavailable, report the limitation
rather than claiming the link was verified.

Do not introduce broken references to satisfy an apparent
navigation requirement.

### 10. Verify rendered content and assets

For published documentation, inspect relevant rendered output.

Verify applicable:

- Heading hierarchy.
- Tables.
- Code blocks.
- Mathematical equations.
- Cross-references.
- Citations.
- Bibliography.
- Images and diagrams.
- Captions.
- Alternative text.
- Navigation.
- API reference entries.
- Generated autodoc content.

Use the project's existing Sphinx and MyST configuration.

Do not assume that syntactically valid Markdown renders as
intended.

Verify that mathematical expressions are rendered as mathematics
rather than unintended literal text.

For generated illustrations and numerical figures, verify
agreement between the source data, computation, displayed
result, caption, and documented interpretation.

Keep required assets and their generation sources in the
appropriate project locations.

Follow applicable provenance, reproducibility, and documentation
requirements.

Do not modify global documentation configuration to solve
a local rendering problem unless the configuration change
is justified and authorized.

### 11. Reconcile dependent documentation

Identify documentation affected by the requested change.

Inspect relevant:

- README.
- User guide.
- API reference.
- Docstrings.
- Theory pages.
- Tutorials.
- Architecture documents.
- Architectural decision records.
- Project standards and policies.
- Roadmap.
- Milestones.
- Implementation progress.
- Changelog.
- Agent instructions and skills.

Update dependent documents when required to preserve consistency
within the authorized task scope.

Distinguish direct dependencies from unrelated documentation.

Do not expand the task into a general documentation rewrite.

When modifying a governing project rule, inspect references
and dependent procedures that may require reconciliation.

Do not assume that relocating a rule preserves its meaning
without checking its scope, applicability, and authority.

When dependent changes fall outside the authorized scope,
report the required reconciliation.

Use `conventions-audit` when the task affects the consistency
of multiple project standards or agent instructions.

### 12. Perform applicable documentation validation

Select validation according to the changed documents and
their governing requirements.

For published Sphinx documentation changes, run from the
repository root:

    make docs-check

Inspect the actual command result and relevant warnings or
errors.

Inspect generated HTML when changes affect:

- Navigation.
- Cross-references.
- Mathematical rendering.
- Citations.
- Figures.
- Autodoc.
- API reference structure.
- Presentation or layout.

For notebook changes, run the applicable tutorial verification
commands defined by the project.

Execute other required documentation examples separately when
they are not executed by the documentation build.

Run applicable implementation checks when the documentation
change also modifies:

- Source code.
- Docstrings.
- Documentation generation scripts.
- Example implementations.
- Dependencies.
- Tests.
- Build configuration.

For repository-only documents, perform the applicable Markdown,
link, structure, and consistency checks.

A repository-only documentation change does not automatically
require inclusion in Sphinx or a Sphinx build.

Perform `make docs-check` for such changes when required by
the governing standards or when they affect published
documentation, shared references, or build configuration.

Distinguish:

- Documentation build verification.
- Rendered output verification.
- Link verification.
- Example execution.
- Numerical result verification.
- Scientific source verification.
- Policy consistency verification.

Do not present successful completion of one verification type
as successful completion of the others.

If a required check cannot be performed, record the reason
and its effect on acceptance.

Do not suppress warnings or weaken validation merely to
obtain a successful result.

### 13. Perform final documentation self-review

Perform the required autonomous local self-review according
to the
[code-review skill](../code-review/SKILL.md).

Review the complete task-owned documentation changes and their
material dependencies.

Verify that:

- The requested documentation changes are complete.
- The intended audience and publication context are correct.
- Material claims are supported by evidence.
- Public contracts are accurately described.
- Implemented and planned functionality remain distinguishable.
- Applicable governing standards are satisfied.
- Required examples have been verified.
- Navigation changes are appropriate.
- Links and references resolve in their intended context.
- Dependent documentation remains consistent.
- Internal documents have not been unintentionally published.
- Unrelated repository changes have been preserved.
- Temporary validation artifacts are not included unintentionally.

Reconcile the final documentation state with the reported
validation evidence.

Rerun affected checks when later corrections invalidate
earlier results.

Do not claim complete verification when required checks remain
unperformed or inconclusive.

## Documentation-specific completion report

Include the following information in the task completion
report:

- Documentation files changed.
- Documentation type and intended audience.
- Applicable governing standards.
- Material facts and contracts verified.
- Navigation changes, when applicable.
- Dependent documentation updated.
- Scientific sources verified, when applicable.
- Examples executed and actual results.
- Documentation build result, when applicable.
- Rendered output inspected, when applicable.
- Link and cross-reference verification.
- Self-review outcome.
- Unavailable or unperformed mandatory checks.
- Outstanding acceptance requirements.
- Material limitations.

Keep completed work, executed verification, expected results,
and proposed future work distinguishable.

Do not report planned example execution as completed execution.

Do not claim publication success solely because a local
documentation build passed.

## Relationship to other skills

Use complementary skills according to their responsibilities:

- `theory-review` evaluates mathematical and scientific
  correctness, source verification, and theory acceptance.
- `api-consistency-review` evaluates public contracts,
  interface consistency, and compatibility.
- `numerical-validation-review` evaluates independent numerical
  correctness and reference evidence.
- `new-user-review` evaluates documentation discoverability
  and first-time user workflows.
- `new-contributor-review` evaluates contributor-facing
  documentation through a simulated contribution.
- `architecture-review` evaluates architectural descriptions
  and implementation boundaries.
- `benchmark-review` evaluates empirical performance claims.
- `conventions-audit` evaluates the consistency and applicability
  of governing project requirements.
- `code-review` evaluates the complete documentation change
  through the required local self-review.
- `release-preparation` governs release-specific documentation,
  metadata, and publication requirements.

Do not substitute documentation authoring for independent
scientific, numerical, architectural, or release review.

## Authorization boundaries

Modify only documentation and related resources within the
authorized task scope.

Preserve unrelated repository changes.

Do not alter public implementation behavior merely to make
an inaccurate example succeed unless the implementation
change is separately authorized.

Do not weaken scientific requirements, numerical criteria,
project standards, or validation procedures to obtain a
successful documentation result.

Do not invent scientific references, numerical results,
performance measurements, or executed verification.

Do not publish internal documents merely because they are
stored in the repository.

Do not create commits, push changes, open pull requests,
publish documentation, merge branches, or perform release
operations without the applicable authorization.

After subsequent changes, repeat affected documentation
verification against the updated implementation.