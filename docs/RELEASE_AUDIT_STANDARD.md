# Release Audit Standard

Every Axilentra release requires a documented audit before its tag is
created or published. This standard applies to people and coding assistants.
The [version upgrade procedure](VERSION_UPGRADE_CONVENTIONS.md) controls
release authorization and publication; this audit supplements, rather than
replaces, its checks and the roadmap's release-specific acceptance criteria.

## Table Of Contents

- [Audit target and timing](#audit-target-and-timing)
- [Audit procedure](#audit-procedure)
- [Required review areas](#required-review-areas)
- [Findings and release decision](#findings-and-release-decision)
- [Report and evidence](#report-and-evidence)
- [Coding assistants](#coding-assistants)

## Audit target and timing

Audit the exact release-candidate commit on `main`, after the release
metadata and changelog are committed and before creating the tag. Record its
full commit ID, intended version, date, and comparison baseline: the previous
release tag, or an explicit initial baseline if there is no previous release.
Use a clean checkout of the candidate for checks and builds, with output kept
separate from the source. Review the changes since the baseline and assess the
current state of every required area below. A previous catalog audit or PR
review is useful evidence, but is not a substitute for this release audit.

If the candidate changes after the audit, assess the new commit and changes,
rerun affected checks, and update the report and decision before tagging.
Repeat the full review when the changes or evidence make the earlier review
inadequate. Do not treat checks on a different commit as checks on the final
candidate; explain what each result actually covers.

## Audit procedure

1. Establish the release scope, target commit, baseline, published support
   commitments and applicable roadmap and milestone criteria. Identify
   unresolved issues and changes to prior release decisions.
2. Review each area below against the actual candidate, project standards,
   relevant source, tests, documentation and existing evidence. For each
   area, record **verified**, **not applicable** with a reason, or
   **unverified** with the missing evidence and risk. Do not infer implemented
   functionality from a roadmap or catalog entry.
3. Run the required checks and examine their results. Record exact commands,
   environment, exit status, relevant versions and commit IDs. Check CI
   results for the commits actually tested; distinguish earlier integration
   CI from checks on an unpushed release-candidate commit. Report failing,
   skipped, unavailable and unrun checks explicitly.
4. Record findings with evidence, impact, disposition and follow-up. Fix
   release blockers and verify the fixes; evaluate any remaining risks under
   the decision rules below. Changes to the candidate require reassessment.
   Make ordinary code changes through the normal branch and PR workflow,
   not directly on `main`.
5. Have an authorized repository administrator review the evidence and
   record the release decision before the tag is created. If the audit is
   incomplete or the decision is not recorded, do not release.

## Required review areas

- **Release scope and readiness:** Compare the candidate with the roadmap,
  milestones, changelog and previous release. Verify the applicable Definition
  of Done, intended changes, known limitations, open issues and version
  compatibility claims. Verify that the roadmap and milestones in the candidate
  record this release as the [version upgrade procedure](VERSION_UPGRADE_CONVENTIONS.md#3-run-validation-mandatory)
  requires; missing or incorrect records are a blocker. Name every milestone
  criterion that targets this version and is not met. Distinguish implemented features from plans and
  catalog dispositions.
- **Code and contracts:** Review changed code and affected call paths,
  public APIs, errors, compatibility, registry and backend behavior as
  applicable. Check numerical methods and vectorization against their
  standards, independent references and declared contracts where relevant.
- **Tests and CI:** Run `make check` and `make test-release` on the candidate
  and examine relevant CI results. Verify that contract, regression and
  supported-environment tests cover the release scope. A CI run for an earlier
  commit is not a CI run for the candidate; record coverage and gaps accurately.
- **Documentation and examples:** Run `make docs-check`. Check API reference,
  changelog, support policy, installation guidance and limitations against
  the candidate. Verify changed or affected tutorials as required by project
  conventions and report their results separately.
- **Build and installation:** Build the wheel and source distribution from
  the candidate and test installation and import in clean environments
  appropriate to the published support matrix. Check version metadata and
  package contents. Do not assume these local artifacts are identical to the
  separately rebuilt publication artifacts, or claim every supported platform
  was tested from one environment.
- **Dependencies and security:** Review applicable runtime, optional, build
  and development dependencies, including supported versions, license
  compatibility and known security concerns, in proportion to their role.
  Review release-relevant security risks and handling of sensitive data.
  Follow the [dependency policy](DEPENDENCY_POLICY.md) and
  [security policy](https://github.com/MateuszBala/axilentra/blob/main/SECURITY.md);
  use private reporting for vulnerability details. Do not imply that a
  dependency check proves the absence of flaws.
- **Performance and resources:** Review relevant scaling, memory and
  compatibility risks. When the [benchmarking conventions](BENCHMARKING_CONVENTIONS.md)
  require measurements, assess reproducible results and a comparable baseline
  where one exists. A timing heuristic alone does not establish a performance
  claim.

An area can be not applicable only with a specific explanation. Where a check
is required by another standard or by the release scope, an inability to run
it is not a pass and blocks the release until the requirement is met.

## Findings and release decision

For each finding record an identifier, affected area and version or commit,
description, evidence or reproduction, impact, severity, disposition, and
follow-up owner or reference. Use at least these release dispositions:

- **Blocker:** A failed or missing required check, an unmet release criterion,
  or a confirmed issue that makes release unsafe or violates its contract.
  Resolve it and verify the fix before release.
- **Non-blocking:** A limitation or issue that does not violate a required
  release criterion. Record its impact, rationale, mitigation or follow-up,
  and any necessary user-facing disclosure.

An authorized administrator records either **accepted** or **blocked** for
the exact candidate. Acceptance requires no unresolved blockers, completion of
required checks, and explicit acceptance of remaining non-blocking risks. A
missing requirement cannot be relabeled non-blocking merely to release.
Where a security finding needs confidentiality, record its disposition through
the private channel without publishing sensitive details.

## Report and evidence

Keep the audit report and supporting local files outside Git under
`.tmp/audit/<version>/`, consistent with the existing audit storage
convention. Retain the report for the release operator to review. Preserve
accepted project decisions, non-sensitive limitations and necessary
follow-ups in appropriate tracked project documents or issue/PR records;
the audit report itself is not a substitute for those decisions.

The report must contain:

1. Version, candidate commit, baseline, date, participants and their roles.
2. Scope and a result for each required area, including reasons for
   non-applicability and explicit gaps.
3. Commands and results, tool and backend versions, environments, CI links or
   references, tested commits, and relevant numerical or benchmark evidence.
4. Findings and dispositions, verification of fixes, accepted residual
   risks, follow-up references, and any sensitive matter tracked privately.
5. The administrator's decision, identity, date and the exact commit
   accepted or blocked. Include reassessment after candidate changes.

Do not put credentials, unnecessary personal data or vulnerability details
into reports, public issues, PRs or release notes. `.tmp/` is Git-ignored, not
necessarily private or access-controlled; use the security policy's private
channel for sensitive information.

## Coding assistants

An assistant may collect evidence and draft the report, but must inspect the
candidate, run applicable checks it is authorized to run, and distinguish
observed facts from assumptions. It must not invent results, claim an
independent review that did not occur, mark skipped work as passed, or
disclose sensitive information. Report blockers and unresolved gaps to the
user. An assistant cannot accept the audit or authorize a release in place of
the administrator.

The optional
[release review panel](https://github.com/MateuszBala/axilentra/blob/main/.agents/skills/release-review-panel/SKILL.md)
can provide role-specific evidence for the audit. It does not replace any
required audit area, check, or administrator decision.
