---
name: release-preparation
description: 'Use when auditing an Axilentra release candidate, preparing release metadata, validating a release, or publishing a version, release tag, or GitHub release. Select the appropriate execution mode and preserve release authorization boundaries.'
---

# Prepare, audit, or publish a release

First read the governing documents. They define the requirements and commands; this
skill creates no exceptions to them.

- [Version upgrade conventions](../../../docs/VERSION_UPGRADE_CONVENTIONS.md)
- [Release audit standard](../../../docs/RELEASE_AUDIT_STANDARD.md)
- [Release notes guide](../../../docs/RELEASE_NOTES.md)

## Select the mode

| Mode | When the user asks to | Allows | Procedure |
| --- | --- | --- | --- |
| `audit` | Review, assess, or verify readiness | Reading, checks, scratch resources, a report | [references/audit.md](references/audit.md) |
| `prepare` | Prepare a release | Release metadata changes; a commit only if authorized | [references/prepare.md](references/prepare.md) |
| `publish` | Publish, tag, or release | Only the publication operations the user authorized | [references/publish.md](references/publish.md) |

Read only the procedure for the selected mode. Do not move to another mode without
a request. Asking to prepare does not authorize publishing, and asking to publish
does not waive preparation, the audit, or administrator acceptance. If
authorization for a state change is unclear, report the step instead of doing it.

## Rules for every mode

- Resolve the candidate and the baseline (the previous release tag) to SHAs. For a
  first release, use an explicit initial baseline; do not create a tag for it.
- Never substitute another candidate. Evidence from another commit is not evidence
  for this one, and any change to the candidate requires reassessment.
- A missing check that the audit standard requires is a blocker, whatever the reason
  it is missing. Do not downgrade it.
- Only an authorized repository administrator accepts a release. Do not infer
  acceptance from passing checks, a panel verdict, silence, or admin credentials.
- Having permission to perform an operation is not authorization to perform it.
- Preserve unrelated changes. Do not make ordinary code changes directly on `main`;
  use the normal branch and PR workflow.
- Keep credentials and vulnerability details out of reports.

## When something fails

Stop and establish what already succeeded locally and remotely; a failed command
may have changed state. Do not repeat a state-changing command blindly. Follow the
recovery notes in the version upgrade conventions, and only with explicit
authorization. Never move or delete tags, delete releases, revert, or force-push to
recover automatically.
