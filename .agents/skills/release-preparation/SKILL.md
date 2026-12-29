---
name: release-preparation
description: 'Use when auditing an Axilentra release candidate, preparing release metadata, validating a release, or publishing a version, release tag, or GitHub release. Select the appropriate execution mode and preserve release authorization boundaries.'
---

# Manage release preparation and publication

Coordinate release-related activities while preserving candidate
identity, validation evidence, project requirements, and authorization
boundaries.

The governing release documents are:

- [Version upgrade conventions](../../../docs/VERSION_UPGRADE_CONVENTIONS.md).
- [Release audit standard](../../../docs/RELEASE_AUDIT_STANDARD.md).
- [Release notes guide](../../../docs/RELEASE_NOTES.md).

Read these documents before performing release-related activities.

The governing documents remain the source of truth for release
requirements, mandatory checks, release procedure, and authorization.

This skill does not establish exceptions to those requirements.

## Execution modes

Select the execution mode according to the user's requested outcome.

| Mode | Purpose |
| --- | --- |
| `audit` | Evaluate a release candidate or release readiness without modifying the candidate or remote repository state. |
| `prepare` | Prepare release metadata, perform required validation, and establish the exact release candidate. |
| `publish` | Perform explicitly authorized release publication operations after all mandatory requirements have been satisfied. |

A request to review, inspect, assess, or verify release readiness
authorizes audit mode only.

A request to prepare a release does not authorize publication.

A request to publish a release does not waive preparation,
validation, audit, or administrator acceptance requirements.

Do not silently transition from one execution mode to another.

When the requested scope does not establish authorization for a
state-changing operation, report the required action without
performing it.

## Shared requirements

For every execution mode:

- Establish the intended release version, when specified.
- Identify the candidate revision and comparison baseline.
- Inspect the applicable release requirements.
- Preserve unrelated repository changes.
- Record actual commands, observations, and validation results.
- Distinguish confirmed defects from unavailable verification.
- Do not silently substitute another candidate revision.
- Do not invent release criteria or authorization.
- Do not disclose credentials or sensitive security findings.

Resolve committed candidates and comparison revisions to exact
commit SHAs.

Use the applicable previous release tag as the comparison baseline.

For the first release, establish an explicit initial baseline
according to the release audit standard.

Do not create a previous release tag merely to establish a
comparison baseline.

## Audit mode

Use audit mode when evaluating a release candidate, inspecting
release mechanics, or assessing release readiness.

Audit mode is read-only with respect to the reviewed candidate
and remote repository state.

Temporary environments, isolated checkouts, local build artifacts,
and audit reports may be created in accordance with the governing
release audit standard.

### 1. Establish the audit type

Select one of:

- `preliminary`: evaluate a candidate before the formal release
  commit and publication prerequisites have been established.
- `formal`: perform the mandatory release audit against the exact
  committed release candidate on `main`.

A preliminary audit may evaluate a candidate on a working branch
or integration branch.

A preliminary audit does not replace the mandatory formal audit.

A formal audit must satisfy the candidate identity, timing,
environment, evidence, and decision requirements of the release
audit standard.

When invoked by the release review panel, use preliminary audit
mode unless the established scope explicitly identifies a formal
release candidate and all formal audit prerequisites are satisfied.

### 2. Establish candidate identity

Record:

- Audit type.
- Intended release version.
- Original candidate ref.
- Resolved candidate commit SHA.
- Comparison baseline.
- Candidate branch or revision context.
- Release metadata state.
- Applicable roadmap and milestone criteria.
- Relevant limitations.

Use a clean checkout of the exact candidate for validation and
build activities.

Keep validation outputs and temporary resources separate from
the reviewed source.

If the exact candidate cannot be obtained or verified, report
the affected audit as incomplete.

Do not silently substitute the latest branch revision.

### 3. Inspect release metadata

Inspect:

- `pyproject.toml`.
- `src/axilentra/__init__.py`.
- The README version badge.
- `CHANGELOG.md`.
- Applicable release notes and compatibility information.

Verify the consistency of existing version metadata.

When the target release version is established, evaluate the
metadata against that intended version.

Distinguish metadata defects from preparation steps that have
not yet been performed.

In a preliminary audit, unsynchronized target-version metadata
may represent pending release preparation rather than an
implementation defect.

