# Axilentra — Roadmap

Small, independently testable releases. All versions are proposed, not started; completion dates remain `—` until actual release. Dates should use YYYY-MM-DD. Versions are sequential delivery targets, not a calendar promise.

Status vocabulary: `planned`, `in progress`, `blocked`, `released`. The version header records actual completion date only. Patch releases may be inserted for fixes; do not silently change catalog IDs.

See `IMPLEMENTATION_PROGRESS.md` for ID-level scope and `MILESTONES.md`. A disposition is not an implemented method; deferrals require a recorded reason and follow-up.

## Table Of Contents

- [Common Definition of Done](#common-definition-of-done)
- [0.1.0 (planned, —)](#010-planned-)
- [0.2.0 (planned, —)](#020-planned-)
- [0.3.0 (planned, —)](#030-planned-)
- [0.4.0 (planned, —)](#040-planned-)
- [0.5.0 (planned, —)](#050-planned-)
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
- [0.71.0 (planned, —)](#0710-planned-)
- [1.0.0 (planned, —)](#100-planned-)

## Common Definition of Done

For every release: scoped tests and CI pass, changelog and docs updated, versioned artifacts build and install, known limitations documented. For algorithm releases: verify numerical correctness against independent references, handle invalid inputs, audit licenses and optional dependencies, record supported backends and complexity assumptions. Benchmark claims require actual measurements.

## 0.1.0 (planned, —)

**Scope:** Project foundation.

### TODO

- [ ] Create src-layout package, pyproject.toml, license and contribution policy.
- [ ] Set supported Python/platform matrix and CI; configure formatting, linting, typing and tests.
- [ ] Create public API conventions, errors, result types, registry and stable method IDs.
- [ ] Audit original catalog: duplicates, malformed entries, families versus executable algorithms; record dispositions.

### DoD

- [ ] Clean install and import in supported CI environments.
- [ ] Registry schema and API contract tests pass.
- [ ] Eight malformed entries have explicit audit decisions or remain tracked as unresolved blockers for catalog-complete release.
- [ ] Publish a minimal release with changelog and reproducible build.
- [ ] Common Definition of Done satisfied.

## 0.2.0 (planned, —)

**Scope:** Backend and test infrastructure.

### TODO

- [ ] Implement lazy optional dependencies, adapters, native backend protocol, explicit backend override.
- [ ] Add reference fixtures, deterministic seeds, numerical tolerances and benchmark harness.
- [ ] Define capability metadata for time/memory complexity, streaming, devices and domains.

### DoD

- [ ] Missing extras produce actionable errors without breaking base import.
- [ ] Adapter and native reference implementation pass identical contract tests.
- [ ] CI verifies clean installation, no eager optional imports and reproducible fixtures.
- [ ] Common Definition of Done satisfied.

## 0.3.0 (planned, —)

**Scope:** axilentra.statistics — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: C0126, C0127, C0172, C0173, C0174, C0180, C0191, C0228, C0243, C0279, C0292, C0301, C0303, C0313, C0319, C0344, C0348, C0351, C0391, C0466, C0536, C0569, C0659, C0763, E0273.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.4.0 (planned, —)

**Scope:** axilentra.statistics — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 23 assigned catalog entries: C0088, C0092, E0274, C0169, C0275, E0275, C0305, C0316, E0276, E0277, E0278, C0345, C0349, E0279, C0427, E0280, E0281, C0502, C0573, C0575, E0282, E0283, E0284.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.5.0 (planned, —)

**Scope:** axilentra.probability — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: C0014, C0048, C0096, C0170, C0230, C0234, C0263, C0295, C0380, C0431, C0485, C0581, C0616, C0648, C0710, C0715, E0142, E0143, C0049, C0050, C0117, C0258, C0282, E0144, E0145.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.6.0 (planned, —)

**Scope:** axilentra.probability — catalog and extensions — part 2.

### TODO

- [ ] Audit and deliver the 15 assigned catalog entries: E0146, C0401, C0455, C0468, C0486, C0489, E0147, C0491, E0148, C0593, C0594, C0650, C0668, C0701, C0708.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.7.0 (planned, —)

**Scope:** axilentra.numerical — catalog.

### TODO

- [ ] Audit and deliver the 2 assigned catalog entries: C0216, C0382.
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

- [ ] Audit and deliver the 25 assigned catalog entries: E0111, E0112, E0113, E0114, E0115, E0116, E0117, E0118, E0119, E0120, E0121, E0122, E0123, E0124, E0125, E0126, E0127, E0128, E0129, E0130, E0131, E0132, E0133, E0134, E0135.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.9.0 (planned, —)

**Scope:** axilentra.numerical — extensions — part 2.

### TODO

- [ ] Audit and deliver the 3 assigned catalog entries: E0136, E0137, E0138.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0004, C0043, C0056, C0057, C0058, C0067, C0094, C0273, C0299, C0333, C0338, C0394, C0586, C0740, C0741, C0041, C0059, C0082, C0119, C0146, C0147, C0153, C0156, C0171, C0204.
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

- [ ] Audit and deliver the 13 assigned catalog entries: C0208, C0269, C0298, C0314, C0336, C0352, C0375, C0480, C0595, C0651, C0652, C0677, C0714.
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

- [ ] Audit and deliver the 25 assigned catalog entries: E0333, E0334, E0335, E0336, E0337, E0338, E0339, E0340, E0341, E0342, E0343, E0344, E0345, E0346, E0347, E0348, E0349, E0350, E0351, E0352, E0353, E0354, E0355, E0356, E0357.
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

- [ ] Audit and deliver the 1 assigned catalog entries: E0358.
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

- [ ] Audit and deliver the 12 assigned catalog entries: C0011, C0012, C0079, C0112, C0139, C0159, C0168, C0615, C0717, C0753, C0754, C0024.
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

- [ ] Audit and deliver the 25 assigned catalog entries: E0151, E0152, E0153, E0154, E0155, E0156, E0157, E0158, E0159, E0160, E0161, E0162, E0163, E0164, E0165, E0166, E0167, E0168, E0169, E0170, E0171, E0172, E0173, E0174, E0175.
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

- [ ] Audit and deliver the 14 assigned catalog entries: E0176, E0177, E0178, E0179, E0180, E0181, E0182, E0183, E0184, E0185, E0186, E0187, E0188, E0189.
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

- [ ] Audit and deliver the 6 assigned catalog entries: C0187, C0199, C0248, C0249, C0463, C0661.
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

- [ ] Audit and deliver the 25 assigned catalog entries: E0190, E0191, E0192, E0193, E0194, E0195, E0196, E0197, E0198, E0199, E0200, E0201, E0202, E0203, E0204, E0205, E0206, E0207, E0208, E0209, E0210, E0211, E0212, E0213, E0214.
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

- [ ] Audit and deliver the 25 assigned catalog entries: E0215, E0216, E0217, E0218, E0219, E0220, E0221, E0222, E0223, E0224, E0225, E0226, E0227, E0228, E0229, E0230, E0231, E0232, E0233, E0234, E0235, E0236, E0237, E0238, E0239.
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

- [ ] Audit and deliver the 25 assigned catalog entries: E0240, E0241, E0242, E0243, E0244, E0245, E0246, E0247, E0248, E0249, E0250, E0251, E0252, E0253, E0254, E0255, E0256, E0257, E0258, E0259, E0260, E0261, E0262, E0263, E0264.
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

- [ ] Audit and deliver the 8 assigned catalog entries: E0265, E0266, E0267, E0268, E0269, E0270, E0271, E0272.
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

- [ ] Audit and deliver the 15 assigned catalog entries: E0091, E0092, E0093, E0094, E0095, E0096, E0097, E0098, E0099, E0100, E0101, E0102, C0628, E0103, E0104.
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

- [ ] Audit and deliver the 25 assigned catalog entries: E0008, E0009, E0010, E0011, E0012, E0013, E0014, E0015, E0016, E0017, E0018, E0019, E0020, E0021, E0022, E0023, E0024, E0025, E0026, E0027, E0028, E0029, E0030, E0031, E0032.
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

- [ ] Audit and deliver the 25 assigned catalog entries: E0033, E0034, E0035, E0036, E0037, E0038, E0039, E0040, E0041, E0042, E0043, E0044, E0045, E0046, E0047, E0048, E0049, E0050, E0051, E0052, E0053, E0054, E0055, E0056, E0057.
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

- [ ] Audit and deliver the 23 assigned catalog entries: E0058, E0059, E0060, E0061, E0062, E0063, E0064, E0065, E0066, E0067, E0068, E0069, E0070, E0071, E0072, E0073, E0074, E0075, E0076, E0077, E0078, E0079, E0080.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0026, C0030, C0031, C0035, C0037, C0106, C0150, C0309, C0343, C0373, C0398, C0461, C0597, C0676, C0706, C0711, C0029, C0034, C0055, C0107, C0125, C0184, C0399, C0426, C0490.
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

- [ ] Audit and deliver the 5 assigned catalog entries: C0504, C0505, C0634, C0666, C0690.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0003, C0105, C0215, C0237, C0254, C0256, C0260, C0262, C0371, C0417, C0418, C0453, C0465, C0492, C0494, C0517, C0584, C0589, C0603, E0285, E0286, E0287, E0288, E0289, C0025.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0038, C0039, C0064, E0290, E0291, C0189, E0292, C0201, C0202, C0203, C0209, C0221, C0224, C0251, C0252, C0253, C0255, C0277, C0285, C0286, C0290, C0291, C0296, E0293, E0294.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0312, C0334, C0342, C0354, C0355, C0360, C0361, C0370, C0372, C0376, C0383, C0430, C0435, C0456, E0295, C0482, C0483, C0484, C0493, C0498, C0540, C0541, C0577, C0578, C0579.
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

- [ ] Audit and deliver the 10 assigned catalog entries: C0590, C0591, C0621, C0635, C0636, C0673, C0679, C0680, C0681, E0296.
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

- [ ] Audit and deliver the 18 assigned catalog entries: C0021, C0065, C0196, C0471, C0499, C0637, C0694, C0695, C0749, C0098, C0217, C0266, C0267, C0500, C0501, C0503, C0592, C0699.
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

- [ ] Audit and deliver the 21 assigned catalog entries: C0099, C0233, C0276, C0384, C0385, C0386, C0387, C0410, C0032, C0033, C0218, C0236, C0374, C0407, C0408, C0409, C0411, C0647, C0751, C0752, C0759.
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

- [ ] Audit and deliver the 17 assigned catalog entries: C0689, C0161, C0163, C0164, C0219, C0220, C0289, C0310, C0350, C0358, C0428, C0443, C0512, C0514, C0576, C0622, C0623.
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

- [ ] Audit and deliver the 24 assigned catalog entries: C0091, C0176, C0177, C0178, C0283, C0294, C0306, C0419, C0452, C0462, C0472, C0539, C0596, C0624, C0692, C0124, C0205, C0206, C0379, C0415, C0433, C0588, C0693, C0765.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.36.0 (planned, —)

**Scope:** axilentra.dynamics — catalog and extensions — part 1.

### TODO

- [ ] Audit and deliver the 25 assigned catalog entries: C0095, C0142, C0158, C0304, C0340, C0414, C0442, C0531, C0532, C0533, C0583, C0614, C0639, C0760, C0017, C0019, C0063, E0001, C0076, C0103, C0104, C0152, E0002, E0003, E0004.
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

- [ ] Audit and deliver the 14 assigned catalog entries: C0293, E0005, C0403, C0488, E0006, C0530, C0542, C0604, C0642, C0643, C0665, C0674, C0675, E0007.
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

- [ ] Audit and deliver the 14 assigned catalog entries: C0284, C0356, C0438, C0439, E0087, C0122, E0088, C0207, C0222, E0089, C0429, C0548, E0090, C0700.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.39.0 (planned, —)

**Scope:** axilentra.transport — catalog and extensions.

### TODO

- [ ] Audit and deliver the 9 assigned catalog entries: C0244, C0445, C0617, C0703, C0742, C0743, C0144, C0602, C0747.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.40.0 (planned, —)

**Scope:** axilentra.topology — catalog and extensions.

### TODO

- [ ] Audit and deliver the 18 assigned catalog entries: C0061, C0071, C0357, C0473, C0474, C0475, C0713, C0744, C0764, C0022, C0149, C0271, C0272, C0404, C0476, C0608, C0685, C0686.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0051, C0085, C0242, C0265, C0274, C0278, C0392, C0457, C0716, C0062, C0080, E0105, C0140, C0143, E0106, E0107, E0108, E0109, C0412, C0470, C0481, C0549, E0110, C0625, C0684.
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

- [ ] Audit and deliver the 9 assigned catalog entries: C0116, C0671, E0327, E0328, E0329, C0672, E0330, E0331, E0332.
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

- [ ] Audit and deliver the 21 assigned catalog entries: C0010, C0054, C0121, C0396, C0447, C0464, C0495, C0496, C0572, C0606, C0618, C0145, C0247, C0381, E0139, E0140, C0444, C0446, E0141, C0638, C0745.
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

- [ ] Audit and deliver the 17 assigned catalog entries: C0186, C0232, C0235, C0487, C0090, C0129, C0192, C0193, C0194, C0261, C0268, C0317, C0416, C0479, C0537, C0663, C0664.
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

- [ ] Audit and deliver the 9 assigned catalog entries: C0006, C0086, C0101, C0300, C0653, C0654, C0656, C0755, C0655.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0110, C0231, C0246, C0353, C0377, C0458, C0469, C0551, C0042, C0044, C0047, C0052, C0053, C0060, C0081, C0083, C0084, C0154, C0155, C0239, C0264, C0320, C0400, C0405, C0477.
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

- [ ] Audit and deliver the 9 assigned catalog entries: C0598, C0599, C0600, C0609, C0619, C0620, C0739, C0746, C0750.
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

- [ ] Audit and deliver the 7 assigned catalog entries: C0322, C0339, C0432, C0467, C0078, C0151, C0288.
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

- [ ] Audit and deliver the 17 assigned catalog entries: C0007, C0008, C0009, C0066, C0070, C0507, C0607, C0005, C0097, C0198, C0270, C0281, C0402, C0413, C0516, C0601, C0649.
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

- [ ] Audit and deliver the 25 assigned catalog entries: E0297, E0298, E0299, E0300, E0301, E0302, E0303, E0304, E0305, E0306, E0307, E0308, E0309, E0310, E0311, E0312, E0313, E0314, E0315, E0316, E0317, E0318, E0319, E0320, E0321.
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

- [ ] Audit and deliver the 5 assigned catalog entries: E0322, E0323, E0324, E0325, E0326.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0087, C0100, C0133, C0181, C0190, C0337, C0359, C0378, C0440, C0633, C0682, C0702, C0704, C0707, C0766, C0046, C0089, C0102, C0114, C0120, C0128, C0130, C0134, C0135, C0136.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0137, C0138, C0148, C0160, C0165, C0200, C0214, C0307, C0323, C0325, C0326, C0329, C0331, C0420, C0515, C0547, C0552, C0553, C0554, C0555, C0556, C0557, C0558, C0559, C0560.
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

- [ ] Audit and deliver the 20 assigned catalog entries: C0561, C0562, C0563, C0564, C0565, C0566, C0567, C0570, C0571, E0149, C0585, C0626, C0627, C0640, C0641, C0646, C0683, C0712, C0757, E0150.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0109, C0346, C0613, C0001, C0002, C0075, C0093, C0108, C0132, C0185, C0188, C0195, C0212, C0223, C0280, C0287, C0324, C0330, C0332, C0335, C0367, C0454, C0518, C0544, C0546.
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

- [ ] Audit and deliver the 10 assigned catalog entries: C0605, C0629, C0632, C0688, C0691, C0705, C0718, C0719, C0736, C0756.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0131, C0347, C0388, C0389, C0434, C0720, C0728, C0737, C0738, C0016, C0111, C0167, C0179, C0210, C0211, C0302, C0497, C0568, C0587, C0612, C0687, C0721, C0722, C0723, C0724.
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

- [ ] Audit and deliver the 12 assigned catalog entries: C0725, C0726, C0727, C0729, C0730, C0731, C0732, C0733, C0734, C0735, C0748, C0758.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0028, C0045, C0162, C0197, C0226, C0238, C0259, C0519, C0520, C0521, C0529, C0227, C0250, C0297, C0460, C0522, C0523, C0524, C0525, C0526, C0527, C0528, C0534, C0580, C0611.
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

- [ ] Audit and deliver the 5 assigned catalog entries: C0644, C0645, C0678, C0698, C0762.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0448, C0450, C0508, C0068, C0069, C0072, C0073, C0074, C0118, C0182, C0327, C0328, E0082, C0390, C0406, C0449, C0451, E0083, E0084, C0509, C0510, C0511, C0545, E0085, C0630.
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

- [ ] Audit and deliver the 3 assigned catalog entries: E0086, C0657, C0658.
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

- [ ] Audit and deliver the 14 assigned catalog entries: C0015, C0315, C0013, C0020, C0040, E0081, C0362, C0363, C0364, C0365, C0366, C0395, C0574, C0631.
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

- [ ] Audit and deliver the 9 assigned catalog entries: C0368, C0369, C0397, C0535, C0018, C0023, C0027, C0183, C0459.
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

- [ ] Audit and deliver the 25 assigned catalog entries: C0077, C0113, C0123, C0157, C0166, C0175, C0229, C0245, C0257, C0318, C0321, C0341, C0422, C0425, C0513, C0538, C0543, C0550, C0660, C0662, C0667, C0669, C0696, C0761, C0036.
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

- [ ] Audit and deliver the 13 assigned catalog entries: C0115, C0141, C0225, C0240, C0241, C0393, C0421, C0423, C0424, C0441, C0506, C0670, C0709.
- [ ] Verify candidate package APIs, licenses and compatibility; implement missing algorithms natively where justified.
- [ ] Expose canonical names and aliases through the registry; add documentation and examples.

### DoD

- [ ] Every assigned ID is implemented, linked to a tested canonical alias, or explicitly dispositioned with rationale (non-algorithm, duplicate or deferred).
- [ ] Implemented methods pass reference, edge-case and backend contract tests; optional dependencies tested in isolation.
- [ ] Registry metadata, user documentation and changelog updated; no unrecorded API break.
- [ ] Common Definition of Done satisfied.

## 0.67.0 (planned, —)

**Scope:** Streaming and incremental execution.

### TODO

- [ ] Implement streaming protocol, rolling state and reset/snapshot support.
- [ ] Select eligible algorithms from registry; benchmark batch equivalence and event ordering.

### DoD

- [ ] Published support matrix and measured latency/throughput; batch equivalence within documented tolerance.
- [ ] Common Definition of Done satisfied.

## 0.68.0 (planned, —)

**Scope:** CPU acceleration.

### TODO

- [ ] Profile hotspots; add optional Numba/native CPU paths where beneficial.
- [ ] Benchmark single-thread and multicore execution with reproducible fixtures.

### DoD

- [ ] Reference agreement and measured performance/memory reports; no unsupported speed claims.
- [ ] Common Definition of Done satisfied.

## 0.71.0 (planned, —)

**Scope:** Catalog closure and integration.

### TODO

- [ ] Reconcile all 1,124 source entries and unresolved aliases, fragments and deferred items.
- [ ] Run cross-module pipelines, dependency and license audit, documentation build and regression benchmarks.

### DoD

- [ ] Every catalog ID has a disposition; unsupported methods clearly excluded from supported API.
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
