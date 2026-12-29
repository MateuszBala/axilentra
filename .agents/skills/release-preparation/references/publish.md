# Publish mode

Use only when the user explicitly asks for publication. The rules in
[SKILL.md](../SKILL.md) apply. Follow the order and commands in the
[version upgrade conventions](../../../../docs/VERSION_UPGRADE_CONVENTIONS.md).

1. **Check the prerequisites:** the candidate is on `main`, its metadata matches the
   version, the formal audit covers this exact SHA with no open blockers, an
   administrator recorded acceptance of it, and you have admin permission.
2. **List the authorized operations:** tag, push `main`, push the tag, publish the
   GitHub release, synchronize `develop`. Authorization for one does not cover the
   others.
3. **Immediately before tagging, compare** the candidate SHA with the accepted one.
   If it changed, stop: reassess, update the audit, and obtain a new decision.
4. **Check existing state:** local and remote tags, branches, and releases. If the
   version already exists or conflicts, stop and report. Do not overwrite, move, or
   recreate it.
5. **Perform only the authorized operations,** in the documented order. Verify the
   target before each one. Stop at the first one that is not authorized and report
   the remaining steps.
6. **Verify the result** with the documented post-release checks: the remote tag and
   its commit, the GitHub release, the publication workflow and artifacts, and
   branch synchronization. Success at one stage does not imply success at the next.
7. **Report** the version, SHA, decision reference, operations and results, release
   URL, and anything pending or failed. Do not claim publication without evidence of
   the published state.