Report such prerequisites explicitly.

Do not update version files or the changelog during audit mode.

### 4. Assess operational release readiness

Determine which publication prerequisites can be verified without
changing the candidate or remote repository state.

Inspect the requirements implemented by
`scripts/check_release_readiness.sh`.

Run the readiness script only when the execution context is
appropriate for its purpose and the required prerequisites can
be evaluated.

Record whether the script was executed and its actual result.

Distinguish:

- Candidate quality.
- Release metadata readiness.
- Local repository readiness.
- Availability of required tools.
- GitHub authentication.
- Repository administrator permission.
- Authorization to perform release operations.

Do not interpret the absence of publication privileges as a
defect in the candidate implementation.

Do not treat a successful readiness check as authorization to
publish or as completion of the formal release audit.

When the candidate is not on `main`, or the review environment
cannot satisfy the readiness script's operational prerequisites,
report the limitation without changing branches, authenticating
accounts, or modifying repository state to make the check pass.

### 5. Perform the release audit

Evaluate the candidate against the required areas and checks
defined by the release audit standard.

For a formal audit, complete every required audit area and
mandatory verification.

For a preliminary audit, perform the applicable checks and
identify remaining formal audit requirements.

Use the specialized project review skills where appropriate.

Evidence from the
[release review panel](../release-review-panel/SKILL.md)
may contribute to the audit but does not replace mandatory
audit requirements.

When audit mode is invoked by the release review panel, do not
invoke the panel recursively.

Inspect and record applicable CI evidence for the commits that
were actually tested.

Do not present results obtained on another revision as results
obtained on the reviewed candidate.

Distinguish regression evidence from independent scientific
or numerical verification.

Do not treat a missing mandatory check as a successful check.

Apply the release audit standard's blocking requirements when
required evidence or validation is unavailable.

### 6. Record the audit result

Prepare the audit report according to the governing release
audit standard.

Use its required report location, evidence requirements, finding
dispositions, and decision rules.

Report audit completeness independently of technical readiness.

Use the following audit completeness values:

- `complete`: all mandatory requirements within the established
  audit scope have been verified.
- `incomplete`: one or more mandatory requirements within the
  established audit scope remain unverified.

Use the following technical readiness values:

- `blocked`: a release-blocking condition exists according to
  the governing release requirements.
- `incomplete`: no release-blocking condition has been established,
  but required verification remains incomplete.
- `not blocked`: all mandatory requirements within the established
  audit scope have been satisfied and no unresolved blocking
  conditions remain.

A confirmed blocking condition takes precedence over incomplete
audit coverage.

A missing required check that blocks release under the release
audit standard must be reported as a blocking condition.

Do not downgrade a release blocker to an incomplete or
non-blocking finding merely because its cause is an unavailable
tool, dependency, environment, or external source.

For preliminary audits, explicitly identify the conditions that
must still be satisfied before the formal audit and publication.

A `not blocked` preliminary audit does not establish formal
release readiness.

### 7. Record administrator decision status

For a formal audit, record the administrator decision using:

- `accepted`: an authorized administrator has recorded acceptance
  of the exact candidate according to the release audit standard.
- `blocked`: an authorized administrator has recorded a decision
  blocking the exact candidate.
- `pending`: the required administrator decision has not been
  recorded or cannot be verified.

Record the decision identity, date, and candidate commit SHA
as required by the release audit standard.

The agent may collect evidence and prepare the report.

The agent must not accept the audit or authorize release in
place of the administrator.

Do not infer acceptance from successful tests, a positive panel
verdict, silence, or possession of administrator credentials.

For a preliminary audit, administrator acceptance of the formal
release candidate is not applicable.

## Prepare mode

Use prepare mode only when the user explicitly requests release
preparation.

Follow the governing version upgrade procedure.

Do not perform publication operations as part of prepare mode.

### 1. Establish preparation scope and authorization

Determine:

- Intended release version.
- Target repository.
- Current repository state.
- Applicable release preparation requirements.
- Authorized local changes.
- Whether creation of the release metadata commit is authorized.

Verify the intended version before changing release files.

Do not invent a release version or silently select a different
version.

Respect the repository's release-specific branch and administrator
requirements.

The release metadata procedure is distinct from ordinary
implementation work.

