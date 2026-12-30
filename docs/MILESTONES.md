# Axilentra — Milestones

Milestones are acceptance gates, not calendar deadlines. All are initially planned. Mark complete only once evidence is linked and the corresponding roadmap releases are accepted. The release commit of a target version updates its milestones, as the [version upgrade procedure](VERSION_UPGRADE_CONVENTIONS.md#3-run-validation-mandatory) requires.

| Milestone | Target release | Status | Completed |
|---|---|---|---|
| M01 — Foundation and backend contracts | 0.2.0 | completed | 2026-12-29 |
| M02 — Numerical and signal foundation | 0.25.0 | planned | — |
| M03 — Time-series and mathematical intelligence | 0.37.0 | planned | — |
| M04 — Geometry and optimization | 0.43.0 | planned | — |
| M05 — Specialist analysis and simulation | 0.54.0 | planned | — |
| M06 — Financial and optional ML modules | 0.66.0 | planned | — |
| M07 — Quantum information | 0.73.0 | planned | — |
| M08 — Execution backends and catalog closure | 0.78.0 | planned | — |
| M09 — Stable public release | 1.0.0 | planned | — |

## Table Of Contents

- [M01 — Foundation and backend contracts](#m01--foundation-and-backend-contracts)
- [M02 — Numerical and signal foundation](#m02--numerical-and-signal-foundation)
- [M03 — Time-series and mathematical intelligence](#m03--time-series-and-mathematical-intelligence)
- [M04 — Geometry and optimization](#m04--geometry-and-optimization)
- [M05 — Specialist analysis and simulation](#m05--specialist-analysis-and-simulation)
- [M06 — Financial and optional ML modules](#m06--financial-and-optional-ml-modules)
- [M07 — Quantum information](#m07--quantum-information)
- [M08 — Execution backends and catalog closure](#m08--execution-backends-and-catalog-closure)
- [M09 — Stable public release](#m09--stable-public-release)
- [Project-wide completion criteria](#project-wide-completion-criteria)

## M01 — Foundation and backend contracts

**Status:** completed  
**Completed:** 2026-12-29  
**Evidence:** [0.1.0 release](https://github.com/MateuszBala/axilentra/releases/tag/v0.1.0);
[0.2.0 release](https://github.com/MateuszBala/axilentra/releases/tag/v0.2.0) and its
[scope and pull requests](ROADMAP.md#020-released-2026-12-29);
[CI run of the release commit](https://github.com/MateuszBala/axilentra/commit/8966203f82e2be5bcb9a27ea1b31845d1f0eff32/checks); [ADR-0003](adr/0003-separate-api-and-backends.md).
The [catalog status](CATALOG_STATUS.md) separates implemented, aliased, rejected and
deferred entries. It is part of
[0.2.1](https://github.com/MateuszBala/axilentra/releases/tag/v0.2.1).

### Acceptance checklist

- [x] Package, CI, registry, reference tests and adapter protocol operational.
- [x] Public read-only registry discovery and lookup are documented and tested.
- [x] All roadmap versions through this gate satisfy their DoD.
- [x] Implemented, aliased, rejected and deferred entries are separately reported; no deferred item is counted as implemented.
- [x] Evidence links (release tags, CI runs, test reports and relevant decisions) recorded.

## M02 — Numerical and signal foundation

**Status:** planned  
**Completed:** —  
**Evidence:** —

### Acceptance checklist

- [ ] Statistics, probability, numerical methods, validation, signal, smoothing, interpolation and extrapolation audited and delivered or dispositioned.
- [ ] All roadmap versions through this gate satisfy their DoD.
- [ ] Implemented, aliased, rejected and deferred entries are separately reported; no deferred item is counted as implemented.
- [ ] Evidence links (release tags, CI runs, test reports and relevant decisions) recorded.

## M03 — Time-series and mathematical intelligence

**Status:** planned  
**Completed:** —  
**Evidence:** —

### Acceptance checklist

- [ ] Time series, stochastic, spectral, fractal, RMT, information and dynamics modules integrated.
- [ ] All roadmap versions through this gate satisfy their DoD.
- [ ] Implemented, aliased, rejected and deferred entries are separately reported; no deferred item is counted as implemented.
- [ ] Evidence links (release tags, CI runs, test reports and relevant decisions) recorded.

## M04 — Geometry and optimization

**Status:** planned  
**Completed:** —  
**Evidence:** —

### Acceptance checklist

- [ ] Geometry, transport, topology, networks, tensors and optimization integrated.
- [ ] All roadmap versions through this gate satisfy their DoD.
- [ ] Implemented, aliased, rejected and deferred entries are separately reported; no deferred item is counted as implemented.
- [ ] Evidence links (release tags, CI runs, test reports and relevant decisions) recorded.

## M05 — Specialist analysis and simulation

**Status:** planned  
**Completed:** —  
**Evidence:** —

### Acceptance checklist

- [ ] Extremes, survival, anomalies, causal, synthetic and risk modules integrated.
- [ ] All roadmap versions through this gate satisfy their DoD.
- [ ] Implemented, aliased, rejected and deferred entries are separately reported; no deferred item is counted as implemented.
- [ ] Evidence links (release tags, CI runs, test reports and relevant decisions) recorded.

## M06 — Financial and optional ML modules

**Status:** planned  
**Completed:** —  
**Evidence:** —

### Acceptance checklist

- [ ] Finance submodules and original ML catalog integrated.
- [ ] All roadmap versions through this gate satisfy their DoD.
- [ ] Implemented, aliased, rejected and deferred entries are separately reported; no deferred item is counted as implemented.
- [ ] Evidence links (release tags, CI runs, test reports and relevant decisions) recorded.

## M07 — Quantum information

**Status:** planned  
**Completed:** —  
**Evidence:** —

### Acceptance checklist

- [ ] Complex numbers, quantum states, entropies, distances, divergences, state geometry, channels, and quantum transport integrated.
- [ ] All roadmap versions through this gate satisfy their DoD.
- [ ] Implemented, aliased, rejected and deferred entries are separately reported; no deferred item is counted as implemented.
- [ ] Evidence links (release tags, CI runs, test reports and relevant decisions) recorded.

## M08 — Execution backends and catalog closure

**Status:** planned  
**Completed:** —  
**Evidence:** —

### Acceptance checklist

- [ ] Streaming and CPU feasibility audited; support and catalog gaps documented.
- [ ] All roadmap versions through this gate satisfy their DoD.
- [ ] Implemented, aliased, rejected and deferred entries are separately reported; no deferred item is counted as implemented.
- [ ] Evidence links (release tags, CI runs, test reports and relevant decisions) recorded.

## M09 — Stable public release

**Status:** planned  
**Completed:** —  
**Evidence:** —

### Acceptance checklist

- [ ] Stable API, release artifacts, compatibility and maintenance policy published.
- [ ] All roadmap versions through this gate satisfy their DoD.
- [ ] Implemented, aliased, rejected and deferred entries are separately reported; no deferred item is counted as implemented.
- [ ] Evidence links (release tags, CI runs, test reports and relevant decisions) recorded.

## Project-wide completion criteria

- [ ] Stable public API and documented method registry.
- [ ] Every original and extension ID reconciled; published support count based on unique implemented methods only.
- [ ] Independent numerical validation, reproducibility, dependency and license checks.
- [ ] Hardware capability claims supported by benchmarks or explicitly marked unavailable.
- [ ] No mandatory dependency on every external library; optional extras verified.
