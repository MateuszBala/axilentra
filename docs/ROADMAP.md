# Axilentra — Roadmap

Small, independently testable releases. Versions marked `planned` are proposals; their completion dates remain `—` until actual release. Dates should use YYYY-MM-DD. Versions are sequential delivery targets, not a calendar promise.

Status vocabulary: `planned`, `in progress`, `blocked`, `released`. The version header records actual completion date only. The release commit updates this file, as the [version upgrade procedure](VERSION_UPGRADE_CONVENTIONS.md#3-run-validation-mandatory) requires. Patch releases may be inserted for fixes; do not silently change catalog IDs.

See `IMPLEMENTATION_PROGRESS.md` for ID-level scope and `MILESTONES.md`. A disposition is not an implemented method; deferrals require a recorded reason and follow-up.

## Table Of Contents

- [Common Definition of Done](#common-definition-of-done)
- [0.1.0 (released, 2026-12-29)](#010-released-2026-12-29)
- [0.2.0 (released, 2026-12-29)](#020-released-2026-12-29)
- [0.2.1 (released, 2026-12-29)](#021-released-2026-12-29)
- [0.2.2 (released, 2026-12-29)](#022-released-2026-12-29)
- [0.3.0 (released, 2026-12-30)](#030-released-2026-12-30)
- [0.4.0 (released, 2026-12-31)](#040-released-2026-12-31)
- [0.5.0 (released, 2027-01-02)](#050-released-2027-01-02)
- [0.6.0 (planned, —)](#060-planned-)
- [0.7.0 (planned, —)](#070-planned-)
- [0.8.0 (planned, —)](#080-planned-)
- [0.9.0 (planned, —)](#090-planned-)
- [0.10.0 (planned, —)](#0100-planned-)
- [0.11.0 (planned, —)](#0110-planned-)
- [0.12.0 (planned, —)](#0120-planned-)
- [0.13.0 (planned, —)](#0130-planned-)
- [0.14.0 (planned, —)](#0140-planned-)
- [0.15.0 (planned, —)](#0150-planned-)
- [0.16.0 (planned, —)](#0160-planned-)
- [0.17.0 (planned, —)](#0170-planned-)
- [0.18.0 (planned, —)](#0180-planned-)
- [0.19.0 (planned, —)](#0190-planned-)
- [0.20.0 (planned, —)](#0200-planned-)
- [0.21.0 (planned, —)](#0210-planned-)
- [0.22.0 (planned, —)](#0220-planned-)
- [0.23.0 (planned, —)](#0230-planned-)
- [0.24.0 (planned, —)](#0240-planned-)
- [0.25.0 (planned, —)](#0250-planned-)
- [0.26.0 (planned, —)](#0260-planned-)
- [0.27.0 (planned, —)](#0270-planned-)
- [0.28.0 (planned, —)](#0280-planned-)
- [0.29.0 (planned, —)](#0290-planned-)
- [0.30.0 (planned, —)](#0300-planned-)
- [0.31.0 (planned, —)](#0310-planned-)
- [0.32.0 (planned, —)](#0320-planned-)
- [0.33.0 (planned, —)](#0330-planned-)
- [0.34.0 (planned, —)](#0340-planned-)
- [0.35.0 (planned, —)](#0350-planned-)
- [0.36.0 (planned, —)](#0360-planned-)
- [0.37.0 (planned, —)](#0370-planned-)
- [0.38.0 (planned, —)](#0380-planned-)
- [0.39.0 (planned, —)](#0390-planned-)
- [0.40.0 (planned, —)](#0400-planned-)
- [0.41.0 (planned, —)](#0410-planned-)
- [0.42.0 (planned, —)](#0420-planned-)
- [0.43.0 (planned, —)](#0430-planned-)
- [0.44.0 (planned, —)](#0440-planned-)
- [0.45.0 (planned, —)](#0450-planned-)
- [0.46.0 (planned, —)](#0460-planned-)
- [0.47.0 (planned, —)](#0470-planned-)
- [0.48.0 (planned, —)](#0480-planned-)
- [0.49.0 (planned, —)](#0490-planned-)
- [0.50.0 (planned, —)](#0500-planned-)
- [0.51.0 (planned, —)](#0510-planned-)
- [0.52.0 (planned, —)](#0520-planned-)
- [0.53.0 (planned, —)](#0530-planned-)
- [0.54.0 (planned, —)](#0540-planned-)
- [0.55.0 (planned, —)](#0550-planned-)
- [0.56.0 (planned, —)](#0560-planned-)
- [0.57.0 (planned, —)](#0570-planned-)
- [0.58.0 (planned, —)](#0580-planned-)
- [0.59.0 (planned, —)](#0590-planned-)
- [0.60.0 (planned, —)](#0600-planned-)
- [0.61.0 (planned, —)](#0610-planned-)
- [0.62.0 (planned, —)](#0620-planned-)
- [0.63.0 (planned, —)](#0630-planned-)
- [0.64.0 (planned, —)](#0640-planned-)
- [0.65.0 (planned, —)](#0650-planned-)
- [0.66.0 (planned, —)](#0660-planned-)
- [0.67.0 (planned, —)](#0670-planned-)
- [0.68.0 (planned, —)](#0680-planned-)
- [0.69.0 (planned, —)](#0690-planned-)
- [0.70.0 (planned, —)](#0700-planned-)
- [0.71.0 (planned, —)](#0710-planned-)
- [0.72.0 (planned, —)](#0720-planned-)
- [0.73.0 (planned, —)](#0730-planned-)
- [0.74.0 (planned, —)](#0740-planned-)
- [0.75.0 (planned, —)](#0750-planned-)
- [0.78.0 (planned, —)](#0780-planned-)
- [1.0.0 (planned, —)](#100-planned-)

## Common Definition of Done

For every release: scoped tests and CI pass, changelog and docs updated,
versioned artifacts build and install, known limitations documented, and the
[release audit](RELEASE_AUDIT_STANDARD.md) is completed and accepted before
tagging. For algorithm releases: verify numerical correctness against
independent references, handle invalid inputs, audit licenses and optional
dependencies, and record supported backends and complexity assumptions.
Benchmark claims require actual measurements.

## 0.1.0 (released, 2026-12-29)

**Scope:** Project foundation.

### TODO

- [x] Create src-layout package, pyproject.toml, license and contribution policy.
- [x] Set supported Python/platform matrix and CI; configure formatting, linting, typing and tests.
- [x] Complete public API conventions and assess error and result types for
      the currently delivered public API.
  - [x] Document the current public API and compatibility policy in the
        [API stability policy](API_STABILITY_POLICY.md).
  - [x] Record principles for function and class interfaces, errors, results
        and array contracts in the
        [API stability policy](API_STABILITY_POLICY.md#api-design-principles).
  - [x] Add and test experimental examples of public backend errors and an
        optimization result; these do not implement a backend or optimizer.
  - [x] Assess exception types for the currently delivered public API; no
        additional exception types are needed for its present behavior.
  - [x] Document missing exception contracts in the vectorization
        diagnostics, including invalid source markers, syntax and object arrays.
  - [x] Assess result types for the currently delivered public API; no
        additional result types are needed for its present behavior. Reassess
        exception and result needs if the release scope changes.
- [x] Implement a minimal explicit internal method registry with readable
      canonical identifiers, separate catalog ID associations and a short
      English `summary` for each method. Track planned, excluded and unresolved
      entries in the backlog, not the registry.
- [x] Define stability and change rules for canonical method identifiers in
      the [method identifier policy](METHOD_IDENTIFIER_POLICY.md).
- [x] Document the separate public API, registry and backend contract test
      scopes and the approach to shared backend test cases in the
      [testing conventions](TESTING_PYTHON_CONVENTIONS.md#contract-test-scopes).
- [x] Audit the 1,124 source IDs and record preliminary dispositions,
      relationships, rationale, and follow-up in the local 0.1.0 audit.
      Method-level verification remains due before each method release.

### DoD

- [x] Clean install and import in supported CI environments.
- [x] Registry model and validation tests pass, including duplicate
      identifiers, catalog ID associations and an empty registry; test
      fixtures are not exposed as product methods.
- [x] Contract tests pass for the currently delivered public API: package
      version, experimental errors, optimization result and vectorization
      diagnostics. Reassess and rerun them if the 0.1.0 API scope changes;
      no numerical methods or backends are delivered yet.
- [x] All source IDs are present in the backlog, with the eight original
      fragments and the additional unresolved entry tracked for catalog closure.
- [x] Define how the future registry records and validates accepted alias and
      variant relationships without treating audit dispositions as implementations,
      in the [registry relationship design](architecture/registry_relationships.md).
- [x] Publish a minimal release with changelog and reproducible build:
      [v0.1.0](https://github.com/MateuszBala/axilentra/releases/tag/v0.1.0) and
      [PyPI](https://pypi.org/project/axilentra/0.1.0/).
- [x] Common Definition of Done satisfied.

## 0.2.0 (released, 2026-12-29)

**Scope:** Backend and test infrastructure.

### TODO

- [x] Implement lazy optional dependencies, adapters, native backend protocol, explicit backend override.
- [x] Define and test concrete backend error behavior and any necessary public
      exception types, preserving recognized upstream error causes.
- [x] Add a documented public read-only interface for listing and looking up
      registered methods, with defined unknown-method behavior and stability
      guarantees; expose verified backend and dependency metadata.
- [x] Implement and test required canonical-name compatibility aliases in
      the public lookup interface, following the
      [method identifier policy](METHOD_IDENTIFIER_POLICY.md).
- [x] Add reference fixtures, deterministic seeds, numerical tolerances and benchmark harness.
- [x] Define capability metadata for time/memory complexity, streaming, devices and domains.
- [x] Deliver the arithmetic mean, [E0273](IMPLEMENTATION_PROGRESS.md#e0273), as the
      reference method. It moved here from 0.3.0 because this release needs a
      real method to validate the backend contract.

### Evidence

The scope was delivered in three pull requests. Each lists its checks and
passed CI on Python 3.12, 3.13, and 3.14:

- [#8](https://github.com/MateuszBala/axilentra/pull/8): method registry, public discovery, and aliases.
- [#9](https://github.com/MateuszBala/axilentra/pull/9): backend selection, capability checks, and errors.
- [#10](https://github.com/MateuszBala/axilentra/pull/10): arithmetic mean with its native and
  NumPy backends, reference tests, benchmarks, and installation checks.

The release audit was accepted for commit `8966203`. The release is published as
[v0.2.0](https://github.com/MateuszBala/axilentra/releases/tag/v0.2.0) and on
[PyPI](https://pypi.org/project/axilentra/0.2.0/).

### DoD

- [x] Missing extras produce actionable errors without breaking base import.
- [x] A real native reference implementation and adapter pass shared
      contract cases for their declared capabilities, with independent
      numerical reference tests and justified tolerances where applicable.
- [x] Unknown backends, unsupported capabilities and missing dependencies
      produce documented errors without silent fallback; default and explicit
      backend selection behave as specified.
- [x] Public registry discovery and lookup tests pass, including empty
      registries, unknown methods and access without optional dependencies.
- [x] CI verifies clean installation, no eager optional imports and reproducible fixtures.
- [x] Common Definition of Done satisfied.

## 0.2.1 (released, 2026-12-29)

**Scope:** Fixes for the arithmetic mean and completion of M01.

### TODO

- [x] Resolve the remaining findings of the 0.2.0 review and ship the `py.typed` marker:
      [#16](https://github.com/MateuszBala/axilentra/pull/16).
- [x] Report the status of all catalog entries in the [catalog status](CATALOG_STATUS.md):
      [#15](https://github.com/MateuszBala/axilentra/pull/15).
- [x] Update the roadmap and milestones in the release commit:
      [#17](https://github.com/MateuszBala/axilentra/pull/17).

The release is published as
[v0.2.1](https://github.com/MateuszBala/axilentra/releases/tag/v0.2.1) and on
[PyPI](https://pypi.org/project/axilentra/0.2.1/).

### DoD

- [x] Regression tests cover each corrected behavior of the arithmetic mean.
- [x] Common Definition of Done satisfied.

## 0.2.2 (released, 2026-12-29)

**Scope:** Corrections of the arithmetic mean, shared input tools, and NumPy as a
required dependency.

### TODO

- [x] Accept tables of numbers that pandas converts to object arrays, and test with real
      pandas objects: [#19](https://github.com/MateuszBala/axilentra/pull/19).
- [x] Build the documentation with a docutils version without known advisories:
      [#20](https://github.com/MateuszBala/axilentra/pull/20).
- [x] Reject times in lists with numbers:
      [#22](https://github.com/MateuszBala/axilentra/pull/22).
- [x] Share the input checks in `axilentra.array_tools`:
      [#23](https://github.com/MateuszBala/axilentra/pull/23).
- [x] Require NumPy, as [ADR-0004](adr/0004-require-numpy.md) records:
      [#24](https://github.com/MateuszBala/axilentra/pull/24).

The release is published as
[v0.2.2](https://github.com/MateuszBala/axilentra/releases/tag/v0.2.2) and on
[PyPI](https://pypi.org/project/axilentra/0.2.2/).

### DoD

- [x] Regression tests cover each corrected behavior of the arithmetic mean.
- [x] Every function of `axilentra.array_tools` is documented and tested.
- [x] Common Definition of Done satisfied.

## 0.3.0 (released, 2026-12-30)

**Scope:** axilentra.statistics — catalog and extensions — part 1.

### TODO

- [x] Audit and deliver the 24 assigned catalog entries: [C0126](IMPLEMENTATION_PROGRESS.md#c0126), [C0127](IMPLEMENTATION_PROGRESS.md#c0127), [C0172](IMPLEMENTATION_PROGRESS.md#c0172), [C0173](IMPLEMENTATION_PROGRESS.md#c0173), [C0174](IMPLEMENTATION_PROGRESS.md#c0174), [C0180](IMPLEMENTATION_PROGRESS.md#c0180), [C0191](IMPLEMENTATION_PROGRESS.md#c0191), [C0228](IMPLEMENTATION_PROGRESS.md#c0228), [C0243](IMPLEMENTATION_PROGRESS.md#c0243), [C0279](IMPLEMENTATION_PROGRESS.md#c0279), [C0292](IMPLEMENTATION_PROGRESS.md#c0292), [C0301](IMPLEMENTATION_PROGRESS.md#c0301), [C0303](IMPLEMENTATION_PROGRESS.md#c0303), [C0313](IMPLEMENTATION_PROGRESS.md#c0313), [C0319](IMPLEMENTATION_PROGRESS.md#c0319), [C0344](IMPLEMENTATION_PROGRESS.md#c0344), [C0348](IMPLEMENTATION_PROGRESS.md#c0348), [C0351](IMPLEMENTATION_PROGRESS.md#c0351), [C0391](IMPLEMENTATION_PROGRESS.md#c0391), [C0466](IMPLEMENTATION_PROGRESS.md#c0466), [C0536](IMPLEMENTATION_PROGRESS.md#c0536), [C0569](IMPLEMENTATION_PROGRESS.md#c0569), [C0659](IMPLEMENTATION_PROGRESS.md#c0659), [C0763](IMPLEMENTATION_PROGRESS.md#c0763).
- [x] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [x] Expose canonical names and aliases through the registry; add documentation and examples.

The methods were delivered in [#26](https://github.com/MateuszBala/axilentra/pull/26), [#27](https://github.com/MateuszBala/axilentra/pull/27), [#28](https://github.com/MateuszBala/axilentra/pull/28), [#29](https://github.com/MateuszBala/axilentra/pull/29), [#30](https://github.com/MateuszBala/axilentra/pull/30), [#32](https://github.com/MateuszBala/axilentra/pull/32),
[#33](https://github.com/MateuszBala/axilentra/pull/33), and [#36](https://github.com/MateuszBala/axilentra/pull/36). The corrections after the reviews are in
[#37](https://github.com/MateuszBala/axilentra/pull/37). Of the 24 entries, 20 are implemented, 2 are aliases, and 2 are
families of methods; see the [catalog status](CATALOG_STATUS.md).

The release is published as
[v0.3.0](https://github.com/MateuszBala/axilentra/releases/tag/v0.3.0) and on
[PyPI](https://pypi.org/project/axilentra/0.3.0/).

### DoD

- [x] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [x] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [x] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [x] Common Definition of Done satisfied.

## 0.4.0 (released, 2026-12-31)

**Scope:** axilentra.statistics — catalog and extensions — part 2.

### TODO

- [x] Audit and deliver the 23 assigned catalog entries: [C0088](IMPLEMENTATION_PROGRESS.md#c0088), [C0092](IMPLEMENTATION_PROGRESS.md#c0092), [E0274](IMPLEMENTATION_PROGRESS.md#e0274), [C0169](IMPLEMENTATION_PROGRESS.md#c0169), [C0275](IMPLEMENTATION_PROGRESS.md#c0275), [E0275](IMPLEMENTATION_PROGRESS.md#e0275), [C0305](IMPLEMENTATION_PROGRESS.md#c0305), [C0316](IMPLEMENTATION_PROGRESS.md#c0316), [E0276](IMPLEMENTATION_PROGRESS.md#e0276), [E0277](IMPLEMENTATION_PROGRESS.md#e0277), [E0278](IMPLEMENTATION_PROGRESS.md#e0278), [C0345](IMPLEMENTATION_PROGRESS.md#c0345), [C0349](IMPLEMENTATION_PROGRESS.md#c0349), [E0279](IMPLEMENTATION_PROGRESS.md#e0279), [C0427](IMPLEMENTATION_PROGRESS.md#c0427), [E0280](IMPLEMENTATION_PROGRESS.md#e0280), [E0281](IMPLEMENTATION_PROGRESS.md#e0281), [C0502](IMPLEMENTATION_PROGRESS.md#c0502), [C0573](IMPLEMENTATION_PROGRESS.md#c0573), [C0575](IMPLEMENTATION_PROGRESS.md#c0575), [E0282](IMPLEMENTATION_PROGRESS.md#e0282), [E0283](IMPLEMENTATION_PROGRESS.md#e0283), [E0284](IMPLEMENTATION_PROGRESS.md#e0284).
- [x] Add `skewness` and `kurtosis` to `axilentra.statistics`. Define the result for constant data, the bias correction, and whether the kurtosis of a normal distribution is 0 or 3. Entries: [E0359](IMPLEMENTATION_PROGRESS.md#e0359), [E0360](IMPLEMENTATION_PROGRESS.md#e0360).
- [x] Add the normalized cumulants of orders 5 to 8 to `axilentra.statistics` as `pentosis`, `hexosis`, `heptosis`, and `octosis`. The names come from Ladrem et al., Eur. Phys. J. C 75, 431 (2015), [doi:10.1140/epjc/s10052-015-3658-4](https://doi.org/10.1140/epjc/s10052-015-3658-4), which gives several definitions for each. Proposed definition: the cumulant of order n divided by the variance to the power n/2, as for `skewness` and `kurtosis`. Document that the names are uncommon and that the values need a lot of data. Entries: [E0361](IMPLEMENTATION_PROGRESS.md#e0361), [E0362](IMPLEMENTATION_PROGRESS.md#e0362), [E0363](IMPLEMENTATION_PROGRESS.md#e0363), [E0364](IMPLEMENTATION_PROGRESS.md#e0364).
- [x] Add the conversion between moments and cumulants, in both directions, to `axilentra.statistics`. Explain its relation to the Bell polynomials on the theory page. Entry: [E0365](IMPLEMENTATION_PROGRESS.md#e0365).
- [x] Add the comparisons of distribution functions to `axilentra.statistics`: the Kolmogorov–Smirnov, Cramér, and Lévy distances, and the Cramér–von Mises and Anderson–Darling criteria. They take samples of one variable, like `energy_distance`. Document that the energy distance is the Cramér distance times the square root of 2, and that the two criteria depend on the reference distribution. Significance tests are not part of this item. References: [Gibbs and Su, 2002](https://doi.org/10.1111/j.1751-5823.2002.tb00178.x); [Anderson and Darling, 1952](https://doi.org/10.1214/aoms/1177729437). Entries: [E0366](IMPLEMENTATION_PROGRESS.md#e0366), [E0367](IMPLEMENTATION_PROGRESS.md#e0367), [E0368](IMPLEMENTATION_PROGRESS.md#e0368), [E0369](IMPLEMENTATION_PROGRESS.md#e0369), [E0370](IMPLEMENTATION_PROGRESS.md#e0370).
- [x] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [x] Expose canonical names and aliases through the registry; add documentation and examples.

The methods were delivered in [#41](https://github.com/MateuszBala/axilentra/pull/41), [#42](https://github.com/MateuszBala/axilentra/pull/42), [#43](https://github.com/MateuszBala/axilentra/pull/43), [#44](https://github.com/MateuszBala/axilentra/pull/44), [#45](https://github.com/MateuszBala/axilentra/pull/45), and
[#46](https://github.com/MateuszBala/axilentra/pull/46). The corrections after the review of the whole release are in
[#47](https://github.com/MateuszBala/axilentra/pull/47). Of the 35 entries, 30 are implemented and 5 are aliases; see the
[catalog status](CATALOG_STATUS.md).

The release is published as
[v0.4.0](https://github.com/MateuszBala/axilentra/releases/tag/v0.4.0) and on
[PyPI](https://pypi.org/project/axilentra/0.4.0/).

### DoD

- [x] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [x] `skewness`, `kurtosis`, `pentosis`, `hexosis`, `heptosis`, and `octosis` are delivered under their extension IDs, or explicitly dispositioned with rationale.
- [x] The conversion between moments and cumulants is delivered under its extension ID, or explicitly dispositioned with rationale.
- [x] The five comparisons of distribution functions are delivered under their extension IDs, or explicitly dispositioned with rationale.
- [x] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [x] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [x] Common Definition of Done satisfied.

## 0.5.0 (released, 2027-01-02)

**Scope:** axilentra.probability — catalog and extensions — part 1.

### TODO

- [x] Audit and deliver the 25 assigned catalog entries: [C0014](IMPLEMENTATION_PROGRESS.md#c0014), [C0048](IMPLEMENTATION_PROGRESS.md#c0048), [C0096](IMPLEMENTATION_PROGRESS.md#c0096), [C0170](IMPLEMENTATION_PROGRESS.md#c0170), [C0230](IMPLEMENTATION_PROGRESS.md#c0230), [C0234](IMPLEMENTATION_PROGRESS.md#c0234), [C0263](IMPLEMENTATION_PROGRESS.md#c0263), [C0295](IMPLEMENTATION_PROGRESS.md#c0295), [C0380](IMPLEMENTATION_PROGRESS.md#c0380), [C0431](IMPLEMENTATION_PROGRESS.md#c0431), [C0485](IMPLEMENTATION_PROGRESS.md#c0485), [C0581](IMPLEMENTATION_PROGRESS.md#c0581), [C0616](IMPLEMENTATION_PROGRESS.md#c0616), [C0648](IMPLEMENTATION_PROGRESS.md#c0648), [C0710](IMPLEMENTATION_PROGRESS.md#c0710), [C0715](IMPLEMENTATION_PROGRESS.md#c0715), [E0142](IMPLEMENTATION_PROGRESS.md#e0142), [E0143](IMPLEMENTATION_PROGRESS.md#e0143), [C0049](IMPLEMENTATION_PROGRESS.md#c0049), [C0050](IMPLEMENTATION_PROGRESS.md#c0050), [C0117](IMPLEMENTATION_PROGRESS.md#c0117), [C0258](IMPLEMENTATION_PROGRESS.md#c0258), [C0282](IMPLEMENTATION_PROGRESS.md#c0282), [E0144](IMPLEMENTATION_PROGRESS.md#e0144), [E0145](IMPLEMENTATION_PROGRESS.md#e0145).
- [x] Add the Edgeworth and Gram–Charlier (type A) expansions of a density from cumulants to `axilentra.probability`. Use the Hermite polynomials of NumPy (`numpy.polynomial.hermite_e`). Document that a truncated expansion can be negative and is suitable only near the normal distribution. Entries: [E0371](IMPLEMENTATION_PROGRESS.md#e0371), [E0372](IMPLEMENTATION_PROGRESS.md#e0372).
- [x] Add the Gauss–Hermite series of a density to `axilentra.probability`. Its coefficients are averages over the data or integrals of a density, not functions of the cumulants. Document that it gives no estimate of its error. Entry: [E0373](IMPLEMENTATION_PROGRESS.md#e0373).
- [x] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [x] Expose canonical names and aliases through the registry; add documentation and examples.

The methods were delivered in [#49](https://github.com/MateuszBala/axilentra/pull/49), [#50](https://github.com/MateuszBala/axilentra/pull/50), [#51](https://github.com/MateuszBala/axilentra/pull/51), [#52](https://github.com/MateuszBala/axilentra/pull/52), [#53](https://github.com/MateuszBala/axilentra/pull/53), and
[#54](https://github.com/MateuszBala/axilentra/pull/54). The guides to the Bayesian methods are in
[#55](https://github.com/MateuszBala/axilentra/pull/55), and the corrections after the review of the whole release are in
[#56](https://github.com/MateuszBala/axilentra/pull/56). Python 3.12 was dropped in
[#57](https://github.com/MateuszBala/axilentra/pull/57). Of the 28 entries, 24 are implemented, 3 are aliases, and 1 is a family; see the
[catalog status](CATALOG_STATUS.md).

The release is published as
[v0.5.0](https://github.com/MateuszBala/axilentra/releases/tag/v0.5.0) and on
[PyPI](https://pypi.org/project/axilentra/0.5.0/).

### DoD

- [x] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [x] The Edgeworth, Gram–Charlier, and Gauss–Hermite expansions are delivered under their extension IDs, or explicitly dispositioned with rationale.
- [x] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [x] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [x] Common Definition of Done satisfied.

## 0.6.0 (planned, —)

**Scope:** axilentra.probability — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 15 assigned catalog entries: [E0146](IMPLEMENTATION_PROGRESS.md#e0146), [C0401](IMPLEMENTATION_PROGRESS.md#c0401), [C0455](IMPLEMENTATION_PROGRESS.md#c0455), [C0468](IMPLEMENTATION_PROGRESS.md#c0468), [C0486](IMPLEMENTATION_PROGRESS.md#c0486), [C0489](IMPLEMENTATION_PROGRESS.md#c0489), [E0147](IMPLEMENTATION_PROGRESS.md#e0147), [C0491](IMPLEMENTATION_PROGRESS.md#c0491), [E0148](IMPLEMENTATION_PROGRESS.md#e0148), [C0593](IMPLEMENTATION_PROGRESS.md#c0593), [C0594](IMPLEMENTATION_PROGRESS.md#c0594), [C0650](IMPLEMENTATION_PROGRESS.md#c0650), [C0668](IMPLEMENTATION_PROGRESS.md#c0668), [C0701](IMPLEMENTATION_PROGRESS.md#c0701), [C0708](IMPLEMENTATION_PROGRESS.md#c0708).
- [ ] Add the total variation, Bhattacharyya, and Minkowski (Lr) distances to `axilentra.probability`. Like the Hellinger distance of 0.5.0, they compare two lists of probabilities of the same cells, each with the sum 1; multiply densities by the widths of the cells first. The Minkowski distance also accepts the widths of the cells, and then compares the densities. Document that the Bhattacharyya distance is not a metric, and that the Minkowski distance depends on the grid measure: for a power other than 1, the widths of the cells can change the result. References: [Gibbs and Su, 2002](https://doi.org/10.1111/j.1751-5823.2002.tb00178.x); [Kailath, 1967](https://doi.org/10.1109/TCOM.1967.1089532); [Nielsen, 2019](https://doi.org/10.1007/978-3-030-26980-7_37); [Cha, 2007](https://www.naun.org/main/NAUN/ijmmas/mmmas-49.pdf). Entries: [E0374](IMPLEMENTATION_PROGRESS.md#e0374), [E0375](IMPLEMENTATION_PROGRESS.md#e0375), [E0376](IMPLEMENTATION_PROGRESS.md#e0376).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] The total variation, Bhattacharyya, and Minkowski distances are delivered under their extension IDs, or explicitly dispositioned with rationale.
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.7.0 (planned, —)

**Scope:** axilentra.numerical — catalog.

### TODO

- [ ] Audit and deliver the 2 assigned catalog entries: [C0216](IMPLEMENTATION_PROGRESS.md#c0216), [C0382](IMPLEMENTATION_PROGRESS.md#c0382).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.8.0 (planned, —)

**Scope:** axilentra.numerical — extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [E0111](IMPLEMENTATION_PROGRESS.md#e0111), [E0112](IMPLEMENTATION_PROGRESS.md#e0112), [E0113](IMPLEMENTATION_PROGRESS.md#e0113), [E0114](IMPLEMENTATION_PROGRESS.md#e0114), [E0115](IMPLEMENTATION_PROGRESS.md#e0115), [E0116](IMPLEMENTATION_PROGRESS.md#e0116), [E0117](IMPLEMENTATION_PROGRESS.md#e0117), [E0118](IMPLEMENTATION_PROGRESS.md#e0118), [E0119](IMPLEMENTATION_PROGRESS.md#e0119), [E0120](IMPLEMENTATION_PROGRESS.md#e0120), [E0121](IMPLEMENTATION_PROGRESS.md#e0121), [E0122](IMPLEMENTATION_PROGRESS.md#e0122), [E0123](IMPLEMENTATION_PROGRESS.md#e0123), [E0124](IMPLEMENTATION_PROGRESS.md#e0124), [E0125](IMPLEMENTATION_PROGRESS.md#e0125), [E0126](IMPLEMENTATION_PROGRESS.md#e0126), [E0127](IMPLEMENTATION_PROGRESS.md#e0127), [E0128](IMPLEMENTATION_PROGRESS.md#e0128), [E0129](IMPLEMENTATION_PROGRESS.md#e0129), [E0130](IMPLEMENTATION_PROGRESS.md#e0130), [E0131](IMPLEMENTATION_PROGRESS.md#e0131), [E0132](IMPLEMENTATION_PROGRESS.md#e0132), [E0133](IMPLEMENTATION_PROGRESS.md#e0133), [E0134](IMPLEMENTATION_PROGRESS.md#e0134), [E0135](IMPLEMENTATION_PROGRESS.md#e0135).
- [ ] Add Hermite Approximation, next to the Chebyshev and Legendre approximations. It differs from Hermite Interpolation, planned for 0.22.0. Do not duplicate the polynomials that NumPy provides. Entry: [E0377](IMPLEMENTATION_PROGRESS.md#e0377).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Hermite Approximation is delivered under its extension ID, or explicitly dispositioned with rationale.
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.9.0 (planned, —)

**Scope:** axilentra.numerical — extensions — part 2.

### TODO

- [ ] Audit and deliver the 3 assigned catalog entries: [E0136](IMPLEMENTATION_PROGRESS.md#e0136), [E0137](IMPLEMENTATION_PROGRESS.md#e0137), [E0138](IMPLEMENTATION_PROGRESS.md#e0138).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.10.0 (planned, —)

**Scope:** axilentra.validation — catalog — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0004](IMPLEMENTATION_PROGRESS.md#c0004), [C0043](IMPLEMENTATION_PROGRESS.md#c0043), [C0056](IMPLEMENTATION_PROGRESS.md#c0056), [C0057](IMPLEMENTATION_PROGRESS.md#c0057), [C0058](IMPLEMENTATION_PROGRESS.md#c0058), [C0067](IMPLEMENTATION_PROGRESS.md#c0067), [C0094](IMPLEMENTATION_PROGRESS.md#c0094), [C0273](IMPLEMENTATION_PROGRESS.md#c0273), [C0299](IMPLEMENTATION_PROGRESS.md#c0299), [C0333](IMPLEMENTATION_PROGRESS.md#c0333), [C0338](IMPLEMENTATION_PROGRESS.md#c0338), [C0394](IMPLEMENTATION_PROGRESS.md#c0394), [C0586](IMPLEMENTATION_PROGRESS.md#c0586), [C0740](IMPLEMENTATION_PROGRESS.md#c0740), [C0741](IMPLEMENTATION_PROGRESS.md#c0741), [C0041](IMPLEMENTATION_PROGRESS.md#c0041), [C0059](IMPLEMENTATION_PROGRESS.md#c0059), [C0082](IMPLEMENTATION_PROGRESS.md#c0082), [C0119](IMPLEMENTATION_PROGRESS.md#c0119), [C0146](IMPLEMENTATION_PROGRESS.md#c0146), [C0147](IMPLEMENTATION_PROGRESS.md#c0147), [C0153](IMPLEMENTATION_PROGRESS.md#c0153), [C0156](IMPLEMENTATION_PROGRESS.md#c0156), [C0171](IMPLEMENTATION_PROGRESS.md#c0171), [C0204](IMPLEMENTATION_PROGRESS.md#c0204).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.11.0 (planned, —)

**Scope:** axilentra.validation — catalog — part 2.

### TODO

- [ ] Audit and deliver the 13 assigned catalog entries: [C0208](IMPLEMENTATION_PROGRESS.md#c0208), [C0269](IMPLEMENTATION_PROGRESS.md#c0269), [C0298](IMPLEMENTATION_PROGRESS.md#c0298), [C0314](IMPLEMENTATION_PROGRESS.md#c0314), [C0336](IMPLEMENTATION_PROGRESS.md#c0336), [C0352](IMPLEMENTATION_PROGRESS.md#c0352), [C0375](IMPLEMENTATION_PROGRESS.md#c0375), [C0480](IMPLEMENTATION_PROGRESS.md#c0480), [C0595](IMPLEMENTATION_PROGRESS.md#c0595), [C0651](IMPLEMENTATION_PROGRESS.md#c0651), [C0652](IMPLEMENTATION_PROGRESS.md#c0652), [C0677](IMPLEMENTATION_PROGRESS.md#c0677), [C0714](IMPLEMENTATION_PROGRESS.md#c0714).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.12.0 (planned, —)

**Scope:** axilentra.validation — extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [E0333](IMPLEMENTATION_PROGRESS.md#e0333), [E0334](IMPLEMENTATION_PROGRESS.md#e0334), [E0335](IMPLEMENTATION_PROGRESS.md#e0335), [E0336](IMPLEMENTATION_PROGRESS.md#e0336), [E0337](IMPLEMENTATION_PROGRESS.md#e0337), [E0338](IMPLEMENTATION_PROGRESS.md#e0338), [E0339](IMPLEMENTATION_PROGRESS.md#e0339), [E0340](IMPLEMENTATION_PROGRESS.md#e0340), [E0341](IMPLEMENTATION_PROGRESS.md#e0341), [E0342](IMPLEMENTATION_PROGRESS.md#e0342), [E0343](IMPLEMENTATION_PROGRESS.md#e0343), [E0344](IMPLEMENTATION_PROGRESS.md#e0344), [E0345](IMPLEMENTATION_PROGRESS.md#e0345), [E0346](IMPLEMENTATION_PROGRESS.md#e0346), [E0347](IMPLEMENTATION_PROGRESS.md#e0347), [E0348](IMPLEMENTATION_PROGRESS.md#e0348), [E0349](IMPLEMENTATION_PROGRESS.md#e0349), [E0350](IMPLEMENTATION_PROGRESS.md#e0350), [E0351](IMPLEMENTATION_PROGRESS.md#e0351), [E0352](IMPLEMENTATION_PROGRESS.md#e0352), [E0353](IMPLEMENTATION_PROGRESS.md#e0353), [E0354](IMPLEMENTATION_PROGRESS.md#e0354), [E0355](IMPLEMENTATION_PROGRESS.md#e0355), [E0356](IMPLEMENTATION_PROGRESS.md#e0356), [E0357](IMPLEMENTATION_PROGRESS.md#e0357).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.13.0 (planned, —)

**Scope:** axilentra.validation — extensions — part 2.

### TODO

- [ ] Audit and deliver the 1 assigned catalog entries: [E0358](IMPLEMENTATION_PROGRESS.md#e0358).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.14.0 (planned, —)

**Scope:** axilentra.signal — catalog.

### TODO

- [ ] Audit and deliver the 12 assigned catalog entries: [C0011](IMPLEMENTATION_PROGRESS.md#c0011), [C0012](IMPLEMENTATION_PROGRESS.md#c0012), [C0079](IMPLEMENTATION_PROGRESS.md#c0079), [C0112](IMPLEMENTATION_PROGRESS.md#c0112), [C0139](IMPLEMENTATION_PROGRESS.md#c0139), [C0159](IMPLEMENTATION_PROGRESS.md#c0159), [C0168](IMPLEMENTATION_PROGRESS.md#c0168), [C0615](IMPLEMENTATION_PROGRESS.md#c0615), [C0717](IMPLEMENTATION_PROGRESS.md#c0717), [C0753](IMPLEMENTATION_PROGRESS.md#c0753), [C0754](IMPLEMENTATION_PROGRESS.md#c0754), [C0024](IMPLEMENTATION_PROGRESS.md#c0024).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.15.0 (planned, —)

**Scope:** axilentra.signal — extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [E0151](IMPLEMENTATION_PROGRESS.md#e0151), [E0152](IMPLEMENTATION_PROGRESS.md#e0152), [E0153](IMPLEMENTATION_PROGRESS.md#e0153), [E0154](IMPLEMENTATION_PROGRESS.md#e0154), [E0155](IMPLEMENTATION_PROGRESS.md#e0155), [E0156](IMPLEMENTATION_PROGRESS.md#e0156), [E0157](IMPLEMENTATION_PROGRESS.md#e0157), [E0158](IMPLEMENTATION_PROGRESS.md#e0158), [E0159](IMPLEMENTATION_PROGRESS.md#e0159), [E0160](IMPLEMENTATION_PROGRESS.md#e0160), [E0161](IMPLEMENTATION_PROGRESS.md#e0161), [E0162](IMPLEMENTATION_PROGRESS.md#e0162), [E0163](IMPLEMENTATION_PROGRESS.md#e0163), [E0164](IMPLEMENTATION_PROGRESS.md#e0164), [E0165](IMPLEMENTATION_PROGRESS.md#e0165), [E0166](IMPLEMENTATION_PROGRESS.md#e0166), [E0167](IMPLEMENTATION_PROGRESS.md#e0167), [E0168](IMPLEMENTATION_PROGRESS.md#e0168), [E0169](IMPLEMENTATION_PROGRESS.md#e0169), [E0170](IMPLEMENTATION_PROGRESS.md#e0170), [E0171](IMPLEMENTATION_PROGRESS.md#e0171), [E0172](IMPLEMENTATION_PROGRESS.md#e0172), [E0173](IMPLEMENTATION_PROGRESS.md#e0173), [E0174](IMPLEMENTATION_PROGRESS.md#e0174), [E0175](IMPLEMENTATION_PROGRESS.md#e0175).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.16.0 (planned, —)

**Scope:** axilentra.signal — extensions — part 2.

### TODO

- [ ] Audit and deliver the 14 assigned catalog entries: [E0176](IMPLEMENTATION_PROGRESS.md#e0176), [E0177](IMPLEMENTATION_PROGRESS.md#e0177), [E0178](IMPLEMENTATION_PROGRESS.md#e0178), [E0179](IMPLEMENTATION_PROGRESS.md#e0179), [E0180](IMPLEMENTATION_PROGRESS.md#e0180), [E0181](IMPLEMENTATION_PROGRESS.md#e0181), [E0182](IMPLEMENTATION_PROGRESS.md#e0182), [E0183](IMPLEMENTATION_PROGRESS.md#e0183), [E0184](IMPLEMENTATION_PROGRESS.md#e0184), [E0185](IMPLEMENTATION_PROGRESS.md#e0185), [E0186](IMPLEMENTATION_PROGRESS.md#e0186), [E0187](IMPLEMENTATION_PROGRESS.md#e0187), [E0188](IMPLEMENTATION_PROGRESS.md#e0188), [E0189](IMPLEMENTATION_PROGRESS.md#e0189).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.17.0 (planned, —)

**Scope:** axilentra.smoothing — catalog.

### TODO

- [ ] Audit and deliver the 6 assigned catalog entries: [C0187](IMPLEMENTATION_PROGRESS.md#c0187), [C0199](IMPLEMENTATION_PROGRESS.md#c0199), [C0248](IMPLEMENTATION_PROGRESS.md#c0248), [C0249](IMPLEMENTATION_PROGRESS.md#c0249), [C0463](IMPLEMENTATION_PROGRESS.md#c0463), [C0661](IMPLEMENTATION_PROGRESS.md#c0661).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.18.0 (planned, —)

**Scope:** axilentra.smoothing — extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [E0190](IMPLEMENTATION_PROGRESS.md#e0190), [E0191](IMPLEMENTATION_PROGRESS.md#e0191), [E0192](IMPLEMENTATION_PROGRESS.md#e0192), [E0193](IMPLEMENTATION_PROGRESS.md#e0193), [E0194](IMPLEMENTATION_PROGRESS.md#e0194), [E0195](IMPLEMENTATION_PROGRESS.md#e0195), [E0196](IMPLEMENTATION_PROGRESS.md#e0196), [E0197](IMPLEMENTATION_PROGRESS.md#e0197), [E0198](IMPLEMENTATION_PROGRESS.md#e0198), [E0199](IMPLEMENTATION_PROGRESS.md#e0199), [E0200](IMPLEMENTATION_PROGRESS.md#e0200), [E0201](IMPLEMENTATION_PROGRESS.md#e0201), [E0202](IMPLEMENTATION_PROGRESS.md#e0202), [E0203](IMPLEMENTATION_PROGRESS.md#e0203), [E0204](IMPLEMENTATION_PROGRESS.md#e0204), [E0205](IMPLEMENTATION_PROGRESS.md#e0205), [E0206](IMPLEMENTATION_PROGRESS.md#e0206), [E0207](IMPLEMENTATION_PROGRESS.md#e0207), [E0208](IMPLEMENTATION_PROGRESS.md#e0208), [E0209](IMPLEMENTATION_PROGRESS.md#e0209), [E0210](IMPLEMENTATION_PROGRESS.md#e0210), [E0211](IMPLEMENTATION_PROGRESS.md#e0211), [E0212](IMPLEMENTATION_PROGRESS.md#e0212), [E0213](IMPLEMENTATION_PROGRESS.md#e0213), [E0214](IMPLEMENTATION_PROGRESS.md#e0214).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.19.0 (planned, —)

**Scope:** axilentra.smoothing — extensions — part 2.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [E0215](IMPLEMENTATION_PROGRESS.md#e0215), [E0216](IMPLEMENTATION_PROGRESS.md#e0216), [E0217](IMPLEMENTATION_PROGRESS.md#e0217), [E0218](IMPLEMENTATION_PROGRESS.md#e0218), [E0219](IMPLEMENTATION_PROGRESS.md#e0219), [E0220](IMPLEMENTATION_PROGRESS.md#e0220), [E0221](IMPLEMENTATION_PROGRESS.md#e0221), [E0222](IMPLEMENTATION_PROGRESS.md#e0222), [E0223](IMPLEMENTATION_PROGRESS.md#e0223), [E0224](IMPLEMENTATION_PROGRESS.md#e0224), [E0225](IMPLEMENTATION_PROGRESS.md#e0225), [E0226](IMPLEMENTATION_PROGRESS.md#e0226), [E0227](IMPLEMENTATION_PROGRESS.md#e0227), [E0228](IMPLEMENTATION_PROGRESS.md#e0228), [E0229](IMPLEMENTATION_PROGRESS.md#e0229), [E0230](IMPLEMENTATION_PROGRESS.md#e0230), [E0231](IMPLEMENTATION_PROGRESS.md#e0231), [E0232](IMPLEMENTATION_PROGRESS.md#e0232), [E0233](IMPLEMENTATION_PROGRESS.md#e0233), [E0234](IMPLEMENTATION_PROGRESS.md#e0234), [E0235](IMPLEMENTATION_PROGRESS.md#e0235), [E0236](IMPLEMENTATION_PROGRESS.md#e0236), [E0237](IMPLEMENTATION_PROGRESS.md#e0237), [E0238](IMPLEMENTATION_PROGRESS.md#e0238), [E0239](IMPLEMENTATION_PROGRESS.md#e0239).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.20.0 (planned, —)

**Scope:** axilentra.smoothing — extensions — part 3.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [E0240](IMPLEMENTATION_PROGRESS.md#e0240), [E0241](IMPLEMENTATION_PROGRESS.md#e0241), [E0242](IMPLEMENTATION_PROGRESS.md#e0242), [E0243](IMPLEMENTATION_PROGRESS.md#e0243), [E0244](IMPLEMENTATION_PROGRESS.md#e0244), [E0245](IMPLEMENTATION_PROGRESS.md#e0245), [E0246](IMPLEMENTATION_PROGRESS.md#e0246), [E0247](IMPLEMENTATION_PROGRESS.md#e0247), [E0248](IMPLEMENTATION_PROGRESS.md#e0248), [E0249](IMPLEMENTATION_PROGRESS.md#e0249), [E0250](IMPLEMENTATION_PROGRESS.md#e0250), [E0251](IMPLEMENTATION_PROGRESS.md#e0251), [E0252](IMPLEMENTATION_PROGRESS.md#e0252), [E0253](IMPLEMENTATION_PROGRESS.md#e0253), [E0254](IMPLEMENTATION_PROGRESS.md#e0254), [E0255](IMPLEMENTATION_PROGRESS.md#e0255), [E0256](IMPLEMENTATION_PROGRESS.md#e0256), [E0257](IMPLEMENTATION_PROGRESS.md#e0257), [E0258](IMPLEMENTATION_PROGRESS.md#e0258), [E0259](IMPLEMENTATION_PROGRESS.md#e0259), [E0260](IMPLEMENTATION_PROGRESS.md#e0260), [E0261](IMPLEMENTATION_PROGRESS.md#e0261), [E0262](IMPLEMENTATION_PROGRESS.md#e0262), [E0263](IMPLEMENTATION_PROGRESS.md#e0263), [E0264](IMPLEMENTATION_PROGRESS.md#e0264).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.21.0 (planned, —)

**Scope:** axilentra.smoothing — extensions — part 4.

### TODO

- [ ] Audit and deliver the 8 assigned catalog entries: [E0265](IMPLEMENTATION_PROGRESS.md#e0265), [E0266](IMPLEMENTATION_PROGRESS.md#e0266), [E0267](IMPLEMENTATION_PROGRESS.md#e0267), [E0268](IMPLEMENTATION_PROGRESS.md#e0268), [E0269](IMPLEMENTATION_PROGRESS.md#e0269), [E0270](IMPLEMENTATION_PROGRESS.md#e0270), [E0271](IMPLEMENTATION_PROGRESS.md#e0271), [E0272](IMPLEMENTATION_PROGRESS.md#e0272).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.22.0 (planned, —)

**Scope:** axilentra.interpolation — catalog and extensions.

### TODO

- [ ] Audit and deliver the 15 assigned catalog entries: [E0091](IMPLEMENTATION_PROGRESS.md#e0091), [E0092](IMPLEMENTATION_PROGRESS.md#e0092), [E0093](IMPLEMENTATION_PROGRESS.md#e0093), [E0094](IMPLEMENTATION_PROGRESS.md#e0094), [E0095](IMPLEMENTATION_PROGRESS.md#e0095), [E0096](IMPLEMENTATION_PROGRESS.md#e0096), [E0097](IMPLEMENTATION_PROGRESS.md#e0097), [E0098](IMPLEMENTATION_PROGRESS.md#e0098), [E0099](IMPLEMENTATION_PROGRESS.md#e0099), [E0100](IMPLEMENTATION_PROGRESS.md#e0100), [E0101](IMPLEMENTATION_PROGRESS.md#e0101), [E0102](IMPLEMENTATION_PROGRESS.md#e0102), [C0628](IMPLEMENTATION_PROGRESS.md#c0628), [E0103](IMPLEMENTATION_PROGRESS.md#e0103), [E0104](IMPLEMENTATION_PROGRESS.md#e0104).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.23.0 (planned, —)

**Scope:** axilentra.extrapolation — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [E0008](IMPLEMENTATION_PROGRESS.md#e0008), [E0009](IMPLEMENTATION_PROGRESS.md#e0009), [E0010](IMPLEMENTATION_PROGRESS.md#e0010), [E0011](IMPLEMENTATION_PROGRESS.md#e0011), [E0012](IMPLEMENTATION_PROGRESS.md#e0012), [E0013](IMPLEMENTATION_PROGRESS.md#e0013), [E0014](IMPLEMENTATION_PROGRESS.md#e0014), [E0015](IMPLEMENTATION_PROGRESS.md#e0015), [E0016](IMPLEMENTATION_PROGRESS.md#e0016), [E0017](IMPLEMENTATION_PROGRESS.md#e0017), [E0018](IMPLEMENTATION_PROGRESS.md#e0018), [E0019](IMPLEMENTATION_PROGRESS.md#e0019), [E0020](IMPLEMENTATION_PROGRESS.md#e0020), [E0021](IMPLEMENTATION_PROGRESS.md#e0021), [E0022](IMPLEMENTATION_PROGRESS.md#e0022), [E0023](IMPLEMENTATION_PROGRESS.md#e0023), [E0024](IMPLEMENTATION_PROGRESS.md#e0024), [E0025](IMPLEMENTATION_PROGRESS.md#e0025), [E0026](IMPLEMENTATION_PROGRESS.md#e0026), [E0027](IMPLEMENTATION_PROGRESS.md#e0027), [E0028](IMPLEMENTATION_PROGRESS.md#e0028), [E0029](IMPLEMENTATION_PROGRESS.md#e0029), [E0030](IMPLEMENTATION_PROGRESS.md#e0030), [E0031](IMPLEMENTATION_PROGRESS.md#e0031), [E0032](IMPLEMENTATION_PROGRESS.md#e0032).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.24.0 (planned, —)

**Scope:** axilentra.extrapolation — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [E0033](IMPLEMENTATION_PROGRESS.md#e0033), [E0034](IMPLEMENTATION_PROGRESS.md#e0034), [E0035](IMPLEMENTATION_PROGRESS.md#e0035), [E0036](IMPLEMENTATION_PROGRESS.md#e0036), [E0037](IMPLEMENTATION_PROGRESS.md#e0037), [E0038](IMPLEMENTATION_PROGRESS.md#e0038), [E0039](IMPLEMENTATION_PROGRESS.md#e0039), [E0040](IMPLEMENTATION_PROGRESS.md#e0040), [E0041](IMPLEMENTATION_PROGRESS.md#e0041), [E0042](IMPLEMENTATION_PROGRESS.md#e0042), [E0043](IMPLEMENTATION_PROGRESS.md#e0043), [E0044](IMPLEMENTATION_PROGRESS.md#e0044), [E0045](IMPLEMENTATION_PROGRESS.md#e0045), [E0046](IMPLEMENTATION_PROGRESS.md#e0046), [E0047](IMPLEMENTATION_PROGRESS.md#e0047), [E0048](IMPLEMENTATION_PROGRESS.md#e0048), [E0049](IMPLEMENTATION_PROGRESS.md#e0049), [E0050](IMPLEMENTATION_PROGRESS.md#e0050), [E0051](IMPLEMENTATION_PROGRESS.md#e0051), [E0052](IMPLEMENTATION_PROGRESS.md#e0052), [E0053](IMPLEMENTATION_PROGRESS.md#e0053), [E0054](IMPLEMENTATION_PROGRESS.md#e0054), [E0055](IMPLEMENTATION_PROGRESS.md#e0055), [E0056](IMPLEMENTATION_PROGRESS.md#e0056), [E0057](IMPLEMENTATION_PROGRESS.md#e0057).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.25.0 (planned, —)

**Scope:** axilentra.extrapolation — catalog and extensions — part 3.

### TODO

- [ ] Audit and deliver the 23 assigned catalog entries: [E0058](IMPLEMENTATION_PROGRESS.md#e0058), [E0059](IMPLEMENTATION_PROGRESS.md#e0059), [E0060](IMPLEMENTATION_PROGRESS.md#e0060), [E0061](IMPLEMENTATION_PROGRESS.md#e0061), [E0062](IMPLEMENTATION_PROGRESS.md#e0062), [E0063](IMPLEMENTATION_PROGRESS.md#e0063), [E0064](IMPLEMENTATION_PROGRESS.md#e0064), [E0065](IMPLEMENTATION_PROGRESS.md#e0065), [E0066](IMPLEMENTATION_PROGRESS.md#e0066), [E0067](IMPLEMENTATION_PROGRESS.md#e0067), [E0068](IMPLEMENTATION_PROGRESS.md#e0068), [E0069](IMPLEMENTATION_PROGRESS.md#e0069), [E0070](IMPLEMENTATION_PROGRESS.md#e0070), [E0071](IMPLEMENTATION_PROGRESS.md#e0071), [E0072](IMPLEMENTATION_PROGRESS.md#e0072), [E0073](IMPLEMENTATION_PROGRESS.md#e0073), [E0074](IMPLEMENTATION_PROGRESS.md#e0074), [E0075](IMPLEMENTATION_PROGRESS.md#e0075), [E0076](IMPLEMENTATION_PROGRESS.md#e0076), [E0077](IMPLEMENTATION_PROGRESS.md#e0077), [E0078](IMPLEMENTATION_PROGRESS.md#e0078), [E0079](IMPLEMENTATION_PROGRESS.md#e0079), [E0080](IMPLEMENTATION_PROGRESS.md#e0080).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.26.0 (planned, —)

**Scope:** axilentra.timeseries — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0026](IMPLEMENTATION_PROGRESS.md#c0026), [C0030](IMPLEMENTATION_PROGRESS.md#c0030), [C0031](IMPLEMENTATION_PROGRESS.md#c0031), [C0035](IMPLEMENTATION_PROGRESS.md#c0035), [C0037](IMPLEMENTATION_PROGRESS.md#c0037), [C0106](IMPLEMENTATION_PROGRESS.md#c0106), [C0150](IMPLEMENTATION_PROGRESS.md#c0150), [C0309](IMPLEMENTATION_PROGRESS.md#c0309), [C0343](IMPLEMENTATION_PROGRESS.md#c0343), [C0373](IMPLEMENTATION_PROGRESS.md#c0373), [C0398](IMPLEMENTATION_PROGRESS.md#c0398), [C0461](IMPLEMENTATION_PROGRESS.md#c0461), [C0597](IMPLEMENTATION_PROGRESS.md#c0597), [C0676](IMPLEMENTATION_PROGRESS.md#c0676), [C0706](IMPLEMENTATION_PROGRESS.md#c0706), [C0711](IMPLEMENTATION_PROGRESS.md#c0711), [C0029](IMPLEMENTATION_PROGRESS.md#c0029), [C0034](IMPLEMENTATION_PROGRESS.md#c0034), [C0055](IMPLEMENTATION_PROGRESS.md#c0055), [C0107](IMPLEMENTATION_PROGRESS.md#c0107), [C0125](IMPLEMENTATION_PROGRESS.md#c0125), [C0184](IMPLEMENTATION_PROGRESS.md#c0184), [C0399](IMPLEMENTATION_PROGRESS.md#c0399), [C0426](IMPLEMENTATION_PROGRESS.md#c0426), [C0490](IMPLEMENTATION_PROGRESS.md#c0490).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.27.0 (planned, —)

**Scope:** axilentra.timeseries — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 5 assigned catalog entries: [C0504](IMPLEMENTATION_PROGRESS.md#c0504), [C0505](IMPLEMENTATION_PROGRESS.md#c0505), [C0634](IMPLEMENTATION_PROGRESS.md#c0634), [C0666](IMPLEMENTATION_PROGRESS.md#c0666), [C0690](IMPLEMENTATION_PROGRESS.md#c0690).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.28.0 (planned, —)

**Scope:** axilentra.stochastic — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0003](IMPLEMENTATION_PROGRESS.md#c0003), [C0105](IMPLEMENTATION_PROGRESS.md#c0105), [C0215](IMPLEMENTATION_PROGRESS.md#c0215), [C0237](IMPLEMENTATION_PROGRESS.md#c0237), [C0254](IMPLEMENTATION_PROGRESS.md#c0254), [C0256](IMPLEMENTATION_PROGRESS.md#c0256), [C0260](IMPLEMENTATION_PROGRESS.md#c0260), [C0262](IMPLEMENTATION_PROGRESS.md#c0262), [C0371](IMPLEMENTATION_PROGRESS.md#c0371), [C0417](IMPLEMENTATION_PROGRESS.md#c0417), [C0418](IMPLEMENTATION_PROGRESS.md#c0418), [C0453](IMPLEMENTATION_PROGRESS.md#c0453), [C0465](IMPLEMENTATION_PROGRESS.md#c0465), [C0492](IMPLEMENTATION_PROGRESS.md#c0492), [C0494](IMPLEMENTATION_PROGRESS.md#c0494), [C0517](IMPLEMENTATION_PROGRESS.md#c0517), [C0584](IMPLEMENTATION_PROGRESS.md#c0584), [C0589](IMPLEMENTATION_PROGRESS.md#c0589), [C0603](IMPLEMENTATION_PROGRESS.md#c0603), [E0285](IMPLEMENTATION_PROGRESS.md#e0285), [E0286](IMPLEMENTATION_PROGRESS.md#e0286), [E0287](IMPLEMENTATION_PROGRESS.md#e0287), [E0288](IMPLEMENTATION_PROGRESS.md#e0288), [E0289](IMPLEMENTATION_PROGRESS.md#e0289), [C0025](IMPLEMENTATION_PROGRESS.md#c0025).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.29.0 (planned, —)

**Scope:** axilentra.stochastic — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0038](IMPLEMENTATION_PROGRESS.md#c0038), [C0039](IMPLEMENTATION_PROGRESS.md#c0039), [C0064](IMPLEMENTATION_PROGRESS.md#c0064), [E0290](IMPLEMENTATION_PROGRESS.md#e0290), [E0291](IMPLEMENTATION_PROGRESS.md#e0291), [C0189](IMPLEMENTATION_PROGRESS.md#c0189), [E0292](IMPLEMENTATION_PROGRESS.md#e0292), [C0201](IMPLEMENTATION_PROGRESS.md#c0201), [C0202](IMPLEMENTATION_PROGRESS.md#c0202), [C0203](IMPLEMENTATION_PROGRESS.md#c0203), [C0209](IMPLEMENTATION_PROGRESS.md#c0209), [C0221](IMPLEMENTATION_PROGRESS.md#c0221), [C0224](IMPLEMENTATION_PROGRESS.md#c0224), [C0251](IMPLEMENTATION_PROGRESS.md#c0251), [C0252](IMPLEMENTATION_PROGRESS.md#c0252), [C0253](IMPLEMENTATION_PROGRESS.md#c0253), [C0255](IMPLEMENTATION_PROGRESS.md#c0255), [C0277](IMPLEMENTATION_PROGRESS.md#c0277), [C0285](IMPLEMENTATION_PROGRESS.md#c0285), [C0286](IMPLEMENTATION_PROGRESS.md#c0286), [C0290](IMPLEMENTATION_PROGRESS.md#c0290), [C0291](IMPLEMENTATION_PROGRESS.md#c0291), [C0296](IMPLEMENTATION_PROGRESS.md#c0296), [E0293](IMPLEMENTATION_PROGRESS.md#e0293), [E0294](IMPLEMENTATION_PROGRESS.md#e0294).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.30.0 (planned, —)

**Scope:** axilentra.stochastic — catalog and extensions — part 3.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0312](IMPLEMENTATION_PROGRESS.md#c0312), [C0334](IMPLEMENTATION_PROGRESS.md#c0334), [C0342](IMPLEMENTATION_PROGRESS.md#c0342), [C0354](IMPLEMENTATION_PROGRESS.md#c0354), [C0355](IMPLEMENTATION_PROGRESS.md#c0355), [C0360](IMPLEMENTATION_PROGRESS.md#c0360), [C0361](IMPLEMENTATION_PROGRESS.md#c0361), [C0370](IMPLEMENTATION_PROGRESS.md#c0370), [C0372](IMPLEMENTATION_PROGRESS.md#c0372), [C0376](IMPLEMENTATION_PROGRESS.md#c0376), [C0383](IMPLEMENTATION_PROGRESS.md#c0383), [C0430](IMPLEMENTATION_PROGRESS.md#c0430), [C0435](IMPLEMENTATION_PROGRESS.md#c0435), [C0456](IMPLEMENTATION_PROGRESS.md#c0456), [E0295](IMPLEMENTATION_PROGRESS.md#e0295), [C0482](IMPLEMENTATION_PROGRESS.md#c0482), [C0483](IMPLEMENTATION_PROGRESS.md#c0483), [C0484](IMPLEMENTATION_PROGRESS.md#c0484), [C0493](IMPLEMENTATION_PROGRESS.md#c0493), [C0498](IMPLEMENTATION_PROGRESS.md#c0498), [C0540](IMPLEMENTATION_PROGRESS.md#c0540), [C0541](IMPLEMENTATION_PROGRESS.md#c0541), [C0577](IMPLEMENTATION_PROGRESS.md#c0577), [C0578](IMPLEMENTATION_PROGRESS.md#c0578), [C0579](IMPLEMENTATION_PROGRESS.md#c0579).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.31.0 (planned, —)

**Scope:** axilentra.stochastic — catalog and extensions — part 4.

### TODO

- [ ] Audit and deliver the 10 assigned catalog entries: [C0590](IMPLEMENTATION_PROGRESS.md#c0590), [C0591](IMPLEMENTATION_PROGRESS.md#c0591), [C0621](IMPLEMENTATION_PROGRESS.md#c0621), [C0635](IMPLEMENTATION_PROGRESS.md#c0635), [C0636](IMPLEMENTATION_PROGRESS.md#c0636), [C0673](IMPLEMENTATION_PROGRESS.md#c0673), [C0679](IMPLEMENTATION_PROGRESS.md#c0679), [C0680](IMPLEMENTATION_PROGRESS.md#c0680), [C0681](IMPLEMENTATION_PROGRESS.md#c0681), [E0296](IMPLEMENTATION_PROGRESS.md#e0296).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.32.0 (planned, —)

**Scope:** axilentra.spectral — catalog and extensions.

### TODO

- [ ] Audit and deliver the 18 assigned catalog entries: [C0021](IMPLEMENTATION_PROGRESS.md#c0021), [C0065](IMPLEMENTATION_PROGRESS.md#c0065), [C0196](IMPLEMENTATION_PROGRESS.md#c0196), [C0471](IMPLEMENTATION_PROGRESS.md#c0471), [C0499](IMPLEMENTATION_PROGRESS.md#c0499), [C0637](IMPLEMENTATION_PROGRESS.md#c0637), [C0694](IMPLEMENTATION_PROGRESS.md#c0694), [C0695](IMPLEMENTATION_PROGRESS.md#c0695), [C0749](IMPLEMENTATION_PROGRESS.md#c0749), [C0098](IMPLEMENTATION_PROGRESS.md#c0098), [C0217](IMPLEMENTATION_PROGRESS.md#c0217), [C0266](IMPLEMENTATION_PROGRESS.md#c0266), [C0267](IMPLEMENTATION_PROGRESS.md#c0267), [C0500](IMPLEMENTATION_PROGRESS.md#c0500), [C0501](IMPLEMENTATION_PROGRESS.md#c0501), [C0503](IMPLEMENTATION_PROGRESS.md#c0503), [C0592](IMPLEMENTATION_PROGRESS.md#c0592), [C0699](IMPLEMENTATION_PROGRESS.md#c0699).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.33.0 (planned, —)

**Scope:** axilentra.fractals — catalog and extensions.

### TODO

- [ ] Audit and deliver the 21 assigned catalog entries: [C0099](IMPLEMENTATION_PROGRESS.md#c0099), [C0233](IMPLEMENTATION_PROGRESS.md#c0233), [C0276](IMPLEMENTATION_PROGRESS.md#c0276), [C0384](IMPLEMENTATION_PROGRESS.md#c0384), [C0385](IMPLEMENTATION_PROGRESS.md#c0385), [C0386](IMPLEMENTATION_PROGRESS.md#c0386), [C0387](IMPLEMENTATION_PROGRESS.md#c0387), [C0410](IMPLEMENTATION_PROGRESS.md#c0410), [C0032](IMPLEMENTATION_PROGRESS.md#c0032), [C0033](IMPLEMENTATION_PROGRESS.md#c0033), [C0218](IMPLEMENTATION_PROGRESS.md#c0218), [C0236](IMPLEMENTATION_PROGRESS.md#c0236), [C0374](IMPLEMENTATION_PROGRESS.md#c0374), [C0407](IMPLEMENTATION_PROGRESS.md#c0407), [C0408](IMPLEMENTATION_PROGRESS.md#c0408), [C0409](IMPLEMENTATION_PROGRESS.md#c0409), [C0411](IMPLEMENTATION_PROGRESS.md#c0411), [C0647](IMPLEMENTATION_PROGRESS.md#c0647), [C0751](IMPLEMENTATION_PROGRESS.md#c0751), [C0752](IMPLEMENTATION_PROGRESS.md#c0752), [C0759](IMPLEMENTATION_PROGRESS.md#c0759).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.34.0 (planned, —)

**Scope:** axilentra.rmt — catalog and extensions.

### TODO

- [ ] Audit and deliver the 17 assigned catalog entries: [C0689](IMPLEMENTATION_PROGRESS.md#c0689), [C0161](IMPLEMENTATION_PROGRESS.md#c0161), [C0163](IMPLEMENTATION_PROGRESS.md#c0163), [C0164](IMPLEMENTATION_PROGRESS.md#c0164), [C0219](IMPLEMENTATION_PROGRESS.md#c0219), [C0220](IMPLEMENTATION_PROGRESS.md#c0220), [C0289](IMPLEMENTATION_PROGRESS.md#c0289), [C0310](IMPLEMENTATION_PROGRESS.md#c0310), [C0350](IMPLEMENTATION_PROGRESS.md#c0350), [C0358](IMPLEMENTATION_PROGRESS.md#c0358), [C0428](IMPLEMENTATION_PROGRESS.md#c0428), [C0443](IMPLEMENTATION_PROGRESS.md#c0443), [C0512](IMPLEMENTATION_PROGRESS.md#c0512), [C0514](IMPLEMENTATION_PROGRESS.md#c0514), [C0576](IMPLEMENTATION_PROGRESS.md#c0576), [C0622](IMPLEMENTATION_PROGRESS.md#c0622), [C0623](IMPLEMENTATION_PROGRESS.md#c0623).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.35.0 (planned, —)

**Scope:** axilentra.information — catalog and extensions.

### TODO

- [ ] Audit and deliver the 24 assigned catalog entries: [C0091](IMPLEMENTATION_PROGRESS.md#c0091), [C0176](IMPLEMENTATION_PROGRESS.md#c0176), [C0177](IMPLEMENTATION_PROGRESS.md#c0177), [C0178](IMPLEMENTATION_PROGRESS.md#c0178), [C0283](IMPLEMENTATION_PROGRESS.md#c0283), [C0294](IMPLEMENTATION_PROGRESS.md#c0294), [C0306](IMPLEMENTATION_PROGRESS.md#c0306), [C0419](IMPLEMENTATION_PROGRESS.md#c0419), [C0452](IMPLEMENTATION_PROGRESS.md#c0452), [C0462](IMPLEMENTATION_PROGRESS.md#c0462), [C0472](IMPLEMENTATION_PROGRESS.md#c0472), [C0539](IMPLEMENTATION_PROGRESS.md#c0539), [C0596](IMPLEMENTATION_PROGRESS.md#c0596), [C0624](IMPLEMENTATION_PROGRESS.md#c0624), [C0692](IMPLEMENTATION_PROGRESS.md#c0692), [C0124](IMPLEMENTATION_PROGRESS.md#c0124), [C0205](IMPLEMENTATION_PROGRESS.md#c0205), [C0206](IMPLEMENTATION_PROGRESS.md#c0206), [C0379](IMPLEMENTATION_PROGRESS.md#c0379), [C0415](IMPLEMENTATION_PROGRESS.md#c0415), [C0433](IMPLEMENTATION_PROGRESS.md#c0433), [C0588](IMPLEMENTATION_PROGRESS.md#c0588), [C0693](IMPLEMENTATION_PROGRESS.md#c0693), [C0765](IMPLEMENTATION_PROGRESS.md#c0765).
- [ ] Add the general Csiszár f-divergence, the Pearson chi-square and Jeffreys divergences, and the Jensen–Shannon distance (the square root of the divergence) to `axilentra.information`. Test the general function against the special cases, including the Kullback–Leibler divergence and the total variation of 0.6.0. References: [Sason and Verdú, 2016](https://doi.org/10.1109/TIT.2016.2603151); [Endres and Schindelin, 2003](https://doi.org/10.1109/TIT.2003.813506). Entries: [E0378](IMPLEMENTATION_PROGRESS.md#e0378), [E0379](IMPLEMENTATION_PROGRESS.md#e0379), [E0380](IMPLEMENTATION_PROGRESS.md#e0380), [E0381](IMPLEMENTATION_PROGRESS.md#e0381).
- [ ] Add the integral probability metric for a finite set of test functions to `axilentra.information`. For an infinite class, refer to the methods with a direct solution: total variation, Wasserstein-1, Kolmogorov–Smirnov, and maximum mean discrepancy. Reference: [Sriperumbudur et al., 2012](https://doi.org/10.1214/12-EJS722). Entry: [E0382](IMPLEMENTATION_PROGRESS.md#e0382).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] The f-divergence family, the Jensen–Shannon distance, and the integral probability metric are delivered under their extension IDs, or explicitly dispositioned with rationale.
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.36.0 (planned, —)

**Scope:** axilentra.dynamics — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0095](IMPLEMENTATION_PROGRESS.md#c0095), [C0142](IMPLEMENTATION_PROGRESS.md#c0142), [C0158](IMPLEMENTATION_PROGRESS.md#c0158), [C0304](IMPLEMENTATION_PROGRESS.md#c0304), [C0340](IMPLEMENTATION_PROGRESS.md#c0340), [C0414](IMPLEMENTATION_PROGRESS.md#c0414), [C0442](IMPLEMENTATION_PROGRESS.md#c0442), [C0531](IMPLEMENTATION_PROGRESS.md#c0531), [C0532](IMPLEMENTATION_PROGRESS.md#c0532), [C0533](IMPLEMENTATION_PROGRESS.md#c0533), [C0583](IMPLEMENTATION_PROGRESS.md#c0583), [C0614](IMPLEMENTATION_PROGRESS.md#c0614), [C0639](IMPLEMENTATION_PROGRESS.md#c0639), [C0760](IMPLEMENTATION_PROGRESS.md#c0760), [C0017](IMPLEMENTATION_PROGRESS.md#c0017), [C0019](IMPLEMENTATION_PROGRESS.md#c0019), [C0063](IMPLEMENTATION_PROGRESS.md#c0063), [E0001](IMPLEMENTATION_PROGRESS.md#e0001), [C0076](IMPLEMENTATION_PROGRESS.md#c0076), [C0103](IMPLEMENTATION_PROGRESS.md#c0103), [C0104](IMPLEMENTATION_PROGRESS.md#c0104), [C0152](IMPLEMENTATION_PROGRESS.md#c0152), [E0002](IMPLEMENTATION_PROGRESS.md#e0002), [E0003](IMPLEMENTATION_PROGRESS.md#e0003), [E0004](IMPLEMENTATION_PROGRESS.md#e0004).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.37.0 (planned, —)

**Scope:** axilentra.dynamics — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 14 assigned catalog entries: [C0293](IMPLEMENTATION_PROGRESS.md#c0293), [E0005](IMPLEMENTATION_PROGRESS.md#e0005), [C0403](IMPLEMENTATION_PROGRESS.md#c0403), [C0488](IMPLEMENTATION_PROGRESS.md#c0488), [E0006](IMPLEMENTATION_PROGRESS.md#e0006), [C0530](IMPLEMENTATION_PROGRESS.md#c0530), [C0542](IMPLEMENTATION_PROGRESS.md#c0542), [C0604](IMPLEMENTATION_PROGRESS.md#c0604), [C0642](IMPLEMENTATION_PROGRESS.md#c0642), [C0643](IMPLEMENTATION_PROGRESS.md#c0643), [C0665](IMPLEMENTATION_PROGRESS.md#c0665), [C0674](IMPLEMENTATION_PROGRESS.md#c0674), [C0675](IMPLEMENTATION_PROGRESS.md#c0675), [E0007](IMPLEMENTATION_PROGRESS.md#e0007).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.38.0 (planned, —)

**Scope:** axilentra.geometry — catalog and extensions.

### TODO

- [ ] Audit and deliver the 14 assigned catalog entries: [C0284](IMPLEMENTATION_PROGRESS.md#c0284), [C0356](IMPLEMENTATION_PROGRESS.md#c0356), [C0438](IMPLEMENTATION_PROGRESS.md#c0438), [C0439](IMPLEMENTATION_PROGRESS.md#c0439), [E0087](IMPLEMENTATION_PROGRESS.md#e0087), [C0122](IMPLEMENTATION_PROGRESS.md#c0122), [E0088](IMPLEMENTATION_PROGRESS.md#e0088), [C0207](IMPLEMENTATION_PROGRESS.md#c0207), [C0222](IMPLEMENTATION_PROGRESS.md#c0222), [E0089](IMPLEMENTATION_PROGRESS.md#e0089), [C0429](IMPLEMENTATION_PROGRESS.md#c0429), [C0548](IMPLEMENTATION_PROGRESS.md#c0548), [E0090](IMPLEMENTATION_PROGRESS.md#e0090), [C0700](IMPLEMENTATION_PROGRESS.md#c0700).
- [ ] Add the Fisher–Rao distance between probability distributions to `axilentra.geometry`. It is separate from the cataloged variant for positive definite matrices. Reference: [Rao, 2009](https://doi.org/10.4249/scholarpedia.7085). Entry: [E0383](IMPLEMENTATION_PROGRESS.md#e0383).
- [ ] Deliver the Bures–Wasserstein distance between real positive semidefinite matrices as part of the Bures–Wasserstein entry above. 0.69.0 extends it to complex matrices. Reference: [Bhatia, Jain and Lim, 2019](https://doi.org/10.1016/j.exmath.2018.01.002).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] The Fisher–Rao distance between distributions is delivered under its extension ID, and the Bures–Wasserstein distance under its catalog ID, or explicitly dispositioned with rationale.
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.39.0 (planned, —)

**Scope:** axilentra.transport — catalog and extensions.

### TODO

- [ ] Audit and deliver the 9 assigned catalog entries: [C0244](IMPLEMENTATION_PROGRESS.md#c0244), [C0445](IMPLEMENTATION_PROGRESS.md#c0445), [C0617](IMPLEMENTATION_PROGRESS.md#c0617), [C0703](IMPLEMENTATION_PROGRESS.md#c0703), [C0742](IMPLEMENTATION_PROGRESS.md#c0742), [C0743](IMPLEMENTATION_PROGRESS.md#c0743), [C0144](IMPLEMENTATION_PROGRESS.md#c0144), [C0602](IMPLEMENTATION_PROGRESS.md#c0602), [C0747](IMPLEMENTATION_PROGRESS.md#c0747).
- [ ] Add the Sinkhorn divergence and the Prokhorov distance to `axilentra.transport`. The Prokhorov distance is here because, for finite samples, it can be found from a coupling. Reference for the Sinkhorn divergence: [Feydy et al., 2019](https://doi.org/10.48550/arXiv.1810.08278); for the Prokhorov distance: [Gibbs and Su, 2002](https://doi.org/10.1111/j.1751-5823.2002.tb00178.x). Entries: [E0384](IMPLEMENTATION_PROGRESS.md#e0384), [E0385](IMPLEMENTATION_PROGRESS.md#e0385).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] The Sinkhorn divergence and the Prokhorov distance are delivered under their extension IDs, or explicitly dispositioned with rationale.
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.40.0 (planned, —)

**Scope:** axilentra.topology — catalog and extensions.

### TODO

- [ ] Audit and deliver the 18 assigned catalog entries: [C0061](IMPLEMENTATION_PROGRESS.md#c0061), [C0071](IMPLEMENTATION_PROGRESS.md#c0071), [C0357](IMPLEMENTATION_PROGRESS.md#c0357), [C0473](IMPLEMENTATION_PROGRESS.md#c0473), [C0474](IMPLEMENTATION_PROGRESS.md#c0474), [C0475](IMPLEMENTATION_PROGRESS.md#c0475), [C0713](IMPLEMENTATION_PROGRESS.md#c0713), [C0744](IMPLEMENTATION_PROGRESS.md#c0744), [C0764](IMPLEMENTATION_PROGRESS.md#c0764), [C0022](IMPLEMENTATION_PROGRESS.md#c0022), [C0149](IMPLEMENTATION_PROGRESS.md#c0149), [C0271](IMPLEMENTATION_PROGRESS.md#c0271), [C0272](IMPLEMENTATION_PROGRESS.md#c0272), [C0404](IMPLEMENTATION_PROGRESS.md#c0404), [C0476](IMPLEMENTATION_PROGRESS.md#c0476), [C0608](IMPLEMENTATION_PROGRESS.md#c0608), [C0685](IMPLEMENTATION_PROGRESS.md#c0685), [C0686](IMPLEMENTATION_PROGRESS.md#c0686).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.41.0 (planned, —)

**Scope:** axilentra.networks — catalog and extensions.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0051](IMPLEMENTATION_PROGRESS.md#c0051), [C0085](IMPLEMENTATION_PROGRESS.md#c0085), [C0242](IMPLEMENTATION_PROGRESS.md#c0242), [C0265](IMPLEMENTATION_PROGRESS.md#c0265), [C0274](IMPLEMENTATION_PROGRESS.md#c0274), [C0278](IMPLEMENTATION_PROGRESS.md#c0278), [C0392](IMPLEMENTATION_PROGRESS.md#c0392), [C0457](IMPLEMENTATION_PROGRESS.md#c0457), [C0716](IMPLEMENTATION_PROGRESS.md#c0716), [C0062](IMPLEMENTATION_PROGRESS.md#c0062), [C0080](IMPLEMENTATION_PROGRESS.md#c0080), [E0105](IMPLEMENTATION_PROGRESS.md#e0105), [C0140](IMPLEMENTATION_PROGRESS.md#c0140), [C0143](IMPLEMENTATION_PROGRESS.md#c0143), [E0106](IMPLEMENTATION_PROGRESS.md#e0106), [E0107](IMPLEMENTATION_PROGRESS.md#e0107), [E0108](IMPLEMENTATION_PROGRESS.md#e0108), [E0109](IMPLEMENTATION_PROGRESS.md#e0109), [C0412](IMPLEMENTATION_PROGRESS.md#c0412), [C0470](IMPLEMENTATION_PROGRESS.md#c0470), [C0481](IMPLEMENTATION_PROGRESS.md#c0481), [C0549](IMPLEMENTATION_PROGRESS.md#c0549), [E0110](IMPLEMENTATION_PROGRESS.md#e0110), [C0625](IMPLEMENTATION_PROGRESS.md#c0625), [C0684](IMPLEMENTATION_PROGRESS.md#c0684).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.42.0 (planned, —)

**Scope:** axilentra.tensors — catalog and extensions.

### TODO

- [ ] Audit and deliver the 9 assigned catalog entries: [C0116](IMPLEMENTATION_PROGRESS.md#c0116), [C0671](IMPLEMENTATION_PROGRESS.md#c0671), [E0327](IMPLEMENTATION_PROGRESS.md#e0327), [E0328](IMPLEMENTATION_PROGRESS.md#e0328), [E0329](IMPLEMENTATION_PROGRESS.md#e0329), [C0672](IMPLEMENTATION_PROGRESS.md#c0672), [E0330](IMPLEMENTATION_PROGRESS.md#e0330), [E0331](IMPLEMENTATION_PROGRESS.md#e0331), [E0332](IMPLEMENTATION_PROGRESS.md#e0332).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.43.0 (planned, —)

**Scope:** axilentra.optimization — catalog and extensions.

### TODO

- [ ] Audit and deliver the 21 assigned catalog entries: [C0010](IMPLEMENTATION_PROGRESS.md#c0010), [C0054](IMPLEMENTATION_PROGRESS.md#c0054), [C0121](IMPLEMENTATION_PROGRESS.md#c0121), [C0396](IMPLEMENTATION_PROGRESS.md#c0396), [C0447](IMPLEMENTATION_PROGRESS.md#c0447), [C0464](IMPLEMENTATION_PROGRESS.md#c0464), [C0495](IMPLEMENTATION_PROGRESS.md#c0495), [C0496](IMPLEMENTATION_PROGRESS.md#c0496), [C0572](IMPLEMENTATION_PROGRESS.md#c0572), [C0606](IMPLEMENTATION_PROGRESS.md#c0606), [C0618](IMPLEMENTATION_PROGRESS.md#c0618), [C0145](IMPLEMENTATION_PROGRESS.md#c0145), [C0247](IMPLEMENTATION_PROGRESS.md#c0247), [C0381](IMPLEMENTATION_PROGRESS.md#c0381), [E0139](IMPLEMENTATION_PROGRESS.md#e0139), [E0140](IMPLEMENTATION_PROGRESS.md#e0140), [C0444](IMPLEMENTATION_PROGRESS.md#c0444), [C0446](IMPLEMENTATION_PROGRESS.md#c0446), [E0141](IMPLEMENTATION_PROGRESS.md#e0141), [C0638](IMPLEMENTATION_PROGRESS.md#c0638), [C0745](IMPLEMENTATION_PROGRESS.md#c0745).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.44.0 (planned, —)

**Scope:** axilentra.extremes — catalog and extensions.

### TODO

- [ ] Audit and deliver the 17 assigned catalog entries: [C0186](IMPLEMENTATION_PROGRESS.md#c0186), [C0232](IMPLEMENTATION_PROGRESS.md#c0232), [C0235](IMPLEMENTATION_PROGRESS.md#c0235), [C0487](IMPLEMENTATION_PROGRESS.md#c0487), [C0090](IMPLEMENTATION_PROGRESS.md#c0090), [C0129](IMPLEMENTATION_PROGRESS.md#c0129), [C0192](IMPLEMENTATION_PROGRESS.md#c0192), [C0193](IMPLEMENTATION_PROGRESS.md#c0193), [C0194](IMPLEMENTATION_PROGRESS.md#c0194), [C0261](IMPLEMENTATION_PROGRESS.md#c0261), [C0268](IMPLEMENTATION_PROGRESS.md#c0268), [C0317](IMPLEMENTATION_PROGRESS.md#c0317), [C0416](IMPLEMENTATION_PROGRESS.md#c0416), [C0479](IMPLEMENTATION_PROGRESS.md#c0479), [C0537](IMPLEMENTATION_PROGRESS.md#c0537), [C0663](IMPLEMENTATION_PROGRESS.md#c0663), [C0664](IMPLEMENTATION_PROGRESS.md#c0664).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.45.0 (planned, —)

**Scope:** axilentra.survival — catalog and extensions.

### TODO

- [ ] Audit and deliver the 9 assigned catalog entries: [C0006](IMPLEMENTATION_PROGRESS.md#c0006), [C0086](IMPLEMENTATION_PROGRESS.md#c0086), [C0101](IMPLEMENTATION_PROGRESS.md#c0101), [C0300](IMPLEMENTATION_PROGRESS.md#c0300), [C0653](IMPLEMENTATION_PROGRESS.md#c0653), [C0654](IMPLEMENTATION_PROGRESS.md#c0654), [C0656](IMPLEMENTATION_PROGRESS.md#c0656), [C0755](IMPLEMENTATION_PROGRESS.md#c0755), [C0655](IMPLEMENTATION_PROGRESS.md#c0655).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.46.0 (planned, —)

**Scope:** axilentra.anomalies — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0110](IMPLEMENTATION_PROGRESS.md#c0110), [C0231](IMPLEMENTATION_PROGRESS.md#c0231), [C0246](IMPLEMENTATION_PROGRESS.md#c0246), [C0353](IMPLEMENTATION_PROGRESS.md#c0353), [C0377](IMPLEMENTATION_PROGRESS.md#c0377), [C0458](IMPLEMENTATION_PROGRESS.md#c0458), [C0469](IMPLEMENTATION_PROGRESS.md#c0469), [C0551](IMPLEMENTATION_PROGRESS.md#c0551), [C0042](IMPLEMENTATION_PROGRESS.md#c0042), [C0044](IMPLEMENTATION_PROGRESS.md#c0044), [C0047](IMPLEMENTATION_PROGRESS.md#c0047), [C0052](IMPLEMENTATION_PROGRESS.md#c0052), [C0053](IMPLEMENTATION_PROGRESS.md#c0053), [C0060](IMPLEMENTATION_PROGRESS.md#c0060), [C0081](IMPLEMENTATION_PROGRESS.md#c0081), [C0083](IMPLEMENTATION_PROGRESS.md#c0083), [C0084](IMPLEMENTATION_PROGRESS.md#c0084), [C0154](IMPLEMENTATION_PROGRESS.md#c0154), [C0155](IMPLEMENTATION_PROGRESS.md#c0155), [C0239](IMPLEMENTATION_PROGRESS.md#c0239), [C0264](IMPLEMENTATION_PROGRESS.md#c0264), [C0320](IMPLEMENTATION_PROGRESS.md#c0320), [C0400](IMPLEMENTATION_PROGRESS.md#c0400), [C0405](IMPLEMENTATION_PROGRESS.md#c0405), [C0477](IMPLEMENTATION_PROGRESS.md#c0477).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.47.0 (planned, —)

**Scope:** axilentra.anomalies — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 9 assigned catalog entries: [C0598](IMPLEMENTATION_PROGRESS.md#c0598), [C0599](IMPLEMENTATION_PROGRESS.md#c0599), [C0600](IMPLEMENTATION_PROGRESS.md#c0600), [C0609](IMPLEMENTATION_PROGRESS.md#c0609), [C0619](IMPLEMENTATION_PROGRESS.md#c0619), [C0620](IMPLEMENTATION_PROGRESS.md#c0620), [C0739](IMPLEMENTATION_PROGRESS.md#c0739), [C0746](IMPLEMENTATION_PROGRESS.md#c0746), [C0750](IMPLEMENTATION_PROGRESS.md#c0750).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.48.0 (planned, —)

**Scope:** axilentra.causal — catalog and extensions.

### TODO

- [ ] Audit and deliver the 7 assigned catalog entries: [C0322](IMPLEMENTATION_PROGRESS.md#c0322), [C0339](IMPLEMENTATION_PROGRESS.md#c0339), [C0432](IMPLEMENTATION_PROGRESS.md#c0432), [C0467](IMPLEMENTATION_PROGRESS.md#c0467), [C0078](IMPLEMENTATION_PROGRESS.md#c0078), [C0151](IMPLEMENTATION_PROGRESS.md#c0151), [C0288](IMPLEMENTATION_PROGRESS.md#c0288).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.49.0 (planned, —)

**Scope:** axilentra.synthetic — catalog.

### TODO

- [ ] Audit and deliver the 17 assigned catalog entries: [C0007](IMPLEMENTATION_PROGRESS.md#c0007), [C0008](IMPLEMENTATION_PROGRESS.md#c0008), [C0009](IMPLEMENTATION_PROGRESS.md#c0009), [C0066](IMPLEMENTATION_PROGRESS.md#c0066), [C0070](IMPLEMENTATION_PROGRESS.md#c0070), [C0507](IMPLEMENTATION_PROGRESS.md#c0507), [C0607](IMPLEMENTATION_PROGRESS.md#c0607), [C0005](IMPLEMENTATION_PROGRESS.md#c0005), [C0097](IMPLEMENTATION_PROGRESS.md#c0097), [C0198](IMPLEMENTATION_PROGRESS.md#c0198), [C0270](IMPLEMENTATION_PROGRESS.md#c0270), [C0281](IMPLEMENTATION_PROGRESS.md#c0281), [C0402](IMPLEMENTATION_PROGRESS.md#c0402), [C0413](IMPLEMENTATION_PROGRESS.md#c0413), [C0516](IMPLEMENTATION_PROGRESS.md#c0516), [C0601](IMPLEMENTATION_PROGRESS.md#c0601), [C0649](IMPLEMENTATION_PROGRESS.md#c0649).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.50.0 (planned, —)

**Scope:** axilentra.synthetic — extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [E0297](IMPLEMENTATION_PROGRESS.md#e0297), [E0298](IMPLEMENTATION_PROGRESS.md#e0298), [E0299](IMPLEMENTATION_PROGRESS.md#e0299), [E0300](IMPLEMENTATION_PROGRESS.md#e0300), [E0301](IMPLEMENTATION_PROGRESS.md#e0301), [E0302](IMPLEMENTATION_PROGRESS.md#e0302), [E0303](IMPLEMENTATION_PROGRESS.md#e0303), [E0304](IMPLEMENTATION_PROGRESS.md#e0304), [E0305](IMPLEMENTATION_PROGRESS.md#e0305), [E0306](IMPLEMENTATION_PROGRESS.md#e0306), [E0307](IMPLEMENTATION_PROGRESS.md#e0307), [E0308](IMPLEMENTATION_PROGRESS.md#e0308), [E0309](IMPLEMENTATION_PROGRESS.md#e0309), [E0310](IMPLEMENTATION_PROGRESS.md#e0310), [E0311](IMPLEMENTATION_PROGRESS.md#e0311), [E0312](IMPLEMENTATION_PROGRESS.md#e0312), [E0313](IMPLEMENTATION_PROGRESS.md#e0313), [E0314](IMPLEMENTATION_PROGRESS.md#e0314), [E0315](IMPLEMENTATION_PROGRESS.md#e0315), [E0316](IMPLEMENTATION_PROGRESS.md#e0316), [E0317](IMPLEMENTATION_PROGRESS.md#e0317), [E0318](IMPLEMENTATION_PROGRESS.md#e0318), [E0319](IMPLEMENTATION_PROGRESS.md#e0319), [E0320](IMPLEMENTATION_PROGRESS.md#e0320), [E0321](IMPLEMENTATION_PROGRESS.md#e0321).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.51.0 (planned, —)

**Scope:** axilentra.synthetic — extensions — part 2.

### TODO

- [ ] Audit and deliver the 5 assigned catalog entries: [E0322](IMPLEMENTATION_PROGRESS.md#e0322), [E0323](IMPLEMENTATION_PROGRESS.md#e0323), [E0324](IMPLEMENTATION_PROGRESS.md#e0324), [E0325](IMPLEMENTATION_PROGRESS.md#e0325), [E0326](IMPLEMENTATION_PROGRESS.md#e0326).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.52.0 (planned, —)

**Scope:** axilentra.risk — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0087](IMPLEMENTATION_PROGRESS.md#c0087), [C0100](IMPLEMENTATION_PROGRESS.md#c0100), [C0133](IMPLEMENTATION_PROGRESS.md#c0133), [C0181](IMPLEMENTATION_PROGRESS.md#c0181), [C0190](IMPLEMENTATION_PROGRESS.md#c0190), [C0337](IMPLEMENTATION_PROGRESS.md#c0337), [C0359](IMPLEMENTATION_PROGRESS.md#c0359), [C0378](IMPLEMENTATION_PROGRESS.md#c0378), [C0440](IMPLEMENTATION_PROGRESS.md#c0440), [C0633](IMPLEMENTATION_PROGRESS.md#c0633), [C0682](IMPLEMENTATION_PROGRESS.md#c0682), [C0702](IMPLEMENTATION_PROGRESS.md#c0702), [C0704](IMPLEMENTATION_PROGRESS.md#c0704), [C0707](IMPLEMENTATION_PROGRESS.md#c0707), [C0766](IMPLEMENTATION_PROGRESS.md#c0766), [C0046](IMPLEMENTATION_PROGRESS.md#c0046), [C0089](IMPLEMENTATION_PROGRESS.md#c0089), [C0102](IMPLEMENTATION_PROGRESS.md#c0102), [C0114](IMPLEMENTATION_PROGRESS.md#c0114), [C0120](IMPLEMENTATION_PROGRESS.md#c0120), [C0128](IMPLEMENTATION_PROGRESS.md#c0128), [C0130](IMPLEMENTATION_PROGRESS.md#c0130), [C0134](IMPLEMENTATION_PROGRESS.md#c0134), [C0135](IMPLEMENTATION_PROGRESS.md#c0135), [C0136](IMPLEMENTATION_PROGRESS.md#c0136).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.53.0 (planned, —)

**Scope:** axilentra.risk — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0137](IMPLEMENTATION_PROGRESS.md#c0137), [C0138](IMPLEMENTATION_PROGRESS.md#c0138), [C0148](IMPLEMENTATION_PROGRESS.md#c0148), [C0160](IMPLEMENTATION_PROGRESS.md#c0160), [C0165](IMPLEMENTATION_PROGRESS.md#c0165), [C0200](IMPLEMENTATION_PROGRESS.md#c0200), [C0214](IMPLEMENTATION_PROGRESS.md#c0214), [C0307](IMPLEMENTATION_PROGRESS.md#c0307), [C0323](IMPLEMENTATION_PROGRESS.md#c0323), [C0325](IMPLEMENTATION_PROGRESS.md#c0325), [C0326](IMPLEMENTATION_PROGRESS.md#c0326), [C0329](IMPLEMENTATION_PROGRESS.md#c0329), [C0331](IMPLEMENTATION_PROGRESS.md#c0331), [C0420](IMPLEMENTATION_PROGRESS.md#c0420), [C0515](IMPLEMENTATION_PROGRESS.md#c0515), [C0547](IMPLEMENTATION_PROGRESS.md#c0547), [C0552](IMPLEMENTATION_PROGRESS.md#c0552), [C0553](IMPLEMENTATION_PROGRESS.md#c0553), [C0554](IMPLEMENTATION_PROGRESS.md#c0554), [C0555](IMPLEMENTATION_PROGRESS.md#c0555), [C0556](IMPLEMENTATION_PROGRESS.md#c0556), [C0557](IMPLEMENTATION_PROGRESS.md#c0557), [C0558](IMPLEMENTATION_PROGRESS.md#c0558), [C0559](IMPLEMENTATION_PROGRESS.md#c0559), [C0560](IMPLEMENTATION_PROGRESS.md#c0560).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.54.0 (planned, —)

**Scope:** axilentra.risk — catalog and extensions — part 3.

### TODO

- [ ] Audit and deliver the 20 assigned catalog entries: [C0561](IMPLEMENTATION_PROGRESS.md#c0561), [C0562](IMPLEMENTATION_PROGRESS.md#c0562), [C0563](IMPLEMENTATION_PROGRESS.md#c0563), [C0564](IMPLEMENTATION_PROGRESS.md#c0564), [C0565](IMPLEMENTATION_PROGRESS.md#c0565), [C0566](IMPLEMENTATION_PROGRESS.md#c0566), [C0567](IMPLEMENTATION_PROGRESS.md#c0567), [C0570](IMPLEMENTATION_PROGRESS.md#c0570), [C0571](IMPLEMENTATION_PROGRESS.md#c0571), [E0149](IMPLEMENTATION_PROGRESS.md#e0149), [C0585](IMPLEMENTATION_PROGRESS.md#c0585), [C0626](IMPLEMENTATION_PROGRESS.md#c0626), [C0627](IMPLEMENTATION_PROGRESS.md#c0627), [C0640](IMPLEMENTATION_PROGRESS.md#c0640), [C0641](IMPLEMENTATION_PROGRESS.md#c0641), [C0646](IMPLEMENTATION_PROGRESS.md#c0646), [C0683](IMPLEMENTATION_PROGRESS.md#c0683), [C0712](IMPLEMENTATION_PROGRESS.md#c0712), [C0757](IMPLEMENTATION_PROGRESS.md#c0757), [E0150](IMPLEMENTATION_PROGRESS.md#e0150).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.55.0 (planned, —)

**Scope:** axilentra.finance.returns — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0109](IMPLEMENTATION_PROGRESS.md#c0109), [C0346](IMPLEMENTATION_PROGRESS.md#c0346), [C0613](IMPLEMENTATION_PROGRESS.md#c0613), [C0001](IMPLEMENTATION_PROGRESS.md#c0001), [C0002](IMPLEMENTATION_PROGRESS.md#c0002), [C0075](IMPLEMENTATION_PROGRESS.md#c0075), [C0093](IMPLEMENTATION_PROGRESS.md#c0093), [C0108](IMPLEMENTATION_PROGRESS.md#c0108), [C0132](IMPLEMENTATION_PROGRESS.md#c0132), [C0185](IMPLEMENTATION_PROGRESS.md#c0185), [C0188](IMPLEMENTATION_PROGRESS.md#c0188), [C0195](IMPLEMENTATION_PROGRESS.md#c0195), [C0212](IMPLEMENTATION_PROGRESS.md#c0212), [C0223](IMPLEMENTATION_PROGRESS.md#c0223), [C0280](IMPLEMENTATION_PROGRESS.md#c0280), [C0287](IMPLEMENTATION_PROGRESS.md#c0287), [C0324](IMPLEMENTATION_PROGRESS.md#c0324), [C0330](IMPLEMENTATION_PROGRESS.md#c0330), [C0332](IMPLEMENTATION_PROGRESS.md#c0332), [C0335](IMPLEMENTATION_PROGRESS.md#c0335), [C0367](IMPLEMENTATION_PROGRESS.md#c0367), [C0454](IMPLEMENTATION_PROGRESS.md#c0454), [C0518](IMPLEMENTATION_PROGRESS.md#c0518), [C0544](IMPLEMENTATION_PROGRESS.md#c0544), [C0546](IMPLEMENTATION_PROGRESS.md#c0546).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.56.0 (planned, —)

**Scope:** axilentra.finance.returns — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 10 assigned catalog entries: [C0605](IMPLEMENTATION_PROGRESS.md#c0605), [C0629](IMPLEMENTATION_PROGRESS.md#c0629), [C0632](IMPLEMENTATION_PROGRESS.md#c0632), [C0688](IMPLEMENTATION_PROGRESS.md#c0688), [C0691](IMPLEMENTATION_PROGRESS.md#c0691), [C0705](IMPLEMENTATION_PROGRESS.md#c0705), [C0718](IMPLEMENTATION_PROGRESS.md#c0718), [C0719](IMPLEMENTATION_PROGRESS.md#c0719), [C0736](IMPLEMENTATION_PROGRESS.md#c0736), [C0756](IMPLEMENTATION_PROGRESS.md#c0756).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.57.0 (planned, —)

**Scope:** axilentra.finance.volume — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0131](IMPLEMENTATION_PROGRESS.md#c0131), [C0347](IMPLEMENTATION_PROGRESS.md#c0347), [C0388](IMPLEMENTATION_PROGRESS.md#c0388), [C0389](IMPLEMENTATION_PROGRESS.md#c0389), [C0434](IMPLEMENTATION_PROGRESS.md#c0434), [C0720](IMPLEMENTATION_PROGRESS.md#c0720), [C0728](IMPLEMENTATION_PROGRESS.md#c0728), [C0737](IMPLEMENTATION_PROGRESS.md#c0737), [C0738](IMPLEMENTATION_PROGRESS.md#c0738), [C0016](IMPLEMENTATION_PROGRESS.md#c0016), [C0111](IMPLEMENTATION_PROGRESS.md#c0111), [C0167](IMPLEMENTATION_PROGRESS.md#c0167), [C0179](IMPLEMENTATION_PROGRESS.md#c0179), [C0210](IMPLEMENTATION_PROGRESS.md#c0210), [C0211](IMPLEMENTATION_PROGRESS.md#c0211), [C0302](IMPLEMENTATION_PROGRESS.md#c0302), [C0497](IMPLEMENTATION_PROGRESS.md#c0497), [C0568](IMPLEMENTATION_PROGRESS.md#c0568), [C0587](IMPLEMENTATION_PROGRESS.md#c0587), [C0612](IMPLEMENTATION_PROGRESS.md#c0612), [C0687](IMPLEMENTATION_PROGRESS.md#c0687), [C0721](IMPLEMENTATION_PROGRESS.md#c0721), [C0722](IMPLEMENTATION_PROGRESS.md#c0722), [C0723](IMPLEMENTATION_PROGRESS.md#c0723), [C0724](IMPLEMENTATION_PROGRESS.md#c0724).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.58.0 (planned, —)

**Scope:** axilentra.finance.volume — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 12 assigned catalog entries: [C0725](IMPLEMENTATION_PROGRESS.md#c0725), [C0726](IMPLEMENTATION_PROGRESS.md#c0726), [C0727](IMPLEMENTATION_PROGRESS.md#c0727), [C0729](IMPLEMENTATION_PROGRESS.md#c0729), [C0730](IMPLEMENTATION_PROGRESS.md#c0730), [C0731](IMPLEMENTATION_PROGRESS.md#c0731), [C0732](IMPLEMENTATION_PROGRESS.md#c0732), [C0733](IMPLEMENTATION_PROGRESS.md#c0733), [C0734](IMPLEMENTATION_PROGRESS.md#c0734), [C0735](IMPLEMENTATION_PROGRESS.md#c0735), [C0748](IMPLEMENTATION_PROGRESS.md#c0748), [C0758](IMPLEMENTATION_PROGRESS.md#c0758).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.59.0 (planned, —)

**Scope:** axilentra.finance.volatility — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0028](IMPLEMENTATION_PROGRESS.md#c0028), [C0045](IMPLEMENTATION_PROGRESS.md#c0045), [C0162](IMPLEMENTATION_PROGRESS.md#c0162), [C0197](IMPLEMENTATION_PROGRESS.md#c0197), [C0226](IMPLEMENTATION_PROGRESS.md#c0226), [C0238](IMPLEMENTATION_PROGRESS.md#c0238), [C0259](IMPLEMENTATION_PROGRESS.md#c0259), [C0519](IMPLEMENTATION_PROGRESS.md#c0519), [C0520](IMPLEMENTATION_PROGRESS.md#c0520), [C0521](IMPLEMENTATION_PROGRESS.md#c0521), [C0529](IMPLEMENTATION_PROGRESS.md#c0529), [C0227](IMPLEMENTATION_PROGRESS.md#c0227), [C0250](IMPLEMENTATION_PROGRESS.md#c0250), [C0297](IMPLEMENTATION_PROGRESS.md#c0297), [C0460](IMPLEMENTATION_PROGRESS.md#c0460), [C0522](IMPLEMENTATION_PROGRESS.md#c0522), [C0523](IMPLEMENTATION_PROGRESS.md#c0523), [C0524](IMPLEMENTATION_PROGRESS.md#c0524), [C0525](IMPLEMENTATION_PROGRESS.md#c0525), [C0526](IMPLEMENTATION_PROGRESS.md#c0526), [C0527](IMPLEMENTATION_PROGRESS.md#c0527), [C0528](IMPLEMENTATION_PROGRESS.md#c0528), [C0534](IMPLEMENTATION_PROGRESS.md#c0534), [C0580](IMPLEMENTATION_PROGRESS.md#c0580), [C0611](IMPLEMENTATION_PROGRESS.md#c0611).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.60.0 (planned, —)

**Scope:** axilentra.finance.volatility — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 5 assigned catalog entries: [C0644](IMPLEMENTATION_PROGRESS.md#c0644), [C0645](IMPLEMENTATION_PROGRESS.md#c0645), [C0678](IMPLEMENTATION_PROGRESS.md#c0678), [C0698](IMPLEMENTATION_PROGRESS.md#c0698), [C0762](IMPLEMENTATION_PROGRESS.md#c0762).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.61.0 (planned, —)

**Scope:** axilentra.finance.orderbook — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0448](IMPLEMENTATION_PROGRESS.md#c0448), [C0450](IMPLEMENTATION_PROGRESS.md#c0450), [C0508](IMPLEMENTATION_PROGRESS.md#c0508), [C0068](IMPLEMENTATION_PROGRESS.md#c0068), [C0069](IMPLEMENTATION_PROGRESS.md#c0069), [C0072](IMPLEMENTATION_PROGRESS.md#c0072), [C0073](IMPLEMENTATION_PROGRESS.md#c0073), [C0074](IMPLEMENTATION_PROGRESS.md#c0074), [C0118](IMPLEMENTATION_PROGRESS.md#c0118), [C0182](IMPLEMENTATION_PROGRESS.md#c0182), [C0327](IMPLEMENTATION_PROGRESS.md#c0327), [C0328](IMPLEMENTATION_PROGRESS.md#c0328), [E0082](IMPLEMENTATION_PROGRESS.md#e0082), [C0390](IMPLEMENTATION_PROGRESS.md#c0390), [C0406](IMPLEMENTATION_PROGRESS.md#c0406), [C0449](IMPLEMENTATION_PROGRESS.md#c0449), [C0451](IMPLEMENTATION_PROGRESS.md#c0451), [E0083](IMPLEMENTATION_PROGRESS.md#e0083), [E0084](IMPLEMENTATION_PROGRESS.md#e0084), [C0509](IMPLEMENTATION_PROGRESS.md#c0509), [C0510](IMPLEMENTATION_PROGRESS.md#c0510), [C0511](IMPLEMENTATION_PROGRESS.md#c0511), [C0545](IMPLEMENTATION_PROGRESS.md#c0545), [E0085](IMPLEMENTATION_PROGRESS.md#e0085), [C0630](IMPLEMENTATION_PROGRESS.md#c0630).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.62.0 (planned, —)

**Scope:** axilentra.finance.orderbook — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 3 assigned catalog entries: [E0086](IMPLEMENTATION_PROGRESS.md#e0086), [C0657](IMPLEMENTATION_PROGRESS.md#c0657), [C0658](IMPLEMENTATION_PROGRESS.md#c0658).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.63.0 (planned, —)

**Scope:** axilentra.finance.execution — catalog and extensions.

### TODO

- [ ] Audit and deliver the 14 assigned catalog entries: [C0015](IMPLEMENTATION_PROGRESS.md#c0015), [C0315](IMPLEMENTATION_PROGRESS.md#c0315), [C0013](IMPLEMENTATION_PROGRESS.md#c0013), [C0020](IMPLEMENTATION_PROGRESS.md#c0020), [C0040](IMPLEMENTATION_PROGRESS.md#c0040), [E0081](IMPLEMENTATION_PROGRESS.md#e0081), [C0362](IMPLEMENTATION_PROGRESS.md#c0362), [C0363](IMPLEMENTATION_PROGRESS.md#c0363), [C0364](IMPLEMENTATION_PROGRESS.md#c0364), [C0365](IMPLEMENTATION_PROGRESS.md#c0365), [C0366](IMPLEMENTATION_PROGRESS.md#c0366), [C0395](IMPLEMENTATION_PROGRESS.md#c0395), [C0574](IMPLEMENTATION_PROGRESS.md#c0574), [C0631](IMPLEMENTATION_PROGRESS.md#c0631).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.64.0 (planned, —)

**Scope:** axilentra.finance — catalog and extensions.

### TODO

- [ ] Audit and deliver the 9 assigned catalog entries: [C0368](IMPLEMENTATION_PROGRESS.md#c0368), [C0369](IMPLEMENTATION_PROGRESS.md#c0369), [C0397](IMPLEMENTATION_PROGRESS.md#c0397), [C0535](IMPLEMENTATION_PROGRESS.md#c0535), [C0018](IMPLEMENTATION_PROGRESS.md#c0018), [C0023](IMPLEMENTATION_PROGRESS.md#c0023), [C0027](IMPLEMENTATION_PROGRESS.md#c0027), [C0183](IMPLEMENTATION_PROGRESS.md#c0183), [C0459](IMPLEMENTATION_PROGRESS.md#c0459).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.65.0 (planned, —)

**Scope:** axilentra.ml — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: [C0077](IMPLEMENTATION_PROGRESS.md#c0077), [C0113](IMPLEMENTATION_PROGRESS.md#c0113), [C0123](IMPLEMENTATION_PROGRESS.md#c0123), [C0157](IMPLEMENTATION_PROGRESS.md#c0157), [C0166](IMPLEMENTATION_PROGRESS.md#c0166), [C0175](IMPLEMENTATION_PROGRESS.md#c0175), [C0229](IMPLEMENTATION_PROGRESS.md#c0229), [C0245](IMPLEMENTATION_PROGRESS.md#c0245), [C0257](IMPLEMENTATION_PROGRESS.md#c0257), [C0318](IMPLEMENTATION_PROGRESS.md#c0318), [C0321](IMPLEMENTATION_PROGRESS.md#c0321), [C0341](IMPLEMENTATION_PROGRESS.md#c0341), [C0422](IMPLEMENTATION_PROGRESS.md#c0422), [C0425](IMPLEMENTATION_PROGRESS.md#c0425), [C0513](IMPLEMENTATION_PROGRESS.md#c0513), [C0538](IMPLEMENTATION_PROGRESS.md#c0538), [C0543](IMPLEMENTATION_PROGRESS.md#c0543), [C0550](IMPLEMENTATION_PROGRESS.md#c0550), [C0660](IMPLEMENTATION_PROGRESS.md#c0660), [C0662](IMPLEMENTATION_PROGRESS.md#c0662), [C0667](IMPLEMENTATION_PROGRESS.md#c0667), [C0669](IMPLEMENTATION_PROGRESS.md#c0669), [C0696](IMPLEMENTATION_PROGRESS.md#c0696), [C0761](IMPLEMENTATION_PROGRESS.md#c0761), [C0036](IMPLEMENTATION_PROGRESS.md#c0036).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.66.0 (planned, —)

**Scope:** axilentra.ml — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 13 assigned catalog entries: [C0115](IMPLEMENTATION_PROGRESS.md#c0115), [C0141](IMPLEMENTATION_PROGRESS.md#c0141), [C0225](IMPLEMENTATION_PROGRESS.md#c0225), [C0240](IMPLEMENTATION_PROGRESS.md#c0240), [C0241](IMPLEMENTATION_PROGRESS.md#c0241), [C0393](IMPLEMENTATION_PROGRESS.md#c0393), [C0421](IMPLEMENTATION_PROGRESS.md#c0421), [C0423](IMPLEMENTATION_PROGRESS.md#c0423), [C0424](IMPLEMENTATION_PROGRESS.md#c0424), [C0441](IMPLEMENTATION_PROGRESS.md#c0441), [C0506](IMPLEMENTATION_PROGRESS.md#c0506), [C0670](IMPLEMENTATION_PROGRESS.md#c0670), [C0709](IMPLEMENTATION_PROGRESS.md#c0709).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.67.0 (planned, —)

**Scope:** axilentra.complex — complex numbers and matrices.

### TODO

- [ ] Decide in an ADR how complex data enter the library: accepted types, precision, and the behavior of the methods that take only real numbers. Those methods must keep rejecting complex input instead of dropping the imaginary part.
- [ ] Add shared input checks for complex vectors and matrices: Hermitian, positive semidefinite, and unitary, with a documented tolerance.
- [ ] Add the basic operations: conjugate transpose, tensor (Kronecker) product, commutator, and Schatten norms. Entries: [E0386](IMPLEMENTATION_PROGRESS.md#e0386), [E0387](IMPLEMENTATION_PROGRESS.md#e0387), [E0388](IMPLEMENTATION_PROGRESS.md#e0388), [E0389](IMPLEMENTATION_PROGRESS.md#e0389).
- [ ] Add functions of Hermitian matrices through their eigenvalues: square root, power, logarithm, and exponential. Define the result for eigenvalues equal to 0. Entry: [E0390](IMPLEMENTATION_PROGRESS.md#e0390).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every method of this release is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale.
- [ ] The ADR is accepted, and tests confirm that methods for real numbers reject complex input.
- [ ] Results for real matrices agree with the existing real methods.
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.68.0 (planned, —)

**Scope:** axilentra.information.quantum — quantum states and entropies — part 1.

### TODO

- [ ] Add quantum states: validation of density matrices, pure states from vectors, partial trace, and purity. Entries: [E0391](IMPLEMENTATION_PROGRESS.md#e0391), [E0392](IMPLEMENTATION_PROGRESS.md#e0392), [E0393](IMPLEMENTATION_PROGRESS.md#e0393).
- [ ] Add the von Neumann entropy, the quantum conditional entropy, and the quantum mutual information. Entries: [E0394](IMPLEMENTATION_PROGRESS.md#e0394), [E0395](IMPLEMENTATION_PROGRESS.md#e0395), [E0396](IMPLEMENTATION_PROGRESS.md#e0396).
- [ ] Add the entanglement measures negativity and, for two qubits, concurrence. Entries: [E0397](IMPLEMENTATION_PROGRESS.md#e0397), [E0398](IMPLEMENTATION_PROGRESS.md#e0398).
- [ ] Record the conventions for all quantum releases: natural logarithms with a choice of the base, the order of subsystems, and finite dimensions only.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every method of this release is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale.
- [ ] For diagonal density matrices, the entropies agree with the classical entropies of 0.35.0.
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.69.0 (planned, —)

**Scope:** axilentra.information.quantum — distances between quantum states — part 2.

### TODO

- [ ] Add the distances based on a norm: trace, Hilbert–Schmidt, and the general Schatten distance. Reference: [Watrous, 2018](https://doi.org/10.1017/9781316848142). Entries: [E0399](IMPLEMENTATION_PROGRESS.md#e0399), [E0400](IMPLEMENTATION_PROGRESS.md#e0400), [E0401](IMPLEMENTATION_PROGRESS.md#e0401).
- [ ] Add the quantum fidelity and the distances based on it: Bures distance, Bures angle, and purified distance, and the Fubini–Study distance for pure states. Use the squared fidelity and say so, because sources differ. References: [Jozsa, 1994](https://doi.org/10.1080/09500349414552171); [Tomamichel, 2016](https://doi.org/10.1007/978-3-319-21891-5). Entries: [E0402](IMPLEMENTATION_PROGRESS.md#e0402), [E0403](IMPLEMENTATION_PROGRESS.md#e0403), [E0404](IMPLEMENTATION_PROGRESS.md#e0404), [E0405](IMPLEMENTATION_PROGRESS.md#e0405), [E0406](IMPLEMENTATION_PROGRESS.md#e0406).
- [ ] Add the quantum Hellinger distance, and document that it differs from the Bures distance. Reference: [Gibilisco and Isola, 2003](https://doi.org/10.1063/1.1598279). Entry: [E0407](IMPLEMENTATION_PROGRESS.md#e0407).
- [ ] Add the comparison by a finite set of observables (quantum observable integral probability metric). Entry: [E0408](IMPLEMENTATION_PROGRESS.md#e0408).
- [ ] Extend the Bures–Wasserstein distance of 0.38.0 to complex positive semidefinite matrices.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every method of this release is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale.
- [ ] For states that commute, the distances agree with their classical counterparts: total variation, Hellinger, and Fisher–Rao.
- [ ] Tests check the Fuchs–van de Graaf inequalities between the fidelity and the trace distance ([Fuchs and van de Graaf, 1999](https://doi.org/10.1109/18.761271)).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.70.0 (planned, —)

**Scope:** axilentra.information.quantum — quantum divergences — part 3.

### TODO

- [ ] Add the Umegaki relative entropy, the Petz–Rényi and sandwiched Rényi divergences, and the max-relative entropy. References: [Watrous, 2018](https://doi.org/10.1017/9781316848142); [Müller-Lennert et al., 2013](https://doi.org/10.1063/1.4838856); [Datta, 2009](https://doi.org/10.1109/TIT.2009.2018325). Entries: [E0409](IMPLEMENTATION_PROGRESS.md#e0409), [E0410](IMPLEMENTATION_PROGRESS.md#e0410), [E0411](IMPLEMENTATION_PROGRESS.md#e0411), [E0412](IMPLEMENTATION_PROGRESS.md#e0412).
- [ ] Add the quantum Jensen–Shannon divergence and distance. Reference: [Virosztek, 2021](https://doi.org/10.1016/j.aim.2021.107595). Entries: [E0413](IMPLEMENTATION_PROGRESS.md#e0413), [E0414](IMPLEMENTATION_PROGRESS.md#e0414).
- [ ] Add the quantum Chernoff divergence. Reference: [Audenaert et al., 2007](https://doi.org/10.1103/PhysRevLett.98.160501). Entry: [E0415](IMPLEMENTATION_PROGRESS.md#e0415).
- [ ] Define the results for states without full rank, including when a divergence is infinite.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every method of this release is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale.
- [ ] For states that commute, the divergences agree with the classical ones of 0.35.0.
- [ ] Tests check the limits of the Rényi families at the orders 1, 1/2, and infinity.
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.71.0 (planned, —)

**Scope:** axilentra.information.quantum — geometry of quantum states and embeddings — part 4.

### TODO

- [ ] Add the Petz family of monotone metrics and its members: the symmetric logarithmic derivative (SLD, Bures), right logarithmic derivative (RLD), Bogoliubov–Kubo–Mori, and geometric mean metrics. They are metric tensors at a state of full rank, not distances between two states. Reference: [Petz, 1996](https://doi.org/10.1016/0024-3795%2894%2900211-8). Entries: [E0416](IMPLEMENTATION_PROGRESS.md#e0416), [E0417](IMPLEMENTATION_PROGRESS.md#e0417), [E0418](IMPLEMENTATION_PROGRESS.md#e0418), [E0419](IMPLEMENTATION_PROGRESS.md#e0419), [E0420](IMPLEMENTATION_PROGRESS.md#e0420).
- [ ] Add the Wigner–Yanase distance. Reference: [Gibilisco and Isola, 2003](https://doi.org/10.1063/1.1598279). Entry: [E0421](IMPLEMENTATION_PROGRESS.md#e0421).
- [ ] Add the maximum mean discrepancy with a quantum kernel, computed classically from state vectors given by the user. Document that it is a metric only if the embedding separates the distributions, and that it implies no quantum advantage. Reference for the kernel: [Schuld and Killoran, 2019](https://doi.org/10.1103/PhysRevLett.122.040504). Entry: [E0422](IMPLEMENTATION_PROGRESS.md#e0422).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every method of this release is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale.
- [ ] Along commuting directions, every metric agrees with the classical Fisher information.
- [ ] The discrepancy with a quantum kernel equals the Hilbert–Schmidt distance between the mean states.
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.72.0 (planned, —)

**Scope:** axilentra.information.quantum — quantum channels — part 5.

### TODO

- [ ] Add quantum channels: the Kraus and Choi representations, the conversion between them, validation, and application to a state. Entry: [E0423](IMPLEMENTATION_PROGRESS.md#e0423).
- [ ] Select a solver for semidefinite programs and add it as an optional dependency, after an audit of its license and supported platforms.
- [ ] Add the diamond distance between channels. Reference: [Watrous, 2018](https://doi.org/10.1017/9781316848142). Entry: [E0424](IMPLEMENTATION_PROGRESS.md#e0424).
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every method of this release is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale.
- [ ] The diamond distance agrees with cases that have a known solution, and the accuracy of the solver is documented.
- [ ] Tests check that channels do not increase the trace distance between states.
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.73.0 (planned, —)

**Scope:** axilentra.information.quantum — quantum optimal transport — part 6.

### TODO

- [ ] Add the quantum Wasserstein distance of order 1 for systems of several parts. Reference: [De Palma et al., 2021](https://doi.org/10.1109/TIT.2021.3076442). Entry: [E0425](IMPLEMENTATION_PROGRESS.md#e0425).
- [ ] Add the quantum transport cost over couplings and the cost based on channels. Document that they are costs, not always distances. References: [Cole et al., 2023](https://doi.org/10.1007/s11040-023-09456-7); [De Palma and Trevisan, 2021](https://doi.org/10.1007/s00023-021-01042-3). Entries: [E0426](IMPLEMENTATION_PROGRESS.md#e0426), [E0427](IMPLEMENTATION_PROGRESS.md#e0427).
- [ ] Assess the Carlen–Maas transport distance first, because it needs an optimization over paths of states. Implement it, or defer it with a recorded reason. Reference: [Carlen and Maas, 2017](https://doi.org/10.1016/j.jfa.2017.05.003). Entry: [E0428](IMPLEMENTATION_PROGRESS.md#e0428).
- [ ] Measure how the time and memory grow with the number of subsystems, and document the practical limits.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every method of this release is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale.
- [ ] For diagonal states, the quantum Wasserstein distance of order 1 agrees with the classical one for the Hamming distance.
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.74.0 (planned, —)

**Scope:** Streaming and incremental execution.

### TODO

- [ ] Implement streaming protocol, rolling state and reset/snapshot support.
- [ ] Select eligible algorithms from registry; benchmark batch equivalence and event ordering.

### DoD

- [ ] Published support matrix and measured latency/throughput; batch equivalence within documented tolerance.
- [ ] Common Definition of Done satisfied.

## 0.75.0 (planned, —)

**Scope:** CPU acceleration.

### TODO

- [ ] Profile hotspots; add optional Numba/native CPU paths where beneficial.
- [ ] Benchmark single-thread and multicore execution with reproducible fixtures.

### DoD

- [ ] Reference agreement and measured performance/memory reports; no unsupported speed claims.
- [ ] Common Definition of Done satisfied.

## 0.78.0 (planned, —)

**Scope:** Catalog closure and integration.

### TODO

- [ ] Reconcile all 1,194 catalog entries and unresolved aliases, fragments and deferred items.
- [ ] Run cross-module pipelines, dependency and license audit, documentation build and regression benchmarks.

### DoD

- [ ] Every catalog ID has a disposition; unsupported methods clearly excluded from supported API.
- [ ] Resolve or formally reject unresolved source fragments, review possible
      overlaps, and verify definitions and relations for entries entering the
      supported API; do not require 1,194 distinct implementations.
- [ ] All published methods pass contract tests and installation matrix; release candidate accepted.
- [ ] Common Definition of Done satisfied.

## 1.0.0 (planned, —)

**Scope:** Stable public API.

### TODO

- [ ] Freeze supported public API and compatibility policy.
- [ ] Resolve release-blocking issues, complete migration guide and publish support matrix.
- [ ] Publish stable artifacts and documentation.

### DoD

- [ ] All promised stable methods pass CI and reference tests.
- [ ] No unresolved release-blocking defects; catalog gaps explicitly documented.
- [ ] Wheel and source distribution install in clean environments; release tag and changelog published.
- [ ] Common Definition of Done satisfied.
