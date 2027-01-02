# Catalog Status

This report counts the 1,194 catalog entries by delivery status: 1,124 from the
source workbook and 70 planned additions. It
covers release 0.5.0. The [implementation backlog](IMPLEMENTATION_PROGRESS.md)
holds the current state of each entry, and `axilentra.registry` lists the
methods you can call.

## Table Of Contents

- [Delivery status](#delivery-status)
- [Preliminary classification](#preliminary-classification)
- [Proposed aliases](#proposed-aliases)
- [Variants](#variants)
- [Possible overlaps](#possible-overlaps)
- [Concepts that are not algorithms](#concepts-that-are-not-algorithms)
- [Unresolved source entries](#unresolved-source-entries)

## Delivery status

Each entry has exactly one status:

| Status | Entries | Meaning |
| --- | ---: | --- |
| Implemented | 78 | Registered, tested, and documented: [E0273](IMPLEMENTATION_PROGRESS.md#e0273) Arithmetic Mean, as `statistics.mean`; [C0172](IMPLEMENTATION_PROGRESS.md#c0172) Empirical Quantiles, as `statistics.quantile`; [C0292](IMPLEMENTATION_PROGRESS.md#c0292) IQR, as `statistics.interquartile_range`; [C0351](IMPLEMENTATION_PROGRESS.md#c0351) MAD, as `statistics.median_absolute_deviation`; [C0763](IMPLEMENTATION_PROGRESS.md#c0763) Z-score, as `statistics.zscore`; [C0348](IMPLEMENTATION_PROGRESS.md#c0348) Covariance Matrix, as `statistics.covariance_matrix`; [C0344](IMPLEMENTATION_PROGRESS.md#c0344) Correlation Matrix, as `statistics.correlation_matrix`; [C0659](IMPLEMENTATION_PROGRESS.md#c0659) SVD, as `statistics.singular_value_decomposition`; [C0466](IMPLEMENTATION_PROGRESS.md#c0466) PCA, as `statistics.principal_component_analysis`; [C0313](IMPLEMENTATION_PROGRESS.md#c0313) Higher-Order Cumulants, as `statistics.cumulant`; [C0191](IMPLEMENTATION_PROGRESS.md#c0191) Expectiles, as `statistics.expectile`; [C0303](IMPLEMENTATION_PROGRESS.md#c0303) Kernel Density Estimation, as `statistics.kernel_density`; [C0536](IMPLEMENTATION_PROGRESS.md#c0536) Quantile Regression, as `statistics.quantile_regression`; [C0319](IMPLEMENTATION_PROGRESS.md#c0319) Ledoit–Wolf Shrinkage, as `statistics.ledoit_wolf_covariance`; [C0391](IMPLEMENTATION_PROGRESS.md#c0391) Minimum Covariance Determinant, as `statistics.minimum_covariance_determinant`; [C0243](IMPLEMENTATION_PROGRESS.md#c0243) Graphical LASSO, as `statistics.graphical_lasso`; [C0173](IMPLEMENTATION_PROGRESS.md#c0173) Energy Distance (univariate variant), as `statistics.energy_distance`; [C0126](IMPLEMENTATION_PROGRESS.md#c0126) Distance Correlation, as `statistics.distance_correlation`; [C0127](IMPLEMENTATION_PROGRESS.md#c0127) Distance Correlation Matrix, as `statistics.distance_correlation_matrix`; [C0228](IMPLEMENTATION_PROGRESS.md#c0228) Gaussian Mixture Models, as `statistics.gaussian_mixture`; [C0279](IMPLEMENTATION_PROGRESS.md#c0279) ICA, as `statistics.independent_component_analysis`; [E0359](IMPLEMENTATION_PROGRESS.md#e0359) Skewness, as `statistics.skewness`; [E0360](IMPLEMENTATION_PROGRESS.md#e0360) Kurtosis, as `statistics.kurtosis`; [E0361](IMPLEMENTATION_PROGRESS.md#e0361) Pentosis, as `statistics.pentosis`; [E0362](IMPLEMENTATION_PROGRESS.md#e0362) Hexosis, as `statistics.hexosis`; [E0363](IMPLEMENTATION_PROGRESS.md#e0363) Heptosis, as `statistics.heptosis`; [E0364](IMPLEMENTATION_PROGRESS.md#e0364) Octosis, as `statistics.octosis`; [E0365](IMPLEMENTATION_PROGRESS.md#e0365) Moment–Cumulant Conversion, as `statistics.moment_cumulant_conversion`; [E0366](IMPLEMENTATION_PROGRESS.md#e0366) Kolmogorov–Smirnov Distance, as `statistics.kolmogorov_smirnov_distance`; [E0367](IMPLEMENTATION_PROGRESS.md#e0367) Cramér Distance, as `statistics.cramer_distance`; [E0368](IMPLEMENTATION_PROGRESS.md#e0368) Lévy Distance, as `statistics.levy_distance`; [E0369](IMPLEMENTATION_PROGRESS.md#e0369) Cramér–von Mises Criterion, as `statistics.cramer_von_mises_criterion`; [E0370](IMPLEMENTATION_PROGRESS.md#e0370) Anderson–Darling Criterion, as `statistics.anderson_darling_criterion`; [C0169](IMPLEMENTATION_PROGRESS.md#c0169) Empirical Characteristic Function (O(nk)), as `statistics.empirical_characteristic_function`; [C0305](IMPLEMENTATION_PROGRESS.md#c0305) Kernel Mean Embedding (Gram matrix), as `statistics.kernel_mean_embedding`; [E0283](IMPLEMENTATION_PROGRESS.md#e0283) Trimmed Mean, as `statistics.trimmed_mean`; [C0575](IMPLEMENTATION_PROGRESS.md#c0575) Rolling MAD, as `statistics.rolling_median_absolute_deviation`; [C0088](IMPLEMENTATION_PROGRESS.md#c0088) Conditional Empirical Distribution, as `statistics.conditional_distribution`; [C0092](IMPLEMENTATION_PROGRESS.md#c0092) Conditional Quantiles (empirical), as `statistics.conditional_quantile`; [C0345](IMPLEMENTATION_PROGRESS.md#c0345) Cross-Correlation Matrix, as `statistics.cross_correlation_matrix`; [C0316](IMPLEMENTATION_PROGRESS.md#c0316) Lagged Correlation Matrix, as `statistics.lagged_correlation_matrix`; [C0275](IMPLEMENTATION_PROGRESS.md#c0275) Hotelling T² (O(nd²+d³) fit), as `statistics.hotelling_t_squared`; [E0278](IMPLEMENTATION_PROGRESS.md#e0278) Low-Rank Approximation, as `statistics.low_rank_approximation`; [E0280](IMPLEMENTATION_PROGRESS.md#e0280) Optimal Singular Value Thresholding, as `statistics.optimal_singular_value_threshold`; [E0282](IMPLEMENTATION_PROGRESS.md#e0282) Singular Value Shrinkage, as `statistics.singular_value_shrinkage`; [C0573](IMPLEMENTATION_PROGRESS.md#c0573) Robust PCA, as `statistics.robust_principal_component_analysis`; [C0427](IMPLEMENTATION_PROGRESS.md#c0427) NMF, as `statistics.nonnegative_matrix_factorization`; [E0275](IMPLEMENTATION_PROGRESS.md#e0275) Isotonic Regression, as `statistics.isotonic_regression`; [E0274](IMPLEMENTATION_PROGRESS.md#e0274) Convex Regression, as `statistics.convex_regression`; [E0276](IMPLEMENTATION_PROGRESS.md#e0276) Lepski Method, as `statistics.lepski_selection`; [E0277](IMPLEMENTATION_PROGRESS.md#e0277) Local Polynomial Bandwidth Selection, as `statistics.local_polynomial_bandwidth`; [E0371](IMPLEMENTATION_PROGRESS.md#e0371) Edgeworth Expansion, as `probability.edgeworth_expansion`; [E0372](IMPLEMENTATION_PROGRESS.md#e0372) Gram–Charlier Expansion (type A), as `probability.gram_charlier_expansion`; [E0373](IMPLEMENTATION_PROGRESS.md#e0373) Gauss–Hermite Series, as `probability.gauss_hermite_series`; [C0258](IMPLEMENTATION_PROGRESS.md#c0258) Hellinger Distance (histogram), as `probability.hellinger_distance`; [E0142](IMPLEMENTATION_PROGRESS.md#e0142) Akaike Weights, as `probability.akaike_weights`; [E0145](IMPLEMENTATION_PROGRESS.md#e0145) Inverse Error Weighting, as `probability.inverse_error_weighting`; [E0143](IMPLEMENTATION_PROGRESS.md#e0143) Bates–Granger Combination, as `probability.bates_granger_combination`; [C0049](IMPLEMENTATION_PROGRESS.md#c0049) Bayesian Model Averaging, as `probability.bayesian_model_averaging`; [E0144](IMPLEMENTATION_PROGRESS.md#e0144) Interval Intersection, as `probability.interval_intersection`; [C0485](IMPLEMENTATION_PROGRESS.md#c0485) Polynomial Chaos Expansion (basis evaluation), as `probability.polynomial_chaos_basis`; [C0117](IMPLEMENTATION_PROGRESS.md#c0117) Dempster–Shafer Theory (exact up to O(4^d) for dense mass functions), as `probability.dempster_shafer_combination`; [C0282](IMPLEMENTATION_PROGRESS.md#c0282) Imprecise Probability Theory, as `probability.interval_probability_expectation`; [C0648](IMPLEMENTATION_PROGRESS.md#c0648) Student-t, as `probability.student_t_distribution`; [C0616](IMPLEMENTATION_PROGRESS.md#c0616) Skewed Student-t, as `probability.skewed_student_t_distribution`; [C0230](IMPLEMENTATION_PROGRESS.md#c0230) Generalized Error Distribution, as `probability.generalized_error_distribution`; [C0295](IMPLEMENTATION_PROGRESS.md#c0295) Johnson SU, as `probability.johnson_su_distribution`; [C0234](IMPLEMENTATION_PROGRESS.md#c0234) Generalized Hyperbolic, as `probability.generalized_hyperbolic_distribution`; [C0431](IMPLEMENTATION_PROGRESS.md#c0431) Normal Inverse Gaussian, as `probability.normal_inverse_gaussian_distribution`; [C0014](IMPLEMENTATION_PROGRESS.md#c0014) Alpha-Stable Distribution (additional density evaluation cost), as `probability.stable_distribution`; [C0170](IMPLEMENTATION_PROGRESS.md#c0170) Empirical Copula, as `probability.empirical_copula`; [C0715](IMPLEMENTATION_PROGRESS.md#c0715) Vine Copulas (fixed structure O(In d²)), as `probability.vine_copula`; [C0380](IMPLEMENTATION_PROGRESS.md#c0380) MCMC, as `probability.no_u_turn_sampling`; [C0263](IMPLEMENTATION_PROGRESS.md#c0263) Hierarchical Bayesian Models (MCMC), as `probability.hierarchical_normal_model`; [C0710](IMPLEMENTATION_PROGRESS.md#c0710) Variational Inference (I iterations, model cost), as `probability.gaussian_variational_inference`; [E0374](IMPLEMENTATION_PROGRESS.md#e0374) Total Variation Distance, as `probability.total_variation_distance`; [E0375](IMPLEMENTATION_PROGRESS.md#e0375) Bhattacharyya Distance, as `probability.bhattacharyya_distance`; [E0376](IMPLEMENTATION_PROGRESS.md#e0376) Minkowski Distance (Lr, between densities), as `probability.minkowski_distance`. |
| Aliased | 10 | Accepted as another name of an implemented method: [C0301](IMPLEMENTATION_PROGRESS.md#c0301) KDE, of `statistics.kernel_density`; [C0174](IMPLEMENTATION_PROGRESS.md#c0174) Energy Distance (multivariate), of `statistics.energy_distance`; [E0279](IMPLEMENTATION_PROGRESS.md#e0279) Median Ensemble, of `statistics.quantile`; [C0502](IMPLEMENTATION_PROGRESS.md#c0502) Quantile Regression (1D uproszczona), of `statistics.quantile_regression`; [C0349](IMPLEMENTATION_PROGRESS.md#c0349) Lagged Correlation Matrix (single lag), of `statistics.lagged_correlation_matrix`; [E0284](IMPLEMENTATION_PROGRESS.md#e0284) Truncated SVD, of `statistics.singular_value_decomposition`; [E0281](IMPLEMENTATION_PROGRESS.md#e0281) PCA Reconstruction, of `statistics.principal_component_analysis`; [C0050](IMPLEMENTATION_PROGRESS.md#c0050) Bayesian Model Averaging (M models, C model cost), of `probability.bayesian_model_averaging`; [C0581](IMPLEMENTATION_PROGRESS.md#c0581) Lévy Stable Distributions, of `probability.stable_distribution`; [C0096](IMPLEMENTATION_PROGRESS.md#c0096) Copula Functions (empirical copula), of `probability.empirical_copula`. |
| Family | 3 | A group of methods without a function of its own, closed with a reference to an implemented member. [C0180](IMPLEMENTATION_PROGRESS.md#c0180) Shrinkage Estimators, with the member [C0319](IMPLEMENTATION_PROGRESS.md#c0319); [C0569](IMPLEMENTATION_PROGRESS.md#c0569) Robust Covariance, with the member [C0391](IMPLEMENTATION_PROGRESS.md#c0391); [C0048](IMPLEMENTATION_PROGRESS.md#c0048) Bayesian Inference (sampling), with the member [C0380](IMPLEMENTATION_PROGRESS.md#c0380). |
| Rejected | 1 | Outside the scope: [C0213](IMPLEMENTATION_PROGRESS.md#c0213) FPGA-based inference is a hardware technology. |
| Deferred | 1,102 | Not delivered. 1,094 entries are assigned to later [roadmap](ROADMAP.md) releases, and 8 are source fragments without an identified method. |

A deferred entry is not an implemented method, even if a candidate package or a
classification is recorded for it.

## Preliminary classification

The 0.1.0 catalog audit classified the entries by name and source notes. The
classification is **preliminary**: it does not prove that two methods are
mathematically equivalent, and it does not change the delivery status. Verify the
definitions before you implement, merge, or reject an entry.

| Classification | Entries | Meaning |
| --- | ---: | --- |
| Retained candidate | 828 | A separate method, unless verification shows otherwise. Includes the implemented entries. |
| Family | 171 | A broad group of methods; choose a specific scope first. |
| Variant | 43 | A special form of another entry; it may not need its own function. |
| Possible overlap | 41 | May describe the same method as another entry. |
| Proposed alias | 26 | Appears to be another name of an entry. |
| Unresolved source | 9 | The source text is incomplete. |
| Not an algorithm | 5 | A concept or convention. |
| Excluded | 1 | Outside the scope. |
| Planned addition | 70 | Added after the audit, so not classified: E0359 to E0428. |

The following tables list the entries that need a decision about their relation or
source. The release is the one planned for the entry. Retained candidates and
families are listed only in the backlog.

## Proposed aliases

| Entry | Name | Proposed canonical entry | Release |
| --- | --- | --- | --- |
| [C0008](IMPLEMENTATION_PROGRESS.md#c0008) | Agent-Based Simulation | [C0009](IMPLEMENTATION_PROGRESS.md#c0009) Agent-Based Simulation (ABM) | 0.49.0 |
| [C0039](IMPLEMENTATION_PROGRESS.md#c0039) | Autoregressive Conditional Duration (O(Inp)) | [C0038](IMPLEMENTATION_PROGRESS.md#c0038) Autoregressive Conditional Duration | 0.29.0 |
| [C0050](IMPLEMENTATION_PROGRESS.md#c0050) | Bayesian Model Averaging (M models, C model cost) | [C0049](IMPLEMENTATION_PROGRESS.md#c0049) Bayesian Model Averaging | 0.5.0 |
| [C0096](IMPLEMENTATION_PROGRESS.md#c0096) | Copula Functions (empirical copula) | [C0170](IMPLEMENTATION_PROGRESS.md#c0170) Empirical Copula | 0.5.0 |
| [C0104](IMPLEMENTATION_PROGRESS.md#c0104) | Critical Slowing Down (O(n) for a fixed window) | [C0103](IMPLEMENTATION_PROGRESS.md#c0103) Critical Slowing Down | 0.36.0 |
| [C0116](IMPLEMENTATION_PROGRESS.md#c0116) | Dekompozycja tensorowa | [C0671](IMPLEMENTATION_PROGRESS.md#c0671) Tensor Decomposition | 0.42.0 |
| [C0147](IMPLEMENTATION_PROGRESS.md#c0147) | Dynamic Quantile Test (fixed number of regressors) | [C0146](IMPLEMENTATION_PROGRESS.md#c0146) Dynamic Quantile Test | 0.10.0 |
| [C0179](IMPLEMENTATION_PROGRESS.md#c0179) | Volume Entropy | [C0726](IMPLEMENTATION_PROGRESS.md#c0726) Volume Entropy | 0.57.0 |
| [C0291](IMPLEMENTATION_PROGRESS.md#c0291) | Inverse Statistics (naive O(n²)) | [C0290](IMPLEMENTATION_PROGRESS.md#c0290) Inverse Statistics | 0.29.0 |
| [C0301](IMPLEMENTATION_PROGRESS.md#c0301) | KDE | [C0303](IMPLEMENTATION_PROGRESS.md#c0303) Kernel Density Estimation | 0.3.0 |
| [C0323](IMPLEMENTATION_PROGRESS.md#c0323) | Liquidity adjusted ES | [C0329](IMPLEMENTATION_PROGRESS.md#c0329) Liquidity-adjusted ES | 0.53.0 |
| [C0324](IMPLEMENTATION_PROGRESS.md#c0324) | Liquidity Adjusted Return | [C0330](IMPLEMENTATION_PROGRESS.md#c0330) Liquidity-adjusted return | 0.55.0 |
| [C0325](IMPLEMENTATION_PROGRESS.md#c0325) | Liquidity adjusted VaR | [C0331](IMPLEMENTATION_PROGRESS.md#c0331) Liquidity-adjusted VaR | 0.53.0 |
| [C0386](IMPLEMENTATION_PROGRESS.md#c0386) | MFDCCA | [C0384](IMPLEMENTATION_PROGRESS.md#c0384) MF-DCCA | 0.33.0 |
| [C0387](IMPLEMENTATION_PROGRESS.md#c0387) | MFDFA | [C0385](IMPLEMENTATION_PROGRESS.md#c0385) MF-DFA | 0.33.0 |
| [C0417](IMPLEMENTATION_PROGRESS.md#c0417) | Multivariate Hawkes | [C0418](IMPLEMENTATION_PROGRESS.md#c0418) Multivariate Hawkes Processes | 0.28.0 |
| [C0423](IMPLEMENTATION_PROGRESS.md#c0423) | Neural Point Process | [C0424](IMPLEMENTATION_PROGRESS.md#c0424) Neural Point Processes | 0.66.0 |
| [C0455](IMPLEMENTATION_PROGRESS.md#c0455) | P-boxes | [C0491](IMPLEMENTATION_PROGRESS.md#c0491) Probability Boxes | 0.6.0 |
| [C0539](IMPLEMENTATION_PROGRESS.md#c0539) | Relative Entropy | [C0306](IMPLEMENTATION_PROGRESS.md#c0306) KL Divergence | 0.35.0 |
| [C0583](IMPLEMENTATION_PROGRESS.md#c0583) | RQA | [C0533](IMPLEMENTATION_PROGRESS.md#c0533) Recurrence Quantification Analysis | 0.36.0 |
| [C0636](IMPLEMENTATION_PROGRESS.md#c0636) | State-Dependent Hawkes | [C0635](IMPLEMENTATION_PROGRESS.md#c0635) State Dependent Hawkes Processes | 0.31.0 |
| [C0653](IMPLEMENTATION_PROGRESS.md#c0653) | Survival Analysis (Cox) | [C0101](IMPLEMENTATION_PROGRESS.md#c0101) Cox Model (after sorting, fixed number of regressors) | 0.45.0 |
| [C0654](IMPLEMENTATION_PROGRESS.md#c0654) | Survival Analysis (Kaplan–Meier) | [C0300](IMPLEMENTATION_PROGRESS.md#c0300) Kaplan–Meier | 0.45.0 |
| [C0658](IMPLEMENTATION_PROGRESS.md#c0658) | Survival-Weighted Order Book (O(d C)) | [C0657](IMPLEMENTATION_PROGRESS.md#c0657) Survival-Weighted Order Book | 0.62.0 |
| [C0752](IMPLEMENTATION_PROGRESS.md#c0752) | Wavelet Leaders (fixed number of filters per scale) | [C0751](IMPLEMENTATION_PROGRESS.md#c0751) Wavelet Leaders | 0.33.0 |
| [C0754](IMPLEMENTATION_PROGRESS.md#c0754) | Wavelet Transform (DWT) | [C0139](IMPLEMENTATION_PROGRESS.md#c0139) DWT | 0.14.0 |

## Variants

| Entry | Name | Related entry | Release |
| --- | --- | --- | --- |
| [C0012](IMPLEMENTATION_PROGRESS.md#c0012) | Allan Variance (multiple scales) | [C0011](IMPLEMENTATION_PROGRESS.md#c0011) Allan Variance (single scale) | 0.14.0 |
| [C0035](IMPLEMENTATION_PROGRESS.md#c0035) | Autocorrelation Function (FFT) | [C0037](IMPLEMENTATION_PROGRESS.md#c0037) Autokorelacja | 0.26.0 |
| [C0107](IMPLEMENTATION_PROGRESS.md#c0107) | Cross-Quantilogram Matrix (d² pairs: O(nd²) per quantile) | [C0106](IMPLEMENTATION_PROGRESS.md#c0106) Cross-Quantilogram (one pair and lag) | 0.26.0 |
| [C0127](IMPLEMENTATION_PROGRESS.md#c0127) | Distance Correlation Matrix (naive O(n²d²)) | [C0126](IMPLEMENTATION_PROGRESS.md#c0126) Distance Correlation | 0.3.0 |
| [C0144](IMPLEMENTATION_PROGRESS.md#c0144) | Dynamic Optimal Transport (per step) | [C0445](IMPLEMENTATION_PROGRESS.md#c0445) Optimal Transport | 0.39.0 |
| [C0162](IMPLEMENTATION_PROGRESS.md#c0162) | EGARCH | [C0226](IMPLEMENTATION_PROGRESS.md#c0226) GARCH | 0.59.0 |
| [C0174](IMPLEMENTATION_PROGRESS.md#c0174) | Energy Distance (multivariate) | [C0173](IMPLEMENTATION_PROGRESS.md#c0173) Energy Distance (univariate variant) | 0.3.0 |
| [C0197](IMPLEMENTATION_PROGRESS.md#c0197) | FIGARCH (truncated memory) | [C0226](IMPLEMENTATION_PROGRESS.md#c0226) GARCH | 0.59.0 |
| [C0203](IMPLEMENTATION_PROGRESS.md#c0203) | First Passage Time (observed path) | [C0202](IMPLEMENTATION_PROGRESS.md#c0202) First Passage Time | 0.29.0 |
| [C0238](IMPLEMENTATION_PROGRESS.md#c0238) | GJR-GARCH | [C0226](IMPLEMENTATION_PROGRESS.md#c0226) GARCH | 0.59.0 |
| [C0244](IMPLEMENTATION_PROGRESS.md#c0244) | Gromov–Wasserstein | [C0445](IMPLEMENTATION_PROGRESS.md#c0445) Optimal Transport | 0.39.0 |
| [C0249](IMPLEMENTATION_PROGRESS.md#c0249) | Hampel Filter (variable window) | [C0248](IMPLEMENTATION_PROGRESS.md#c0248) Hampel Filter (fixed window) | 0.17.0 |
| [C0349](IMPLEMENTATION_PROGRESS.md#c0349) | Lagged Correlation Matrix (single lag) | [C0316](IMPLEMENTATION_PROGRESS.md#c0316) Lagged Correlation Matrix | 0.4.0 |
| [C0383](IMPLEMENTATION_PROGRESS.md#c0383) | Merton Jump Diffusion | [C0296](IMPLEMENTATION_PROGRESS.md#c0296) Jump Diffusion | 0.30.0 |
| [C0421](IMPLEMENTATION_PROGRESS.md#c0421) | Neural Hawkes | [C0424](IMPLEMENTATION_PROGRESS.md#c0424) Neural Point Processes | 0.66.0 |
| [C0439](IMPLEMENTATION_PROGRESS.md#c0439) | Ollivier–Ricci Flow (per step) | [C0438](IMPLEMENTATION_PROGRESS.md#c0438) Ollivier–Ricci Curvature | 0.38.0 |
| [C0502](IMPLEMENTATION_PROGRESS.md#c0502) | Quantile Regression (1D uproszczona) | [C0536](IMPLEMENTATION_PROGRESS.md#c0536) Quantile Regression | 0.4.0 |
| [C0505](IMPLEMENTATION_PROGRESS.md#c0505) | Quantilogram (multiple lags O(nk)) | [C0504](IMPLEMENTATION_PROGRESS.md#c0504) Quantilogram (single lag) | 0.27.0 |
| [C0527](IMPLEMENTATION_PROGRESS.md#c0527) | Realized Semivariance (asymmetry) | [C0526](IMPLEMENTATION_PROGRESS.md#c0526) Realized Semivariance | 0.59.0 |
| [C0534](IMPLEMENTATION_PROGRESS.md#c0534) | Regime Switching GARCH (aproksymacja) | [C0226](IMPLEMENTATION_PROGRESS.md#c0226) GARCH | 0.59.0 |
| [C0559](IMPLEMENTATION_PROGRESS.md#c0559) | Risk Entropy (empiryczna) | [C0558](IMPLEMENTATION_PROGRESS.md#c0558) Risk Entropy | 0.53.0 |
| [C0594](IMPLEMENTATION_PROGRESS.md#c0594) | Saddlepoint Approximation (1D, O(I C) function evaluation cost) | [C0593](IMPLEMENTATION_PROGRESS.md#c0593) Saddlepoint Approximation | 0.6.0 |
| [C0597](IMPLEMENTATION_PROGRESS.md#c0597) | SARIMA | [C0030](IMPLEMENTATION_PROGRESS.md#c0030) ARIMA | 0.26.0 |
| [C0641](IMPLEMENTATION_PROGRESS.md#c0641) | Stochastic Reachability (Monte Carlo) | [C0640](IMPLEMENTATION_PROGRESS.md#c0640) Stochastic Reachability | 0.54.0 |
| [C0664](IMPLEMENTATION_PROGRESS.md#c0664) | Tail Dependence Matrix (d² par) | [C0663](IMPLEMENTATION_PROGRESS.md#c0663) Tail Dependence (empirical ranks) | 0.44.0 |
| [C0669](IMPLEMENTATION_PROGRESS.md#c0669) | Temporal Fusion Transformer | [C0696](IMPLEMENTATION_PROGRESS.md#c0696) Transformers (attention O(n²d)) | 0.65.0 |
| [C0693](IMPLEMENTATION_PROGRESS.md#c0693) | Transfer Entropy Matrix (d² pairs, fixed lag: O(nd²)) | [C0692](IMPLEMENTATION_PROGRESS.md#c0692) Transfer Entropy (histogram, fixed lag) | 0.35.0 |
| [C0703](IMPLEMENTATION_PROGRESS.md#c0703) | Unbalanced Optimal Transport | [C0445](IMPLEMENTATION_PROGRESS.md#c0445) Optimal Transport | 0.39.0 |
| [C0732](IMPLEMENTATION_PROGRESS.md#c0732) | Volume Profile Migration (sorted levels) | [C0731](IMPLEMENTATION_PROGRESS.md#c0731) Volume Profile Migration | 0.58.0 |
| [C0755](IMPLEMENTATION_PROGRESS.md#c0755) | Weibull AFT | [C0006](IMPLEMENTATION_PROGRESS.md#c0006) AFT | 0.45.0 |
| [E0037](IMPLEMENTATION_PROGRESS.md#e0037) | Kalman Prediction | [C0199](IMPLEMENTATION_PROGRESS.md#c0199) Filtr Kalmana | 0.24.0 |
| [E0098](IMPLEMENTATION_PROGRESS.md#e0098) | Natural Cubic Spline | [E0095](IMPLEMENTATION_PROGRESS.md#e0095) Cubic Spline | 0.22.0 |
| [E0281](IMPLEMENTATION_PROGRESS.md#e0281) | PCA Reconstruction | [C0466](IMPLEMENTATION_PROGRESS.md#c0466) PCA | 0.4.0 |
| [E0284](IMPLEMENTATION_PROGRESS.md#e0284) | Truncated SVD | [C0659](IMPLEMENTATION_PROGRESS.md#c0659) SVD | 0.4.0 |
| [E0285](IMPLEMENTATION_PROGRESS.md#e0285) | Adaptive Kalman Filter | [C0199](IMPLEMENTATION_PROGRESS.md#c0199) Filtr Kalmana | 0.28.0 |
| [E0291](IMPLEMENTATION_PROGRESS.md#e0291) | Ensemble Kalman Filter | [C0199](IMPLEMENTATION_PROGRESS.md#c0199) Filtr Kalmana | 0.29.0 |
| [E0292](IMPLEMENTATION_PROGRESS.md#e0292) | Extended Kalman Filter | [C0199](IMPLEMENTATION_PROGRESS.md#c0199) Filtr Kalmana | 0.29.0 |
| [E0293](IMPLEMENTATION_PROGRESS.md#e0293) | Kalman–Bucy Filter | [C0199](IMPLEMENTATION_PROGRESS.md#c0199) Filtr Kalmana | 0.29.0 |
| [E0296](IMPLEMENTATION_PROGRESS.md#e0296) | Unscented Kalman Filter | [C0199](IMPLEMENTATION_PROGRESS.md#c0199) Filtr Kalmana | 0.31.0 |
| [E0327](IMPLEMENTATION_PROGRESS.md#e0327) | CP Decomposition | [C0671](IMPLEMENTATION_PROGRESS.md#c0671) Tensor Decomposition | 0.42.0 |
| [E0328](IMPLEMENTATION_PROGRESS.md#e0328) | Higher-Order SVD | [C0671](IMPLEMENTATION_PROGRESS.md#c0671) Tensor Decomposition | 0.42.0 |
| [E0331](IMPLEMENTATION_PROGRESS.md#e0331) | Tensor Train | [C0671](IMPLEMENTATION_PROGRESS.md#c0671) Tensor Decomposition | 0.42.0 |
| [E0332](IMPLEMENTATION_PROGRESS.md#e0332) | Tucker Decomposition | [C0671](IMPLEMENTATION_PROGRESS.md#c0671) Tensor Decomposition | 0.42.0 |

## Possible overlaps

| Entry | Name | Compare with | Release |
| --- | --- | --- | --- |
| [C0014](IMPLEMENTATION_PROGRESS.md#c0014) | Alpha-Stable Distribution (additional density evaluation cost) | [C0581](IMPLEMENTATION_PROGRESS.md#c0581) Lévy Stable Distributions | 0.5.0 |
| [C0037](IMPLEMENTATION_PROGRESS.md#c0037) | Autokorelacja | [C0035](IMPLEMENTATION_PROGRESS.md#c0035) Autocorrelation Function (FFT) | 0.26.0 |
| [C0047](IMPLEMENTATION_PROGRESS.md#c0047) | Bayesian Change Point Detection | [C0053](IMPLEMENTATION_PROGRESS.md#c0053) Bayesian Online Change Point Detection (full history) | 0.46.0 |
| [C0052](IMPLEMENTATION_PROGRESS.md#c0052) | Bayesian Online Change Point | [C0053](IMPLEMENTATION_PROGRESS.md#c0053) Bayesian Online Change Point Detection (full history) | 0.46.0 |
| [C0053](IMPLEMENTATION_PROGRESS.md#c0053) | Bayesian Online Change Point Detection (full history) | [C0052](IMPLEMENTATION_PROGRESS.md#c0052) Bayesian Online Change Point | 0.46.0 |
| [C0187](IMPLEMENTATION_PROGRESS.md#c0187) | EWMA | [E0201](IMPLEMENTATION_PROGRESS.md#e0201) EMA | 0.17.0 |
| [C0201](IMPLEMENTATION_PROGRESS.md#c0201) | First Passage Theory (Monte Carlo) | [C0202](IMPLEMENTATION_PROGRESS.md#c0202) First Passage Time | 0.29.0 |
| [C0202](IMPLEMENTATION_PROGRESS.md#c0202) | First Passage Time | [C0201](IMPLEMENTATION_PROGRESS.md#c0201) First Passage Theory (Monte Carlo) | 0.29.0 |
| [C0205](IMPLEMENTATION_PROGRESS.md#c0205) | Fisher Information (O(nd²)) | [C0206](IMPLEMENTATION_PROGRESS.md#c0206) Fisher Information Matrix (O(nd²)) | 0.35.0 |
| [C0206](IMPLEMENTATION_PROGRESS.md#c0206) | Fisher Information Matrix (O(nd²)) | [C0205](IMPLEMENTATION_PROGRESS.md#c0205) Fisher Information (O(nd²)) | 0.35.0 |
| [C0210](IMPLEMENTATION_PROGRESS.md#c0210) | Footprint | [C0211](IMPLEMENTATION_PROGRESS.md#c0211) Footprint Analysis | 0.57.0 |
| [C0211](IMPLEMENTATION_PROGRESS.md#c0211) | Footprint Analysis | [C0210](IMPLEMENTATION_PROGRESS.md#c0210) Footprint | 0.57.0 |
| [C0271](IMPLEMENTATION_PROGRESS.md#c0271) | Hodge Decomposition (dense, O(S³)) | [C0272](IMPLEMENTATION_PROGRESS.md#c0272) Hodge Theory (dense, O(S³)) | 0.40.0 |
| [C0272](IMPLEMENTATION_PROGRESS.md#c0272) | Hodge Theory (dense, O(S³)) | [C0271](IMPLEMENTATION_PROGRESS.md#c0271) Hodge Decomposition (dense, O(S³)) | 0.40.0 |
| [C0355](IMPLEMENTATION_PROGRESS.md#c0355) | Malliavin Calculus (Monte Carlo) | [C0354](IMPLEMENTATION_PROGRESS.md#c0354) Malliavin Calculus | 0.30.0 |
| [C0365](IMPLEMENTATION_PROGRESS.md#c0365) | Market Impact Residual Analysis | [C0366](IMPLEMENTATION_PROGRESS.md#c0366) Market Impact Residuals | 0.63.0 |
| [C0366](IMPLEMENTATION_PROGRESS.md#c0366) | Market Impact Residuals | [C0365](IMPLEMENTATION_PROGRESS.md#c0365) Market Impact Residual Analysis | 0.63.0 |
| [C0368](IMPLEMENTATION_PROGRESS.md#c0368) | Market Profile | [C0369](IMPLEMENTATION_PROGRESS.md#c0369) Market Profile TPO (precomputed assignments) | 0.64.0 |
| [C0369](IMPLEMENTATION_PROGRESS.md#c0369) | Market Profile TPO (precomputed assignments) | [C0368](IMPLEMENTATION_PROGRESS.md#c0368) Market Profile | 0.64.0 |
| [C0373](IMPLEMENTATION_PROGRESS.md#c0373) | Markov Switching | [C0399](IMPLEMENTATION_PROGRESS.md#c0399) Regime Modeling | 0.26.0 |
| [C0524](IMPLEMENTATION_PROGRESS.md#c0524) | Realized Semicovariance (matrix O(nd²)) | [C0525](IMPLEMENTATION_PROGRESS.md#c0525) Realized Semicovariances | 0.59.0 |
| [C0525](IMPLEMENTATION_PROGRESS.md#c0525) | Realized Semicovariances | [C0524](IMPLEMENTATION_PROGRESS.md#c0524) Realized Semicovariance (matrix O(nd²)) | 0.59.0 |
| [C0530](IMPLEMENTATION_PROGRESS.md#c0530) | Reconstruction Phase Space (dystanse) | [C0665](IMPLEMENTATION_PROGRESS.md#c0665) Takens (rekonstrukcja i dystanse) | 0.37.0 |
| [C0581](IMPLEMENTATION_PROGRESS.md#c0581) | Lévy Stable Distributions | [C0014](IMPLEMENTATION_PROGRESS.md#c0014) Alpha-Stable Distribution (additional density evaluation cost) | 0.5.0 |
| [C0586](IMPLEMENTATION_PROGRESS.md#c0586) | Runs Test | [C0740](IMPLEMENTATION_PROGRESS.md#c0740) Wald–Wolfowitz | 0.10.0 |
| [C0599](IMPLEMENTATION_PROGRESS.md#c0599) | Scan Statistics | [C0600](IMPLEMENTATION_PROGRESS.md#c0600) Scan Statistics (all intervals using prefix sums) | 0.47.0 |
| [C0600](IMPLEMENTATION_PROGRESS.md#c0600) | Scan Statistics (all intervals using prefix sums) | [C0599](IMPLEMENTATION_PROGRESS.md#c0599) Scan Statistics | 0.47.0 |
| [C0619](IMPLEMENTATION_PROGRESS.md#c0619) | Spatial Scan Statistics | [C0620](IMPLEMENTATION_PROGRESS.md#c0620) Spatial Scan Statistics (boundary pairs, cost depends on the region) | 0.47.0 |
| [C0620](IMPLEMENTATION_PROGRESS.md#c0620) | Spatial Scan Statistics (boundary pairs, cost depends on the region) | [C0619](IMPLEMENTATION_PROGRESS.md#c0619) Spatial Scan Statistics | 0.47.0 |
| [C0665](IMPLEMENTATION_PROGRESS.md#c0665) | Takens (rekonstrukcja i dystanse) | [C0530](IMPLEMENTATION_PROGRESS.md#c0530) Reconstruction Phase Space (dystanse) | 0.37.0 |
| [C0724](IMPLEMENTATION_PROGRESS.md#c0724) | Volume Distribution Entropy | [C0726](IMPLEMENTATION_PROGRESS.md#c0726) Volume Entropy | 0.57.0 |
| [C0726](IMPLEMENTATION_PROGRESS.md#c0726) | Volume Entropy | [C0724](IMPLEMENTATION_PROGRESS.md#c0724) Volume Distribution Entropy | 0.58.0 |
| [C0729](IMPLEMENTATION_PROGRESS.md#c0729) | Volume Profile | [C0735](IMPLEMENTATION_PROGRESS.md#c0735) Volume-at-Price | 0.58.0 |
| [C0735](IMPLEMENTATION_PROGRESS.md#c0735) | Volume-at-Price | [C0729](IMPLEMENTATION_PROGRESS.md#c0729) Volume Profile | 0.58.0 |
| [C0740](IMPLEMENTATION_PROGRESS.md#c0740) | Wald–Wolfowitz | [C0586](IMPLEMENTATION_PROGRESS.md#c0586) Runs Test | 0.10.0 |
| [E0201](IMPLEMENTATION_PROGRESS.md#e0201) | EMA | [C0187](IMPLEMENTATION_PROGRESS.md#c0187) EWMA | 0.18.0 |
| [E0229](IMPLEMENTATION_PROGRESS.md#e0229) | Local Quantile Regression | [C0502](IMPLEMENTATION_PROGRESS.md#c0502) Quantile Regression (1D uproszczona) | 0.19.0 |
| [E0230](IMPLEMENTATION_PROGRESS.md#e0230) | LOESS | [E0231](IMPLEMENTATION_PROGRESS.md#e0231) LOWESS | 0.19.0 |
| [E0231](IMPLEMENTATION_PROGRESS.md#e0231) | LOWESS | [E0230](IMPLEMENTATION_PROGRESS.md#e0230) LOESS | 0.19.0 |
| [E0269](IMPLEMENTATION_PROGRESS.md#e0269) | Whittaker Smoothing | [E0270](IMPLEMENTATION_PROGRESS.md#e0270) Whittaker–Henderson | 0.21.0 |
| [E0270](IMPLEMENTATION_PROGRESS.md#e0270) | Whittaker–Henderson | [E0269](IMPLEMENTATION_PROGRESS.md#e0269) Whittaker Smoothing | 0.21.0 |

## Concepts that are not algorithms

An entry can still lead to a method if a specific transformation or estimator is
defined for it.

| Entry | Name | Release |
| --- | --- | --- |
| [C0184](IMPLEMENTATION_PROGRESS.md#c0184) | Event Time | 0.26.0 |
| [C0490](IMPLEMENTATION_PROGRESS.md#c0490) | Price Change Time | 0.26.0 |
| [C0690](IMPLEMENTATION_PROGRESS.md#c0690) | Trade Time | 0.27.0 |
| [C0714](IMPLEMENTATION_PROGRESS.md#c0714) | Ville Inequality (inequality, not an algorithm) | 0.11.0 |
| [C0765](IMPLEMENTATION_PROGRESS.md#c0765) | Kolmogorov Complexity | 0.35.0 |

## Unresolved source entries

Find the complete source text before catalog closure, or reject the entry. Do not
assign a fragment to a neighboring entry without evidence.

| Entry | Name | Release |
| --- | --- | --- |
| [C0241](IMPLEMENTATION_PROGRESS.md#c0241) | Graph Neural Networks | 0.66.0 |
| [C0308](IMPLEMENTATION_PROGRESS.md#source-fragments--audit-only-8) | classical closed-form O(n)) | — (source fragment) |
| [C0311](IMPLEMENTATION_PROGRESS.md#source-fragments--audit-only-8) | cost depends on the algorithm) | — (source fragment) |
| [C0436](IMPLEMENTATION_PROGRESS.md#source-fragments--audit-only-8) | expected O(n) under certain conditions, segment cost O(1)) | — (source fragment) |
| [C0437](IMPLEMENTATION_PROGRESS.md#source-fragments--audit-only-8) | Ollivier depends on OT) | — (source fragment) |
| [C0478](IMPLEMENTATION_PROGRESS.md#source-fragments--audit-only-8) | full spectrum adds O(n³)) | — (source fragment) |
| [C0582](IMPLEMENTATION_PROGRESS.md#source-fragments--audit-only-8) | fundamental solution O(k³)) | — (source fragment) |
| [C0610](IMPLEMENTATION_PROGRESS.md#source-fragments--audit-only-8) | general networks depend on the contraction) | — (source fragment) |
| [C0697](IMPLEMENTATION_PROGRESS.md#source-fragments--audit-only-8) | training depends on the architecture) | — (source fragment) |
