# Version Upgrade Conventions

This document defines the mandatory procedure for publishing a new package version.

## Table Of Contents

- [Critical Rule](#critical-rule)
- [Prerequisites](#prerequisites)
- [Release Variables](#release-variables)
- [Release Procedure](#release-procedure)
  - [1. Synchronize local `main`](#1-synchronize-local-main)
  - [2. Update the package version and README badge](#2-update-the-package-version-and-readme-badge)
  - [3. Run validation (mandatory)](#3-run-validation-mandatory)
  - [4. Commit release metadata](#4-commit-release-metadata)
  - [5. Audit the release candidate (mandatory)](#5-audit-the-release-candidate-mandatory)
  - [6. Create release tag](#6-create-release-tag)
  - [7. Push `main` and tag](#7-push-main-and-tag)
  - [8. Publish GitHub Release via `gh`](#8-publish-github-release-via-gh)
  - [9. Synchronize `develop` with `main`](#9-synchronize-develop-with-main)
- [Post-Release Verification](#post-release-verification)
- [Recovery Notes](#recovery-notes)

## Critical Rule

Version publication is allowed only:

- on branch `main`
- by a repository admin

Any release executed outside this rule is invalid and must be reverted.

## Prerequisites

Required tools and access:

- `git`
- `python3`
- `gh` (GitHub CLI) authenticated for the target repository
- admin permission on the repository

Verify access and repository state:

```bash
bash scripts/check_release_readiness.sh
```

Expected conditions before release:

- working tree is clean
- current branch is `main`
- `viewerPermission` is `ADMIN`
- versions in `pyproject.toml`, `src/axilentra/__init__.py`, and the README badge match

Run this check before changing release files; it requires a clean working
tree and does not modify files, create tags, or publish a release.

For the first release, there may be no previous release tag. Use an explicit
initial baseline in the release audit rather than requiring or creating a
previous release tag.

## Release Variables

Set release variables once at the beginning:

```bash
export VERSION="X.Y.Z"
export TAG="v${VERSION}"
```

Optional semantic version guard:

```bash
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || {
  echo "VERSION must match X.Y.Z" >&2
  exit 1
}
```

## Release Procedure

### 1. Synchronize local `main`

```bash
git checkout main
git pull --ff-only origin main
```

### 2. Update the package version and README badge

Run the dedicated version-update script:

```bash
bash scripts/update_version_in_files.sh "$VERSION"
```

The script updates `pyproject.toml`, `src/axilentra/__init__.py`, and the
README version badge. Verify the changes:

```bash
grep -nE '^version[[:space:]]*=[[:space:]]*"' pyproject.toml
grep -nE '^__version__[[:space:]]*=[[:space:]]*"' src/axilentra/__init__.py
grep -n 'badge/version-' README.md
git diff -- pyproject.toml src/axilentra/__init__.py README.md
```

### 3. Run validation (mandatory)

Before validation, finalize the `CHANGELOG.md` entry for the release and add a
fresh `[Unreleased]` section. Follow the [release notes guide](RELEASE_NOTES.md).

Record the release in the project plans at the same time. The release commit must
describe the state that its tag publishes, so that no follow-up change is needed on
`develop`:

- **[ROADMAP.md](ROADMAP.md):** change the header of the version and its entry in the
  table of contents to `X.Y.Z (released, YYYY-MM-DD)`, with the changelog date.
  Update links to the old header. Mark the completed items, and link the pull
  requests, the GitHub release, and the PyPI page. Add a short section for a patch
  release that has none.
- **[MILESTONES.md](MILESTONES.md):** update the table, status, evidence, and
  checklist of every milestone that targets this version. Complete a milestone only
  if all its criteria are met; otherwise use `in progress` and state what is missing.

Some of these statements become true only with the audit decision and the
publication: the audit criterion, the release status, and the links. Mark them now,
because the tag is created only after the audit is accepted. Do not mark any other
criterion that is not met yet; it blocks the release. Do not write the SHA of the
release commit into these files, because a commit cannot contain its own SHA; the tag
identifies it. If the audit is not accepted or the release date changes, correct the
files and audit the new candidate before tagging.

`make check` compares both files with the package version and the changelog.

```bash
make check
make test-release
make docs-check
make test-minimum
make test-pymc PYMC_TEST_OPTIONS=
make test-pymc-minimum PYMC_TEST_OPTIONS=
make check-distribution ARTIFACT=wheel
make check-distribution ARTIFACT=sdist
```

Rerun the notebooks whose compatible version is the new release, so that their
stored output shows the new version. Follow the
[tutorial conventions](TUTORIALS_CONVENTIONS.md), run
`make -C tutorials/notebooks verify`, and commit the notebooks separately from
the version files.

The release-procedure tests run only when explicitly selected. They simulate
first and subsequent releases in temporary repositories; they do not tag or
publish the actual repository and do not replace the required release audit.

### 4. Commit release metadata

Stage all three version files together with the changelog, the roadmap, and the
milestones, and inspect the staged changes. Add other files whose links to the
roadmap header changed:

```bash
git add pyproject.toml src/axilentra/__init__.py README.md CHANGELOG.md \
  docs/ROADMAP.md docs/MILESTONES.md
git diff --cached
```

Once the staged changes are correct, commit them using the fixed message format:

```bash
git commit -m "chore: ${TAG}"
```

Example:

- `chore: v1.4.0`

### 5. Audit the release candidate (mandatory)

Complete the [release audit](RELEASE_AUDIT_STANDARD.md) for the exact release
commit, including its required checks and the administrator's recorded
decision. A catalog audit or an earlier CI run alone is insufficient. Resolve
blockers before proceeding; if the candidate changes, reassess it under the
audit standard. Do not tag or publish without an accepted audit.

### 6. Create release tag

```bash
git tag -a "$TAG" -m "Release ${TAG}"
```

### 7. Push `main` and tag

```bash
git push origin main
git push origin "$TAG"
```

### 8. Publish GitHub Release via `gh`

```bash
gh release create "$TAG" \
  --verify-tag \
  --target main \
  --title "$TAG" \
  --generate-notes
```

### 9. Synchronize `develop` with `main`

```bash
git checkout develop
git pull --ff-only origin develop
git merge --no-ff main -m "chore: sync develop with main after ${TAG}"
git push origin develop
```

This merge also brings the updated roadmap and milestones to `develop`. Do not
prepare a separate change to record the release.

## Post-Release Verification

```bash
gh release view "$TAG"
git checkout main
git pull --ff-only origin main
git tag --list "$TAG"
```

## Recovery Notes

If a tag was created by mistake and release was not finalized yet:

```bash
git tag -d "$TAG"
git push --delete origin "$TAG"
```

If the release commit was pushed and must be reverted, use a regular revert commit (never force-push `main`):

```bash
git revert HEAD
git push origin main
```
