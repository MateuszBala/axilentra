# Audit mode

Read-only for the candidate and the remote repository. The rules in
[SKILL.md](../SKILL.md) apply.

1. **Choose the type.**
   - `formal`: the mandatory audit of the exact release commit on `main`, meeting
     every requirement of the
     [release audit standard](../../../../docs/RELEASE_AUDIT_STANDARD.md).
   - `preliminary`: anything earlier, on any branch. It never replaces the formal
     audit. Use it when called by the release review panel, unless the scope is an
     established formal candidate.
2. **Record the candidate:** version, ref, SHA, baseline, and applicable roadmap and
   milestone criteria. Check and build from a clean checkout of that SHA.
3. **Inspect the metadata:** `pyproject.toml`, `src/axilentra/__init__.py`, the
   README badge, `CHANGELOG.md`, `docs/ROADMAP.md`, and `docs/MILESTONES.md`. In a preliminary audit, a version that has not
   been updated yet is pending work, not a defect.
4. **Assess operational readiness** from the requirements in
   `scripts/check_release_readiness.sh`. Run the script only where its prerequisites
   can be met. Do not switch branches or change authentication to make it pass.
   Missing publication rights are not a defect of the candidate, and a pass is
   neither the audit nor authorization.
5. **Audit every area** in the standard, using the specialized review skills where
   useful. For a preliminary audit, perform the applicable checks and list what the
   formal audit still needs. Check which commit each CI run tested. Panel reports
   are supporting evidence; when the panel called this mode, do not start the panel
   again.
6. **Write the report** in the location and form the standard requires, with:
   - **Completeness:** `complete` or `incomplete`.
   - **Technical readiness:** `blocked` when any release-blocking condition exists,
     including a missing required check; otherwise `incomplete` when other
     verification is missing; otherwise `not blocked`.
   - **Administrator decision** (formal only): `accepted`, `blocked`, or `pending`,
     with identity, date, and SHA. Use `pending` unless a recorded decision for this
     exact SHA can be verified.

A `not blocked` preliminary audit does not establish release readiness.