Do not use release preparation as authorization to make unrelated
implementation changes directly on `main`.

### 2. Verify preparation prerequisites

Follow the prerequisite and repository synchronization steps
defined by the version upgrade conventions.

Before editing release files, run from the repository root:

    bash scripts/check_release_readiness.sh

Verify that the command actually succeeds.

The readiness check requires the appropriate branch, a clean
working tree, authenticated GitHub CLI access, repository
administrator permission, and consistent existing version
metadata.

Do not bypass a failed readiness check.

Do not modify, discard, stash, or overwrite unrelated changes
merely to satisfy the clean-working-tree requirement.

Do not change authentication, repository permissions, or
repository configuration without applicable authorization.

If a prerequisite cannot be satisfied, stop the affected
preparation operation and report the blocker.

A non-mutating preliminary audit may still be performed when
appropriate.

### 3. Prepare release metadata

Update the version using the dedicated version update script:

    bash scripts/update_version_in_files.sh X.Y.Z

Replace `X.Y.Z` with the established release version.

Verify the updated version files and README badge.

Finalize the changelog according to the release notes guide.

Ensure that the changelog accurately describes implemented
changes, compatibility implications, known limitations, and
applicable user-facing information.

Do not introduce unsupported functionality claims or unverified
release claims.

Inspect the complete release metadata diff.

Do not include unrelated changes in the release metadata update.

### 4. Perform required validation

Run the validation required by the version upgrade conventions,
release audit standard, and applicable project standards.

Use the actual final prepared metadata and implementation state
for validation.

Record executed commands, results, environment information,
unavailable checks, and outstanding blockers.

Perform the required autonomous local self-review using the
[code-review skill](../code-review/SKILL.md).

If subsequent changes invalidate earlier validation evidence,
rerun the affected checks.

Do not present earlier successful validation as current when
relevant changes have invalidated it.

### 5. Establish the release commit

When creation of the release metadata commit is authorized,
follow the governing release procedure.

Inspect the exact staged release metadata diff before committing.

Use the release metadata commit message format defined by the
version upgrade conventions.

Record the resulting release commit SHA.

Do not include unrelated working tree or staged changes.

If commit creation is not authorized, report the prepared state
and the remaining commit operation.

Do not represent uncommitted metadata as the final formal release
candidate.

### 6. Audit the prepared candidate

After the release metadata commit has been established, perform
the formal release audit when its prerequisites are satisfied.

Use audit mode and the governing release audit standard.

Report all remaining blocking findings, required checks, and
administrator decision status.

If a blocker requires ordinary implementation changes, follow
the normal branch and pull request workflow.

Do not make unrelated implementation corrections directly on
`main` as part of release preparation.

Reassess the candidate after any subsequent change.

### 7. Complete preparation reporting

Report:

- Intended release version.
- Modified release files.
- Release metadata commit status and SHA, when available.
- Validation results.
- Self-review outcome.
- Formal audit status.
- Technical readiness.
- Administrator decision status.
- Remaining prerequisites and blockers.

Do not create release tags, push branches or tags, publish
releases, or synchronize remote branches in prepare mode.

Successful preparation does not establish publication
authorization.

## Publish mode

Use publish mode only when the user explicitly requests the
applicable release publication operations.

Follow the governing version upgrade conventions and release
audit standard.

### 1. Verify publication authorization

Identify the exact release version, repository, candidate commit,
and requested publication operations.

Verify that:

- The intended release candidate is established on `main`.
- The applicable repository state requirements are satisfied.
- The release metadata matches the intended version.
- The mandatory formal release audit applies to the exact candidate.
- All release-blocking conditions have been resolved.
- Required validation evidence remains applicable.
- An authorized administrator has recorded acceptance of the
  exact candidate.
- The applicable publication operations are authorized.

Verify repository administrator permission using the documented
mechanism.

Administrator permission is a capability requirement, not a
substitute for explicit authorization.

Do not infer authorization for additional repository operations
from authorization to perform one publication operation.

### 2. Reconcile candidate and audit evidence

Immediately before creating the release tag or performing a
publication operation, verify that the candidate remains the
commit accepted by the formal audit.

Compare the intended version, commit SHA, release metadata, and
recorded administrator decision.

If the candidate has changed:

