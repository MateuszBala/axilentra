# Prepare mode

Use only when the user explicitly asks to prepare a release. The rules in
[SKILL.md](../SKILL.md) apply. Follow the
[version upgrade conventions](../../../../docs/VERSION_UPGRADE_CONVENTIONS.md) for
the exact steps.

1. Confirm the version, the repository, and whether the release commit is
   authorized. Do not choose a version yourself.
2. Synchronize as documented, then run
   `bash scripts/check_release_readiness.sh` from the repository root before editing
   anything. If it fails, stop and report the reason. Do not stash or discard
   changes, or alter authentication or permissions, to make it pass.
3. Run `bash scripts/update_version_in_files.sh X.Y.Z` and check the version files
   and the README badge. Finalize the changelog using the release notes guide, with
   only implemented and verified changes. In the same commit, record the release in
   `docs/ROADMAP.md` and `docs/MILESTONES.md` as the conventions require; do not
   leave this for `develop`. Tell the user about every milestone criterion that is
   not met. Review the exact diff.
4. Run the validation required by the conventions and standards on the final state,
   then the self-review in the [code-review skill](../../code-review/SKILL.md).
   Rerun checks affected by later changes.
5. If authorized, inspect the staged diff and create the release commit with the
   documented message format. Record its SHA. Without authorization, report the
   prepared state; uncommitted metadata is not a formal candidate.
6. Perform the formal audit of that commit in [audit mode](audit.md).
7. Report the version, changed files, commit, checks, audit result, administrator
   decision, and remaining steps.

Do not tag, push, publish, or synchronize branches in this mode.
