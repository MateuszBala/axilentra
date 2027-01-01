# Axilentra — Implementation progress

Canonical implementation backlog for the Axilentra Python package. Checked entries are implemented; all others are planned or need an audit. This document tracks **catalog entries**, not necessarily distinct executable algorithms.

## Table Of Contents

- [How to use this checklist](#how-to-use-this-checklist)
- [Scope](#scope)
- [axilentra.statistics (60)](#axilentrastatistics-60)
- [axilentra.probability (46)](#axilentraprobability-46)
- [axilentra.numerical (31)](#axilentranumerical-31)
- [axilentra.validation (64)](#axilentravalidation-64)
- [axilentra.signal (51)](#axilentrasignal-51)
- [axilentra.smoothing (89)](#axilentrasmoothing-89)
- [axilentra.interpolation (15)](#axilentrainterpolation-15)
- [axilentra.extrapolation (73)](#axilentraextrapolation-73)
- [axilentra.timeseries (30)](#axilentratimeseries-30)
- [axilentra.stochastic (85)](#axilentrastochastic-85)
- [axilentra.spectral (18)](#axilentraspectral-18)
- [axilentra.fractals (21)](#axilentrafractals-21)
- [axilentra.rmt (17)](#axilentrarmt-17)
- [axilentra.information (29)](#axilentrainformation-29)
- [axilentra.dynamics (39)](#axilentradynamics-39)
- [axilentra.geometry (15)](#axilentrageometry-15)
- [axilentra.transport (11)](#axilentratransport-11)
- [axilentra.topology (18)](#axilentratopology-18)
- [axilentra.networks (25)](#axilentranetworks-25)
- [axilentra.tensors (9)](#axilentratensors-9)
- [axilentra.optimization (21)](#axilentraoptimization-21)
- [axilentra.extremes (17)](#axilentraextremes-17)
- [axilentra.survival (9)](#axilentrasurvival-9)
- [axilentra.anomalies (34)](#axilentraanomalies-34)
- [axilentra.causal (7)](#axilentracausal-7)
- [axilentra.synthetic (47)](#axilentrasynthetic-47)
- [axilentra.risk (70)](#axilentrarisk-70)
- [axilentra.finance.returns (35)](#axilentrafinancereturns-35)
- [axilentra.finance.volume (37)](#axilentrafinancevolume-37)
- [axilentra.finance.volatility (30)](#axilentrafinancevolatility-30)
- [axilentra.finance.orderbook (28)](#axilentrafinanceorderbook-28)
- [axilentra.finance.execution (14)](#axilentrafinanceexecution-14)
- [axilentra.finance (9)](#axilentrafinance-9)
- [axilentra.ml (38)](#axilentraml-38)
- [axilentra.complex (5)](#axilentracomplex-5)
- [axilentra.information.quantum (38)](#axilentrainformationquantum-38)
- [Source fragments — audit only (8)](#source-fragments--audit-only-8)
- [Excluded source entries (1)](#excluded-source-entries-1)

## How to use this checklist

- [x] Establish the method registry and canonical IDs (see `ROADMAP.md`, 0.1.0).

The 0.1.0 catalog audit recorded preliminary dispositions and relationships.
The [catalog status](CATALOG_STATUS.md) reports them and the delivery status;
update it together with the entries below.
Audit reports are kept locally in `.tmp/audit/<version>/` and are not tracked
in Git; preserve accepted decisions in the backlog. Audit dispositions do not
indicate implementation status and do not replace the public method registry.

For each entry, verify its definition and module, then select an implementation route. `ADAPTER?` is an unverified candidate from the prior package audit; `NATIVE?` means no package was identified, not that none exists; `AUDIT` means no candidate was assigned or the entry needs reconstruction. Prefer a mature compatible adapter, otherwise implement natively. Record the final backend and callable in the registry.

Check an item only after implementation and tests, or after a documented non-implementation disposition (alias, duplicate, non-algorithm, rejected or deferred). For the latter, append the disposition and link to the canonical ID or decision; do not count it as implemented. For actual implementation completion require API registration, reference tests, edge cases, documented numerical tolerances, optional-dependency behavior and documentation.

Source: the source workbook, sheets `Catalog 766` (C IDs preserve original source IDs) and `Extensions` (E IDs up to E0358 assigned in source order). The IDs E0359 to E0428 are later additions planned in the [roadmap](ROADMAP.md); they are not in the workbook. Names and annotations are translated where needed. The old project prefix is replaced by `axilentra`.

## Scope

| Scope | Entries |
|---|---:|
| Original catalog | 766 |
| Smoothing, extrapolation and other extensions | 358 |
| Planned additions, not in the source workbook | 70 |
| Total | 1,194 |

Later comprehensive AI/DNN expansion is outside this baseline; it needs a separate audited backlog.

## axilentra.statistics (60)

- [x] **C0088** — Conditional Empirical Distribution — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.conditional_distribution`; callable [`axilentra.statistics.conditional_distribution`](api/statistics.md); [theory](theory/statistics/conditional_distribution.md).

  (c0088)=
  <a name="c0088"></a>
- [x] **C0092** — Conditional Quantiles (empirical) — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.conditional_quantile`; callable [`axilentra.statistics.conditional_quantile`](api/statistics.md); [theory](theory/statistics/conditional_quantile.md).

  (c0092)=
  <a name="c0092"></a>
- [x] **C0126** — Distance Correlation — IMPLEMENTED — `numpy` — `0.3.0`

  Identifier `statistics.distance_correlation`; callable [`axilentra.statistics.distance_correlation`](api/statistics.md); [theory](theory/statistics/distance_correlation.md).

  (c0126)=
  <a name="c0126"></a>
- [x] **C0127** — Distance Correlation Matrix (naive O(n²d²)) — IMPLEMENTED — `numpy` — `0.3.0`

  Identifier `statistics.distance_correlation_matrix`; callable [`axilentra.statistics.distance_correlation_matrix`](api/statistics.md); [theory](theory/statistics/distance_correlation_matrix.md).

  (c0127)=
  <a name="c0127"></a>
- [x] **C0169** — Empirical Characteristic Function (O(nk)) — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.empirical_characteristic_function`; callable [`axilentra.statistics.empirical_characteristic_function`](api/statistics.md); [theory](theory/statistics/empirical_characteristic_function.md).

  (c0169)=
  <a name="c0169"></a>
- [x] **C0172** — Empirical Quantiles — IMPLEMENTED — `numpy` — `0.3.0`

  Identifier `statistics.quantile`; callable [`axilentra.statistics.quantile`](api/statistics.md); [theory](theory/statistics/quantile.md).

  (c0172)=
  <a name="c0172"></a>
- [x] **C0173** — Energy Distance (univariate variant) — IMPLEMENTED — `numpy` — `0.3.0`

  Identifier `statistics.energy_distance`; callable [`axilentra.statistics.energy_distance`](api/statistics.md); [theory](theory/statistics/energy_distance.md).

  (c0173)=
  <a name="c0173"></a>
- [x] **C0174** — Energy Distance (multivariate) — ALIAS — [C0173](#c0173), as `statistics.energy_distance` — `0.3.0`

  The definition is the same for one and several variables, so one function covers both entries.

  (c0174)=
  <a name="c0174"></a>
- [x] **C0180** — Shrinkage Estimators — FAMILY — `0.3.0`

  A group of methods without a function of its own. Delivered member: [C0319](#c0319) Ledoit–Wolf Shrinkage.

  (c0180)=
  <a name="c0180"></a>
- [x] **C0191** — Expectiles — IMPLEMENTED — `scipy` — `0.3.0`

  Identifier `statistics.expectile`; callable [`axilentra.statistics.expectile`](api/statistics.md); [theory](theory/statistics/expectile.md).

  (c0191)=
  <a name="c0191"></a>
- [x] **C0228** — Gaussian Mixture Models (for diagonal covariance: O(Inkd)) — IMPLEMENTED — `scikit-learn` — `0.3.0`

  Identifier `statistics.gaussian_mixture`; callable [`axilentra.statistics.gaussian_mixture`](api/statistics.md); [theory](theory/statistics/gaussian_mixture.md).

  (c0228)=
  <a name="c0228"></a>
- [x] **C0243** — Graphical LASSO (O(I d³), d = dimension) — IMPLEMENTED — `scikit-learn` — `0.3.0`

  Identifier `statistics.graphical_lasso`; callable [`axilentra.statistics.graphical_lasso`](api/statistics.md); [theory](theory/statistics/graphical_lasso.md).

  (c0243)=
  <a name="c0243"></a>
- [x] **C0275** — Hotelling T² (O(nd²+d³) fit) — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.hotelling_t_squared`; callable [`axilentra.statistics.hotelling_t_squared`](api/statistics.md); [theory](theory/statistics/hotelling_t_squared.md).

  (c0275)=
  <a name="c0275"></a>
- [x] **C0279** — ICA (after whitening) — IMPLEMENTED — `numpy`, `python-picard` — `0.3.0`

  Identifier `statistics.independent_component_analysis`; callable [`axilentra.statistics.independent_component_analysis`](api/statistics.md); [theory](theory/statistics/independent_component_analysis.md).

  (c0279)=
  <a name="c0279"></a>
- [x] **C0292** — IQR — IMPLEMENTED — `numpy` — `0.3.0`

  Identifier `statistics.interquartile_range`; callable [`axilentra.statistics.interquartile_range`](api/statistics.md); [theory](theory/statistics/interquartile_range.md).

  (c0292)=
  <a name="c0292"></a>
- [x] **C0301** — KDE — ALIAS — [C0303](#c0303), as `statistics.kernel_density` — `0.3.0`

  KDE is the usual abbreviation of kernel density estimation; the entry names no other variant.

  (c0301)=
  <a name="c0301"></a>
- [x] **C0303** — Kernel Density Estimation — IMPLEMENTED — `scipy` — `0.3.0`

  Identifier `statistics.kernel_density`; callable [`axilentra.statistics.kernel_density`](api/statistics.md); [theory](theory/statistics/kernel_density.md).

  (c0303)=
  <a name="c0303"></a>
- [x] **C0305** — Kernel Mean Embedding (Gram matrix) — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.kernel_mean_embedding`; callable [`axilentra.statistics.kernel_mean_embedding`](api/statistics.md); [theory](theory/statistics/kernel_mean_embedding.md). It returns the embedding at given points, the means of the rows of a Gram matrix, not the matrix.

  (c0305)=
  <a name="c0305"></a>
- [x] **C0313** — Higher-Order Cumulants (O(n) per moment) — IMPLEMENTED — `numpy` — `0.3.0`

  Identifier `statistics.cumulant`; callable [`axilentra.statistics.cumulant`](api/statistics.md); [theory](theory/statistics/cumulant.md).

  (c0313)=
  <a name="c0313"></a>
- [x] **C0316** — Lagged Correlation Matrix — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.lagged_correlation_matrix`; callable [`axilentra.statistics.lagged_correlation_matrix`](api/statistics.md); [theory](theory/statistics/lagged_correlation_matrix.md).

  (c0316)=
  <a name="c0316"></a>
- [x] **C0319** — Ledoit–Wolf Shrinkage — IMPLEMENTED — `scikit-learn` — `0.3.0`

  Identifier `statistics.ledoit_wolf_covariance`; callable [`axilentra.statistics.ledoit_wolf_covariance`](api/statistics.md); [theory](theory/statistics/ledoit_wolf_covariance.md).

  (c0319)=
  <a name="c0319"></a>
- [x] **C0344** — Correlation Matrix — IMPLEMENTED — `numpy` — `0.3.0`

  Identifier `statistics.correlation_matrix`; callable [`axilentra.statistics.correlation_matrix`](api/statistics.md); [theory](theory/statistics/correlation_matrix.md).

  (c0344)=
  <a name="c0344"></a>
- [x] **C0345** — Cross-Correlation Matrix — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.cross_correlation_matrix`; callable [`axilentra.statistics.cross_correlation_matrix`](api/statistics.md); [theory](theory/statistics/cross_correlation_matrix.md).

  (c0345)=
  <a name="c0345"></a>
- [x] **C0348** — Covariance Matrix — IMPLEMENTED — `numpy` — `0.3.0`

  Identifier `statistics.covariance_matrix`; callable [`axilentra.statistics.covariance_matrix`](api/statistics.md); [theory](theory/statistics/covariance_matrix.md).

  (c0348)=
  <a name="c0348"></a>
- [x] **C0349** — Lagged Correlation Matrix (single lag) — ALIAS — [C0316](#c0316), as `statistics.lagged_correlation_matrix` — `0.4.0`

  One integer as `lag` gives one matrix.

  (c0349)=
  <a name="c0349"></a>
- [x] **C0351** — MAD — IMPLEMENTED — `numpy` — `0.3.0`

  Identifier `statistics.median_absolute_deviation`; callable [`axilentra.statistics.median_absolute_deviation`](api/statistics.md); [theory](theory/statistics/median_absolute_deviation.md). The abbreviation means the median absolute deviation from the median, as the candidate `scipy` defines it.

  (c0351)=
  <a name="c0351"></a>
- [x] **C0391** — Minimum Covariance Determinant (O(I(nd²+d³)) for I trials) — IMPLEMENTED — `scipy` — `0.3.0`

  Identifier `statistics.minimum_covariance_determinant`; callable [`axilentra.statistics.minimum_covariance_determinant`](api/statistics.md); [theory](theory/statistics/minimum_covariance_determinant.md).

  (c0391)=
  <a name="c0391"></a>
- [x] **C0427** — NMF — IMPLEMENTED — `scikit-learn` — `0.4.0`

  Identifier `statistics.nonnegative_matrix_factorization`; callable [`axilentra.statistics.nonnegative_matrix_factorization`](api/statistics.md); [theory](theory/statistics/nonnegative_matrix_factorization.md).

  (c0427)=
  <a name="c0427"></a>
- [x] **C0466** — PCA — IMPLEMENTED — `numpy` — `0.3.0`

  Identifier `statistics.principal_component_analysis`; callable [`axilentra.statistics.principal_component_analysis`](api/statistics.md); [theory](theory/statistics/principal_component_analysis.md).

  (c0466)=
  <a name="c0466"></a>
- [x] **C0502** — Quantile Regression (1D uproszczona) — ALIAS — [C0536](#c0536), as `statistics.quantile_regression` — `0.4.0`

  The function accepts one variable as a one-dimensional sequence; the model and the loss are the same.

  (c0502)=
  <a name="c0502"></a>
- [x] **C0536** — Quantile Regression — IMPLEMENTED — `scipy` — `0.3.0`

  Identifier `statistics.quantile_regression`; callable [`axilentra.statistics.quantile_regression`](api/statistics.md); [theory](theory/statistics/quantile_regression.md).

  (c0536)=
  <a name="c0536"></a>
- [x] **C0569** — Robust Covariance (standard baseline estimation) — FAMILY — `0.3.0`

  A group of methods without a function of its own. Delivered member: [C0391](#c0391) Minimum Covariance Determinant.

  (c0569)=
  <a name="c0569"></a>
- [x] **C0573** — Robust PCA — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.robust_principal_component_analysis`; callable [`axilentra.statistics.robust_principal_component_analysis`](api/statistics.md); [theory](theory/statistics/robust_principal_component_analysis.md).

  (c0573)=
  <a name="c0573"></a>
- [x] **C0575** — Rolling MAD — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.rolling_median_absolute_deviation`; callable [`axilentra.statistics.rolling_median_absolute_deviation`](api/statistics.md); [theory](theory/statistics/rolling_median_absolute_deviation.md).

  (c0575)=
  <a name="c0575"></a>
- [x] **C0659** — SVD — IMPLEMENTED — `numpy` — `0.3.0`

  Identifier `statistics.singular_value_decomposition`; callable [`axilentra.statistics.singular_value_decomposition`](api/statistics.md); [theory](theory/statistics/singular_value_decomposition.md).

  (c0659)=
  <a name="c0659"></a>
- [x] **C0763** — Z-score (O(n), no sorting) — IMPLEMENTED — `numpy` — `0.3.0`

  Identifier `statistics.zscore`; callable [`axilentra.statistics.zscore`](api/statistics.md); [theory](theory/statistics/zscore.md).

  (c0763)=
  <a name="c0763"></a>
- [x] **E0273** — Arithmetic Mean — IMPLEMENTED — native and `numpy` adapter — `0.2.0`

  Identifier `statistics.mean`; callable [`axilentra.statistics.mean`](api/statistics.md); [theory](theory/statistics/arithmetic_mean.md).

  (e0273)=
  <a name="e0273"></a>
- [x] **E0274** — Convex Regression — IMPLEMENTED — `scipy` — `0.4.0`

  Identifier `statistics.convex_regression`; callable [`axilentra.statistics.convex_regression`](api/statistics.md); [theory](theory/statistics/convex_regression.md).

  (e0274)=
  <a name="e0274"></a>
- [x] **E0275** — Isotonic Regression — IMPLEMENTED — `scipy` — `0.4.0`

  Identifier `statistics.isotonic_regression`; callable [`axilentra.statistics.isotonic_regression`](api/statistics.md); [theory](theory/statistics/isotonic_regression.md).

  (e0275)=
  <a name="e0275"></a>
- [x] **E0276** — Lepski Method — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.lepski_selection`; callable [`axilentra.statistics.lepski_selection`](api/statistics.md); [theory](theory/statistics/lepski_selection.md).

  (e0276)=
  <a name="e0276"></a>
- [x] **E0277** — Local Polynomial Bandwidth Selection — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.local_polynomial_bandwidth`; callable [`axilentra.statistics.local_polynomial_bandwidth`](api/statistics.md); [theory](theory/statistics/local_polynomial_bandwidth.md).

  (e0277)=
  <a name="e0277"></a>
- [x] **E0278** — Low-Rank Approximation — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.low_rank_approximation`; callable [`axilentra.statistics.low_rank_approximation`](api/statistics.md); [theory](theory/statistics/low_rank_approximation.md).

  (e0278)=
  <a name="e0278"></a>
- [x] **E0279** — Median Ensemble — ALIAS — [C0172](#c0172), as `statistics.quantile` — `0.4.0`

  The median of the forecasts of several models is the quantile at 0.5 along the axis of the models.

  (e0279)=
  <a name="e0279"></a>
- [x] **E0280** — Optimal Singular Value Thresholding — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.optimal_singular_value_threshold`; callable [`axilentra.statistics.optimal_singular_value_threshold`](api/statistics.md); [theory](theory/statistics/optimal_singular_value_threshold.md).

  (e0280)=
  <a name="e0280"></a>
- [x] **E0281** — PCA Reconstruction — ALIAS — [C0466](#c0466), as `statistics.principal_component_analysis` — `0.4.0`

  The data from the first `k` components; the theory page gives the formula.

  (e0281)=
  <a name="e0281"></a>
- [x] **E0282** — Singular Value Shrinkage — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.singular_value_shrinkage`; callable [`axilentra.statistics.singular_value_shrinkage`](api/statistics.md); [theory](theory/statistics/singular_value_shrinkage.md).

  (e0282)=
  <a name="e0282"></a>
- [x] **E0283** — Trimmed Mean — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.trimmed_mean`; callable [`axilentra.statistics.trimmed_mean`](api/statistics.md); [theory](theory/statistics/trimmed_mean.md).

  (e0283)=
  <a name="e0283"></a>
- [x] **E0284** — Truncated SVD — ALIAS — [C0659](#c0659), as `statistics.singular_value_decomposition` — `0.4.0`

  The first `k` singular values and vectors of the result.

  (e0284)=
  <a name="e0284"></a>

- [x] **E0359** — Skewness — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.skewness`; callable [`axilentra.statistics.skewness`](api/statistics.md); [theory](theory/statistics/skewness.md).

  (e0359)=
  <a name="e0359"></a>

- [x] **E0360** — Kurtosis — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.kurtosis`; callable [`axilentra.statistics.kurtosis`](api/statistics.md); [theory](theory/statistics/kurtosis.md).

  (e0360)=
  <a name="e0360"></a>

- [x] **E0361** — Pentosis — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.pentosis`; callable [`axilentra.statistics.pentosis`](api/statistics.md); [theory](theory/statistics/higher_normalized_cumulants.md).

  (e0361)=
  <a name="e0361"></a>

- [x] **E0362** — Hexosis — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.hexosis`; callable [`axilentra.statistics.hexosis`](api/statistics.md); [theory](theory/statistics/higher_normalized_cumulants.md).

  (e0362)=
  <a name="e0362"></a>

- [x] **E0363** — Heptosis — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.heptosis`; callable [`axilentra.statistics.heptosis`](api/statistics.md); [theory](theory/statistics/higher_normalized_cumulants.md).

  (e0363)=
  <a name="e0363"></a>

- [x] **E0364** — Octosis — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.octosis`; callable [`axilentra.statistics.octosis`](api/statistics.md); [theory](theory/statistics/higher_normalized_cumulants.md).

  (e0364)=
  <a name="e0364"></a>

- [x] **E0365** — Moment–Cumulant Conversion — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.moment_cumulant_conversion`; callable [`axilentra.statistics.moment_cumulant_conversion`](api/statistics.md); [theory](theory/statistics/moment_cumulant_conversion.md).

  (e0365)=
  <a name="e0365"></a>

- [x] **E0366** — Kolmogorov–Smirnov Distance — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.kolmogorov_smirnov_distance`; callable [`axilentra.statistics.kolmogorov_smirnov_distance`](api/statistics.md); [theory](theory/statistics/kolmogorov_smirnov_distance.md).

  (e0366)=
  <a name="e0366"></a>

- [x] **E0367** — Cramér Distance — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.cramer_distance`; callable [`axilentra.statistics.cramer_distance`](api/statistics.md); [theory](theory/statistics/cramer_distance.md).

  (e0367)=
  <a name="e0367"></a>

- [x] **E0368** — Lévy Distance — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.levy_distance`; callable [`axilentra.statistics.levy_distance`](api/statistics.md); [theory](theory/statistics/levy_distance.md).

  (e0368)=
  <a name="e0368"></a>

- [x] **E0369** — Cramér–von Mises Criterion — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.cramer_von_mises_criterion`; callable [`axilentra.statistics.cramer_von_mises_criterion`](api/statistics.md); [theory](theory/statistics/cramer_von_mises_criterion.md).

  (e0369)=
  <a name="e0369"></a>

- [x] **E0370** — Anderson–Darling Criterion — IMPLEMENTED — `numpy` — `0.4.0`

  Identifier `statistics.anderson_darling_criterion`; callable [`axilentra.statistics.anderson_darling_criterion`](api/statistics.md); [theory](theory/statistics/anderson_darling_criterion.md).

  (e0370)=
  <a name="e0370"></a>

## axilentra.probability (46)

- [x] **C0014** — Alpha-Stable Distribution (additional density evaluation cost) — IMPLEMENTED — `numpy`, `scipy` — `0.5.0`

  (c0014)=
  <a name="c0014"></a>
- [x] **C0048** — Bayesian Inference (sampling) — FAMILY — `0.5.0`

  A group of methods without a function of its own. Delivered member: [C0380](#c0380) MCMC.

  (c0048)=
  <a name="c0048"></a>
- [x] **C0049** — Bayesian Model Averaging — IMPLEMENTED — `numpy` — `0.5.0`

  (c0049)=
  <a name="c0049"></a>
- [x] **C0050** — Bayesian Model Averaging (M models, C model cost) — ALIAS — [C0049](#c0049), as `probability.bayesian_model_averaging` — `0.5.0`

  (c0050)=
  <a name="c0050"></a>
- [x] **C0096** — Copula Functions (empirical copula) — ALIAS — [C0170](#c0170), as `probability.empirical_copula` — `0.5.0`

  (c0096)=
  <a name="c0096"></a>
- [x] **C0117** — Dempster–Shafer Theory (exact up to O(4^d) for dense mass functions) — IMPLEMENTED — `numpy` — `0.5.0`

  (c0117)=
  <a name="c0117"></a>
- [x] **C0170** — Empirical Copula — IMPLEMENTED — `numpy` — `0.5.0`

  (c0170)=
  <a name="c0170"></a>
- [x] **C0230** — Generalized Error Distribution — IMPLEMENTED — `scipy` — `0.5.0`

  (c0230)=
  <a name="c0230"></a>
- [x] **C0234** — Generalized Hyperbolic — IMPLEMENTED — `scipy` — `0.5.0`

  (c0234)=
  <a name="c0234"></a>
- [x] **C0258** — Hellinger Distance (histogram) — IMPLEMENTED — `numpy` — `0.5.0`

  (c0258)=
  <a name="c0258"></a>
- [x] **C0263** — Hierarchical Bayesian Models (MCMC) — IMPLEMENTED — `pymc` — `0.5.0`

  (c0263)=
  <a name="c0263"></a>
- [x] **C0282** — Imprecise Probability Theory — IMPLEMENTED — `numpy` — `0.5.0`

  (c0282)=
  <a name="c0282"></a>
- [x] **C0295** — Johnson SU — IMPLEMENTED — `scipy` — `0.5.0`

  (c0295)=
  <a name="c0295"></a>
- [x] **C0380** — MCMC — IMPLEMENTED — `pymc` — `0.5.0`

  (c0380)=
  <a name="c0380"></a>
- [ ] **C0401** — Moment-Based Ambiguity Sets — NATIVE? — no candidate identified — `0.6.0`

  (c0401)=
  <a name="c0401"></a>
- [x] **C0431** — Normal Inverse Gaussian — IMPLEMENTED — `scipy` — `0.5.0`

  (c0431)=
  <a name="c0431"></a>
- [ ] **C0455** — P-boxes — NATIVE? — no candidate identified — `0.6.0`

  (c0455)=
  <a name="c0455"></a>
- [ ] **C0468** — Pearson System — NATIVE? — no candidate identified — `0.6.0`

  (c0468)=
  <a name="c0468"></a>
- [x] **C0485** — Polynomial Chaos Expansion (basis evaluation) — IMPLEMENTED — `numpy` — `0.5.0`

  (c0485)=
  <a name="c0485"></a>
- [ ] **C0486** — Possibility Theory — NATIVE? — no candidate identified — `0.6.0`

  (c0486)=
  <a name="c0486"></a>
- [ ] **C0489** — Power Law Distributions — NATIVE? — no candidate identified — `0.6.0`

  (c0489)=
  <a name="c0489"></a>
- [ ] **C0491** — Probability Boxes — NATIVE? — no candidate identified — `0.6.0`

  (c0491)=
  <a name="c0491"></a>
- [x] **C0581** — Lévy Stable Distributions — ALIAS — [C0014](#c0014), as `probability.stable_distribution` — `0.5.0`

  (c0581)=
  <a name="c0581"></a>
- [ ] **C0593** — Saddlepoint Approximation — NATIVE? — no candidate identified — `0.6.0`

  (c0593)=
  <a name="c0593"></a>
- [ ] **C0594** — Saddlepoint Approximation (1D, O(I C) function evaluation cost) — NATIVE? — no candidate identified — `0.6.0`

  (c0594)=
  <a name="c0594"></a>
- [x] **C0616** — Skewed Student-t — IMPLEMENTED — `scipy` — `0.5.0`

  (c0616)=
  <a name="c0616"></a>
- [x] **C0648** — Student-t — IMPLEMENTED — `scipy` — `0.5.0`

  (c0648)=
  <a name="c0648"></a>
- [ ] **C0650** — Superstatistics — NATIVE? — no candidate identified — `0.6.0`

  (c0650)=
  <a name="c0650"></a>
- [ ] **C0668** — Tempered Stable Distribution (additional density evaluation cost) — NATIVE? — no candidate identified — `0.6.0`

  (c0668)=
  <a name="c0668"></a>
- [ ] **C0701** — Tsallis Nonextensive Statistics — NATIVE? — no candidate identified — `0.6.0`

  (c0701)=
  <a name="c0701"></a>
- [ ] **C0708** — Variance Gamma — NATIVE? — no candidate identified — `0.6.0`

  (c0708)=
  <a name="c0708"></a>
- [x] **C0710** — Variational Inference (I iterations, model cost) — IMPLEMENTED — `pymc` — `0.5.0`

  (c0710)=
  <a name="c0710"></a>
- [x] **C0715** — Vine Copulas (fixed structure O(In d²)) — IMPLEMENTED — `pyvinecopulib` — `0.5.0`

  (c0715)=
  <a name="c0715"></a>
- [x] **E0142** — Akaike Weights — IMPLEMENTED — `numpy` — `0.5.0`

  (e0142)=
  <a name="e0142"></a>
- [x] **E0143** — Bates–Granger Combination — IMPLEMENTED — `numpy` — `0.5.0`

  (e0143)=
  <a name="e0143"></a>
- [x] **E0144** — Interval Intersection — IMPLEMENTED — `numpy` — `0.5.0`

  (e0144)=
  <a name="e0144"></a>
- [x] **E0145** — Inverse Error Weighting — IMPLEMENTED — `numpy` — `0.5.0`

  (e0145)=
  <a name="e0145"></a>
- [ ] **E0146** — Minimax Combination — AUDIT — select adapter or native — `0.6.0`

  (e0146)=
  <a name="e0146"></a>
- [ ] **E0147** — Prediction Envelope — AUDIT — select adapter or native — `0.6.0`

  (e0147)=
  <a name="e0147"></a>
- [ ] **E0148** — Robust Forecast Combination — AUDIT — select adapter or native — `0.6.0`

  (e0148)=
  <a name="e0148"></a>

- [x] **E0371** — Edgeworth Expansion — IMPLEMENTED — `numpy` — `0.5.0`

  (e0371)=
  <a name="e0371"></a>

- [x] **E0372** — Gram–Charlier Expansion (type A) — IMPLEMENTED — `numpy` — `0.5.0`

  (e0372)=
  <a name="e0372"></a>

- [x] **E0373** — Gauss–Hermite Series — IMPLEMENTED — `numpy` — `0.5.0`

  (e0373)=
  <a name="e0373"></a>

- [ ] **E0374** — Total Variation Distance — NATIVE? — no candidate identified — `0.6.0`

  (e0374)=
  <a name="e0374"></a>

- [ ] **E0375** — Bhattacharyya Distance — NATIVE? — no candidate identified — `0.6.0`

  (e0375)=
  <a name="e0375"></a>

- [ ] **E0376** — Minkowski Distance (Lr, between densities) — NATIVE? — no candidate identified — `0.6.0`

  (e0376)=
  <a name="e0376"></a>

## axilentra.numerical (31)

- [ ] **C0216** — Fractional Calculus (discrete convolution) — ADAPTER? `differint` — `0.7.0`

  (c0216)=
  <a name="c0216"></a>
- [ ] **C0382** — Mellin Transform (kwadratura O(nk)) — NATIVE? — no candidate identified — `0.7.0`

  (c0382)=
  <a name="c0382"></a>
- [ ] **E0111** — Adams–Bashforth — AUDIT — select adapter or native — `0.8.0`

  (e0111)=
  <a name="e0111"></a>
- [ ] **E0112** — Affine Arithmetic — AUDIT — select adapter or native — `0.8.0`

  (e0112)=
  <a name="e0112"></a>
- [ ] **E0113** — Aitken Δ² — AUDIT — select adapter or native — `0.8.0`

  (e0113)=
  <a name="e0113"></a>
- [ ] **E0114** — Borel Resummation — AUDIT — select adapter or native — `0.8.0`

  (e0114)=
  <a name="e0114"></a>
- [ ] **E0115** — Borel–Padé — AUDIT — select adapter or native — `0.8.0`

  (e0115)=
  <a name="e0115"></a>
- [ ] **E0116** — Brezinski Theta Algorithm — AUDIT — select adapter or native — `0.8.0`

  (e0116)=
  <a name="e0116"></a>
- [ ] **E0117** — Bulirsch–Stoer — AUDIT — select adapter or native — `0.8.0`

  (e0117)=
  <a name="e0117"></a>
- [ ] **E0118** — Chebyshev Approximation — AUDIT — select adapter or native — `0.8.0`

  (e0118)=
  <a name="e0118"></a>
- [ ] **E0119** — Continued Fractions — AUDIT — select adapter or native — `0.8.0`

  (e0119)=
  <a name="e0119"></a>
- [ ] **E0120** — Euler Method — AUDIT — select adapter or native — `0.8.0`

  (e0120)=
  <a name="e0120"></a>
- [ ] **E0121** — Interval Arithmetic — AUDIT — select adapter or native — `0.8.0`

  (e0121)=
  <a name="e0121"></a>
- [ ] **E0122** — Legendre Approximation — AUDIT — select adapter or native — `0.8.0`

  (e0122)=
  <a name="e0122"></a>
- [ ] **E0123** — Levin Transformation — AUDIT — select adapter or native — `0.8.0`

  (e0123)=
  <a name="e0123"></a>
- [ ] **E0124** — Minimal Polynomial Extrapolation — AUDIT — select adapter or native — `0.8.0`

  (e0124)=
  <a name="e0124"></a>
- [ ] **E0125** — Neville Algorithm — AUDIT — select adapter or native — `0.8.0`

  (e0125)=
  <a name="e0125"></a>
- [ ] **E0126** — Predictor–Corrector Methods — AUDIT — select adapter or native — `0.8.0`

  (e0126)=
  <a name="e0126"></a>
- [ ] **E0127** — Reduced Rank Extrapolation — AUDIT — select adapter or native — `0.8.0`

  (e0127)=
  <a name="e0127"></a>
- [ ] **E0128** — Resurgent Analysis — AUDIT — select adapter or native — `0.8.0`

  (e0128)=
  <a name="e0128"></a>
- [ ] **E0129** — Richardson Extrapolation — AUDIT — select adapter or native — `0.8.0`

  (e0129)=
  <a name="e0129"></a>
- [ ] **E0130** — Romberg Extrapolation — AUDIT — select adapter or native — `0.8.0`

  (e0130)=
  <a name="e0130"></a>
- [ ] **E0131** — Runge–Kutta Methods — AUDIT — select adapter or native — `0.8.0`

  (e0131)=
  <a name="e0131"></a>
- [ ] **E0132** — Shanks Transformation — AUDIT — select adapter or native — `0.8.0`

  (e0132)=
  <a name="e0132"></a>
- [ ] **E0133** — Symplectic Integrators — AUDIT — select adapter or native — `0.8.0`

  (e0133)=
  <a name="e0133"></a>
- [ ] **E0134** — Taylor Models — AUDIT — select adapter or native — `0.8.0`

  (e0134)=
  <a name="e0134"></a>
- [ ] **E0135** — Transseries — AUDIT — select adapter or native — `0.8.0`

  (e0135)=
  <a name="e0135"></a>
- [ ] **E0136** — Vector Extrapolation — AUDIT — select adapter or native — `0.9.0`

  (e0136)=
  <a name="e0136"></a>
- [ ] **E0137** — Wynn Epsilon Algorithm — AUDIT — select adapter or native — `0.9.0`

  (e0137)=
  <a name="e0137"></a>
- [ ] **E0138** — Wynn Rho Algorithm — AUDIT — select adapter or native — `0.9.0`

  (e0138)=
  <a name="e0138"></a>

- [ ] **E0377** — Hermite Approximation — ADAPTER? `numpy` — `0.8.0`

  (e0377)=
  <a name="e0377"></a>

## axilentra.validation (64)

- [ ] **C0004** — Adaptive Conformal Prediction (window sorting) — ADAPTER? `mapie` — `0.10.0`

  (c0004)=
  <a name="c0004"></a>
- [ ] **C0041** — Average Run Length (simulation O(Mn)) — NATIVE? — no candidate identified — `0.10.0`

  (c0041)=
  <a name="c0041"></a>
- [ ] **C0043** — Backtesting — ADAPTER? `backtrader` — `0.10.0`

  (c0043)=
  <a name="c0043"></a>
- [ ] **C0056** — BDS Test — ADAPTER? `statsmodels` — `0.10.0`

  (c0056)=
  <a name="c0056"></a>
- [ ] **C0057** — Benjamini–Hochberg — ADAPTER? `statsmodels` — `0.10.0`

  (c0057)=
  <a name="c0057"></a>
- [ ] **C0058** — Benjamini–Yekutieli — ADAPTER? `statsmodels` — `0.10.0`

  (c0058)=
  <a name="c0058"></a>
- [ ] **C0059** — Berkowitz Test (fixed model) — NATIVE? — no candidate identified — `0.10.0`

  (c0059)=
  <a name="c0059"></a>
- [ ] **C0067** — Bonferroni (O(n)) — ADAPTER? `statsmodels` — `0.10.0`

  (c0067)=
  <a name="c0067"></a>
- [ ] **C0082** — Christoffersen Test — NATIVE? — no candidate identified — `0.10.0`

  (c0082)=
  <a name="c0082"></a>
- [ ] **C0094** — Conformal Prediction — ADAPTER? `mapie` — `0.10.0`

  (c0094)=
  <a name="c0094"></a>
- [ ] **C0119** — Diebold–Mariano Test (fixed lag) — NATIVE? — no candidate identified — `0.10.0`

  (c0119)=
  <a name="c0119"></a>
- [ ] **C0146** — Dynamic Quantile Test — NATIVE? — no candidate identified — `0.10.0`

  (c0146)=
  <a name="c0146"></a>
- [ ] **C0147** — Dynamic Quantile Test (fixed number of regressors) — NATIVE? — no candidate identified — `0.10.0`

  (c0147)=
  <a name="c0147"></a>
- [ ] **C0153** — E-BH — NATIVE? — no candidate identified — `0.10.0`

  (c0153)=
  <a name="c0153"></a>
- [ ] **C0156** — E-processes (constant betting cost) — NATIVE? — no candidate identified — `0.10.0`

  (c0156)=
  <a name="c0156"></a>
- [ ] **C0171** — Empirical p-values — NATIVE? — no candidate identified — `0.10.0`

  (c0171)=
  <a name="c0171"></a>
- [ ] **C0204** — Fisher and Brown (aggregation O(d), additional dependence estimation) — NATIVE? — no candidate identified — `0.10.0`

  (c0204)=
  <a name="c0204"></a>
- [ ] **C0208** — Fissler–Ziegel Scoring — NATIVE? — no candidate identified — `0.11.0`

  (c0208)=
  <a name="c0208"></a>
- [ ] **C0269** — Hinich Bispectrum Test (FFT + frequencies) — NATIVE? — no candidate identified — `0.11.0`

  (c0269)=
  <a name="c0269"></a>
- [ ] **C0273** — Holm — ADAPTER? `statsmodels` — `0.10.0`

  (c0273)=
  <a name="c0273"></a>
- [ ] **C0298** — Model Calibration — NATIVE? — no candidate identified — `0.11.0`

  (c0298)=
  <a name="c0298"></a>
- [ ] **C0299** — Probabilistic Calibration (fixed model) — ADAPTER? `scikit-learn` — `0.10.0`

  (c0299)=
  <a name="c0299"></a>
- [ ] **C0314** — Kupiec Test — NATIVE? — no candidate identified — `0.11.0`

  (c0314)=
  <a name="c0314"></a>
- [ ] **C0333** — Ljung–Box (O(nk)) — ADAPTER? `statsmodels` — `0.10.0`

  (c0333)=
  <a name="c0333"></a>
- [ ] **C0336** — LORD (O(n) przy rekurencji) — NATIVE? — no candidate identified — `0.11.0`

  (c0336)=
  <a name="c0336"></a>
- [ ] **C0338** — Lo–MacKinlay Variance Ratio (O(n) per horizon) — ADAPTER? `arch` — `0.10.0`

  (c0338)=
  <a name="c0338"></a>
- [ ] **C0352** — MAE — NATIVE? — no candidate identified — `0.11.0`

  (c0352)=
  <a name="c0352"></a>
- [ ] **C0375** — Martingale Difference Tests (fixed moment) — NATIVE? — no candidate identified — `0.11.0`

  (c0375)=
  <a name="c0375"></a>
- [ ] **C0394** — Model Confidence Set (bootstrap O(M C)) — ADAPTER? `arch` — `0.10.0`

  (c0394)=
  <a name="c0394"></a>
- [ ] **C0480** — PIT (znana dystrybuanta) — NATIVE? — no candidate identified — `0.11.0`

  (c0480)=
  <a name="c0480"></a>
- [ ] **C0586** — Runs Test — ADAPTER? `statsmodels` — `0.10.0`

  (c0586)=
  <a name="c0586"></a>
- [ ] **C0595** — SAFFRON (implementation-dependent) — NATIVE? — no candidate identified — `0.11.0`

  (c0595)=
  <a name="c0595"></a>
- [ ] **C0651** — Surrogate Data Analysis — NATIVE? — no candidate identified — `0.11.0`

  (c0651)=
  <a name="c0651"></a>
- [ ] **C0652** — Surrogate Data Testing (O(M C)) — NATIVE? — no candidate identified — `0.11.0`

  (c0652)=
  <a name="c0652"></a>
- [ ] **C0677** — Testy pokrycia — NATIVE? — no candidate identified — `0.11.0`

  (c0677)=
  <a name="c0677"></a>
- [ ] **C0714** — Ville Inequality (inequality, not an algorithm) — NATIVE? — no candidate identified — `0.11.0`

  (c0714)=
  <a name="c0714"></a>
- [ ] **C0740** — Wald–Wolfowitz — ADAPTER? `statsmodels` — `0.10.0`

  (c0740)=
  <a name="c0740"></a>
- [ ] **C0741** — Walk-forward — ADAPTER? `scikit-learn` — `0.10.0`

  (c0741)=
  <a name="c0741"></a>
- [ ] **E0333** — Bias — AUDIT — select adapter or native — `0.12.0`

  (e0333)=
  <a name="e0333"></a>
- [ ] **E0334** — Boundary Error — AUDIT — select adapter or native — `0.12.0`

  (e0334)=
  <a name="e0334"></a>
- [ ] **E0335** — Constraint Violation Rate — AUDIT — select adapter or native — `0.12.0`

  (e0335)=
  <a name="e0335"></a>
- [ ] **E0336** — CRPS — AUDIT — select adapter or native — `0.12.0`

  (e0336)=
  <a name="e0336"></a>
- [ ] **E0337** — Derivative Error — AUDIT — select adapter or native — `0.12.0`

  (e0337)=
  <a name="e0337"></a>
- [ ] **E0338** — Directional Accuracy — AUDIT — select adapter or native — `0.12.0`

  (e0338)=
  <a name="e0338"></a>
- [ ] **E0339** — Edge Preservation Index — AUDIT — select adapter or native — `0.12.0`

  (e0339)=
  <a name="e0339"></a>
- [ ] **E0340** — False Anomaly Rate — AUDIT — select adapter or native — `0.12.0`

  (e0340)=
  <a name="e0340"></a>
- [ ] **E0341** — Frequency Response Error — AUDIT — select adapter or native — `0.12.0`

  (e0341)=
  <a name="e0341"></a>
- [ ] **E0342** — Group Delay — AUDIT — select adapter or native — `0.12.0`

  (e0342)=
  <a name="e0342"></a>
- [ ] **E0343** — Interval Coverage — AUDIT — select adapter or native — `0.12.0`

  (e0343)=
  <a name="e0343"></a>
- [ ] **E0344** — Interval Width — AUDIT — select adapter or native — `0.12.0`

  (e0344)=
  <a name="e0344"></a>
- [ ] **E0345** — Jump Localization Error — AUDIT — select adapter or native — `0.12.0`

  (e0345)=
  <a name="e0345"></a>
- [ ] **E0346** — Log Score — AUDIT — select adapter or native — `0.12.0`

  (e0346)=
  <a name="e0346"></a>
- [ ] **E0347** — MASE — AUDIT — select adapter or native — `0.12.0`

  (e0347)=
  <a name="e0347"></a>
- [ ] **E0348** — Mass Conservation Error — AUDIT — select adapter or native — `0.12.0`

  (e0348)=
  <a name="e0348"></a>
- [ ] **E0349** — Peak Amplitude Error — AUDIT — select adapter or native — `0.12.0`

  (e0349)=
  <a name="e0349"></a>
- [ ] **E0350** — Peak Localization Error — AUDIT — select adapter or native — `0.12.0`

  (e0350)=
  <a name="e0350"></a>
- [ ] **E0351** — Phase Distortion — AUDIT — select adapter or native — `0.12.0`

  (e0351)=
  <a name="e0351"></a>
- [ ] **E0352** — Pinball Loss — AUDIT — select adapter or native — `0.12.0`

  (e0352)=
  <a name="e0352"></a>
- [ ] **E0353** — PSNR — AUDIT — select adapter or native — `0.12.0`

  (e0353)=
  <a name="e0353"></a>
- [ ] **E0354** — RMSE — AUDIT — select adapter or native — `0.12.0`

  (e0354)=
  <a name="e0354"></a>
- [ ] **E0355** — Roughness Penalty — AUDIT — select adapter or native — `0.12.0`

  (e0355)=
  <a name="e0355"></a>
- [ ] **E0356** — SNR — AUDIT — select adapter or native — `0.12.0`

  (e0356)=
  <a name="e0356"></a>
- [ ] **E0357** — Spectral Distortion — AUDIT — select adapter or native — `0.12.0`

  (e0357)=
  <a name="e0357"></a>
- [ ] **E0358** — Structural Similarity (SSIM) — AUDIT — select adapter or native — `0.13.0`

  (e0358)=
  <a name="e0358"></a>

## axilentra.signal (51)

- [ ] **C0011** — Allan Variance (single scale) — ADAPTER? `allantools` — `0.14.0`

  (c0011)=
  <a name="c0011"></a>
- [ ] **C0012** — Allan Variance (multiple scales) — ADAPTER? `allantools` — `0.14.0`

  (c0012)=
  <a name="c0012"></a>
- [ ] **C0024** — Multiscale Analysis — NATIVE? — no candidate identified — `0.14.0`

  (c0024)=
  <a name="c0024"></a>
- [ ] **C0079** — CEEMDAN (additional factor M) — ADAPTER? `emd-signal` — `0.14.0`

  (c0079)=
  <a name="c0079"></a>
- [ ] **C0112** — CWT — ADAPTER? `pywavelets` — `0.14.0`

  (c0112)=
  <a name="c0112"></a>
- [ ] **C0139** — DWT — ADAPTER? `pywavelets` — `0.14.0`

  (c0139)=
  <a name="c0139"></a>
- [ ] **C0159** — EEMD (additional factor M) — ADAPTER? `emd-signal` — `0.14.0`

  (c0159)=
  <a name="c0159"></a>
- [ ] **C0168** — EMD — ADAPTER? `emd-signal` — `0.14.0`

  (c0168)=
  <a name="c0168"></a>
- [ ] **C0615** — Singular Spectrum Analysis — ADAPTER? `pyts` — `0.14.0`

  (c0615)=
  <a name="c0615"></a>
- [ ] **C0717** — VMD — ADAPTER? `vmdpy` — `0.14.0`

  (c0717)=
  <a name="c0717"></a>
- [ ] **C0753** — Wavelet Scattering — ADAPTER? `kymatio` — `0.14.0`

  (c0753)=
  <a name="c0753"></a>
- [ ] **C0754** — Wavelet Transform (DWT) — ADAPTER? `pywavelets` — `0.14.0`

  (c0754)=
  <a name="c0754"></a>
- [ ] **E0151** — Adaptive Wavelet Thresholding — AUDIT — select adapter or native — `0.15.0`

  (e0151)=
  <a name="e0151"></a>
- [ ] **E0152** — Adaptive Wiener Filter — AUDIT — select adapter or native — `0.15.0`

  (e0152)=
  <a name="e0152"></a>
- [ ] **E0153** — Bessel Filter — AUDIT — select adapter or native — `0.15.0`

  (e0153)=
  <a name="e0153"></a>
- [ ] **E0154** — Butterworth 2D — AUDIT — select adapter or native — `0.15.0`

  (e0154)=
  <a name="e0154"></a>
- [ ] **E0155** — Butterworth Filter — AUDIT — select adapter or native — `0.15.0`

  (e0155)=
  <a name="e0155"></a>
- [ ] **E0156** — Chebyshev Type I — AUDIT — select adapter or native — `0.15.0`

  (e0156)=
  <a name="e0156"></a>
- [ ] **E0157** — Chebyshev Type II — AUDIT — select adapter or native — `0.15.0`

  (e0157)=
  <a name="e0157"></a>
- [ ] **E0158** — Compressed Sensing — AUDIT — select adapter or native — `0.15.0`

  (e0158)=
  <a name="e0158"></a>
- [ ] **E0159** — Contourlet Transform — AUDIT — select adapter or native — `0.15.0`

  (e0159)=
  <a name="e0159"></a>
- [ ] **E0160** — Curvelet Transform — AUDIT — select adapter or native — `0.15.0`

  (e0160)=
  <a name="e0160"></a>
- [ ] **E0161** — Elliptic Filter — AUDIT — select adapter or native — `0.15.0`

  (e0161)=
  <a name="e0161"></a>
- [ ] **E0162** — FFT Band-Pass — AUDIT — select adapter or native — `0.15.0`

  (e0162)=
  <a name="e0162"></a>
- [ ] **E0163** — FFT Low-Pass — AUDIT — select adapter or native — `0.15.0`

  (e0163)=
  <a name="e0163"></a>
- [ ] **E0164** — FIR Filter — AUDIT — select adapter or native — `0.15.0`

  (e0164)=
  <a name="e0164"></a>
- [ ] **E0165** — Fourier 2D — AUDIT — select adapter or native — `0.15.0`

  (e0165)=
  <a name="e0165"></a>
- [ ] **E0166** — Fractional Fourier Filtering — AUDIT — select adapter or native — `0.15.0`

  (e0166)=
  <a name="e0166"></a>
- [ ] **E0167** — IIR Filter — AUDIT — select adapter or native — `0.15.0`

  (e0167)=
  <a name="e0167"></a>
- [ ] **E0168** — Lanczos Filter — AUDIT — select adapter or native — `0.15.0`

  (e0168)=
  <a name="e0168"></a>
- [ ] **E0169** — LMS Filter — AUDIT — select adapter or native — `0.15.0`

  (e0169)=
  <a name="e0169"></a>
- [ ] **E0170** — MODWT — AUDIT — select adapter or native — `0.15.0`

  (e0170)=
  <a name="e0170"></a>
- [ ] **E0171** — Morphological Closing — AUDIT — select adapter or native — `0.15.0`

  (e0171)=
  <a name="e0171"></a>
- [ ] **E0172** — Morphological Opening — AUDIT — select adapter or native — `0.15.0`

  (e0172)=
  <a name="e0172"></a>
- [ ] **E0173** — Moving Average Cascade — AUDIT — select adapter or native — `0.15.0`

  (e0173)=
  <a name="e0173"></a>
- [ ] **E0174** — MSSA — AUDIT — select adapter or native — `0.15.0`

  (e0174)=
  <a name="e0174"></a>
- [ ] **E0175** — NLMS Filter — AUDIT — select adapter or native — `0.15.0`

  (e0175)=
  <a name="e0175"></a>
- [ ] **E0176** — Notch Filter — AUDIT — select adapter or native — `0.16.0`

  (e0176)=
  <a name="e0176"></a>
- [ ] **E0177** — RLS Filter — AUDIT — select adapter or native — `0.16.0`

  (e0177)=
  <a name="e0177"></a>
- [ ] **E0178** — S-transform Filtering — AUDIT — select adapter or native — `0.16.0`

  (e0178)=
  <a name="e0178"></a>
- [ ] **E0179** — Shearlet Transform — AUDIT — select adapter or native — `0.16.0`

  (e0179)=
  <a name="e0179"></a>
- [ ] **E0180** — Sinc Filter — AUDIT — select adapter or native — `0.16.0`

  (e0180)=
  <a name="e0180"></a>
- [ ] **E0181** — Sparse Dictionary Denoising — AUDIT — select adapter or native — `0.16.0`

  (e0181)=
  <a name="e0181"></a>
- [ ] **E0182** — SWT — AUDIT — select adapter or native — `0.16.0`

  (e0182)=
  <a name="e0182"></a>
- [ ] **E0183** — Synchrosqueezing Transform — AUDIT — select adapter or native — `0.16.0`

  (e0183)=
  <a name="e0183"></a>
- [ ] **E0184** — Wavelet Hard Thresholding — AUDIT — select adapter or native — `0.16.0`

  (e0184)=
  <a name="e0184"></a>
- [ ] **E0185** — Wavelet Packet Decomposition — AUDIT — select adapter or native — `0.16.0`

  (e0185)=
  <a name="e0185"></a>
- [ ] **E0186** — Wavelet Soft Thresholding — AUDIT — select adapter or native — `0.16.0`

  (e0186)=
  <a name="e0186"></a>
- [ ] **E0187** — Wavelet Transform 2D — AUDIT — select adapter or native — `0.16.0`

  (e0187)=
  <a name="e0187"></a>
- [ ] **E0188** — Wiener Filter — AUDIT — select adapter or native — `0.16.0`

  (e0188)=
  <a name="e0188"></a>
- [ ] **E0189** — Zero-Phase Filtering — AUDIT — select adapter or native — `0.16.0`

  (e0189)=
  <a name="e0189"></a>

## axilentra.smoothing (89)

- [ ] **C0187** — EWMA — ADAPTER? `pandas` — `0.17.0`

  (c0187)=
  <a name="c0187"></a>
- [ ] **C0199** — Filtr Kalmana — ADAPTER? `filterpy` — `0.17.0`

  (c0199)=
  <a name="c0199"></a>
- [ ] **C0248** — Hampel Filter (fixed window) — ADAPTER? `hampel` — `0.17.0`

  (c0248)=
  <a name="c0248"></a>
- [ ] **C0249** — Hampel Filter (variable window) — ADAPTER? `hampel` — `0.17.0`

  (c0249)=
  <a name="c0249"></a>
- [ ] **C0463** — Particle Filters — ADAPTER? `filterpy` — `0.17.0`

  (c0463)=
  <a name="c0463"></a>
- [ ] **C0661** — Switching Kalman Filter (per state) — NATIVE? — no candidate identified — `0.17.0`

  (c0661)=
  <a name="c0661"></a>
- [ ] **E0190** — Adaptive Bandwidth KDE — AUDIT — select adapter or native — `0.18.0`

  (e0190)=
  <a name="e0190"></a>
- [ ] **E0191** — Adaptive Moving Average — AUDIT — select adapter or native — `0.18.0`

  (e0191)=
  <a name="e0191"></a>
- [ ] **E0192** — Adaptive Total Variation — AUDIT — select adapter or native — `0.18.0`

  (e0192)=
  <a name="e0192"></a>
- [ ] **E0193** — Anisotropic Diffusion — AUDIT — select adapter or native — `0.18.0`

  (e0193)=
  <a name="e0193"></a>
- [ ] **E0194** — Bayesian Smoothing — AUDIT — select adapter or native — `0.18.0`

  (e0194)=
  <a name="e0194"></a>
- [ ] **E0195** — Biharmonic Smoothing — AUDIT — select adapter or native — `0.18.0`

  (e0195)=
  <a name="e0195"></a>
- [ ] **E0196** — Bilateral Filter — AUDIT — select adapter or native — `0.18.0`

  (e0196)=
  <a name="e0196"></a>
- [ ] **E0197** — Boundary-Corrected KDE — AUDIT — select adapter or native — `0.18.0`

  (e0197)=
  <a name="e0197"></a>
- [ ] **E0198** — Box Blur — AUDIT — select adapter or native — `0.18.0`

  (e0198)=
  <a name="e0198"></a>
- [ ] **E0199** — Centered Moving Average — AUDIT — select adapter or native — `0.18.0`

  (e0199)=
  <a name="e0199"></a>
- [ ] **E0200** — DEMA — AUDIT — select adapter or native — `0.18.0`

  (e0200)=
  <a name="e0200"></a>
- [ ] **E0201** — EMA — AUDIT — select adapter or native — `0.18.0`

  (e0201)=
  <a name="e0201"></a>
- [ ] **E0202** — Fixed-Lag Smoother — AUDIT — select adapter or native — `0.18.0`

  (e0202)=
  <a name="e0202"></a>
- [ ] **E0203** — Fractional Diffusion — AUDIT — select adapter or native — `0.18.0`

  (e0203)=
  <a name="e0203"></a>
- [ ] **E0204** — Fractional Savitzky–Golay — AUDIT — select adapter or native — `0.18.0`

  (e0204)=
  <a name="e0204"></a>
- [ ] **E0205** — Fractional Total Variation — AUDIT — select adapter or native — `0.18.0`

  (e0205)=
  <a name="e0205"></a>
- [ ] **E0206** — FRAMA — AUDIT — select adapter or native — `0.18.0`

  (e0206)=
  <a name="e0206"></a>
- [ ] **E0207** — Fused LASSO — AUDIT — select adapter or native — `0.18.0`

  (e0207)=
  <a name="e0207"></a>
- [ ] **E0208** — Gaussian Blur 2D — AUDIT — select adapter or native — `0.18.0`

  (e0208)=
  <a name="e0208"></a>
- [ ] **E0209** — Gaussian Kernel Smoothing — AUDIT — select adapter or native — `0.18.0`

  (e0209)=
  <a name="e0209"></a>
- [ ] **E0210** — Gaussian Moving Average — AUDIT — select adapter or native — `0.18.0`

  (e0210)=
  <a name="e0210"></a>
- [ ] **E0211** — Gaussian Process Regression — AUDIT — select adapter or native — `0.18.0`

  (e0211)=
  <a name="e0211"></a>
- [ ] **E0212** — Geometric Moving Average — AUDIT — select adapter or native — `0.18.0`

  (e0212)=
  <a name="e0212"></a>
- [ ] **E0213** — Graph Heat Diffusion — AUDIT — select adapter or native — `0.18.0`

  (e0213)=
  <a name="e0213"></a>
- [ ] **E0214** — Guided Filter — AUDIT — select adapter or native — `0.18.0`

  (e0214)=
  <a name="e0214"></a>
- [ ] **E0215** — Harmonic Moving Average — AUDIT — select adapter or native — `0.19.0`

  (e0215)=
  <a name="e0215"></a>
- [ ] **E0216** — Heat Equation Smoothing — AUDIT — select adapter or native — `0.19.0`

  (e0216)=
  <a name="e0216"></a>
- [ ] **E0217** — Heat Kernel Smoothing — AUDIT — select adapter or native — `0.19.0`

  (e0217)=
  <a name="e0217"></a>
- [ ] **E0218** — Higher-Order Trend Filtering — AUDIT — select adapter or native — `0.19.0`

  (e0218)=
  <a name="e0218"></a>
- [ ] **E0219** — Hodge Laplacian Filtering — AUDIT — select adapter or native — `0.19.0`

  (e0219)=
  <a name="e0219"></a>
- [ ] **E0220** — Hodrick–Prescott Filter — AUDIT — select adapter or native — `0.19.0`

  (e0220)=
  <a name="e0220"></a>
- [ ] **E0221** — Holt Smoothing — AUDIT — select adapter or native — `0.19.0`

  (e0221)=
  <a name="e0221"></a>
- [ ] **E0222** — Holt–Winters — AUDIT — select adapter or native — `0.19.0`

  (e0222)=
  <a name="e0222"></a>
- [ ] **E0223** — Huber Regularization — AUDIT — select adapter or native — `0.19.0`

  (e0223)=
  <a name="e0223"></a>
- [ ] **E0224** — Kaufman Adaptive Moving Average — AUDIT — select adapter or native — `0.19.0`

  (e0224)=
  <a name="e0224"></a>
- [ ] **E0225** — L1 Trend Filtering — AUDIT — select adapter or native — `0.19.0`

  (e0225)=
  <a name="e0225"></a>
- [ ] **E0226** — L2 Trend Filtering — AUDIT — select adapter or native — `0.19.0`

  (e0226)=
  <a name="e0226"></a>
- [ ] **E0227** — Laplacian Smoothing — AUDIT — select adapter or native — `0.19.0`

  (e0227)=
  <a name="e0227"></a>
- [ ] **E0228** — Local Polynomial Regression — AUDIT — select adapter or native — `0.19.0`

  (e0228)=
  <a name="e0228"></a>
- [ ] **E0229** — Local Quantile Regression — AUDIT — select adapter or native — `0.19.0`

  (e0229)=
  <a name="e0229"></a>
- [ ] **E0230** — LOESS — AUDIT — select adapter or native — `0.19.0`

  (e0230)=
  <a name="e0230"></a>
- [ ] **E0231** — LOWESS — AUDIT — select adapter or native — `0.19.0`

  (e0231)=
  <a name="e0231"></a>
- [ ] **E0232** — Markov Switching Smoothing — AUDIT — select adapter or native — `0.19.0`

  (e0232)=
  <a name="e0232"></a>
- [ ] **E0233** — Mass-Preserving Smoothing — AUDIT — select adapter or native — `0.19.0`

  (e0233)=
  <a name="e0233"></a>
- [ ] **E0234** — Maximum Entropy Reconstruction — AUDIT — select adapter or native — `0.19.0`

  (e0234)=
  <a name="e0234"></a>
- [ ] **E0235** — Mean Curvature Flow — AUDIT — select adapter or native — `0.19.0`

  (e0235)=
  <a name="e0235"></a>
- [ ] **E0236** — Median Filter 2D — AUDIT — select adapter or native — `0.19.0`

  (e0236)=
  <a name="e0236"></a>
- [ ] **E0237** — Morse–Smale Simplification — AUDIT — select adapter or native — `0.19.0`

  (e0237)=
  <a name="e0237"></a>
- [ ] **E0238** — Moving Least Squares — AUDIT — select adapter or native — `0.19.0`

  (e0238)=
  <a name="e0238"></a>
- [ ] **E0239** — Moving Median — AUDIT — select adapter or native — `0.19.0`

  (e0239)=
  <a name="e0239"></a>
- [ ] **E0240** — Mumford–Shah Functional — AUDIT — select adapter or native — `0.20.0`

  (e0240)=
  <a name="e0240"></a>
- [ ] **E0241** — Nadaraya–Watson — AUDIT — select adapter or native — `0.20.0`

  (e0241)=
  <a name="e0241"></a>
- [ ] **E0242** — Non-Local Means — AUDIT — select adapter or native — `0.20.0`

  (e0242)=
  <a name="e0242"></a>
- [ ] **E0243** — Nonlinear Scale-Space — AUDIT — select adapter or native — `0.20.0`

  (e0243)=
  <a name="e0243"></a>
- [ ] **E0244** — Nonlocal Diffusion — AUDIT — select adapter or native — `0.20.0`

  (e0244)=
  <a name="e0244"></a>
- [ ] **E0245** — P-splines — AUDIT — select adapter or native — `0.20.0`

  (e0245)=
  <a name="e0245"></a>
- [ ] **E0246** — Particle Smoother — AUDIT — select adapter or native — `0.20.0`

  (e0246)=
  <a name="e0246"></a>
- [ ] **E0247** — Perona–Malik Diffusion — AUDIT — select adapter or native — `0.20.0`

  (e0247)=
  <a name="e0247"></a>
- [ ] **E0248** — Positive Spline Approximation — AUDIT — select adapter or native — `0.20.0`

  (e0248)=
  <a name="e0248"></a>
- [ ] **E0249** — Potts Model — AUDIT — select adapter or native — `0.20.0`

  (e0249)=
  <a name="e0249"></a>
- [ ] **E0250** — Ricci Flow Smoothing — AUDIT — select adapter or native — `0.20.0`

  (e0250)=
  <a name="e0250"></a>
- [ ] **E0251** — Robust LOESS — AUDIT — select adapter or native — `0.20.0`

  (e0251)=
  <a name="e0251"></a>
- [ ] **E0252** — RTS Smoother — AUDIT — select adapter or native — `0.20.0`

  (e0252)=
  <a name="e0252"></a>
- [ ] **E0253** — Savitzky–Golay — AUDIT — select adapter or native — `0.20.0`

  (e0253)=
  <a name="e0253"></a>
- [ ] **E0254** — Scale-Space Theory — AUDIT — select adapter or native — `0.20.0`

  (e0254)=
  <a name="e0254"></a>
- [ ] **E0255** — SMA — AUDIT — select adapter or native — `0.20.0`

  (e0255)=
  <a name="e0255"></a>
- [ ] **E0256** — Smoothing Splines — AUDIT — select adapter or native — `0.20.0`

  (e0256)=
  <a name="e0256"></a>
- [ ] **E0257** — TEMA — AUDIT — select adapter or native — `0.20.0`

  (e0257)=
  <a name="e0257"></a>
- [ ] **E0258** — Tikhonov Regularization — AUDIT — select adapter or native — `0.20.0`

  (e0258)=
  <a name="e0258"></a>
- [ ] **E0259** — TMA — AUDIT — select adapter or native — `0.20.0`

  (e0259)=
  <a name="e0259"></a>
- [ ] **E0260** — Topology-Preserving Smoothing — AUDIT — select adapter or native — `0.20.0`

  (e0260)=
  <a name="e0260"></a>
- [ ] **E0261** — Total Generalized Variation — AUDIT — select adapter or native — `0.20.0`

  (e0261)=
  <a name="e0261"></a>
- [ ] **E0262** — Total Variation 2D — AUDIT — select adapter or native — `0.20.0`

  (e0262)=
  <a name="e0262"></a>
- [ ] **E0263** — Total Variation Denoising — AUDIT — select adapter or native — `0.20.0`

  (e0263)=
  <a name="e0263"></a>
- [ ] **E0264** — Trimmed Moving Mean — AUDIT — select adapter or native — `0.20.0`

  (e0264)=
  <a name="e0264"></a>
- [ ] **E0265** — TV Flow — AUDIT — select adapter or native — `0.21.0`

  (e0265)=
  <a name="e0265"></a>
- [ ] **E0266** — Variable Index Dynamic Average — AUDIT — select adapter or native — `0.21.0`

  (e0266)=
  <a name="e0266"></a>
- [ ] **E0267** — Variational Bayesian Smoothing — AUDIT — select adapter or native — `0.21.0`

  (e0267)=
  <a name="e0267"></a>
- [ ] **E0268** — Wasserstein Gradient Flow — AUDIT — select adapter or native — `0.21.0`

  (e0268)=
  <a name="e0268"></a>
- [ ] **E0269** — Whittaker Smoothing — AUDIT — select adapter or native — `0.21.0`

  (e0269)=
  <a name="e0269"></a>
- [ ] **E0270** — Whittaker–Henderson — AUDIT — select adapter or native — `0.21.0`

  (e0270)=
  <a name="e0270"></a>
- [ ] **E0271** — Winsorized Moving Mean — AUDIT — select adapter or native — `0.21.0`

  (e0271)=
  <a name="e0271"></a>
- [ ] **E0272** — WMA — AUDIT — select adapter or native — `0.21.0`

  (e0272)=
  <a name="e0272"></a>

## axilentra.interpolation (15)

- [ ] **C0628** — Spline Approximation (local splines O(n)) — NATIVE? — no candidate identified — `0.22.0`

  (c0628)=
  <a name="c0628"></a>
- [ ] **E0091** — Akima Interpolation — AUDIT — select adapter or native — `0.22.0`

  (e0091)=
  <a name="e0091"></a>
- [ ] **E0092** — B-splines — AUDIT — select adapter or native — `0.22.0`

  (e0092)=
  <a name="e0092"></a>
- [ ] **E0093** — Bézier Curves — AUDIT — select adapter or native — `0.22.0`

  (e0093)=
  <a name="e0093"></a>
- [ ] **E0094** — Catmull–Rom Spline — AUDIT — select adapter or native — `0.22.0`

  (e0094)=
  <a name="e0094"></a>
- [ ] **E0095** — Cubic Spline — AUDIT — select adapter or native — `0.22.0`

  (e0095)=
  <a name="e0095"></a>
- [ ] **E0096** — Hermite Interpolation — AUDIT — select adapter or native — `0.22.0`

  (e0096)=
  <a name="e0096"></a>
- [ ] **E0097** — Linear Interpolation — AUDIT — select adapter or native — `0.22.0`

  (e0097)=
  <a name="e0097"></a>
- [ ] **E0098** — Natural Cubic Spline — AUDIT — select adapter or native — `0.22.0`

  (e0098)=
  <a name="e0098"></a>
- [ ] **E0099** — NURBS — AUDIT — select adapter or native — `0.22.0`

  (e0099)=
  <a name="e0099"></a>
- [ ] **E0100** — PCHIP — AUDIT — select adapter or native — `0.22.0`

  (e0100)=
  <a name="e0100"></a>
- [ ] **E0101** — Radial Basis Functions — AUDIT — select adapter or native — `0.22.0`

  (e0101)=
  <a name="e0101"></a>
- [ ] **E0102** — Schrödinger Bridge Interpolation — AUDIT — select adapter or native — `0.22.0`

  (e0102)=
  <a name="e0102"></a>
- [ ] **E0103** — Tensor Product Splines — AUDIT — select adapter or native — `0.22.0`

  (e0103)=
  <a name="e0103"></a>
- [ ] **E0104** — Thin Plate Splines — AUDIT — select adapter or native — `0.22.0`

  (e0104)=
  <a name="e0104"></a>

## axilentra.extrapolation (73)

- [ ] **E0008** — AAA Algorithm — AUDIT — select adapter or native — `0.23.0`

  (e0008)=
  <a name="e0008"></a>
- [ ] **E0009** — Analytic Continuation — AUDIT — select adapter or native — `0.23.0`

  (e0009)=
  <a name="e0009"></a>
- [ ] **E0010** — Arbitrage-Free Extrapolation — AUDIT — select adapter or native — `0.23.0`

  (e0010)=
  <a name="e0010"></a>
- [ ] **E0011** — Asymptotic Extrapolation — AUDIT — select adapter or native — `0.23.0`

  (e0011)=
  <a name="e0011"></a>
- [ ] **E0012** — Barycentric Rational Approximation — AUDIT — select adapter or native — `0.23.0`

  (e0012)=
  <a name="e0012"></a>
- [ ] **E0013** — Bayesian Dynamic Linear Models — AUDIT — select adapter or native — `0.23.0`

  (e0013)=
  <a name="e0013"></a>
- [ ] **E0014** — Bounded Extrapolation — AUDIT — select adapter or native — `0.23.0`

  (e0014)=
  <a name="e0014"></a>
- [ ] **E0015** — Burg Method — AUDIT — select adapter or native — `0.23.0`

  (e0015)=
  <a name="e0015"></a>
- [ ] **E0016** — Characteristic Function Extrapolation — AUDIT — select adapter or native — `0.23.0`

  (e0016)=
  <a name="e0016"></a>
- [ ] **E0017** — Chebyshev Extrapolation — AUDIT — select adapter or native — `0.23.0`

  (e0017)=
  <a name="e0017"></a>
- [ ] **E0018** — Constant Extrapolation — AUDIT — select adapter or native — `0.23.0`

  (e0018)=
  <a name="e0018"></a>
- [ ] **E0019** — Convexity-Preserving Extrapolation — AUDIT — select adapter or native — `0.23.0`

  (e0019)=
  <a name="e0019"></a>
- [ ] **E0020** — Copula Extrapolation — AUDIT — select adapter or native — `0.23.0`

  (e0020)=
  <a name="e0020"></a>
- [ ] **E0021** — Damped Holt — AUDIT — select adapter or native — `0.23.0`

  (e0021)=
  <a name="e0021"></a>
- [ ] **E0022** — EMD Extrapolation — AUDIT — select adapter or native — `0.23.0`

  (e0022)=
  <a name="e0022"></a>
- [ ] **E0023** — ESPRIT — AUDIT — select adapter or native — `0.23.0`

  (e0023)=
  <a name="e0023"></a>
- [ ] **E0024** — ETS — AUDIT — select adapter or native — `0.23.0`

  (e0024)=
  <a name="e0024"></a>
- [ ] **E0025** — Exponential Extrapolation — AUDIT — select adapter or native — `0.23.0`

  (e0025)=
  <a name="e0025"></a>
- [ ] **E0026** — Fisher–Rao Geodesics — AUDIT — select adapter or native — `0.23.0`

  (e0026)=
  <a name="e0026"></a>
- [ ] **E0027** — Fourier Continuation — AUDIT — select adapter or native — `0.23.0`

  (e0027)=
  <a name="e0027"></a>
- [ ] **E0028** — Fourier Extrapolation — AUDIT — select adapter or native — `0.23.0`

  (e0028)=
  <a name="e0028"></a>
- [ ] **E0029** — Fractional Taylor Expansion — AUDIT — select adapter or native — `0.23.0`

  (e0029)=
  <a name="e0029"></a>
- [ ] **E0030** — Functional Autoregression — AUDIT — select adapter or native — `0.23.0`

  (e0030)=
  <a name="e0030"></a>
- [ ] **E0031** — Functional PCA Forecasting — AUDIT — select adapter or native — `0.23.0`

  (e0031)=
  <a name="e0031"></a>
- [ ] **E0032** — Gaussian Process Extrapolation — AUDIT — select adapter or native — `0.23.0`

  (e0032)=
  <a name="e0032"></a>
- [ ] **E0033** — Gompertz Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0033)=
  <a name="e0033"></a>
- [ ] **E0034** — Hankel DMD — AUDIT — select adapter or native — `0.24.0`

  (e0034)=
  <a name="e0034"></a>
- [ ] **E0035** — Harmonic Regression — AUDIT — select adapter or native — `0.24.0`

  (e0035)=
  <a name="e0035"></a>
- [ ] **E0036** — Interval Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0036)=
  <a name="e0036"></a>
- [ ] **E0037** — Kalman Prediction — AUDIT — select adapter or native — `0.24.0`

  (e0037)=
  <a name="e0037"></a>
- [ ] **E0038** — Laplace Transform Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0038)=
  <a name="e0038"></a>
- [ ] **E0039** — Linear Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0039)=
  <a name="e0039"></a>
- [ ] **E0040** — Linear Prediction — AUDIT — select adapter or native — `0.24.0`

  (e0040)=
  <a name="e0040"></a>
- [ ] **E0041** — Local Polynomial Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0041)=
  <a name="e0041"></a>
- [ ] **E0042** — Log-Euclidean Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0042)=
  <a name="e0042"></a>
- [ ] **E0043** — Logarithmic Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0043)=
  <a name="e0043"></a>
- [ ] **E0044** — Logistic Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0044)=
  <a name="e0044"></a>
- [ ] **E0045** — Markov Switching Forecast — AUDIT — select adapter or native — `0.24.0`

  (e0045)=
  <a name="e0045"></a>
- [ ] **E0046** — Mass-Conserving Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0046)=
  <a name="e0046"></a>
- [ ] **E0047** — Matrix Pencil Method — AUDIT — select adapter or native — `0.24.0`

  (e0047)=
  <a name="e0047"></a>
- [ ] **E0048** — Maximum Entropy Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0048)=
  <a name="e0048"></a>
- [ ] **E0049** — Mittag-Leffler Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0049)=
  <a name="e0049"></a>
- [ ] **E0050** — Monotone Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0050)=
  <a name="e0050"></a>
- [ ] **E0051** — MSSA Forecasting — AUDIT — select adapter or native — `0.24.0`

  (e0051)=
  <a name="e0051"></a>
- [ ] **E0052** — Multiresolution Forecasting — AUDIT — select adapter or native — `0.24.0`

  (e0052)=
  <a name="e0052"></a>
- [ ] **E0053** — MUSIC — AUDIT — select adapter or native — `0.24.0`

  (e0053)=
  <a name="e0053"></a>
- [ ] **E0054** — Nonnegative Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0054)=
  <a name="e0054"></a>
- [ ] **E0055** — Padé Approximation — AUDIT — select adapter or native — `0.24.0`

  (e0055)=
  <a name="e0055"></a>
- [ ] **E0056** — Piecewise Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0056)=
  <a name="e0056"></a>
- [ ] **E0057** — Polynomial Extrapolation — AUDIT — select adapter or native — `0.24.0`

  (e0057)=
  <a name="e0057"></a>
- [ ] **E0058** — Positive-Definite Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0058)=
  <a name="e0058"></a>
- [ ] **E0059** — Power Law Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0059)=
  <a name="e0059"></a>
- [ ] **E0060** — Probability-Preserving Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0060)=
  <a name="e0060"></a>
- [ ] **E0061** — Prony Method — AUDIT — select adapter or native — `0.25.0`

  (e0061)=
  <a name="e0061"></a>
- [ ] **E0062** — Quadratic Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0062)=
  <a name="e0062"></a>
- [ ] **E0063** — Quantile Function Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0063)=
  <a name="e0063"></a>
- [ ] **E0064** — Rational Chebyshev Approximation — AUDIT — select adapter or native — `0.25.0`

  (e0064)=
  <a name="e0064"></a>
- [ ] **E0065** — Rational Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0065)=
  <a name="e0065"></a>
- [ ] **E0066** — Regularized Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0066)=
  <a name="e0066"></a>
- [ ] **E0067** — Riemannian Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0067)=
  <a name="e0067"></a>
- [ ] **E0068** — Robust Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0068)=
  <a name="e0068"></a>
- [ ] **E0069** — Set-Membership Prediction — AUDIT — select adapter or native — `0.25.0`

  (e0069)=
  <a name="e0069"></a>
- [ ] **E0070** — Set-Valued Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0070)=
  <a name="e0070"></a>
- [ ] **E0071** — Shape-Preserving Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0071)=
  <a name="e0071"></a>
- [ ] **E0072** — SPD Manifold Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0072)=
  <a name="e0072"></a>
- [ ] **E0073** — SSA Forecasting — AUDIT — select adapter or native — `0.25.0`

  (e0073)=
  <a name="e0073"></a>
- [ ] **E0074** — Stability-Constrained Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0074)=
  <a name="e0074"></a>
- [ ] **E0075** — Taylor Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0075)=
  <a name="e0075"></a>
- [ ] **E0076** — Theta Method — AUDIT — select adapter or native — `0.25.0`

  (e0076)=
  <a name="e0076"></a>
- [ ] **E0077** — Trigonometric Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0077)=
  <a name="e0077"></a>
- [ ] **E0078** — VMD Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0078)=
  <a name="e0078"></a>
- [ ] **E0079** — Wasserstein Geodesic Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0079)=
  <a name="e0079"></a>
- [ ] **E0080** — Wavelet-Based Extrapolation — AUDIT — select adapter or native — `0.25.0`

  (e0080)=
  <a name="e0080"></a>

## axilentra.timeseries (30)

- [ ] **C0026** — AR — ADAPTER? `statsmodels` — `0.26.0`

  (c0026)=
  <a name="c0026"></a>
- [ ] **C0029** — ARFIMA (truncated memory) — NATIVE? — no candidate identified — `0.26.0`

  (c0029)=
  <a name="c0029"></a>
- [ ] **C0030** — ARIMA — ADAPTER? `statsmodels` — `0.26.0`

  (c0030)=
  <a name="c0030"></a>
- [ ] **C0031** — ARMA — ADAPTER? `statsmodels` — `0.26.0`

  (c0031)=
  <a name="c0031"></a>
- [ ] **C0034** — Autocorrelation Decay (fixed lags) — NATIVE? — no candidate identified — `0.26.0`

  (c0034)=
  <a name="c0034"></a>
- [ ] **C0035** — Autocorrelation Function (FFT) — ADAPTER? `statsmodels` — `0.26.0`

  (c0035)=
  <a name="c0035"></a>
- [ ] **C0037** — Autokorelacja — ADAPTER? `statsmodels` — `0.26.0`

  (c0037)=
  <a name="c0037"></a>
- [ ] **C0055** — Bayesian VAR — NATIVE? — no candidate identified — `0.26.0`

  (c0055)=
  <a name="c0055"></a>
- [ ] **C0106** — Cross-Quantilogram (one pair and lag) — ADAPTER? `qqfrontier` — `0.26.0`

  (c0106)=
  <a name="c0106"></a>
- [ ] **C0107** — Cross-Quantilogram Matrix (d² pairs: O(nd²) per quantile) — NATIVE? — no candidate identified — `0.26.0`

  (c0107)=
  <a name="c0107"></a>
- [ ] **C0125** — Directional Change Analysis — NATIVE? — no candidate identified — `0.26.0`

  (c0125)=
  <a name="c0125"></a>
- [ ] **C0150** — Dynamic Time Warping (equal lengths) — ADAPTER? `tslearn` — `0.26.0`

  (c0150)=
  <a name="c0150"></a>
- [ ] **C0184** — Event Time — NATIVE? — no candidate identified — `0.26.0`

  (c0184)=
  <a name="c0184"></a>
- [ ] **C0309** — Kointegracja Johansena — ADAPTER? `statsmodels` — `0.26.0`

  (c0309)=
  <a name="c0309"></a>
- [ ] **C0343** — MA — ADAPTER? `statsmodels` — `0.26.0`

  (c0343)=
  <a name="c0343"></a>
- [ ] **C0373** — Markov Switching — ADAPTER? `statsmodels` — `0.26.0`

  (c0373)=
  <a name="c0373"></a>
- [ ] **C0398** — State-Space Models — ADAPTER? `statsmodels` — `0.26.0`

  (c0398)=
  <a name="c0398"></a>
- [ ] **C0399** — Regime Modeling — NATIVE? — no candidate identified — `0.26.0`

  (c0399)=
  <a name="c0399"></a>
- [ ] **C0426** — Nonlinear Autoregression — NATIVE? — no candidate identified — `0.26.0`

  (c0426)=
  <a name="c0426"></a>
- [ ] **C0461** — Partial Autocorrelation (O(k²) po ACF) — ADAPTER? `statsmodels` — `0.26.0`

  (c0461)=
  <a name="c0461"></a>
- [ ] **C0490** — Price Change Time — NATIVE? — no candidate identified — `0.26.0`

  (c0490)=
  <a name="c0490"></a>
- [ ] **C0504** — Quantilogram (single lag) — NATIVE? — no candidate identified — `0.27.0`

  (c0504)=
  <a name="c0504"></a>
- [ ] **C0505** — Quantilogram (multiple lags O(nk)) — NATIVE? — no candidate identified — `0.27.0`

  (c0505)=
  <a name="c0505"></a>
- [ ] **C0597** — SARIMA — ADAPTER? `statsmodels` — `0.26.0`

  (c0597)=
  <a name="c0597"></a>
- [ ] **C0634** — STAR — NATIVE? — no candidate identified — `0.27.0`

  (c0634)=
  <a name="c0634"></a>
- [ ] **C0666** — TAR — NATIVE? — no candidate identified — `0.27.0`

  (c0666)=
  <a name="c0666"></a>
- [ ] **C0676** — Granger Causality Test — ADAPTER? `statsmodels` — `0.26.0`

  (c0676)=
  <a name="c0676"></a>
- [ ] **C0690** — Trade Time — NATIVE? — no candidate identified — `0.27.0`

  (c0690)=
  <a name="c0690"></a>
- [ ] **C0706** — VAR — ADAPTER? `statsmodels` — `0.26.0`

  (c0706)=
  <a name="c0706"></a>
- [ ] **C0711** — VECM — ADAPTER? `statsmodels` — `0.26.0`

  (c0711)=
  <a name="c0711"></a>

## axilentra.stochastic (85)

- [ ] **C0003** — Absorbing Markov Chains (propagation) — ADAPTER? `quantecon` — `0.28.0`

  (c0003)=
  <a name="c0003"></a>
- [ ] **C0025** — Anomalous Diffusion (local approximation) — NATIVE? — no candidate identified — `0.28.0`

  (c0025)=
  <a name="c0025"></a>
- [ ] **C0038** — Autoregressive Conditional Duration — NATIVE? — no candidate identified — `0.29.0`

  (c0038)=
  <a name="c0038"></a>
- [ ] **C0039** — Autoregressive Conditional Duration (O(Inp)) — NATIVE? — no candidate identified — `0.29.0`

  (c0039)=
  <a name="c0039"></a>
- [ ] **C0064** — Birth-Death Processes (simulation O(n)) — NATIVE? — no candidate identified — `0.29.0`

  (c0064)=
  <a name="c0064"></a>
- [ ] **C0105** — Cross-Hawkes — ADAPTER? `tick` — `0.28.0`

  (c0105)=
  <a name="c0105"></a>
- [ ] **C0189** — Excursion Theory (simulation) — NATIVE? — no candidate identified — `0.29.0`

  (c0189)=
  <a name="c0189"></a>
- [ ] **C0201** — First Passage Theory (Monte Carlo) — NATIVE? — no candidate identified — `0.29.0`

  (c0201)=
  <a name="c0201"></a>
- [ ] **C0202** — First Passage Time — NATIVE? — no candidate identified — `0.29.0`

  (c0202)=
  <a name="c0202"></a>
- [ ] **C0203** — First Passage Time (observed path) — NATIVE? — no candidate identified — `0.29.0`

  (c0203)=
  <a name="c0203"></a>
- [ ] **C0209** — Fokker–Planck Equation — NATIVE? — no candidate identified — `0.29.0`

  (c0209)=
  <a name="c0209"></a>
- [ ] **C0215** — Fractional Brownian Motion (Cholesky: additional O(n³)) — ADAPTER? `fbm` — `0.28.0`

  (c0215)=
  <a name="c0215"></a>
- [ ] **C0221** — Freidlin–Wentzell Theory (path optimization) — NATIVE? — no candidate identified — `0.29.0`

  (c0221)=
  <a name="c0221"></a>
- [ ] **C0224** — Gambler’s Ruin (simulation) — NATIVE? — no candidate identified — `0.29.0`

  (c0224)=
  <a name="c0224"></a>
- [ ] **C0237** — Geometric Brownian Motion — ADAPTER? `stochastic` — `0.28.0`

  (c0237)=
  <a name="c0237"></a>
- [ ] **C0251** — Hawkes Contagion Models — NATIVE? — no candidate identified — `0.29.0`

  (c0251)=
  <a name="c0251"></a>
- [ ] **C0252** — Hawkes Multi-Kernel — NATIVE? — no candidate identified — `0.29.0`

  (c0252)=
  <a name="c0252"></a>
- [ ] **C0253** — Hawkes Networks — NATIVE? — no candidate identified — `0.29.0`

  (c0253)=
  <a name="c0253"></a>
- [ ] **C0254** — Hawkes Processes — ADAPTER? `tick` — `0.28.0`

  (c0254)=
  <a name="c0254"></a>
- [ ] **C0255** — Hawkes Residuals — NATIVE? — no candidate identified — `0.29.0`

  (c0255)=
  <a name="c0255"></a>
- [ ] **C0256** — Hawkes Simulation (intensity cost) — ADAPTER? `tick` — `0.28.0`

  (c0256)=
  <a name="c0256"></a>
- [ ] **C0260** — Hidden Markov Models (HMM) — ADAPTER? `hmmlearn` — `0.28.0`

  (c0260)=
  <a name="c0260"></a>
- [ ] **C0262** — Hidden Semi-Markov Models (HSMM) — ADAPTER? `hsmmlearn` — `0.28.0`

  (c0262)=
  <a name="c0262"></a>
- [ ] **C0277** — Hydrodynamic Limits (1D grid) — NATIVE? — no candidate identified — `0.29.0`

  (c0277)=
  <a name="c0277"></a>
- [ ] **C0285** — Instanton Methods — NATIVE? — no candidate identified — `0.29.0`

  (c0285)=
  <a name="c0285"></a>
- [ ] **C0286** — Interacting Particle Systems (C depends on the interaction) — NATIVE? — no candidate identified — `0.29.0`

  (c0286)=
  <a name="c0286"></a>
- [ ] **C0290** — Inverse Statistics — NATIVE? — no candidate identified — `0.29.0`

  (c0290)=
  <a name="c0290"></a>
- [ ] **C0291** — Inverse Statistics (naive O(n²)) — NATIVE? — no candidate identified — `0.29.0`

  (c0291)=
  <a name="c0291"></a>
- [ ] **C0296** — Jump Diffusion — NATIVE? — no candidate identified — `0.29.0`

  (c0296)=
  <a name="c0296"></a>
- [ ] **C0312** — Kramers–Moyal Expansion (histogram) — NATIVE? — no candidate identified — `0.30.0`

  (c0312)=
  <a name="c0312"></a>
- [ ] **C0334** — Local Time Theory (discretization) — NATIVE? — no candidate identified — `0.30.0`

  (c0334)=
  <a name="c0334"></a>
- [ ] **C0342** — Lévy First Passage (simulation) — NATIVE? — no candidate identified — `0.30.0`

  (c0342)=
  <a name="c0342"></a>
- [ ] **C0354** — Malliavin Calculus — NATIVE? — no candidate identified — `0.30.0`

  (c0354)=
  <a name="c0354"></a>
- [ ] **C0355** — Malliavin Calculus (Monte Carlo) — NATIVE? — no candidate identified — `0.30.0`

  (c0355)=
  <a name="c0355"></a>
- [ ] **C0360** — Marked Hawkes Processes — NATIVE? — no candidate identified — `0.30.0`

  (c0360)=
  <a name="c0360"></a>
- [ ] **C0361** — Marked Point Processes — NATIVE? — no candidate identified — `0.30.0`

  (c0361)=
  <a name="c0361"></a>
- [ ] **C0370** — Markov Additive Processes — NATIVE? — no candidate identified — `0.30.0`

  (c0370)=
  <a name="c0370"></a>
- [ ] **C0371** — Markov Chain (propagation) — ADAPTER? `quantecon` — `0.28.0`

  (c0371)=
  <a name="c0371"></a>
- [ ] **C0372** — Markov Jump Processes (event-driven simulation) — NATIVE? — no candidate identified — `0.30.0`

  (c0372)=
  <a name="c0372"></a>
- [ ] **C0376** — Martingale Methods — NATIVE? — no candidate identified — `0.30.0`

  (c0376)=
  <a name="c0376"></a>
- [ ] **C0383** — Merton Jump Diffusion — NATIVE? — no candidate identified — `0.30.0`

  (c0383)=
  <a name="c0383"></a>
- [ ] **C0417** — Multivariate Hawkes — ADAPTER? `tick` — `0.28.0`

  (c0417)=
  <a name="c0417"></a>
- [ ] **C0418** — Multivariate Hawkes Processes — ADAPTER? `tick` — `0.28.0`

  (c0418)=
  <a name="c0418"></a>
- [ ] **C0430** — Nonlinear Hawkes — NATIVE? — no candidate identified — `0.30.0`

  (c0430)=
  <a name="c0430"></a>
- [ ] **C0435** — Occupation Time — NATIVE? — no candidate identified — `0.30.0`

  (c0435)=
  <a name="c0435"></a>
- [ ] **C0453** — Ornstein–Uhlenbeck — ADAPTER? `stochastic` — `0.28.0`

  (c0453)=
  <a name="c0453"></a>
- [ ] **C0456** — P-Variation (fixed partition) — NATIVE? — no candidate identified — `0.30.0`

  (c0456)=
  <a name="c0456"></a>
- [ ] **C0465** — Path Signatures — ADAPTER? `iisignature` — `0.28.0`

  (c0465)=
  <a name="c0465"></a>
- [ ] **C0482** — Point Process Likelihood — NATIVE? — no candidate identified — `0.30.0`

  (c0482)=
  <a name="c0482"></a>
- [ ] **C0483** — Point Process Residual Analysis — NATIVE? — no candidate identified — `0.30.0`

  (c0483)=
  <a name="c0483"></a>
- [ ] **C0484** — Point Process Theory — NATIVE? — no candidate identified — `0.30.0`

  (c0484)=
  <a name="c0484"></a>
- [ ] **C0492** — Poisson Process — ADAPTER? `scipy` — `0.28.0`

  (c0492)=
  <a name="c0492"></a>
- [ ] **C0493** — Lévy Processes — NATIVE? — no candidate identified — `0.30.0`

  (c0493)=
  <a name="c0493"></a>
- [ ] **C0494** — Markov Processes — ADAPTER? `quantecon` — `0.28.0`

  (c0494)=
  <a name="c0494"></a>
- [ ] **C0498** — Quadratic Variation — NATIVE? — no candidate identified — `0.30.0`

  (c0498)=
  <a name="c0498"></a>
- [ ] **C0517** — Reaction–Diffusion Models — ADAPTER? `py-pde` — `0.28.0`

  (c0517)=
  <a name="c0517"></a>
- [ ] **C0540** — Renewal Reward Processes — NATIVE? — no candidate identified — `0.30.0`

  (c0540)=
  <a name="c0540"></a>
- [ ] **C0541** — Renewal Theory (empirical inter-arrival times) — NATIVE? — no candidate identified — `0.30.0`

  (c0541)=
  <a name="c0541"></a>
- [ ] **C0577** — Rough Hawkes Processes — NATIVE? — no candidate identified — `0.30.0`

  (c0577)=
  <a name="c0577"></a>
- [ ] **C0578** — Rough Path Theory — NATIVE? — no candidate identified — `0.30.0`

  (c0578)=
  <a name="c0578"></a>
- [ ] **C0579** — Rough Paths — NATIVE? — no candidate identified — `0.30.0`

  (c0579)=
  <a name="c0579"></a>
- [ ] **C0584** — Brownian Motion — ADAPTER? `stochastic` — `0.28.0`

  (c0584)=
  <a name="c0584"></a>
- [ ] **C0589** — Diffusion Equations — ADAPTER? `py-pde` — `0.28.0`

  (c0589)=
  <a name="c0589"></a>
- [ ] **C0590** — Langevin Equation — NATIVE? — no candidate identified — `0.31.0`

  (c0590)=
  <a name="c0590"></a>
- [ ] **C0591** — Navier–Stokes Equation (local explicit scheme, b = number of cells) — NATIVE? — no candidate identified — `0.31.0`

  (c0591)=
  <a name="c0591"></a>
- [ ] **C0603** — SDE — ADAPTER? `sdeint` — `0.28.0`

  (c0603)=
  <a name="c0603"></a>
- [ ] **C0621** — SPDE (1D local scheme) — NATIVE? — no candidate identified — `0.31.0`

  (c0621)=
  <a name="c0621"></a>
- [ ] **C0635** — State Dependent Hawkes Processes — NATIVE? — no candidate identified — `0.31.0`

  (c0635)=
  <a name="c0635"></a>
- [ ] **C0636** — State-Dependent Hawkes — NATIVE? — no candidate identified — `0.31.0`

  (c0636)=
  <a name="c0636"></a>
- [ ] **C0673** — Queueing Theory (event-driven simulation O(n log d)) — NATIVE? — no candidate identified — `0.31.0`

  (c0673)=
  <a name="c0673"></a>
- [ ] **C0679** — Time Changed Brownian Motion — NATIVE? — no candidate identified — `0.31.0`

  (c0679)=
  <a name="c0679"></a>
- [ ] **C0680** — Time Rescaling — NATIVE? — no candidate identified — `0.31.0`

  (c0680)=
  <a name="c0680"></a>
- [ ] **C0681** — Time Rescaling Theorem (exponential model) — NATIVE? — no candidate identified — `0.31.0`

  (c0681)=
  <a name="c0681"></a>
- [ ] **E0285** — Adaptive Kalman Filter — AUDIT — select adapter or native — `0.28.0`

  (e0285)=
  <a name="e0285"></a>
- [ ] **E0286** — Advection Equation — AUDIT — select adapter or native — `0.28.0`

  (e0286)=
  <a name="e0286"></a>
- [ ] **E0287** — Advection–Diffusion — AUDIT — select adapter or native — `0.28.0`

  (e0287)=
  <a name="e0287"></a>
- [ ] **E0288** — Alpha–Beta Filter — AUDIT — select adapter or native — `0.28.0`

  (e0288)=
  <a name="e0288"></a>
- [ ] **E0289** — Alpha–Beta–Gamma Filter — AUDIT — select adapter or native — `0.28.0`

  (e0289)=
  <a name="e0289"></a>
- [ ] **E0290** — Differential Inclusions — AUDIT — select adapter or native — `0.29.0`

  (e0290)=
  <a name="e0290"></a>
- [ ] **E0291** — Ensemble Kalman Filter — AUDIT — select adapter or native — `0.29.0`

  (e0291)=
  <a name="e0291"></a>
- [ ] **E0292** — Extended Kalman Filter — AUDIT — select adapter or native — `0.29.0`

  (e0292)=
  <a name="e0292"></a>
- [ ] **E0293** — Kalman–Bucy Filter — AUDIT — select adapter or native — `0.29.0`

  (e0293)=
  <a name="e0293"></a>
- [ ] **E0294** — Kolmogorov Forward Equation — AUDIT — select adapter or native — `0.29.0`

  (e0294)=
  <a name="e0294"></a>
- [ ] **E0295** — Particle Prediction — AUDIT — select adapter or native — `0.30.0`

  (e0295)=
  <a name="e0295"></a>
- [ ] **E0296** — Unscented Kalman Filter — AUDIT — select adapter or native — `0.31.0`

  (e0296)=
  <a name="e0296"></a>

## axilentra.spectral (18)

- [ ] **C0021** — Spectral Analysis — ADAPTER? `scipy` — `0.32.0`

  (c0021)=
  <a name="c0021"></a>
- [ ] **C0065** — Bispectrum (O(n²) na blok) — ADAPTER? `stingray` — `0.32.0`

  (c0065)=
  <a name="c0065"></a>
- [ ] **C0098** — Copula Spectral Density — NATIVE? — no candidate identified — `0.32.0`

  (c0098)=
  <a name="c0098"></a>
- [ ] **C0196** — FFT — ADAPTER? `scipy` — `0.32.0`

  (c0196)=
  <a name="c0196"></a>
- [ ] **C0217** — Fractional Fourier Transform (fast variant) — NATIVE? — no candidate identified — `0.32.0`

  (c0217)=
  <a name="c0217"></a>
- [ ] **C0266** — Higher-Order Spectral Analysis (order-dependent) — NATIVE? — no candidate identified — `0.32.0`

  (c0266)=
  <a name="c0266"></a>
- [ ] **C0267** — Hilbert–Huang Transform (FFT adds O(kn log n)) — NATIVE? — no candidate identified — `0.32.0`

  (c0267)=
  <a name="c0267"></a>
- [ ] **C0471** — Periodogram — ADAPTER? `scipy` — `0.32.0`

  (c0471)=
  <a name="c0471"></a>
- [ ] **C0499** — Quantile Coherence — ADAPTER? `qqfrontier` — `0.32.0`

  (c0499)=
  <a name="c0499"></a>
- [ ] **C0500** — Quantile Cross-Spectrum — NATIVE? — no candidate identified — `0.32.0`

  (c0500)=
  <a name="c0500"></a>
- [ ] **C0501** — Quantile Periodogram — NATIVE? — no candidate identified — `0.32.0`

  (c0501)=
  <a name="c0501"></a>
- [ ] **C0503** — Quantile Spectral Analysis (per quantile) — NATIVE? — no candidate identified — `0.32.0`

  (c0503)=
  <a name="c0503"></a>
- [ ] **C0592** — S-transform — NATIVE? — no candidate identified — `0.32.0`

  (c0592)=
  <a name="c0592"></a>
- [ ] **C0637** — STFT — ADAPTER? `scipy` — `0.32.0`

  (c0637)=
  <a name="c0637"></a>
- [ ] **C0694** — Transformata Fouriera — ADAPTER? `scipy` — `0.32.0`

  (c0694)=
  <a name="c0694"></a>
- [ ] **C0695** — Transformata Hilberta — ADAPTER? `scipy` — `0.32.0`

  (c0695)=
  <a name="c0695"></a>
- [ ] **C0699** — Trispectrum (O(n³) na blok) — NATIVE? — no candidate identified — `0.32.0`

  (c0699)=
  <a name="c0699"></a>
- [ ] **C0749** — Wavelet Coherence — ADAPTER? `pycwt` — `0.32.0`

  (c0749)=
  <a name="c0749"></a>

## axilentra.fractals (21)

- [ ] **C0032** — Asymmetric MF-DFA — NATIVE? — no candidate identified — `0.33.0`

  (c0032)=
  <a name="c0032"></a>
- [ ] **C0033** — Asymmetric Multifractality — NATIVE? — no candidate identified — `0.33.0`

  (c0033)=
  <a name="c0033"></a>
- [ ] **C0099** — Correlation Dimension — ADAPTER? `nolds` — `0.33.0`

  (c0099)=
  <a name="c0099"></a>
- [ ] **C0218** — Fraktale — NATIVE? — no candidate identified — `0.33.0`

  (c0218)=
  <a name="c0218"></a>
- [ ] **C0233** — Generalized Hurst Exponent — ADAPTER? `fathon` — `0.33.0`

  (c0233)=
  <a name="c0233"></a>
- [ ] **C0236** — Geometria fraktalna — NATIVE? — no candidate identified — `0.33.0`

  (c0236)=
  <a name="c0236"></a>
- [ ] **C0276** — Hurst Exponent — ADAPTER? `hurst` — `0.33.0`

  (c0276)=
  <a name="c0276"></a>
- [ ] **C0374** — Markov Switching Multifractal (aproksymacja) — NATIVE? — no candidate identified — `0.33.0`

  (c0374)=
  <a name="c0374"></a>
- [ ] **C0384** — MF-DCCA — ADAPTER? `fathon` — `0.33.0`

  (c0384)=
  <a name="c0384"></a>
- [ ] **C0385** — MF-DFA — ADAPTER? `fathon` — `0.33.0`

  (c0385)=
  <a name="c0385"></a>
- [ ] **C0386** — MFDCCA — ADAPTER? `fathon` — `0.33.0`

  (c0386)=
  <a name="c0386"></a>
- [ ] **C0387** — MFDFA — ADAPTER? `fathon` — `0.33.0`

  (c0387)=
  <a name="c0387"></a>
- [ ] **C0407** — Multifractal Cascades (dense model) — NATIVE? — no candidate identified — `0.33.0`

  (c0407)=
  <a name="c0407"></a>
- [ ] **C0408** — Multifractal Cross-Correlation — NATIVE? — no candidate identified — `0.33.0`

  (c0408)=
  <a name="c0408"></a>
- [ ] **C0409** — Multifractal Random Walk (naive covariance, additional O(n³)) — NATIVE? — no candidate identified — `0.33.0`

  (c0409)=
  <a name="c0409"></a>
- [ ] **C0410** — Multifractal Spectrum — ADAPTER? `fathon` — `0.33.0`

  (c0410)=
  <a name="c0410"></a>
- [ ] **C0411** — Multifractal Spectrum Shifts — NATIVE? — no candidate identified — `0.33.0`

  (c0411)=
  <a name="c0411"></a>
- [ ] **C0647** — Structure Functions — NATIVE? — no candidate identified — `0.33.0`

  (c0647)=
  <a name="c0647"></a>
- [ ] **C0751** — Wavelet Leaders — NATIVE? — no candidate identified — `0.33.0`

  (c0751)=
  <a name="c0751"></a>
- [ ] **C0752** — Wavelet Leaders (fixed number of filters per scale) — NATIVE? — no candidate identified — `0.33.0`

  (c0752)=
  <a name="c0752"></a>
- [ ] **C0759** — WTMM — NATIVE? — no candidate identified — `0.33.0`

  (c0759)=
  <a name="c0759"></a>

## axilentra.rmt (17)

- [ ] **C0161** — Effective Rank — NATIVE? — no candidate identified — `0.34.0`

  (c0161)=
  <a name="c0161"></a>
- [ ] **C0163** — Eigenvalue Cleaning — NATIVE? — no candidate identified — `0.34.0`

  (c0163)=
  <a name="c0163"></a>
- [ ] **C0164** — Eigenvector Dynamics — NATIVE? — no candidate identified — `0.34.0`

  (c0164)=
  <a name="c0164"></a>
- [ ] **C0219** — Free Convolution — NATIVE? — no candidate identified — `0.34.0`

  (c0219)=
  <a name="c0219"></a>
- [ ] **C0220** — Free Probability (numerical convolution depends on the method) — NATIVE? — no candidate identified — `0.34.0`

  (c0220)=
  <a name="c0220"></a>
- [ ] **C0289** — Inverse Participation Ratio (single vector) — NATIVE? — no candidate identified — `0.34.0`

  (c0289)=
  <a name="c0289"></a>
- [ ] **C0310** — Eigenvalue Concentration — NATIVE? — no candidate identified — `0.34.0`

  (c0310)=
  <a name="c0310"></a>
- [ ] **C0350** — Random Matrices (RMT) — NATIVE? — no candidate identified — `0.34.0`

  (c0350)=
  <a name="c0350"></a>
- [ ] **C0358** — Marchenko–Pastur (spectral analysis) — NATIVE? — no candidate identified — `0.34.0`

  (c0358)=
  <a name="c0358"></a>
- [ ] **C0428** — Non-Hermitian RMT — NATIVE? — no candidate identified — `0.34.0`

  (c0428)=
  <a name="c0428"></a>
- [ ] **C0443** — Operator-Valued Free Probability — NATIVE? — no candidate identified — `0.34.0`

  (c0443)=
  <a name="c0443"></a>
- [ ] **C0512** — R-transform — NATIVE? — no candidate identified — `0.34.0`

  (c0512)=
  <a name="c0512"></a>
- [ ] **C0514** — Random Matrix Spectral Outliers — NATIVE? — no candidate identified — `0.34.0`

  (c0514)=
  <a name="c0514"></a>
- [ ] **C0576** — Rotationally Invariant Estimator — NATIVE? — no candidate identified — `0.34.0`

  (c0576)=
  <a name="c0576"></a>
- [ ] **C0622** — Matrix Spectral Analysis — NATIVE? — no candidate identified — `0.34.0`

  (c0622)=
  <a name="c0622"></a>
- [ ] **C0623** — Spectral Entropy (matrix) — NATIVE? — no candidate identified — `0.34.0`

  (c0623)=
  <a name="c0623"></a>
- [ ] **C0689** — Tracy–Widom (spectral test) — ADAPTER? `tracywidom` — `0.34.0`

  (c0689)=
  <a name="c0689"></a>

## axilentra.information (29)

- [ ] **C0091** — Conditional Mutual Information (histogram) — ADAPTER? `dit` — `0.35.0`

  (c0091)=
  <a name="c0091"></a>
- [ ] **C0124** — Directed Information (truncated memory) — NATIVE? — no candidate identified — `0.35.0`

  (c0124)=
  <a name="c0124"></a>
- [ ] **C0176** — Entropia Rényiego — ADAPTER? `dit` — `0.35.0`

  (c0176)=
  <a name="c0176"></a>
- [ ] **C0177** — Entropia Shannona — ADAPTER? `scipy` — `0.35.0`

  (c0177)=
  <a name="c0177"></a>
- [ ] **C0178** — Entropia Tsallisa — ADAPTER? `dit` — `0.35.0`

  (c0178)=
  <a name="c0178"></a>
- [ ] **C0205** — Fisher Information (O(nd²)) — NATIVE? — no candidate identified — `0.35.0`

  (c0205)=
  <a name="c0205"></a>
- [ ] **C0206** — Fisher Information Matrix (O(nd²)) — NATIVE? — no candidate identified — `0.35.0`

  (c0206)=
  <a name="c0206"></a>
- [ ] **C0283** — Information Bottleneck (iteracyjna optymalizacja) — ADAPTER? `dit` — `0.35.0`

  (c0283)=
  <a name="c0283"></a>
- [ ] **C0294** — Jensen–Shannon Divergence — ADAPTER? `scipy` — `0.35.0`

  (c0294)=
  <a name="c0294"></a>
- [ ] **C0306** — KL Divergence — ADAPTER? `scipy` — `0.35.0`

  (c0306)=
  <a name="c0306"></a>
- [ ] **C0379** — Maximum Mean Discrepancy (MMD) — NATIVE? — no candidate identified — `0.35.0`

  (c0379)=
  <a name="c0379"></a>
- [ ] **C0415** — Multiscale Entropy (sum of per-scale costs) — NATIVE? — no candidate identified — `0.35.0`

  (c0415)=
  <a name="c0415"></a>
- [ ] **C0419** — Mutual Information (histogram) — ADAPTER? `pyinform` — `0.35.0`

  (c0419)=
  <a name="c0419"></a>
- [ ] **C0433** — O-information (entropy estimation) — NATIVE? — no candidate identified — `0.35.0`

  (c0433)=
  <a name="c0433"></a>
- [ ] **C0452** — Ordinal Pattern Analysis — ADAPTER? `ordpy` — `0.35.0`

  (c0452)=
  <a name="c0452"></a>
- [ ] **C0462** — Partial Information Decomposition (definition-dependent) — ADAPTER? `dit` — `0.35.0`

  (c0462)=
  <a name="c0462"></a>
- [ ] **C0472** — Permutation Entropy — ADAPTER? `antropy` — `0.35.0`

  (c0472)=
  <a name="c0472"></a>
- [ ] **C0539** — Relative Entropy — ADAPTER? `scipy` — `0.35.0`

  (c0539)=
  <a name="c0539"></a>
- [ ] **C0588** — Rényi Divergence — NATIVE? — no candidate identified — `0.35.0`

  (c0588)=
  <a name="c0588"></a>
- [ ] **C0596** — Sample Entropy — ADAPTER? `antropy` — `0.35.0`

  (c0596)=
  <a name="c0596"></a>
- [ ] **C0624** — Spectral Entropy (of a signal) — ADAPTER? `antropy` — `0.35.0`

  (c0624)=
  <a name="c0624"></a>
- [ ] **C0692** — Transfer Entropy (histogram, fixed lag) — ADAPTER? `pyinform` — `0.35.0`

  (c0692)=
  <a name="c0692"></a>
- [ ] **C0693** — Transfer Entropy Matrix (d² pairs, fixed lag: O(nd²)) — NATIVE? — no candidate identified — `0.35.0`

  (c0693)=
  <a name="c0693"></a>
- [ ] **C0765** — Kolmogorov Complexity — NATIVE? — no candidate identified — `0.35.0`

  (c0765)=
  <a name="c0765"></a>

- [ ] **E0378** — Csiszár f-Divergence — NATIVE? — no candidate identified — `0.35.0`

  (e0378)=
  <a name="e0378"></a>

- [ ] **E0379** — Pearson Chi-Square Divergence — NATIVE? — no candidate identified — `0.35.0`

  (e0379)=
  <a name="e0379"></a>

- [ ] **E0380** — Jeffreys Divergence — NATIVE? — no candidate identified — `0.35.0`

  (e0380)=
  <a name="e0380"></a>

- [ ] **E0381** — Jensen–Shannon Distance — ADAPTER? `scipy` — `0.35.0`

  (e0381)=
  <a name="e0381"></a>

- [ ] **E0382** — Integral Probability Metric (finite set of test functions) — NATIVE? — no candidate identified — `0.35.0`

  (e0382)=
  <a name="e0382"></a>

## axilentra.dynamics (39)

- [ ] **C0017** — Chaos Analysis — NATIVE? — no candidate identified — `0.36.0`

  (c0017)=
  <a name="c0017"></a>
- [ ] **C0019** — Nonlinear Analysis — NATIVE? — no candidate identified — `0.36.0`

  (c0019)=
  <a name="c0019"></a>
- [ ] **C0063** — Bifurcation Analysis (kontynuacja numeryczna) — NATIVE? — no candidate identified — `0.36.0`

  (c0063)=
  <a name="c0063"></a>
- [ ] **C0076** — Catastrophe Theory (numeryczna eksploracja) — NATIVE? — no candidate identified — `0.36.0`

  (c0076)=
  <a name="c0076"></a>
- [ ] **C0095** — Convergent Cross Mapping (naive nearest-neighbor search) — ADAPTER? `pyedm` — `0.36.0`

  (c0095)=
  <a name="c0095"></a>
- [ ] **C0103** — Critical Slowing Down — NATIVE? — no candidate identified — `0.36.0`

  (c0103)=
  <a name="c0103"></a>
- [ ] **C0104** — Critical Slowing Down (O(n) for a fixed window) — NATIVE? — no candidate identified — `0.36.0`

  (c0104)=
  <a name="c0104"></a>
- [ ] **C0142** — Dynamic Mode Decomposition (DMD) — ADAPTER? `pydmd` — `0.36.0`

  (c0142)=
  <a name="c0142"></a>
- [ ] **C0152** — Strange Attractors (neighbor analysis) — NATIVE? — no candidate identified — `0.36.0`

  (c0152)=
  <a name="c0152"></a>
- [ ] **C0158** — EDMD — ADAPTER? `pydmd` — `0.36.0`

  (c0158)=
  <a name="c0158"></a>
- [ ] **C0293** — Ising Models (Monte Carlo) — NATIVE? — no candidate identified — `0.37.0`

  (c0293)=
  <a name="c0293"></a>
- [ ] **C0304** — Kernel DMD (full matrix) — ADAPTER? `pydmd` — `0.36.0`

  (c0304)=
  <a name="c0304"></a>
- [ ] **C0340** — Lppl – Log-Periodic Power Law (O(In) for a fixed model) — ADAPTER? `lppls` — `0.36.0`

  (c0340)=
  <a name="c0340"></a>
- [ ] **C0403** — Mori–Zwanzig Formalism (truncated memory) — NATIVE? — no candidate identified — `0.37.0`

  (c0403)=
  <a name="c0403"></a>
- [ ] **C0414** — Multiresolution DMD (per window) — ADAPTER? `pydmd` — `0.36.0`

  (c0414)=
  <a name="c0414"></a>
- [ ] **C0442** — Operator Koopmana (EDMD) — ADAPTER? `pykoopman` — `0.36.0`

  (c0442)=
  <a name="c0442"></a>
- [ ] **C0488** — Potts Models (Monte Carlo) — NATIVE? — no candidate identified — `0.37.0`

  (c0488)=
  <a name="c0488"></a>
- [ ] **C0530** — Reconstruction Phase Space (dystanse) — NATIVE? — no candidate identified — `0.37.0`

  (c0530)=
  <a name="c0530"></a>
- [ ] **C0531** — Recurrence Analysis — ADAPTER? `pyrqa` — `0.36.0`

  (c0531)=
  <a name="c0531"></a>
- [ ] **C0532** — Recurrence Plot — ADAPTER? `pyts` — `0.36.0`

  (c0532)=
  <a name="c0532"></a>
- [ ] **C0533** — Recurrence Quantification Analysis — ADAPTER? `pyrqa` — `0.36.0`

  (c0533)=
  <a name="c0533"></a>
- [ ] **C0542** — Renormalization Group — NATIVE? — no candidate identified — `0.37.0`

  (c0542)=
  <a name="c0542"></a>
- [ ] **C0583** — RQA — ADAPTER? `pyrqa` — `0.36.0`

  (c0583)=
  <a name="c0583"></a>
- [ ] **C0604** — Self-Organized Criticality — NATIVE? — no candidate identified — `0.37.0`

  (c0604)=
  <a name="c0604"></a>
- [ ] **C0614** — SINDy (sparse regression, solver-dependent) — ADAPTER? `pysindy` — `0.36.0`

  (c0614)=
  <a name="c0614"></a>
- [ ] **C0639** — Stochastic Koopman Operator (EDMD) — ADAPTER? `pykoopman` — `0.36.0`

  (c0639)=
  <a name="c0639"></a>
- [ ] **C0642** — Stochastic Resonance — NATIVE? — no candidate identified — `0.37.0`

  (c0642)=
  <a name="c0642"></a>
- [ ] **C0643** — Stochastic Thermodynamics (path histogram) — NATIVE? — no candidate identified — `0.37.0`

  (c0643)=
  <a name="c0643"></a>
- [ ] **C0665** — Takens (rekonstrukcja i dystanse) — NATIVE? — no candidate identified — `0.37.0`

  (c0665)=
  <a name="c0665"></a>
- [ ] **C0674** — Phase Transition Theory — NATIVE? — no candidate identified — `0.37.0`

  (c0674)=
  <a name="c0674"></a>
- [ ] **C0675** — Teoria turbulencji — NATIVE? — no candidate identified — `0.37.0`

  (c0675)=
  <a name="c0675"></a>
- [ ] **C0760** — Lyapunov Exponents (neighbor method) — ADAPTER? `nolds` — `0.36.0`

  (c0760)=
  <a name="c0760"></a>
- [ ] **E0001** — Carleman Linearization — AUDIT — select adapter or native — `0.36.0`

  (e0001)=
  <a name="e0001"></a>
- [ ] **E0002** — Farmer–Sidorowich Prediction — AUDIT — select adapter or native — `0.36.0`

  (e0002)=
  <a name="e0002"></a>
- [ ] **E0003** — Fractional Differential Equations — AUDIT — select adapter or native — `0.36.0`

  (e0003)=
  <a name="e0003"></a>
- [ ] **E0004** — Galerkin Projection — AUDIT — select adapter or native — `0.36.0`

  (e0004)=
  <a name="e0004"></a>
- [ ] **E0005** — Local Analog Forecasting — AUDIT — select adapter or native — `0.37.0`

  (e0005)=
  <a name="e0005"></a>
- [ ] **E0006** — Proper Orthogonal Decomposition — AUDIT — select adapter or native — `0.37.0`

  (e0006)=
  <a name="e0006"></a>
- [ ] **E0007** — Volterra Equations — AUDIT — select adapter or native — `0.37.0`

  (e0007)=
  <a name="e0007"></a>

## axilentra.geometry (15)

- [ ] **C0122** — Diffusion Maps — NATIVE? — variant to be specified — `0.38.0`

  (c0122)=
  <a name="c0122"></a>
- [ ] **C0207** — Fisher–Rao Distance (for SPD: O(d³)) — NATIVE? — no candidate identified — `0.38.0`

  (c0207)=
  <a name="c0207"></a>
- [ ] **C0222** — Fréchet Distance (discrete) — NATIVE? — no candidate identified — `0.38.0`

  (c0222)=
  <a name="c0222"></a>
- [ ] **C0284** — Information Geometry (SPD, O(d³)) — ADAPTER? `geomstats` — `0.38.0`

  (c0284)=
  <a name="c0284"></a>
- [ ] **C0356** — Manifold Learning (distance-based methods) — ADAPTER? `scikit-learn` — `0.38.0`

  (c0356)=
  <a name="c0356"></a>
- [ ] **C0429** — Noncommutative Geometry (no single algorithm) — NATIVE? — no candidate identified — `0.38.0`

  (c0429)=
  <a name="c0429"></a>
- [ ] **C0438** — Ollivier–Ricci Curvature — ADAPTER? `graphriccicurvature` — `0.38.0`

  (c0438)=
  <a name="c0438"></a>
- [ ] **C0439** — Ollivier–Ricci Flow (per step) — ADAPTER? `graphriccicurvature` — `0.38.0`

  (c0439)=
  <a name="c0439"></a>
- [ ] **C0548** — Ricci Curvature — AUDIT — family; Forman variant to be specified — `0.38.0`

  (c0548)=
  <a name="c0548"></a>
- [ ] **C0700** — Tropical Geometry (problem-dependent) — NATIVE? — no candidate identified — `0.38.0`

  (c0700)=
  <a name="c0700"></a>
- [ ] **E0087** — Bures–Wasserstein Geometry — AUDIT — select adapter or native — `0.38.0`

  (e0087)=
  <a name="e0087"></a>
- [ ] **E0088** — Ellipsoidal Calculus — AUDIT — select adapter or native — `0.38.0`

  (e0088)=
  <a name="e0088"></a>
- [ ] **E0089** — Manifold Smoothing — AUDIT — select adapter or native — `0.38.0`

  (e0089)=
  <a name="e0089"></a>
- [ ] **E0090** — Riemannian Mean — AUDIT — select adapter or native — `0.38.0`

  (e0090)=
  <a name="e0090"></a>

- [ ] **E0383** — Fisher–Rao Distance (between probability distributions) — NATIVE? — no candidate identified — `0.38.0`

  (e0383)=
  <a name="e0383"></a>

## axilentra.transport (11)

- [ ] **C0144** — Dynamic Optimal Transport (per step) — NATIVE? — no candidate identified — `0.39.0`

  (c0144)=
  <a name="c0144"></a>
- [ ] **C0244** — Gromov–Wasserstein — ADAPTER? `pot` — `0.39.0`

  (c0244)=
  <a name="c0244"></a>
- [ ] **C0445** — Optimal Transport — ADAPTER? `pot` — `0.39.0`

  (c0445)=
  <a name="c0445"></a>
- [ ] **C0602** — Schrödinger Bridges (discrete, per step) — NATIVE? — no candidate identified — `0.39.0`

  (c0602)=
  <a name="c0602"></a>
- [ ] **C0617** — Sliced Wasserstein — ADAPTER? `pot` — `0.39.0`

  (c0617)=
  <a name="c0617"></a>
- [ ] **C0703** — Unbalanced Optimal Transport — ADAPTER? `pot` — `0.39.0`

  (c0703)=
  <a name="c0703"></a>
- [ ] **C0742** — Wasserstein Barycenters (per distribution) — ADAPTER? `pot` — `0.39.0`

  (c0742)=
  <a name="c0742"></a>
- [ ] **C0743** — Wasserstein Distance (general approximate) — ADAPTER? `pot` — `0.39.0`

  (c0743)=
  <a name="c0743"></a>
- [ ] **C0747** — Wasserstein Velocity — NATIVE? — no candidate identified — `0.39.0`

  (c0747)=
  <a name="c0747"></a>

- [ ] **E0384** — Sinkhorn Divergence — ADAPTER? `pot` — `0.39.0`

  (e0384)=
  <a name="e0384"></a>

- [ ] **E0385** — Prokhorov Distance — NATIVE? — no candidate identified — `0.39.0`

  (e0385)=
  <a name="e0385"></a>

## axilentra.topology (18)

- [ ] **C0022** — Spectral-Topological Analysis — NATIVE? — no candidate identified — `0.40.0`

  (c0022)=
  <a name="c0022"></a>
- [ ] **C0061** — Betti Numbers (redukcja) — ADAPTER? `gudhi` — `0.40.0`

  (c0061)=
  <a name="c0061"></a>
- [ ] **C0071** — Bottleneck Distance — ADAPTER? `gudhi` — `0.40.0`

  (c0071)=
  <a name="c0071"></a>
- [ ] **C0149** — Dynamic TDA (per filtration) — NATIVE? — no candidate identified — `0.40.0`

  (c0149)=
  <a name="c0149"></a>
- [ ] **C0271** — Hodge Decomposition (dense, O(S³)) — NATIVE? — no candidate identified — `0.40.0`

  (c0271)=
  <a name="c0271"></a>
- [ ] **C0272** — Hodge Theory (dense, O(S³)) — NATIVE? — no candidate identified — `0.40.0`

  (c0272)=
  <a name="c0272"></a>
- [ ] **C0357** — Mapper Algorithm (clustering-dependent) — ADAPTER? `kmapper` — `0.40.0`

  (c0357)=
  <a name="c0357"></a>
- [ ] **C0404** — Morse Theory (representation-dependent) — NATIVE? — no candidate identified — `0.40.0`

  (c0404)=
  <a name="c0404"></a>
- [ ] **C0473** — Persistence Diagrams — ADAPTER? `gudhi` — `0.40.0`

  (c0473)=
  <a name="c0473"></a>
- [ ] **C0474** — Persistent Entropy (O(S) after reduction) — ADAPTER? `giotto-tda` — `0.40.0`

  (c0474)=
  <a name="c0474"></a>
- [ ] **C0475** — Persistent Homology — ADAPTER? `gudhi` — `0.40.0`

  (c0475)=
  <a name="c0475"></a>
- [ ] **C0476** — Persistent Laplacians (O(S³) per filtration) — NATIVE? — no candidate identified — `0.40.0`

  (c0476)=
  <a name="c0476"></a>
- [ ] **C0608** — Sheaf Theory (complex-dependent) — NATIVE? — no candidate identified — `0.40.0`

  (c0608)=
  <a name="c0608"></a>
- [ ] **C0685** — Topological Change Detection (per filtration) — NATIVE? — no candidate identified — `0.40.0`

  (c0685)=
  <a name="c0685"></a>
- [ ] **C0686** — Topological Data Analysis (TDA) — NATIVE? — no candidate identified — `0.40.0`

  (c0686)=
  <a name="c0686"></a>
- [ ] **C0713** — Vietoris–Rips Complex — ADAPTER? `gudhi` — `0.40.0`

  (c0713)=
  <a name="c0713"></a>
- [ ] **C0744** — Wasserstein Distance for Persistence Diagrams — ADAPTER? `gudhi` — `0.40.0`

  (c0744)=
  <a name="c0744"></a>
- [ ] **C0764** — Zigzag Persistent Homology (algorithm-dependent variant) — ADAPTER? `dionysus` — `0.40.0`

  (c0764)=
  <a name="c0764"></a>

## axilentra.networks (25)

- [ ] **C0051** — Bayesian Networks (structure learning, potentially more difficult) — ADAPTER? `pgmpy` — `0.41.0`

  (c0051)=
  <a name="c0051"></a>
- [ ] **C0062** — Betweenness Centrality — AUDIT — working name; variant to be verified — `0.41.0`

  (c0062)=
  <a name="c0062"></a>
- [ ] **C0080** — Centrality Measures — AUDIT — family; source annotation is incomplete — `0.41.0`

  (c0080)=
  <a name="c0080"></a>
- [ ] **C0085** — Community Detection (heurystyczna) — ADAPTER? `networkx` — `0.41.0`

  (c0085)=
  <a name="c0085"></a>
- [ ] **C0140** — Dynamic Bayesian Networks (uczenie struktury) — NATIVE? — no candidate identified — `0.41.0`

  (c0140)=
  <a name="c0140"></a>
- [ ] **C0143** — Dynamic Networks (na snapshot) — NATIVE? — no candidate identified — `0.41.0`

  (c0143)=
  <a name="c0143"></a>
- [ ] **C0242** — Graph Signal Processing (full spectrum) — ADAPTER? `pygsp` — `0.41.0`

  (c0242)=
  <a name="c0242"></a>
- [ ] **C0265** — Higher-Order Networks — ADAPTER? `xgi` — `0.41.0`

  (c0265)=
  <a name="c0265"></a>
- [ ] **C0274** — Horizontal Visibility Graph (O(n) stosem) — ADAPTER? `ts2vg` — `0.41.0`

  (c0274)=
  <a name="c0274"></a>
- [ ] **C0278** — Hypergraph Theory (E = number of incidences) — ADAPTER? `xgi` — `0.41.0`

  (c0278)=
  <a name="c0278"></a>
- [ ] **C0392** — Minimum Spanning Tree (MST) — ADAPTER? `networkx` — `0.41.0`

  (c0392)=
  <a name="c0392"></a>
- [ ] **C0412** — Multilayer Networks (per iteration) — NATIVE? — no candidate identified — `0.41.0`

  (c0412)=
  <a name="c0412"></a>
- [ ] **C0457** — PageRank — ADAPTER? `networkx` — `0.41.0`

  (c0457)=
  <a name="c0457"></a>
- [ ] **C0470** — Percolation Theory (union-find: O(E α(d))) — NATIVE? — no candidate identified — `0.41.0`

  (c0470)=
  <a name="c0470"></a>
- [ ] **C0481** — PMFG — NATIVE? — no candidate identified — `0.41.0`

  (c0481)=
  <a name="c0481"></a>
- [ ] **C0549** — Ricci Volume Networks — NATIVE? — no candidate identified — `0.41.0`

  (c0549)=
  <a name="c0549"></a>
- [ ] **C0625** — Spectral Graph Theory — NATIVE? — no candidate identified — `0.41.0`

  (c0625)=
  <a name="c0625"></a>
- [ ] **C0684** — TMFG (naive) — NATIVE? — no candidate identified — `0.41.0`

  (c0684)=
  <a name="c0684"></a>
- [ ] **C0716** — Visibility Graph (naive) — ADAPTER? `ts2vg` — `0.41.0`

  (c0716)=
  <a name="c0716"></a>
- [ ] **E0105** — Diffusion Wavelets — AUDIT — select adapter or native — `0.41.0`

  (e0105)=
  <a name="e0105"></a>
- [ ] **E0106** — Graph Fourier Filtering — AUDIT — select adapter or native — `0.41.0`

  (e0106)=
  <a name="e0106"></a>
- [ ] **E0107** — Graph Laplacian Regularization — AUDIT — select adapter or native — `0.41.0`

  (e0107)=
  <a name="e0107"></a>
- [ ] **E0108** — Graph Wavelet Denoising — AUDIT — select adapter or native — `0.41.0`

  (e0108)=
  <a name="e0108"></a>
- [ ] **E0109** — Graph Wavelets — AUDIT — select adapter or native — `0.41.0`

  (e0109)=
  <a name="e0109"></a>
- [ ] **E0110** — Spectral Graph Sparsification — AUDIT — select adapter or native — `0.41.0`

  (e0110)=
  <a name="e0110"></a>

## axilentra.tensors (9)

- [ ] **C0116** — Dekompozycja tensorowa — ADAPTER? `tensorly` — `0.42.0`

  (c0116)=
  <a name="c0116"></a>
- [ ] **C0671** — Tensor Decomposition — ADAPTER? `tensorly` — `0.42.0`

  (c0671)=
  <a name="c0671"></a>
- [ ] **C0672** — Tensor Networks — AUDIT — family; source annotation is incomplete — `0.42.0`

  (c0672)=
  <a name="c0672"></a>
- [ ] **E0327** — CP Decomposition — AUDIT — select adapter or native — `0.42.0`

  (e0327)=
  <a name="e0327"></a>
- [ ] **E0328** — Higher-Order SVD — AUDIT — select adapter or native — `0.42.0`

  (e0328)=
  <a name="e0328"></a>
- [ ] **E0329** — Tensor Extrapolation — AUDIT — select adapter or native — `0.42.0`

  (e0329)=
  <a name="e0329"></a>
- [ ] **E0330** — Tensor Smoothing — AUDIT — select adapter or native — `0.42.0`

  (e0330)=
  <a name="e0330"></a>
- [ ] **E0331** — Tensor Train — AUDIT — select adapter or native — `0.42.0`

  (e0331)=
  <a name="e0331"></a>
- [ ] **E0332** — Tucker Decomposition — AUDIT — select adapter or native — `0.42.0`

  (e0332)=
  <a name="e0332"></a>

## axilentra.optimization (21)

- [ ] **C0010** — Algorytmy genetyczne — ADAPTER? `deap` — `0.43.0`

  (c0010)=
  <a name="c0010"></a>
- [ ] **C0054** — Bayesian Optimization (GP: additional O(I³)) — ADAPTER? `optuna` — `0.43.0`

  (c0054)=
  <a name="c0054"></a>
- [ ] **C0121** — Differential Evolution — ADAPTER? `scipy` — `0.43.0`

  (c0121)=
  <a name="c0121"></a>
- [ ] **C0145** — Dynamic Programming (O(kE) na grafie) — NATIVE? — no candidate identified — `0.43.0`

  (c0145)=
  <a name="c0145"></a>
- [ ] **C0247** — Hamilton–Jacobi–Bellman (dense solver) — NATIVE? — no candidate identified — `0.43.0`

  (c0247)=
  <a name="c0247"></a>
- [ ] **C0381** — Mean Field Games (approximate simulation) — NATIVE? — no candidate identified — `0.43.0`

  (c0381)=
  <a name="c0381"></a>
- [ ] **C0396** — Model Predictive Control — ADAPTER? `do-mpc` — `0.43.0`

  (c0396)=
  <a name="c0396"></a>
- [ ] **C0444** — Optimal Control Theory (discretization) — NATIVE? — no candidate identified — `0.43.0`

  (c0444)=
  <a name="c0444"></a>
- [ ] **C0446** — Optymalizacja stochastyczna — NATIVE? — no candidate identified — `0.43.0`

  (c0446)=
  <a name="c0446"></a>
- [ ] **C0447** — Convex Optimization — ADAPTER? `cvxpy` — `0.43.0`

  (c0447)=
  <a name="c0447"></a>
- [ ] **C0464** — Particle Swarm Optimization — ADAPTER? `pyswarms` — `0.43.0`

  (c0464)=
  <a name="c0464"></a>
- [ ] **C0495** — Programowanie kwadratowe — ADAPTER? `cvxpy` — `0.43.0`

  (c0495)=
  <a name="c0495"></a>
- [ ] **C0496** — Programowanie liniowe — ADAPTER? `scipy` — `0.43.0`

  (c0496)=
  <a name="c0496"></a>
- [ ] **C0572** — Robust Optimization — ADAPTER? `cvxpy` — `0.43.0`

  (c0572)=
  <a name="c0572"></a>
- [ ] **C0606** — Sensitivity Analysis — ADAPTER? `salib` — `0.43.0`

  (c0606)=
  <a name="c0606"></a>
- [ ] **C0618** — Sobol Sensitivity Analysis — ADAPTER? `salib` — `0.43.0`

  (c0618)=
  <a name="c0618"></a>
- [ ] **C0638** — Stochastic Control — NATIVE? — no candidate identified — `0.43.0`

  (c0638)=
  <a name="c0638"></a>
- [ ] **C0745** — Wasserstein Distributionally Robust Optimization — NATIVE? — no candidate identified — `0.43.0`

  (c0745)=
  <a name="c0745"></a>
- [ ] **E0139** — Nonnegative Least Squares — AUDIT — select adapter or native — `0.43.0`

  (e0139)=
  <a name="e0139"></a>
- [ ] **E0140** — Nuclear Norm Minimization — AUDIT — select adapter or native — `0.43.0`

  (e0140)=
  <a name="e0140"></a>
- [ ] **E0141** — Proximal Splitting Methods — AUDIT — select adapter or native — `0.43.0`

  (e0141)=
  <a name="e0141"></a>

## axilentra.extremes (17)

- [ ] **C0090** — Conditional Extremes (fixed dimension) — NATIVE? — no candidate identified — `0.44.0`

  (c0090)=
  <a name="c0090"></a>
- [ ] **C0129** — Distributionally Robust EVT — NATIVE? — no candidate identified — `0.44.0`

  (c0129)=
  <a name="c0129"></a>
- [ ] **C0186** — EVT — ADAPTER? `pyextremes` — `0.44.0`

  (c0186)=
  <a name="c0186"></a>
- [ ] **C0192** — Extremal Index (sorting/thresholding) — NATIVE? — no candidate identified — `0.44.0`

  (c0192)=
  <a name="c0192"></a>
- [ ] **C0193** — Extreme Value Copulas (fixed model) — NATIVE? — no candidate identified — `0.44.0`

  (c0193)=
  <a name="c0193"></a>
- [ ] **C0194** — Extreme Value Mixture Models — NATIVE? — no candidate identified — `0.44.0`

  (c0194)=
  <a name="c0194"></a>
- [ ] **C0232** — Generalized Extreme Value — ADAPTER? `scipy` — `0.44.0`

  (c0232)=
  <a name="c0232"></a>
- [ ] **C0235** — Generalized Pareto Distribution — ADAPTER? `scipy` — `0.44.0`

  (c0235)=
  <a name="c0235"></a>
- [ ] **C0261** — Hidden Regular Variation (fixed dimension) — NATIVE? — no candidate identified — `0.44.0`

  (c0261)=
  <a name="c0261"></a>
- [ ] **C0268** — Hill Estimator — NATIVE? — no candidate identified — `0.44.0`

  (c0268)=
  <a name="c0268"></a>
- [ ] **C0317** — Large Deviation Theory (numeryczna optymalizacja) — NATIVE? — no candidate identified — `0.44.0`

  (c0317)=
  <a name="c0317"></a>
- [ ] **C0416** — Multivariate EVT (model-dependent; no universal O) — NATIVE? — no candidate identified — `0.44.0`

  (c0416)=
  <a name="c0416"></a>
- [ ] **C0479** — Pickands Estimator — NATIVE? — no candidate identified — `0.44.0`

  (c0479)=
  <a name="c0479"></a>
- [ ] **C0487** — POT — ADAPTER? `pot` — `0.44.0`

  (c0487)=
  <a name="c0487"></a>
- [ ] **C0537** — Regular Variation Theory (tail estimation) — NATIVE? — no candidate identified — `0.44.0`

  (c0537)=
  <a name="c0537"></a>
- [ ] **C0663** — Tail Dependence (empirical ranks) — NATIVE? — no candidate identified — `0.44.0`

  (c0663)=
  <a name="c0663"></a>
- [ ] **C0664** — Tail Dependence Matrix (d² par) — NATIVE? — no candidate identified — `0.44.0`

  (c0664)=
  <a name="c0664"></a>

## axilentra.survival (9)

- [ ] **C0006** — AFT — ADAPTER? `lifelines` — `0.45.0`

  (c0006)=
  <a name="c0006"></a>
- [ ] **C0086** — Competing Risks (Aalen–Johansen) — ADAPTER? `lifelines` — `0.45.0`

  (c0086)=
  <a name="c0086"></a>
- [ ] **C0101** — Cox Model (after sorting, fixed number of regressors) — ADAPTER? `lifelines` — `0.45.0`

  (c0101)=
  <a name="c0101"></a>
- [ ] **C0300** — Kaplan–Meier — ADAPTER? `lifelines` — `0.45.0`

  (c0300)=
  <a name="c0300"></a>
- [ ] **C0653** — Survival Analysis (Cox) — ADAPTER? `lifelines` — `0.45.0`

  (c0653)=
  <a name="c0653"></a>
- [ ] **C0654** — Survival Analysis (Kaplan–Meier) — ADAPTER? `lifelines` — `0.45.0`

  (c0654)=
  <a name="c0654"></a>
- [ ] **C0655** — Survival Mixture Models — NATIVE? — no candidate identified — `0.45.0`

  (c0655)=
  <a name="c0655"></a>
- [ ] **C0656** — Survival Random Forest — ADAPTER? `scikit-survival` — `0.45.0`

  (c0656)=
  <a name="c0656"></a>
- [ ] **C0755** — Weibull AFT — ADAPTER? `lifelines` — `0.45.0`

  (c0755)=
  <a name="c0755"></a>

## axilentra.anomalies (34)

- [ ] **C0042** — Aït-Sahalia–Jacod Test (fixed scales) — NATIVE? — no candidate identified — `0.46.0`

  (c0042)=
  <a name="c0042"></a>
- [ ] **C0044** — Bai–Perron (O(k n²) for k changes and O(1) segment cost) — NATIVE? — no candidate identified — `0.46.0`

  (c0044)=
  <a name="c0044"></a>
- [ ] **C0047** — Bayesian Change Point Detection — NATIVE? — no candidate identified — `0.46.0`

  (c0047)=
  <a name="c0047"></a>
- [ ] **C0052** — Bayesian Online Change Point — NATIVE? — no candidate identified — `0.46.0`

  (c0052)=
  <a name="c0052"></a>
- [ ] **C0053** — Bayesian Online Change Point Detection (full history) — NATIVE? — no candidate identified — `0.46.0`

  (c0053)=
  <a name="c0053"></a>
- [ ] **C0060** — Berk–Jones Statistics — NATIVE? — no candidate identified — `0.46.0`

  (c0060)=
  <a name="c0060"></a>
- [ ] **C0081** — Chauvenet Criterion (O(n)) — NATIVE? — no candidate identified — `0.46.0`

  (c0081)=
  <a name="c0081"></a>
- [ ] **C0083** — Co-Jump Tests (O(nd²) for pairs) — NATIVE? — no candidate identified — `0.46.0`

  (c0083)=
  <a name="c0083"></a>
- [ ] **C0084** — Combinatorial Scan Statistics (heuristic; exact method is exponential) — NATIVE? — no candidate identified — `0.46.0`

  (c0084)=
  <a name="c0084"></a>
- [ ] **C0110** — CUSUM — ADAPTER? `mlfinpy` — `0.46.0`

  (c0110)=
  <a name="c0110"></a>
- [ ] **C0154** — E-detectors — NATIVE? — no candidate identified — `0.46.0`

  (c0154)=
  <a name="c0154"></a>
- [ ] **C0155** — E-detectors (recursive variant) — NATIVE? — no candidate identified — `0.46.0`

  (c0155)=
  <a name="c0155"></a>
- [ ] **C0231** — Generalized ESD (O(kn)) — ADAPTER? `outliers` — `0.46.0`

  (c0231)=
  <a name="c0231"></a>
- [ ] **C0239** — GLR (all change points, online scan O(n)) — NATIVE? — no candidate identified — `0.46.0`

  (c0239)=
  <a name="c0239"></a>
- [ ] **C0246** — Grubbs Test (O(n)) — ADAPTER? `pyastronomy` — `0.46.0`

  (c0246)=
  <a name="c0246"></a>
- [ ] **C0264** — Higher Criticism — NATIVE? — no candidate identified — `0.46.0`

  (c0264)=
  <a name="c0264"></a>
- [ ] **C0320** — Lee–Mykland Jump Test (fixed window) — NATIVE? — no candidate identified — `0.46.0`

  (c0320)=
  <a name="c0320"></a>
- [ ] **C0353** — Mahalanobis Distance (O(nd²+d³) fit, O(d²) punkt) — ADAPTER? `scipy` — `0.46.0`

  (c0353)=
  <a name="c0353"></a>
- [ ] **C0377** — Matrix Profile (STOMP) — ADAPTER? `stumpy` — `0.46.0`

  (c0377)=
  <a name="c0377"></a>
- [ ] **C0400** — Modified Z-score — NATIVE? — no candidate identified — `0.46.0`

  (c0400)=
  <a name="c0400"></a>
- [ ] **C0405** — MOSUM (fixed window O(n)) — NATIVE? — no candidate identified — `0.46.0`

  (c0405)=
  <a name="c0405"></a>
- [ ] **C0458** — Page–Hinkley — ADAPTER? `river` — `0.46.0`

  (c0458)=
  <a name="c0458"></a>
- [ ] **C0469** — PELT (worst case) — ADAPTER? `ruptures` — `0.46.0`

  (c0469)=
  <a name="c0469"></a>
- [ ] **C0477** — Pettitt Test (rangowy) — NATIVE? — no candidate identified — `0.46.0`

  (c0477)=
  <a name="c0477"></a>
- [ ] **C0551** — Ripley’s K-function — ADAPTER? `pointpats` — `0.46.0`

  (c0551)=
  <a name="c0551"></a>
- [ ] **C0598** — Scan Likelihood Ratio (all intervals) — NATIVE? — no candidate identified — `0.47.0`

  (c0598)=
  <a name="c0598"></a>
- [ ] **C0599** — Scan Statistics — NATIVE? — no candidate identified — `0.47.0`

  (c0599)=
  <a name="c0599"></a>
- [ ] **C0600** — Scan Statistics (all intervals using prefix sums) — NATIVE? — no candidate identified — `0.47.0`

  (c0600)=
  <a name="c0600"></a>
- [ ] **C0609** — Shiryaev–Roberts (fixed model) — NATIVE? — no candidate identified — `0.47.0`

  (c0609)=
  <a name="c0609"></a>
- [ ] **C0619** — Spatial Scan Statistics — NATIVE? — no candidate identified — `0.47.0`

  (c0619)=
  <a name="c0619"></a>
- [ ] **C0620** — Spatial Scan Statistics (boundary pairs, cost depends on the region) — NATIVE? — no candidate identified — `0.47.0`

  (c0620)=
  <a name="c0620"></a>
- [ ] **C0739** — Wald SPRT — NATIVE? — no candidate identified — `0.47.0`

  (c0739)=
  <a name="c0739"></a>
- [ ] **C0746** — Wasserstein Regime Change Index — NATIVE? — no candidate identified — `0.47.0`

  (c0746)=
  <a name="c0746"></a>
- [ ] **C0750** — Wavelet Jump Detection (upper bound) — NATIVE? — no candidate identified — `0.47.0`

  (c0750)=
  <a name="c0750"></a>

## axilentra.causal (7)

- [ ] **C0078** — Causal Discovery — NATIVE? — no candidate identified — `0.48.0`

  (c0078)=
  <a name="c0078"></a>
- [ ] **C0151** — DYNOTEARS — NATIVE? — no candidate identified — `0.48.0`

  (c0151)=
  <a name="c0151"></a>
- [ ] **C0288** — Invariant Causal Prediction — NATIVE? — no candidate identified — `0.48.0`

  (c0288)=
  <a name="c0288"></a>
- [ ] **C0322** — LiNGAM (DirectLiNGAM variant: O(nd³)) — ADAPTER? `lingam` — `0.48.0`

  (c0322)=
  <a name="c0322"></a>
- [ ] **C0339** — LPCMCI — ADAPTER? `tigramite` — `0.48.0`

  (c0339)=
  <a name="c0339"></a>
- [ ] **C0432** — NOTEARS (iterative matrix optimization) — ADAPTER? `causalnex` — `0.48.0`

  (c0432)=
  <a name="c0432"></a>
- [ ] **C0467** — PCMCI+ (conditional tests, depends on the number of subsets) — ADAPTER? `tigramite` — `0.48.0`

  (c0467)=
  <a name="c0467"></a>

## axilentra.synthetic (47)

- [ ] **C0005** — Adaptive Multilevel Splitting — NATIVE? — no candidate identified — `0.49.0`

  (c0005)=
  <a name="c0005"></a>
- [ ] **C0007** — Agent-Based Models — ADAPTER? `mesa` — `0.49.0`

  (c0007)=
  <a name="c0007"></a>
- [ ] **C0008** — Agent-Based Simulation — ADAPTER? `mesa` — `0.49.0`

  (c0008)=
  <a name="c0008"></a>
- [ ] **C0009** — Agent-Based Simulation (ABM) — ADAPTER? `mesa` — `0.49.0`

  (c0009)=
  <a name="c0009"></a>
- [ ] **C0066** — Block Bootstrap — ADAPTER? `arch` — `0.49.0`

  (c0066)=
  <a name="c0066"></a>
- [ ] **C0070** — Bootstrap — ADAPTER? `arch` — `0.49.0`

  (c0070)=
  <a name="c0070"></a>
- [ ] **C0097** — Copula Monte Carlo — NATIVE? — no candidate identified — `0.49.0`

  (c0097)=
  <a name="c0097"></a>
- [ ] **C0198** — Filtered Historical Simulation — NATIVE? — no candidate identified — `0.49.0`

  (c0198)=
  <a name="c0198"></a>
- [ ] **C0270** — Historical Simulation — NATIVE? — no candidate identified — `0.49.0`

  (c0270)=
  <a name="c0270"></a>
- [ ] **C0281** — Importance Sampling — NATIVE? — no candidate identified — `0.49.0`

  (c0281)=
  <a name="c0281"></a>
- [ ] **C0402** — Monte Carlo — NATIVE? — no candidate identified — `0.49.0`

  (c0402)=
  <a name="c0402"></a>
- [ ] **C0413** — Multilevel Monte Carlo (sum of level costs) — NATIVE? — no candidate identified — `0.49.0`

  (c0413)=
  <a name="c0413"></a>
- [ ] **C0507** — Quasi-Monte Carlo — ADAPTER? `scipy` — `0.49.0`

  (c0507)=
  <a name="c0507"></a>
- [ ] **C0516** — Rare Event Simulation — NATIVE? — no candidate identified — `0.49.0`

  (c0516)=
  <a name="c0516"></a>
- [ ] **C0601** — Scenario Tree (M = number of nodes) — NATIVE? — no candidate identified — `0.49.0`

  (c0601)=
  <a name="c0601"></a>
- [ ] **C0607** — Sequential Monte Carlo — ADAPTER? `particles` — `0.49.0`

  (c0607)=
  <a name="c0607"></a>
- [ ] **C0649** — Subset Simulation — NATIVE? — no candidate identified — `0.49.0`

  (c0649)=
  <a name="c0649"></a>
- [ ] **E0297** — Blue Noise — AUDIT — select adapter or native — `0.50.0`

  (e0297)=
  <a name="e0297"></a>
- [ ] **E0298** — Brown Noise — AUDIT — select adapter or native — `0.50.0`

  (e0298)=
  <a name="e0298"></a>
- [ ] **E0299** — Chirp — AUDIT — select adapter or native — `0.50.0`

  (e0299)=
  <a name="e0299"></a>
- [ ] **E0300** — Damped Oscillator — AUDIT — select adapter or native — `0.50.0`

  (e0300)=
  <a name="e0300"></a>
- [ ] **E0301** — Duplicate Events — AUDIT — select adapter or native — `0.50.0`

  (e0301)=
  <a name="e0301"></a>
- [ ] **E0302** — Fractional Gaussian Noise — AUDIT — select adapter or native — `0.50.0`

  (e0302)=
  <a name="e0302"></a>
- [ ] **E0303** — GARCH Noise — AUDIT — select adapter or native — `0.50.0`

  (e0303)=
  <a name="e0303"></a>
- [ ] **E0304** — Gaussian Pulse — AUDIT — select adapter or native — `0.50.0`

  (e0304)=
  <a name="e0304"></a>
- [ ] **E0305** — Hawkes Noise — AUDIT — select adapter or native — `0.50.0`

  (e0305)=
  <a name="e0305"></a>
- [ ] **E0306** — Heaviside Function — AUDIT — select adapter or native — `0.50.0`

  (e0306)=
  <a name="e0306"></a>
- [ ] **E0307** — Heteroskedastic Noise — AUDIT — select adapter or native — `0.50.0`

  (e0307)=
  <a name="e0307"></a>
- [ ] **E0308** — Impulse Noise — AUDIT — select adapter or native — `0.50.0`

  (e0308)=
  <a name="e0308"></a>
- [ ] **E0309** — Logistic Map — AUDIT — select adapter or native — `0.50.0`

  (e0309)=
  <a name="e0309"></a>
- [ ] **E0310** — Lorenz System — AUDIT — select adapter or native — `0.50.0`

  (e0310)=
  <a name="e0310"></a>
- [ ] **E0311** — Lévy Noise — AUDIT — select adapter or native — `0.50.0`

  (e0311)=
  <a name="e0311"></a>
- [ ] **E0312** — Missing Data Injection — AUDIT — select adapter or native — `0.50.0`

  (e0312)=
  <a name="e0312"></a>
- [ ] **E0313** — Multiplicative Noise — AUDIT — select adapter or native — `0.50.0`

  (e0313)=
  <a name="e0313"></a>
- [ ] **E0314** — Out-of-Order Events — AUDIT — select adapter or native — `0.50.0`

  (e0314)=
  <a name="e0314"></a>
- [ ] **E0315** — Packet Loss Simulation — AUDIT — select adapter or native — `0.50.0`

  (e0315)=
  <a name="e0315"></a>
- [ ] **E0316** — Pink Noise — AUDIT — select adapter or native — `0.50.0`

  (e0316)=
  <a name="e0316"></a>
- [ ] **E0317** — Poisson Noise — AUDIT — select adapter or native — `0.50.0`

  (e0317)=
  <a name="e0317"></a>
- [ ] **E0318** — Quantization Noise — AUDIT — select adapter or native — `0.50.0`

  (e0318)=
  <a name="e0318"></a>
- [ ] **E0319** — Ricker Wavelet — AUDIT — select adapter or native — `0.50.0`

  (e0319)=
  <a name="e0319"></a>
- [ ] **E0320** — Salt-and-Pepper Noise — AUDIT — select adapter or native — `0.50.0`

  (e0320)=
  <a name="e0320"></a>
- [ ] **E0321** — Stale Quotes — AUDIT — select adapter or native — `0.50.0`

  (e0321)=
  <a name="e0321"></a>
- [ ] **E0322** — Student-t Noise — AUDIT — select adapter or native — `0.51.0`

  (e0322)=
  <a name="e0322"></a>
- [ ] **E0323** — Timestamp Jitter — AUDIT — select adapter or native — `0.51.0`

  (e0323)=
  <a name="e0323"></a>
- [ ] **E0324** — Uniform Noise — AUDIT — select adapter or native — `0.51.0`

  (e0324)=
  <a name="e0324"></a>
- [ ] **E0325** — Weierstrass Function — AUDIT — select adapter or native — `0.51.0`

  (e0325)=
  <a name="e0325"></a>
- [ ] **E0326** — White Gaussian Noise — AUDIT — select adapter or native — `0.51.0`

  (e0326)=
  <a name="e0326"></a>

## axilentra.risk (70)

- [ ] **C0046** — Barrier Crossing Probability — NATIVE? — no candidate identified — `0.52.0`

  (c0046)=
  <a name="c0046"></a>
- [ ] **C0087** — Conditional Drawdown at Risk (CDaR) — ADAPTER? `riskfolio-lib` — `0.52.0`

  (c0087)=
  <a name="c0087"></a>
- [ ] **C0089** — Conditional Expected Drawdown (sample of maxima) — NATIVE? — no candidate identified — `0.52.0`

  (c0089)=
  <a name="c0089"></a>
- [ ] **C0100** — CoVaR (quantile regression: solver-dependent) — ADAPTER? `financetoolkit` — `0.52.0`

  (c0100)=
  <a name="c0100"></a>
- [ ] **C0102** — Cramér–Lundberg — NATIVE? — no candidate identified — `0.52.0`

  (c0102)=
  <a name="c0102"></a>
- [ ] **C0114** — DebtRank — NATIVE? — no candidate identified — `0.52.0`

  (c0114)=
  <a name="c0114"></a>
- [ ] **C0120** — Diebold–Yilmaz Spillover Index (VAR + dekompozycja) — NATIVE? — no candidate identified — `0.52.0`

  (c0120)=
  <a name="c0120"></a>
- [ ] **C0128** — Distortion Risk Measures — NATIVE? — no candidate identified — `0.52.0`

  (c0128)=
  <a name="c0128"></a>
- [ ] **C0130** — Distributionally Robust Risk — NATIVE? — no candidate identified — `0.52.0`

  (c0130)=
  <a name="c0130"></a>
- [ ] **C0133** — Downside Deviation — ADAPTER? `riskfolio-lib` — `0.52.0`

  (c0133)=
  <a name="c0133"></a>
- [ ] **C0134** — Drawdown Distribution (single path) — NATIVE? — no candidate identified — `0.52.0`

  (c0134)=
  <a name="c0134"></a>
- [ ] **C0135** — Drawdown Duration Risk — NATIVE? — no candidate identified — `0.52.0`

  (c0135)=
  <a name="c0135"></a>
- [ ] **C0136** — Drawdown Processes (simulation) — NATIVE? — no candidate identified — `0.52.0`

  (c0136)=
  <a name="c0136"></a>
- [ ] **C0137** — Drawdown Recovery Risk — NATIVE? — no candidate identified — `0.53.0`

  (c0137)=
  <a name="c0137"></a>
- [ ] **C0138** — Drawup Distribution — NATIVE? — no candidate identified — `0.53.0`

  (c0138)=
  <a name="c0138"></a>
- [ ] **C0148** — Dynamic Risk Measures via BSDE (example solver) — NATIVE? — no candidate identified — `0.53.0`

  (c0148)=
  <a name="c0148"></a>
- [ ] **C0160** — Effective Number of Risk Dimensions — NATIVE? — no candidate identified — `0.53.0`

  (c0160)=
  <a name="c0160"></a>
- [ ] **C0165** — Eisenberg–Noe (iterations) — NATIVE? — no candidate identified — `0.53.0`

  (c0165)=
  <a name="c0165"></a>
- [ ] **C0181** — EVaR (empiryczna optymalizacja 1D) — ADAPTER? `riskfolio-lib` — `0.52.0`

  (c0181)=
  <a name="c0181"></a>
- [ ] **C0190** — Expected Shortfall (ES/CVaR) — ADAPTER? `empyrical-reloaded` — `0.52.0`

  (c0190)=
  <a name="c0190"></a>
- [ ] **C0200** — First Passage Risk — NATIVE? — no candidate identified — `0.53.0`

  (c0200)=
  <a name="c0200"></a>
- [ ] **C0214** — Fractal Risk Analysis — NATIVE? — no candidate identified — `0.53.0`

  (c0214)=
  <a name="c0214"></a>
- [ ] **C0307** — KL-Divergence Robustness — NATIVE? — no candidate identified — `0.53.0`

  (c0307)=
  <a name="c0307"></a>
- [ ] **C0323** — Liquidity adjusted ES — NATIVE? — no candidate identified — `0.53.0`

  (c0323)=
  <a name="c0323"></a>
- [ ] **C0325** — Liquidity adjusted VaR — NATIVE? — no candidate identified — `0.53.0`

  (c0325)=
  <a name="c0325"></a>
- [ ] **C0326** — Liquidity Risk Models — NATIVE? — no candidate identified — `0.53.0`

  (c0326)=
  <a name="c0326"></a>
- [ ] **C0329** — Liquidity-adjusted ES — NATIVE? — no candidate identified — `0.53.0`

  (c0329)=
  <a name="c0329"></a>
- [ ] **C0331** — Liquidity-adjusted VaR — NATIVE? — no candidate identified — `0.53.0`

  (c0331)=
  <a name="c0331"></a>
- [ ] **C0337** — Lower Partial Moments — ADAPTER? `riskfolio-lib` — `0.52.0`

  (c0337)=
  <a name="c0337"></a>
- [ ] **C0359** — Marginal Expected Shortfall — ADAPTER? `frds` — `0.52.0`

  (c0359)=
  <a name="c0359"></a>
- [ ] **C0378** — Maximum Drawdown — ADAPTER? `empyrical-reloaded` — `0.52.0`

  (c0378)=
  <a name="c0378"></a>
- [ ] **C0420** — Network Contagion Models — NATIVE? — no candidate identified — `0.53.0`

  (c0420)=
  <a name="c0420"></a>
- [ ] **C0440** — Omega Ratio (empiryczny) — ADAPTER? `empyrical-reloaded` — `0.52.0`

  (c0440)=
  <a name="c0440"></a>
- [ ] **C0515** — Range Value at Risk — NATIVE? — no candidate identified — `0.53.0`

  (c0515)=
  <a name="c0515"></a>
- [ ] **C0547** — Reverse Stress Testing — NATIVE? — no candidate identified — `0.53.0`

  (c0547)=
  <a name="c0547"></a>
- [ ] **C0552** — Risk Acceleration — NATIVE? — no candidate identified — `0.53.0`

  (c0552)=
  <a name="c0552"></a>
- [ ] **C0553** — Risk Aggregation — NATIVE? — no candidate identified — `0.53.0`

  (c0553)=
  <a name="c0553"></a>
- [ ] **C0554** — Risk Concentration — NATIVE? — no candidate identified — `0.53.0`

  (c0554)=
  <a name="c0554"></a>
- [ ] **C0555** — Risk Coupling — NATIVE? — no candidate identified — `0.53.0`

  (c0555)=
  <a name="c0555"></a>
- [ ] **C0556** — Risk Curvature — NATIVE? — no candidate identified — `0.53.0`

  (c0556)=
  <a name="c0556"></a>
- [ ] **C0557** — Risk Diffusion — NATIVE? — no candidate identified — `0.53.0`

  (c0557)=
  <a name="c0557"></a>
- [ ] **C0558** — Risk Entropy — NATIVE? — no candidate identified — `0.53.0`

  (c0558)=
  <a name="c0558"></a>
- [ ] **C0559** — Risk Entropy (empiryczna) — NATIVE? — no candidate identified — `0.53.0`

  (c0559)=
  <a name="c0559"></a>
- [ ] **C0560** — Risk Half-Life (fixed model) — NATIVE? — no candidate identified — `0.53.0`

  (c0560)=
  <a name="c0560"></a>
- [ ] **C0561** — Risk of Liquidation — NATIVE? — no candidate identified — `0.54.0`

  (c0561)=
  <a name="c0561"></a>
- [ ] **C0562** — Risk of Ruin — NATIVE? — no candidate identified — `0.54.0`

  (c0562)=
  <a name="c0562"></a>
- [ ] **C0563** — Risk of Ruin (empirical frequency) — NATIVE? — no candidate identified — `0.54.0`

  (c0563)=
  <a name="c0563"></a>
- [ ] **C0564** — Risk Persistence (fixed threshold) — NATIVE? — no candidate identified — `0.54.0`

  (c0564)=
  <a name="c0564"></a>
- [ ] **C0565** — Risk Resiliency — NATIVE? — no candidate identified — `0.54.0`

  (c0565)=
  <a name="c0565"></a>
- [ ] **C0566** — Risk Velocity — NATIVE? — no candidate identified — `0.54.0`

  (c0566)=
  <a name="c0566"></a>
- [ ] **C0567** — RMT Systemic Risk — NATIVE? — no candidate identified — `0.54.0`

  (c0567)=
  <a name="c0567"></a>
- [ ] **C0570** — Robust CVaR — NATIVE? — no candidate identified — `0.54.0`

  (c0570)=
  <a name="c0570"></a>
- [ ] **C0571** — Robust Distortion Risk Measures — NATIVE? — no candidate identified — `0.54.0`

  (c0571)=
  <a name="c0571"></a>
- [ ] **C0585** — Ruin Theory (Monte Carlo) — NATIVE? — no candidate identified — `0.54.0`

  (c0585)=
  <a name="c0585"></a>
- [ ] **C0626** — Spectral Risk — NATIVE? — no candidate identified — `0.54.0`

  (c0626)=
  <a name="c0626"></a>
- [ ] **C0627** — Spectral Risk Measures — NATIVE? — no candidate identified — `0.54.0`

  (c0627)=
  <a name="c0627"></a>
- [ ] **C0633** — SRISK (simulation adds O(Mn)) — ADAPTER? `frds` — `0.52.0`

  (c0633)=
  <a name="c0633"></a>
- [ ] **C0640** — Stochastic Reachability — NATIVE? — no candidate identified — `0.54.0`

  (c0640)=
  <a name="c0640"></a>
- [ ] **C0641** — Stochastic Reachability (Monte Carlo) — NATIVE? — no candidate identified — `0.54.0`

  (c0641)=
  <a name="c0641"></a>
- [ ] **C0646** — Stress Testing — NATIVE? — no candidate identified — `0.54.0`

  (c0646)=
  <a name="c0646"></a>
- [ ] **C0682** — Time Under Water — ADAPTER? `pyfolio-reloaded` — `0.52.0`

  (c0682)=
  <a name="c0682"></a>
- [ ] **C0683** — Time-to-Peak — NATIVE? — no candidate identified — `0.54.0`

  (c0683)=
  <a name="c0683"></a>
- [ ] **C0702** — Ulcer Index — ADAPTER? `quantstats` — `0.52.0`

  (c0702)=
  <a name="c0702"></a>
- [ ] **C0704** — Upper Partial Moments — ADAPTER? `riskfolio-lib` — `0.52.0`

  (c0704)=
  <a name="c0704"></a>
- [ ] **C0707** — VaR historyczny — ADAPTER? `riskfolio-lib` — `0.52.0`

  (c0707)=
  <a name="c0707"></a>
- [ ] **C0712** — Viability Theory (discretization) — NATIVE? — no candidate identified — `0.54.0`

  (c0712)=
  <a name="c0712"></a>
- [ ] **C0757** — Multilevel Risk Analysis — NATIVE? — no candidate identified — `0.54.0`

  (c0757)=
  <a name="c0757"></a>
- [ ] **C0766** — ΔCoVaR — ADAPTER? `financetoolkit` — `0.52.0`

  (c0766)=
  <a name="c0766"></a>
- [ ] **E0149** — Robust Reachability — AUDIT — select adapter or native — `0.54.0`

  (e0149)=
  <a name="e0149"></a>
- [ ] **E0150** — Zonotope Reachability — AUDIT — select adapter or native — `0.54.0`

  (e0150)=
  <a name="e0150"></a>

## axilentra.finance.returns (35)

- [ ] **C0001** — Abnormal Return — NATIVE? — no candidate identified — `0.55.0`

  (c0001)=
  <a name="c0001"></a>
- [ ] **C0002** — Absolute Return Matrix — NATIVE? — no candidate identified — `0.55.0`

  (c0002)=
  <a name="c0002"></a>
- [ ] **C0075** — CAR — NATIVE? — no candidate identified — `0.55.0`

  (c0075)=
  <a name="c0075"></a>
- [ ] **C0093** — Conditional Return Analysis — NATIVE? — no candidate identified — `0.55.0`

  (c0093)=
  <a name="c0093"></a>
- [ ] **C0108** — Cross-Sectional Return — NATIVE? — no candidate identified — `0.55.0`

  (c0108)=
  <a name="c0108"></a>
- [ ] **C0109** — Cumulative Return — ADAPTER? `empyrical-reloaded` — `0.55.0`

  (c0109)=
  <a name="c0109"></a>
- [ ] **C0132** — Downside Correlation Matrix — NATIVE? — no candidate identified — `0.55.0`

  (c0132)=
  <a name="c0132"></a>
- [ ] **C0185** — Event-Based Return — NATIVE? — no candidate identified — `0.55.0`

  (c0185)=
  <a name="c0185"></a>
- [ ] **C0188** — Excess Return — NATIVE? — no candidate identified — `0.55.0`

  (c0188)=
  <a name="c0188"></a>
- [ ] **C0195** — Factor Neutral Return (fixed number of factors) — NATIVE? — no candidate identified — `0.55.0`

  (c0195)=
  <a name="c0195"></a>
- [ ] **C0212** — Forward Return — NATIVE? — no candidate identified — `0.55.0`

  (c0212)=
  <a name="c0212"></a>
- [ ] **C0223** — Gain/Loss Asymmetry — NATIVE? — no candidate identified — `0.55.0`

  (c0223)=
  <a name="c0223"></a>
- [ ] **C0280** — Impact Adjusted Return — NATIVE? — no candidate identified — `0.55.0`

  (c0280)=
  <a name="c0280"></a>
- [ ] **C0287** — Intraday Return — NATIVE? — no candidate identified — `0.55.0`

  (c0287)=
  <a name="c0287"></a>
- [ ] **C0324** — Liquidity Adjusted Return — NATIVE? — no candidate identified — `0.55.0`

  (c0324)=
  <a name="c0324"></a>
- [ ] **C0330** — Liquidity-adjusted return — NATIVE? — no candidate identified — `0.55.0`

  (c0330)=
  <a name="c0330"></a>
- [ ] **C0332** — Liquidity-Time Return — NATIVE? — no candidate identified — `0.55.0`

  (c0332)=
  <a name="c0332"></a>
- [ ] **C0335** — Logarithmic Return — NATIVE? — no candidate identified — `0.55.0`

  (c0335)=
  <a name="c0335"></a>
- [ ] **C0346** — Return Correlation Matrix — ADAPTER? `numpy` — `0.55.0`

  (c0346)=
  <a name="c0346"></a>
- [ ] **C0367** — Market Neutral Return — NATIVE? — no candidate identified — `0.55.0`

  (c0367)=
  <a name="c0367"></a>
- [ ] **C0454** — Overnight Return — NATIVE? — no candidate identified — `0.55.0`

  (c0454)=
  <a name="c0454"></a>
- [ ] **C0518** — Real Return — NATIVE? — no candidate identified — `0.55.0`

  (c0518)=
  <a name="c0518"></a>
- [ ] **C0544** — Residual Return — NATIVE? — no candidate identified — `0.55.0`

  (c0544)=
  <a name="c0544"></a>
- [ ] **C0546** — Return-Volume Cross Matrix — NATIVE? — no candidate identified — `0.55.0`

  (c0546)=
  <a name="c0546"></a>
- [ ] **C0605** — Semicovariance Matrix — NATIVE? — no candidate identified — `0.56.0`

  (c0605)=
  <a name="c0605"></a>
- [ ] **C0613** — Simple Return — ADAPTER? `pandas` — `0.55.0`

  (c0613)=
  <a name="c0613"></a>
- [ ] **C0629** — Spread Adjusted Return — NATIVE? — no candidate identified — `0.56.0`

  (c0629)=
  <a name="c0629"></a>
- [ ] **C0632** — Squared Return Matrix — NATIVE? — no candidate identified — `0.56.0`

  (c0632)=
  <a name="c0632"></a>
- [ ] **C0688** — Total Return — NATIVE? — no candidate identified — `0.56.0`

  (c0688)=
  <a name="c0688"></a>
- [ ] **C0691** — Transaction Cost Adjusted Return — NATIVE? — no candidate identified — `0.56.0`

  (c0691)=
  <a name="c0691"></a>
- [ ] **C0705** — Upside Correlation Matrix — NATIVE? — no candidate identified — `0.56.0`

  (c0705)=
  <a name="c0705"></a>
- [ ] **C0718** — Volatility-Adjusted Return — NATIVE? — no candidate identified — `0.56.0`

  (c0718)=
  <a name="c0718"></a>
- [ ] **C0719** — Volume Adjusted Return — NATIVE? — no candidate identified — `0.56.0`

  (c0719)=
  <a name="c0719"></a>
- [ ] **C0736** — Volume-Time Return — NATIVE? — no candidate identified — `0.56.0`

  (c0736)=
  <a name="c0736"></a>
- [ ] **C0756** — Multi-Horizon Return — NATIVE? — no candidate identified — `0.56.0`

  (c0756)=
  <a name="c0756"></a>

## axilentra.finance.volume (37)

- [ ] **C0016** — Volume Absorption Analysis — NATIVE? — no candidate identified — `0.57.0`

  (c0016)=
  <a name="c0016"></a>
- [ ] **C0111** — CVD — NATIVE? — no candidate identified — `0.57.0`

  (c0111)=
  <a name="c0111"></a>
- [ ] **C0131** — Dollar Bars — ADAPTER? `mlfinpy` — `0.57.0`

  (c0131)=
  <a name="c0131"></a>
- [ ] **C0167** — Price Elasticity with Respect to Volume — NATIVE? — no candidate identified — `0.57.0`

  (c0167)=
  <a name="c0167"></a>
- [ ] **C0179** — Volume Entropy — NATIVE? — no candidate identified — `0.57.0`

  (c0179)=
  <a name="c0179"></a>
- [ ] **C0210** — Footprint — NATIVE? — no candidate identified — `0.57.0`

  (c0210)=
  <a name="c0210"></a>
- [ ] **C0211** — Footprint Analysis — NATIVE? — no candidate identified — `0.57.0`

  (c0211)=
  <a name="c0211"></a>
- [ ] **C0302** — KDE Volume Profile — NATIVE? — no candidate identified — `0.57.0`

  (c0302)=
  <a name="c0302"></a>
- [ ] **C0347** — Volume Correlation Matrix — ADAPTER? `numpy` — `0.57.0`

  (c0347)=
  <a name="c0347"></a>
- [ ] **C0388** — MFE — ADAPTER? `ta-lib` — `0.57.0`

  (c0388)=
  <a name="c0388"></a>
- [ ] **C0389** — MFI — ADAPTER? `ta` — `0.57.0`

  (c0389)=
  <a name="c0389"></a>
- [ ] **C0434** — OBV — ADAPTER? `ta` — `0.57.0`

  (c0434)=
  <a name="c0434"></a>
- [ ] **C0497** — Volume Activity Acceleration — NATIVE? — no candidate identified — `0.57.0`

  (c0497)=
  <a name="c0497"></a>
- [ ] **C0568** — RMT Volume Correlation — NATIVE? — no candidate identified — `0.57.0`

  (c0568)=
  <a name="c0568"></a>
- [ ] **C0587** — RVOL — NATIVE? — no candidate identified — `0.57.0`

  (c0587)=
  <a name="c0587"></a>
- [ ] **C0612** — Signed Volume Autocorrelation — NATIVE? — no candidate identified — `0.57.0`

  (c0612)=
  <a name="c0612"></a>
- [ ] **C0687** — Topological Volume Analysis — NATIVE? — no candidate identified — `0.57.0`

  (c0687)=
  <a name="c0687"></a>
- [ ] **C0720** — Volume Bars — ADAPTER? `mlfinpy` — `0.57.0`

  (c0720)=
  <a name="c0720"></a>
- [ ] **C0721** — Volume Clock — NATIVE? — no candidate identified — `0.57.0`

  (c0721)=
  <a name="c0721"></a>
- [ ] **C0722** — Volume Delta — NATIVE? — no candidate identified — `0.57.0`

  (c0722)=
  <a name="c0722"></a>
- [ ] **C0723** — Volume Distribution Acceleration — NATIVE? — no candidate identified — `0.57.0`

  (c0723)=
  <a name="c0723"></a>
- [ ] **C0724** — Volume Distribution Entropy — NATIVE? — no candidate identified — `0.57.0`

  (c0724)=
  <a name="c0724"></a>
- [ ] **C0725** — Volume Efficiency — NATIVE? — no candidate identified — `0.58.0`

  (c0725)=
  <a name="c0725"></a>
- [ ] **C0726** — Volume Entropy — NATIVE? — no candidate identified — `0.58.0`

  (c0726)=
  <a name="c0726"></a>
- [ ] **C0727** — Volume Imbalance — NATIVE? — no candidate identified — `0.58.0`

  (c0727)=
  <a name="c0727"></a>
- [ ] **C0728** — Volume Imbalance Bars — ADAPTER? `mlfinpy` — `0.57.0`

  (c0728)=
  <a name="c0728"></a>
- [ ] **C0729** — Volume Profile — NATIVE? — no candidate identified — `0.58.0`

  (c0729)=
  <a name="c0729"></a>
- [ ] **C0730** — Volume Profile Entropy (O(b) after histogram construction) — NATIVE? — no candidate identified — `0.58.0`

  (c0730)=
  <a name="c0730"></a>
- [ ] **C0731** — Volume Profile Migration — NATIVE? — no candidate identified — `0.58.0`

  (c0731)=
  <a name="c0731"></a>
- [ ] **C0732** — Volume Profile Migration (sorted levels) — NATIVE? — no candidate identified — `0.58.0`

  (c0732)=
  <a name="c0732"></a>
- [ ] **C0733** — Volume Profile Migration Velocity — NATIVE? — no candidate identified — `0.58.0`

  (c0733)=
  <a name="c0733"></a>
- [ ] **C0734** — Volume Tensor Analysis — NATIVE? — no candidate identified — `0.58.0`

  (c0734)=
  <a name="c0734"></a>
- [ ] **C0735** — Volume-at-Price — NATIVE? — no candidate identified — `0.58.0`

  (c0735)=
  <a name="c0735"></a>
- [ ] **C0737** — VPIN (fixed buckets) — ADAPTER? `orderflow-metrics` — `0.57.0`

  (c0737)=
  <a name="c0737"></a>
- [ ] **C0738** — VWAP — ADAPTER? `ta` — `0.57.0`

  (c0738)=
  <a name="c0738"></a>
- [ ] **C0748** — Wasserstein Volume Distance — NATIVE? — no candidate identified — `0.58.0`

  (c0748)=
  <a name="c0748"></a>
- [ ] **C0758** — Multiscale Directional Volume — NATIVE? — no candidate identified — `0.58.0`

  (c0758)=
  <a name="c0758"></a>

## axilentra.finance.volatility (30)

- [ ] **C0028** — ARCH — ADAPTER? `arch` — `0.59.0`

  (c0028)=
  <a name="c0028"></a>
- [ ] **C0045** — Barndorff-Nielsen–Shephard — ADAPTER? `mfe-toolbox` — `0.59.0`

  (c0045)=
  <a name="c0045"></a>
- [ ] **C0162** — EGARCH — ADAPTER? `arch` — `0.59.0`

  (c0162)=
  <a name="c0162"></a>
- [ ] **C0197** — FIGARCH (truncated memory) — ADAPTER? `arch` — `0.59.0`

  (c0197)=
  <a name="c0197"></a>
- [ ] **C0226** — GARCH — ADAPTER? `arch` — `0.59.0`

  (c0226)=
  <a name="c0226"></a>
- [ ] **C0227** — Garman–Klass — NATIVE? — no candidate identified — `0.59.0`

  (c0227)=
  <a name="c0227"></a>
- [ ] **C0238** — GJR-GARCH — ADAPTER? `arch` — `0.59.0`

  (c0238)=
  <a name="c0238"></a>
- [ ] **C0250** — HAR-RV (OLS O(nd²+d³)) — NATIVE? — no candidate identified — `0.59.0`

  (c0250)=
  <a name="c0250"></a>
- [ ] **C0259** — Heston — ADAPTER? `quantlib` — `0.59.0`

  (c0259)=
  <a name="c0259"></a>
- [ ] **C0297** — Jump Variation — NATIVE? — no candidate identified — `0.59.0`

  (c0297)=
  <a name="c0297"></a>
- [ ] **C0460** — Parkinson Estimator — NATIVE? — no candidate identified — `0.59.0`

  (c0460)=
  <a name="c0460"></a>
- [ ] **C0519** — Realized Bipower Variation — ADAPTER? `mfe-toolbox` — `0.59.0`

  (c0519)=
  <a name="c0519"></a>
- [ ] **C0520** — Realized Covariance — ADAPTER? `mfe-toolbox` — `0.59.0`

  (c0520)=
  <a name="c0520"></a>
- [ ] **C0521** — Realized Kernel (fixed kernel bandwidth) — ADAPTER? `mfe-toolbox` — `0.59.0`

  (c0521)=
  <a name="c0521"></a>
- [ ] **C0522** — Realized Kurtosis — NATIVE? — no candidate identified — `0.59.0`

  (c0522)=
  <a name="c0522"></a>
- [ ] **C0523** — Realized Quarticity — NATIVE? — no candidate identified — `0.59.0`

  (c0523)=
  <a name="c0523"></a>
- [ ] **C0524** — Realized Semicovariance (matrix O(nd²)) — NATIVE? — no candidate identified — `0.59.0`

  (c0524)=
  <a name="c0524"></a>
- [ ] **C0525** — Realized Semicovariances — NATIVE? — no candidate identified — `0.59.0`

  (c0525)=
  <a name="c0525"></a>
- [ ] **C0526** — Realized Semivariance — NATIVE? — no candidate identified — `0.59.0`

  (c0526)=
  <a name="c0526"></a>
- [ ] **C0527** — Realized Semivariance (asymmetry) — NATIVE? — no candidate identified — `0.59.0`

  (c0527)=
  <a name="c0527"></a>
- [ ] **C0528** — Realized Skewness — NATIVE? — no candidate identified — `0.59.0`

  (c0528)=
  <a name="c0528"></a>
- [ ] **C0529** — Realized Variance — ADAPTER? `mfe-toolbox` — `0.59.0`

  (c0529)=
  <a name="c0529"></a>
- [ ] **C0534** — Regime Switching GARCH (aproksymacja) — NATIVE? — no candidate identified — `0.59.0`

  (c0534)=
  <a name="c0534"></a>
- [ ] **C0580** — Rough Volatility — NATIVE? — no candidate identified — `0.59.0`

  (c0580)=
  <a name="c0580"></a>
- [ ] **C0611** — Signed Jump Variation — NATIVE? — no candidate identified — `0.59.0`

  (c0611)=
  <a name="c0611"></a>
- [ ] **C0644** — Stochastic Volatility — NATIVE? — no candidate identified — `0.60.0`

  (c0644)=
  <a name="c0644"></a>
- [ ] **C0645** — Stochastic Volatility-Volume — NATIVE? — no candidate identified — `0.60.0`

  (c0645)=
  <a name="c0645"></a>
- [ ] **C0678** — Threshold Realized Variance — NATIVE? — no candidate identified — `0.60.0`

  (c0678)=
  <a name="c0678"></a>
- [ ] **C0698** — Tripower Variation — NATIVE? — no candidate identified — `0.60.0`

  (c0698)=
  <a name="c0698"></a>
- [ ] **C0762** — Yang–Zhang — NATIVE? — no candidate identified — `0.60.0`

  (c0762)=
  <a name="c0762"></a>

## axilentra.finance.orderbook (28)

- [ ] **C0068** — Book Entropy — NATIVE? — no candidate identified — `0.61.0`

  (c0068)=
  <a name="c0068"></a>
- [ ] **C0069** — Book Turnover — NATIVE? — no candidate identified — `0.61.0`

  (c0069)=
  <a name="c0069"></a>
- [ ] **C0072** — Cancel-to-Trade Ratio — NATIVE? — no candidate identified — `0.61.0`

  (c0072)=
  <a name="c0072"></a>
- [ ] **C0073** — Cancellation Rate — NATIVE? — no candidate identified — `0.61.0`

  (c0073)=
  <a name="c0073"></a>
- [ ] **C0074** — Cancellation Time — NATIVE? — no candidate identified — `0.61.0`

  (c0074)=
  <a name="c0074"></a>
- [ ] **C0118** — Depth Volatility — NATIVE? — no candidate identified — `0.61.0`

  (c0118)=
  <a name="c0118"></a>
- [ ] **C0182** — Event Rate — NATIVE? — no candidate identified — `0.61.0`

  (c0182)=
  <a name="c0182"></a>
- [ ] **C0327** — Liquidity Turnover — NATIVE? — no candidate identified — `0.61.0`

  (c0327)=
  <a name="c0327"></a>
- [ ] **C0328** — Liquidity Turnover Time — NATIVE? — no candidate identified — `0.61.0`

  (c0328)=
  <a name="c0328"></a>
- [ ] **C0390** — Mid-price Change Rate — NATIVE? — no candidate identified — `0.61.0`

  (c0390)=
  <a name="c0390"></a>
- [ ] **C0406** — Multi-Level OFI — NATIVE? — no candidate identified — `0.61.0`

  (c0406)=
  <a name="c0406"></a>
- [ ] **C0448** — Order Book Imbalance (jeden poziom) — ADAPTER? `lobflow` — `0.61.0`

  (c0448)=
  <a name="c0448"></a>
- [ ] **C0449** — Order Flow Analysis — NATIVE? — no candidate identified — `0.61.0`

  (c0449)=
  <a name="c0449"></a>
- [ ] **C0450** — Order Flow Imbalance (OFI) — ADAPTER? `tickflow` — `0.61.0`

  (c0450)=
  <a name="c0450"></a>
- [ ] **C0451** — Order Lifetime (dane L3) — NATIVE? — no candidate identified — `0.61.0`

  (c0451)=
  <a name="c0451"></a>
- [ ] **C0508** — Queue Models — ADAPTER? `simpy` — `0.61.0`

  (c0508)=
  <a name="c0508"></a>
- [ ] **C0509** — Queue-Hawkes — NATIVE? — no candidate identified — `0.61.0`

  (c0509)=
  <a name="c0509"></a>
- [ ] **C0510** — Queue-Reactive Models (simulation O(n log d)) — NATIVE? — no candidate identified — `0.61.0`

  (c0510)=
  <a name="c0510"></a>
- [ ] **C0511** — Quote Lifetime (dane zdarzeniowe) — NATIVE? — no candidate identified — `0.61.0`

  (c0511)=
  <a name="c0511"></a>
- [ ] **C0545** — Resiliency Analysis (single event) — NATIVE? — no candidate identified — `0.61.0`

  (c0545)=
  <a name="c0545"></a>
- [ ] **C0630** — Spread Analysis — NATIVE? — no candidate identified — `0.61.0`

  (c0630)=
  <a name="c0630"></a>
- [ ] **C0657** — Survival-Weighted Order Book — NATIVE? — no candidate identified — `0.62.0`

  (c0657)=
  <a name="c0657"></a>
- [ ] **C0658** — Survival-Weighted Order Book (O(d C)) — NATIVE? — no candidate identified — `0.62.0`

  (c0658)=
  <a name="c0658"></a>
- [ ] **E0082** — Liquidity Wall Extrapolation — AUDIT — select adapter or native — `0.61.0`

  (e0082)=
  <a name="e0082"></a>
- [ ] **E0083** — Parametric Surface Extrapolation — AUDIT — select adapter or native — `0.61.0`

  (e0083)=
  <a name="e0083"></a>
- [ ] **E0084** — Queue Extrapolation — AUDIT — select adapter or native — `0.61.0`

  (e0084)=
  <a name="e0084"></a>
- [ ] **E0085** — Resiliency Extrapolation — AUDIT — select adapter or native — `0.61.0`

  (e0085)=
  <a name="e0085"></a>
- [ ] **E0086** — Spread Extrapolation — AUDIT — select adapter or native — `0.62.0`

  (e0086)=
  <a name="e0086"></a>

## axilentra.finance.execution (14)

- [ ] **C0013** — Almgren–Chriss (numerical variant) — NATIVE? — no candidate identified — `0.63.0`

  (c0013)=
  <a name="c0013"></a>
- [ ] **C0015** — Amihud Illiquidity — ADAPTER? `financetoolkit` — `0.63.0`

  (c0015)=
  <a name="c0015"></a>
- [ ] **C0020** — Slippage Analysis — NATIVE? — no candidate identified — `0.63.0`

  (c0020)=
  <a name="c0020"></a>
- [ ] **C0040** — Avellaneda–Stoikov (classical formula O(1)) — NATIVE? — no candidate identified — `0.63.0`

  (c0040)=
  <a name="c0040"></a>
- [ ] **C0315** — Kyle’s Lambda (single regression) — ADAPTER? `lobflow` — `0.63.0`

  (c0315)=
  <a name="c0315"></a>
- [ ] **C0362** — Market Impact — NATIVE? — no candidate identified — `0.63.0`

  (c0362)=
  <a name="c0362"></a>
- [ ] **C0363** — Market Impact (empiryczny) — NATIVE? — no candidate identified — `0.63.0`

  (c0363)=
  <a name="c0363"></a>
- [ ] **C0364** — Market Impact Models (dopasowanie) — NATIVE? — no candidate identified — `0.63.0`

  (c0364)=
  <a name="c0364"></a>
- [ ] **C0365** — Market Impact Residual Analysis — NATIVE? — no candidate identified — `0.63.0`

  (c0365)=
  <a name="c0365"></a>
- [ ] **C0366** — Market Impact Residuals — NATIVE? — no candidate identified — `0.63.0`

  (c0366)=
  <a name="c0366"></a>
- [ ] **C0395** — Model Kyle’a — NATIVE? — no candidate identified — `0.63.0`

  (c0395)=
  <a name="c0395"></a>
- [ ] **C0574** — Roll Measure — NATIVE? — no candidate identified — `0.63.0`

  (c0574)=
  <a name="c0574"></a>
- [ ] **C0631** — Square Root Market Impact (ewaluacja O(1)) — NATIVE? — no candidate identified — `0.63.0`

  (c0631)=
  <a name="c0631"></a>
- [ ] **E0081** — Bid–Ask Bounce — AUDIT — select adapter or native — `0.63.0`

  (e0081)=
  <a name="e0081"></a>

## axilentra.finance (9)

- [ ] **C0018** — Fundamental Analysis — NATIVE? — no candidate identified — `0.64.0`

  (c0018)=
  <a name="c0018"></a>
- [ ] **C0023** — Technical Analysis — NATIVE? — no candidate identified — `0.64.0`

  (c0023)=
  <a name="c0023"></a>
- [ ] **C0027** — Statistical Arbitrage — NATIVE? — no candidate identified — `0.64.0`

  (c0027)=
  <a name="c0027"></a>
- [ ] **C0183** — Event Study (single event) — NATIVE? — no candidate identified — `0.64.0`

  (c0183)=
  <a name="c0183"></a>
- [ ] **C0368** — Market Profile — ADAPTER? `marketprofile` — `0.64.0`

  (c0368)=
  <a name="c0368"></a>
- [ ] **C0369** — Market Profile TPO (precomputed assignments) — ADAPTER? `marketprofile` — `0.64.0`

  (c0369)=
  <a name="c0369"></a>
- [ ] **C0397** — Modele czynnikowe (PCA) — ADAPTER? `scikit-learn` — `0.64.0`

  (c0397)=
  <a name="c0397"></a>
- [ ] **C0459** — Pairs Trading — NATIVE? — no candidate identified — `0.64.0`

  (c0459)=
  <a name="c0459"></a>
- [ ] **C0535** — Factor Regression — ADAPTER? `statsmodels` — `0.64.0`

  (c0535)=
  <a name="c0535"></a>

## axilentra.ml (38)

- [ ] **C0036** — Autoencoders — NATIVE? — no candidate identified — `0.65.0`

  (c0036)=
  <a name="c0036"></a>
- [ ] **C0077** — CatBoost — ADAPTER? `catboost` — `0.65.0`

  (c0077)=
  <a name="c0077"></a>
- [ ] **C0113** — DBSCAN (worst-case O(n²)) — ADAPTER? `scikit-learn` — `0.65.0`

  (c0113)=
  <a name="c0113"></a>
- [ ] **C0115** — DeepLOB — NATIVE? — no candidate identified — `0.66.0`

  (c0115)=
  <a name="c0115"></a>
- [ ] **C0123** — Diffusion Models — ADAPTER? `diffusers` — `0.65.0`

  (c0123)=
  <a name="c0123"></a>
- [ ] **C0141** — Dynamic Graph Networks (na snapshot) — NATIVE? — no candidate identified — `0.66.0`

  (c0141)=
  <a name="c0141"></a>
- [ ] **C0157** — Echo State Networks (readout regression) — ADAPTER? `reservoirpy` — `0.65.0`

  (c0157)=
  <a name="c0157"></a>
- [ ] **C0166** — Elastic Net — ADAPTER? `scikit-learn` — `0.65.0`

  (c0166)=
  <a name="c0166"></a>
- [ ] **C0175** — Ensemble Learning — ADAPTER? `scikit-learn` — `0.65.0`

  (c0175)=
  <a name="c0175"></a>
- [ ] **C0225** — GAN — NATIVE? — no candidate identified — `0.66.0`

  (c0225)=
  <a name="c0225"></a>
- [ ] **C0229** — Gaussian Processes — ADAPTER? `scikit-learn` — `0.65.0`

  (c0229)=
  <a name="c0229"></a>
- [ ] **C0240** — Graph Neural Networks (trening) — NATIVE? — no candidate identified — `0.66.0`

  (c0240)=
  <a name="c0240"></a>
- [ ] **C0241** — Graph Neural Networks — AUDIT — unresolved truncated source (dense analysis example only) — `0.66.0`

  (c0241)=
  <a name="c0241"></a>
- [ ] **C0245** — GRU — ADAPTER? `torch` — `0.65.0`

  (c0245)=
  <a name="c0245"></a>
- [ ] **C0257** — HDBSCAN (index-dependent) — ADAPTER? `hdbscan` — `0.65.0`

  (c0257)=
  <a name="c0257"></a>
- [ ] **C0318** — LASSO — ADAPTER? `scikit-learn` — `0.65.0`

  (c0318)=
  <a name="c0318"></a>
- [ ] **C0321** — LightGBM — ADAPTER? `lightgbm` — `0.65.0`

  (c0321)=
  <a name="c0321"></a>
- [ ] **C0341** — LSTM — ADAPTER? `torch` — `0.65.0`

  (c0341)=
  <a name="c0341"></a>
- [ ] **C0393** — Mixture of Experts (sum of expert costs) — NATIVE? — no candidate identified — `0.66.0`

  (c0393)=
  <a name="c0393"></a>
- [ ] **C0421** — Neural Hawkes — NATIVE? — no candidate identified — `0.66.0`

  (c0421)=
  <a name="c0421"></a>
- [ ] **C0422** — Neural ODE — ADAPTER? `torchdiffeq` — `0.65.0`

  (c0422)=
  <a name="c0422"></a>
- [ ] **C0423** — Neural Point Process — NATIVE? — no candidate identified — `0.66.0`

  (c0423)=
  <a name="c0423"></a>
- [ ] **C0424** — Neural Point Processes — NATIVE? — no candidate identified — `0.66.0`

  (c0424)=
  <a name="c0424"></a>
- [ ] **C0425** — Neural SDE — ADAPTER? `torchsde` — `0.65.0`

  (c0425)=
  <a name="c0425"></a>
- [ ] **C0441** — Online Learning (O(C) per update) — NATIVE? — no candidate identified — `0.66.0`

  (c0441)=
  <a name="c0441"></a>
- [ ] **C0506** — Quantum Reservoir Computing (classical simulation depends on the number of qubits) — NATIVE? — no candidate identified — `0.66.0`

  (c0506)=
  <a name="c0506"></a>
- [ ] **C0513** — Random Forest (typically O(k n d log n)) — ADAPTER? `scikit-learn` — `0.65.0`

  (c0513)=
  <a name="c0513"></a>
- [ ] **C0538** — Reinforcement Learning — ADAPTER? `stable-baselines3` — `0.65.0`

  (c0538)=
  <a name="c0538"></a>
- [ ] **C0543** — Reservoir Computing — ADAPTER? `reservoirpy` — `0.65.0`

  (c0543)=
  <a name="c0543"></a>
- [ ] **C0550** — Ridge — ADAPTER? `scikit-learn` — `0.65.0`

  (c0550)=
  <a name="c0550"></a>
- [ ] **C0660** — SVM (kernel, typically O(n²)–O(n³)) — ADAPTER? `scikit-learn` — `0.65.0`

  (c0660)=
  <a name="c0660"></a>
- [ ] **C0662** — Symbolic Regression — ADAPTER? `pysr` — `0.65.0`

  (c0662)=
  <a name="c0662"></a>
- [ ] **C0667** — TCN — ADAPTER? `pytorch-tcn` — `0.65.0`

  (c0667)=
  <a name="c0667"></a>
- [ ] **C0669** — Temporal Fusion Transformer — ADAPTER? `pytorch-forecasting` — `0.65.0`

  (c0669)=
  <a name="c0669"></a>
- [ ] **C0670** — Temporal Point Process Transformers — NATIVE? — no candidate identified — `0.66.0`

  (c0670)=
  <a name="c0670"></a>
- [ ] **C0696** — Transformers (attention O(n²d)) — ADAPTER? `torch` — `0.65.0`

  (c0696)=
  <a name="c0696"></a>
- [ ] **C0709** — Variational Autoencoders — NATIVE? — no candidate identified — `0.66.0`

  (c0709)=
  <a name="c0709"></a>
- [ ] **C0761** — XGBoost — ADAPTER? `xgboost` — `0.65.0`

  (c0761)=
  <a name="c0761"></a>

## axilentra.complex (5)

- [ ] **E0386** — Conjugate Transpose — ADAPTER? `numpy` — `0.67.0`

  (e0386)=
  <a name="e0386"></a>

- [ ] **E0387** — Kronecker Product — ADAPTER? `numpy` — `0.67.0`

  (e0387)=
  <a name="e0387"></a>

- [ ] **E0388** — Commutator — NATIVE? — no candidate identified — `0.67.0`

  (e0388)=
  <a name="e0388"></a>

- [ ] **E0389** — Schatten Norm — NATIVE? — no candidate identified — `0.67.0`

  (e0389)=
  <a name="e0389"></a>

- [ ] **E0390** — Functions of Hermitian Matrices (square root, power, logarithm, exponential) — NATIVE? — no candidate identified — `0.67.0`

  (e0390)=
  <a name="e0390"></a>

## axilentra.information.quantum (38)

- [ ] **E0391** — Density Matrix of Pure States and Mixtures — ADAPTER? `qutip` — `0.68.0`

  (e0391)=
  <a name="e0391"></a>

- [ ] **E0392** — Partial Trace — ADAPTER? `qutip` — `0.68.0`

  (e0392)=
  <a name="e0392"></a>

- [ ] **E0393** — Purity — ADAPTER? `qutip` — `0.68.0`

  (e0393)=
  <a name="e0393"></a>

- [ ] **E0394** — Von Neumann Entropy — ADAPTER? `qutip` — `0.68.0`

  (e0394)=
  <a name="e0394"></a>

- [ ] **E0395** — Quantum Conditional Entropy — ADAPTER? `qutip` — `0.68.0`

  (e0395)=
  <a name="e0395"></a>

- [ ] **E0396** — Quantum Mutual Information — ADAPTER? `qutip` — `0.68.0`

  (e0396)=
  <a name="e0396"></a>

- [ ] **E0397** — Negativity — ADAPTER? `qutip` — `0.68.0`

  (e0397)=
  <a name="e0397"></a>

- [ ] **E0398** — Concurrence (two qubits) — ADAPTER? `qutip` — `0.68.0`

  (e0398)=
  <a name="e0398"></a>

- [ ] **E0399** — Trace Distance — ADAPTER? `qutip` — `0.69.0`

  (e0399)=
  <a name="e0399"></a>

- [ ] **E0400** — Hilbert–Schmidt Distance — ADAPTER? `qutip` — `0.69.0`

  (e0400)=
  <a name="e0400"></a>

- [ ] **E0401** — Schatten Distance — NATIVE? — no candidate identified — `0.69.0`

  (e0401)=
  <a name="e0401"></a>

- [ ] **E0402** — Quantum Fidelity — ADAPTER? `qutip` — `0.69.0`

  (e0402)=
  <a name="e0402"></a>

- [ ] **E0403** — Bures Distance — ADAPTER? `qutip` — `0.69.0`

  (e0403)=
  <a name="e0403"></a>

- [ ] **E0404** — Bures Angle — ADAPTER? `qutip` — `0.69.0`

  (e0404)=
  <a name="e0404"></a>

- [ ] **E0405** — Purified Distance — NATIVE? — no candidate identified — `0.69.0`

  (e0405)=
  <a name="e0405"></a>

- [ ] **E0406** — Fubini–Study Distance — NATIVE? — no candidate identified — `0.69.0`

  (e0406)=
  <a name="e0406"></a>

- [ ] **E0407** — Quantum Hellinger Distance — ADAPTER? `qutip` — `0.69.0`

  (e0407)=
  <a name="e0407"></a>

- [ ] **E0408** — Quantum Observable Integral Probability Metric — NATIVE? — no candidate identified — `0.69.0`

  (e0408)=
  <a name="e0408"></a>

- [ ] **E0409** — Umegaki Relative Entropy — ADAPTER? `qutip` — `0.70.0`

  (e0409)=
  <a name="e0409"></a>

- [ ] **E0410** — Petz–Rényi Divergence — NATIVE? — no candidate identified — `0.70.0`

  (e0410)=
  <a name="e0410"></a>

- [ ] **E0411** — Sandwiched Rényi Divergence — NATIVE? — no candidate identified — `0.70.0`

  (e0411)=
  <a name="e0411"></a>

- [ ] **E0412** — Max-Relative Entropy — NATIVE? — no candidate identified — `0.70.0`

  (e0412)=
  <a name="e0412"></a>

- [ ] **E0413** — Quantum Jensen–Shannon Divergence — NATIVE? — no candidate identified — `0.70.0`

  (e0413)=
  <a name="e0413"></a>

- [ ] **E0414** — Quantum Jensen–Shannon Distance — NATIVE? — no candidate identified — `0.70.0`

  (e0414)=
  <a name="e0414"></a>

- [ ] **E0415** — Quantum Chernoff Divergence — NATIVE? — no candidate identified — `0.70.0`

  (e0415)=
  <a name="e0415"></a>

- [ ] **E0416** — Petz Monotone Metric Family — NATIVE? — no candidate identified — `0.71.0`

  (e0416)=
  <a name="e0416"></a>

- [ ] **E0417** — SLD (Bures) Metric Tensor — NATIVE? — no candidate identified — `0.71.0`

  (e0417)=
  <a name="e0417"></a>

- [ ] **E0418** — RLD Metric Tensor — NATIVE? — no candidate identified — `0.71.0`

  (e0418)=
  <a name="e0418"></a>

- [ ] **E0419** — Bogoliubov–Kubo–Mori Metric Tensor — NATIVE? — no candidate identified — `0.71.0`

  (e0419)=
  <a name="e0419"></a>

- [ ] **E0420** — Geometric Mean Metric Tensor — NATIVE? — no candidate identified — `0.71.0`

  (e0420)=
  <a name="e0420"></a>

- [ ] **E0421** — Wigner–Yanase Distance — NATIVE? — no candidate identified — `0.71.0`

  (e0421)=
  <a name="e0421"></a>

- [ ] **E0422** — Quantum-Kernel Maximum Mean Discrepancy — NATIVE? — no candidate identified — `0.71.0`

  (e0422)=
  <a name="e0422"></a>

- [ ] **E0423** — Quantum Channel (Kraus and Choi representations) — ADAPTER? `qutip` — `0.72.0`

  (e0423)=
  <a name="e0423"></a>

- [ ] **E0424** — Diamond Distance — ADAPTER? `qutip` — `0.72.0`

  (e0424)=
  <a name="e0424"></a>

- [ ] **E0425** — Quantum Wasserstein Distance of Order 1 — NATIVE? — no candidate identified — `0.73.0`

  (e0425)=
  <a name="e0425"></a>

- [ ] **E0426** — Quantum Transport Coupling Cost — NATIVE? — no candidate identified — `0.73.0`

  (e0426)=
  <a name="e0426"></a>

- [ ] **E0427** — Channel-Based Quantum Transport Cost — NATIVE? — no candidate identified — `0.73.0`

  (e0427)=
  <a name="e0427"></a>

- [ ] **E0428** — Carlen–Maas Quantum Transport Distance — NATIVE? — no candidate identified — `0.73.0`

  (e0428)=
  <a name="e0428"></a>

## Source fragments — audit only (8)

- [ ] **C0308** — classical closed-form O(n)) — AUDIT — source fragment — `0.1.0`
- [ ] **C0311** — cost depends on the algorithm) — AUDIT — source fragment — `0.1.0`
- [ ] **C0436** — expected O(n) under certain conditions, segment cost O(1)) — AUDIT — source fragment — `0.1.0`
- [ ] **C0437** — Ollivier depends on OT) — AUDIT — source fragment — `0.1.0`
- [ ] **C0478** — full spectrum adds O(n³)) — AUDIT — source fragment — `0.1.0`
- [ ] **C0582** — fundamental solution O(k³)) — AUDIT — source fragment — `0.1.0`
- [ ] **C0610** — general networks depend on the contraction) — AUDIT — source fragment — `0.1.0`
- [ ] **C0697** — training depends on the architecture) — AUDIT — source fragment — `0.1.0`

## Excluded source entries (1)

- [x] **C0213** — FPGA-based inference — EXCLUDED — hardware technology, not a mathematical algorithm; outside the CPU-only scope. This is an audit disposition, not an implementation.

  (c0213)=
  <a name="c0213"></a>
