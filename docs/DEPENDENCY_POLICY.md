# Dependency Policy

## Table Of Contents

- [Choosing a dependency](#choosing-a-dependency)
- [Declaring dependencies](#declaring-dependencies)
- [Version bounds and review](#version-bounds-and-review)

## Choosing a dependency

NumPy is the only required runtime dependency; see
[ADR-0004](adr/0004-require-numpy.md). Code may import it directly and does not
need to work without it. Before adding another dependency, explain what it
enables, whether an existing dependency can do the job, and how the addition
affects installation, maintenance, and reproducibility. For a numerical
adapter, evaluate the match between the upstream operation and Axilentra's
intended contract, including parameter defaults, edge cases, and numerical
accuracy. Prefer a maintained, tested upstream implementation over duplicating
an algorithm when it meets that contract.

Review the upstream release cadence, supported Python versions and platforms,
security maintenance, installation footprint, and transitive dependencies.
Check license compatibility with the way Axilentra will use or distribute
the dependency, including any required notices. An optional dependency is
not an exception to license review.

## Declaring dependencies

| Dependency type | Where to declare it |
| --- | --- |
| Needed for the base runtime | `[project].dependencies` in `pyproject.toml`. |
| Needed only for an optional backend, feature, or distributed documentation build | A named extra in `[project.optional-dependencies]`. |
| Used only by contributors for development or tests | The appropriate group in `[dependency-groups]`. |
| Required by the package build backend | `[build-system].requires`. |

Keep feature-specific dependencies other than NumPy optional. Test that the base package
imports without extras, that a feature works with its extra installed, and
that using the feature without its extra gives an actionable error. Do not
silently swap to a different algorithm because a dependency is missing.

## Version bounds and review

- Set the minimum to the oldest version verified to provide the required
  behavior, not just a version that installs. For core scientific dependencies,
  consult the [support policy](SUPPORT_POLICY.md).
- Add upper bounds or exclusions only for known incompatibilities, with a
  reference to the reason and a plan to revisit them. Keep exact pins for
  reproducible test or benchmark environments rather than library requirements
  unless the package genuinely requires one version.
- Test the supported minimum and a current compatible version when adding or
  changing a runtime dependency. Document any differences that affect
  numerical results, and record support changes in the changelog.