- Stop the affected publication operation.
- Identify the changes.
- Reassess the candidate according to the release audit standard.
- Refresh affected validation evidence.
- Update the audit report.
- Obtain the required administrator decision for the updated
  candidate.

Do not reuse acceptance of an earlier candidate as acceptance of
a changed candidate.

### 3. Verify existing release state

Inspect relevant local and remote tags, branch state, and
GitHub release state before creating new release objects.

Determine whether the intended version or tag already exists.

If an existing tag or release is found, verify its relationship
to the accepted candidate.

Do not overwrite, delete, move, or recreate existing release
objects merely to continue publication.

When existing state conflicts with the requested operation,
stop and report the discrepancy.

Follow the documented recovery procedure only when separately
authorized.

### 4. Execute the authorized release procedure

Follow the operation order and commands defined by the version
upgrade conventions.

Perform only the publication operations covered by the user's
authorization.

These operations may include:

- Creating the annotated release tag.
- Pushing the release branch.
- Pushing the release tag.
- Publishing the GitHub release.
- Synchronizing `develop` with `main`.
- Pushing the synchronized integration branch.

Before each state-changing operation, verify its target and
applicable authorization.

Do not silently substitute another branch, repository, commit,
tag, or release version.

Do not treat synchronization of `develop` as implicitly
authorized when it requires a merge or push outside the
established authorization scope.

If a required operation is not authorized, stop before
performing it and report the remaining release steps.

### 5. Verify publication

Perform the documented post-release verification.

Verify the actual release version, tag, associated candidate
commit, and GitHub release state.

Verify the required branch synchronization state when the
synchronization operations were authorized and performed.

Inspect relevant publication workflow results and published
artifacts where applicable and available.

Distinguish:

- Local tag creation.
- Remote tag publication.
- GitHub release publication.
- Artifact publication.
- Integration branch synchronization.
- Post-release verification.

Do not present completion of one stage as evidence that all
publication stages succeeded.

Record unavailable or pending external verification explicitly.

### 6. Report publication outcome

Report:

- Release version.
- Accepted candidate commit SHA.
- Administrator decision reference.
- Authorized publication operations performed.
- Actual operation results.
- Tag and release identifiers.
- Verified release URL, when available.
- Post-release verification results.
- Branch synchronization status.
- Remaining operations, failures, and limitations.

Do not claim successful publication without evidence of the
actual published release state.

## Failure and recovery

When an operation fails:

- Identify the failed operation and its actual result.
- Determine which earlier operations completed successfully.
- Inspect the resulting local and remote repository state.
- Identify partially completed release operations.
- Preserve evidence required to diagnose the failure.
- Report remaining blockers and recovery requirements.

Do not assume that a failed command left repository state
unchanged.

Do not repeat state-changing operations without determining
their effect on existing state.

Follow the recovery procedure defined by the governing version
upgrade conventions.

Recovery operations require applicable explicit authorization.

Do not delete or move tags, delete releases, revert commits,
force-push branches, or modify published artifacts merely to
recover automatically from a failed release operation.

Preserve unrelated repository changes and published release
history.

## Relationship to other skills

Use complementary skills according to their responsibilities:

- `release-review-panel`: coordinates optional role-specific
  review evidence.
- `code-review`: evaluates implementation changes and performs
  mandatory autonomous self-review.
- `task-orchestration`: coordinates substantial authorized
  preparation and validation workstreams.
- `conventions-audit`: evaluates the consistency and executability
  of project release requirements.
- `documentation-authoring`: applies documentation requirements
  to release-related documentation changes.

Do not substitute any individual skill or positive panel verdict
for the mandatory formal release audit.

Do not delegate administrator acceptance or publication
authorization to another agent.

## Authorization boundaries

Audit mode permits evidence collection, validation, temporary
resources, and report preparation without modifying the reviewed
candidate or remote repository state.

Prepare mode permits only explicitly authorized preparation
changes and applicable local repository operations.

Publish mode permits only explicitly authorized release
operations after all governing release prerequisites have been
satisfied.

An authorization granted for one mode does not automatically
authorize another mode.

Do not weaken release requirements, bypass mandatory checks,
or misrepresent unavailable verification to complete a release.

The agent reports evidence, readiness, blockers, and limitations.

Final release acceptance remains the responsibility of an
authorized repository administrator.