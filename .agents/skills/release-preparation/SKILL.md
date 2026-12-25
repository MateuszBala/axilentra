---
name: release-preparation
description: 'Use when preparing, validating, or publishing an Axilentra version, release tag, or GitHub release.'
---

# Prepare a release

Release actions are restricted to `main` and repository administrators.

## Procedure

1. Read the [version upgrade conventions](../../../docs/VERSION_UPGRADE_CONVENTIONS.md)
   and the [release notes guide](../../../docs/RELEASE_NOTES.md).
2. Before editing release files, run
   `bash scripts/check_release_readiness.sh` from the repository root.
   It requires a clean worktree, `main`, authenticated `gh`, admin permission,
   and matching package versions.
3. Update versions with `bash scripts/update_version_in_files.sh X.Y.Z`,
   finalize the changelog, and review the exact diff.
4. Run the required validation and follow the documented commit, tag, push,
   and publication procedure.

Do not create tags, push branches, publish releases, or recover/delete remote
tags unless the user explicitly requests the action and the authorization
requirements are met. The readiness script does not publish anything.
