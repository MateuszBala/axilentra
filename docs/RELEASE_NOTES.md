# Release Notes

The [changelog](https://github.com/MateuszBala/axilentra/blob/main/CHANGELOG.md)
records user-facing changes. This page explains how to write and maintain its
entries.

## How to add notes for a new version

### Rules

1. **Newest version goes first**, immediately below `[Unreleased]`.
2. **Version numbers follow [Semantic Versioning](https://semver.org/)**: `MAJOR.MINOR.PATCH`.
   - `MAJOR`: backward-incompatible changes,
   - `MINOR`: backward-compatible new features,
   - `PATCH`: backward-compatible bug fixes.
   - For `0.y.z` versions, the API is considered unstable and may change in any release.
3. **Dates use the ISO 8601 format**: `YYYY-MM-DD`.
4. **Record upcoming changes as you go** in the `[Unreleased]` section. When releasing, replace its heading with the version number and date, then add a new, empty `[Unreleased]` section above it.
5. **Write from the package user's perspective**: describe what changed and how it affects them, rather than copying the commit history.
6. **One bullet point per change.** Format function, class and parameter names as `code`. Where possible, add the issue or PR number, e.g. `(#12)`.
7. **Omit empty categories.**
8. **Always mark incompatible changes** as **BREAKING** and explain how to update existing code.
9. **The version number must match** the one in `pyproject.toml` (or wherever you define it) and the Git tag, e.g. `v1.2.0`.

See the [API stability policy](API_STABILITY_POLICY.md) for deprecation and
compatibility requirements.

### Change categories

| Category | What it covers |
|---|---|
| `Added` | new features |
| `Changed` | changes in existing behavior |
| `Deprecated` | features that will be removed in the future |
| `Removed` | features removed in this version |
| `Fixed` | bug fixes |
| `Security` | security-related fixes |

### Template (copy and fill in)

```markdown
## [X.Y.Z] - YYYY-MM-DD

A short, 1-2 sentence summary of the release.

### Added
- Added `function_name()`, which allows you to ... (#number)

### Changed
- **BREAKING:** `function_name()` now accepts ... instead of ...
  Migration: replace `old_call()` with `new_call()`.

### Deprecated
- `old_function()` will be removed in version X.0.0. Use `new_function()` instead.

### Removed
- Removed ...

### Fixed
- Fixed a bug where ... (#number)

### Security
- Updated `dependency_name` to version ... because of ...
```
