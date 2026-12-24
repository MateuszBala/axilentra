# Axilentra — Implementation progress

Canonical implementation backlog for the Axilentra Python package. All entries start unchecked because no repository implementation has been inspected. This document tracks **catalog entries**, not necessarily distinct executable algorithms.

## Table Of Contents

- [How to use this checklist](#how-to-use-this-checklist)
- [Scope](#scope)
- [axilentra.statistics (48)](#axilentrastatistics-48)
- [axilentra.probability (40)](#axilentraprobability-40)
- [axilentra.numerical (30)](#axilentranumerical-30)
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
- [axilentra.information (24)](#axilentrainformation-24)
- [axilentra.dynamics (39)](#axilentradynamics-39)
- [axilentra.geometry (14)](#axilentrageometry-14)
- [axilentra.transport (9)](#axilentratransport-9)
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
- [Source fragments — audit only (8)](#source-fragments--audit-only-8)

## How to use this checklist

- [ ] Establish the method registry and canonical IDs (see `ROADMAP.md`, 0.1.0).

For each entry, verify its definition and module, then select an implementation route. `ADAPTER?` is an unverified candidate from the prior package audit; `NATIVE?` means no package was identified, not that none exists; `AUDIT` means no candidate was assigned or the entry needs reconstruction. Prefer a mature compatible adapter, otherwise implement natively. Record the final backend and callable in the registry.

Check an item only after implementation and tests, or after a documented non-implementation disposition (alias, duplicate, non-algorithm, rejected or deferred). For the latter, append the disposition and link to the canonical ID or decision; do not count it as implemented. For actual implementation completion require API registration, reference tests, edge cases, documented numerical tolerances, optional-dependency behavior and documentation.

Source: the source workbook, sheets `Catalog 766` (C IDs preserve original source IDs) and `Extensions` (E IDs assigned in source order). Names and annotations are translated where needed. The old project prefix is replaced by `axilentra`.

## Scope

| Scope | Entries |
|---|---:|
| Original catalog | 766 |
| Smoothing, extrapolation and other extensions | 358 |
| Total | 1,124 |

Later comprehensive AI/DNN expansion is outside this baseline; it needs a separate audited backlog.

## axilentra.statistics (48)

- [ ] **C0088** — Conditional Empirical Distribution — NATIVE? — no candidate identified — `0.4.0`
- [ ] **C0092** — Conditional Quantiles (empirical) — NATIVE? — no candidate identified — `0.4.0`
- [ ] **C0126** — Distance Correlation — ADAPTER? `dcor` — `0.3.0`
- [ ] **C0127** — Distance Correlation Matrix (naive O(n²d²)) — ADAPTER? `dcor` — `0.3.0`
- [ ] **C0169** — Empirical Characteristic Function (O(nk)) — NATIVE? — no candidate identified — `0.4.0`
- [ ] **C0172** — Empirical Quantiles — ADAPTER? `scipy` — `0.3.0`
- [ ] **C0173** — Energy Distance (univariate variant) — ADAPTER? `scipy` — `0.3.0`
- [ ] **C0174** — Energy Distance (multivariate) — ADAPTER? `dcor` — `0.3.0`
- [ ] **C0180** — Shrinkage Estimators — ADAPTER? `scikit-learn` — `0.3.0`
- [ ] **C0191** — Expectiles — ADAPTER? `scipy` — `0.3.0`
- [ ] **C0228** — Gaussian Mixture Models (for diagonal covariance: O(Inkd)) — ADAPTER? `scikit-learn` — `0.3.0`
- [ ] **C0243** — Graphical LASSO (O(I d³), d = dimension) — ADAPTER? `scikit-learn` — `0.3.0`
- [ ] **C0275** — Hotelling T² (O(nd²+d³) fit) — NATIVE? — no candidate identified — `0.4.0`
- [ ] **C0279** — ICA (after whitening) — ADAPTER? `scikit-learn` — `0.3.0`
- [ ] **C0292** — IQR — ADAPTER? `scipy` — `0.3.0`
- [ ] **C0301** — KDE — ADAPTER? `scikit-learn` — `0.3.0`
- [ ] **C0303** — Kernel Density Estimation — ADAPTER? `scikit-learn` — `0.3.0`
- [ ] **C0305** — Kernel Mean Embedding (Gram matrix) — NATIVE? — no candidate identified — `0.4.0`
- [ ] **C0313** — Higher-Order Cumulants (O(n) per moment) — ADAPTER? `scipy` — `0.3.0`
- [ ] **C0316** — Lagged Correlation Matrix — NATIVE? — no candidate identified — `0.4.0`
- [ ] **C0319** — Ledoit–Wolf Shrinkage — ADAPTER? `scikit-learn` — `0.3.0`
- [ ] **C0344** — Correlation Matrix — ADAPTER? `numpy` — `0.3.0`
- [ ] **C0345** — Cross-Correlation Matrix — NATIVE? — no candidate identified — `0.4.0`
- [ ] **C0348** — Covariance Matrix — ADAPTER? `numpy` — `0.3.0`
- [ ] **C0349** — Lagged Correlation Matrix (single lag) — NATIVE? — no candidate identified — `0.4.0`
- [ ] **C0351** — MAD — ADAPTER? `scipy` — `0.3.0`
- [ ] **C0391** — Minimum Covariance Determinant (O(I(nd²+d³)) for I trials) — ADAPTER? `scikit-learn` — `0.3.0`
- [ ] **C0427** — NMF — NATIVE? — no candidate identified — `0.4.0`
- [ ] **C0466** — PCA — ADAPTER? `scikit-learn` — `0.3.0`
- [ ] **C0502** — Quantile Regression (1D uproszczona) — NATIVE? — no candidate identified — `0.4.0`
- [ ] **C0536** — Quantile Regression — ADAPTER? `statsmodels` — `0.3.0`
- [ ] **C0569** — Robust Covariance (standard baseline estimation) — ADAPTER? `scikit-learn` — `0.3.0`
- [ ] **C0573** — Robust PCA — NATIVE? — no candidate identified — `0.4.0`
- [ ] **C0575** — Rolling MAD — NATIVE? — no candidate identified — `0.4.0`
- [ ] **C0659** — SVD — ADAPTER? `numpy` — `0.3.0`
- [ ] **C0763** — Z-score (O(n), no sorting) — ADAPTER? `scipy` — `0.3.0`
- [ ] **E0273** — Arithmetic Mean — AUDIT — select adapter or native — `0.3.0`
- [ ] **E0274** — Convex Regression — AUDIT — select adapter or native — `0.4.0`
- [ ] **E0275** — Isotonic Regression — AUDIT — select adapter or native — `0.4.0`
- [ ] **E0276** — Lepski Method — AUDIT — select adapter or native — `0.4.0`
- [ ] **E0277** — Local Polynomial Bandwidth Selection — AUDIT — select adapter or native — `0.4.0`
- [ ] **E0278** — Low-Rank Approximation — AUDIT — select adapter or native — `0.4.0`
- [ ] **E0279** — Median Ensemble — AUDIT — select adapter or native — `0.4.0`
- [ ] **E0280** — Optimal Singular Value Thresholding — AUDIT — select adapter or native — `0.4.0`
- [ ] **E0281** — PCA Reconstruction — AUDIT — select adapter or native — `0.4.0`
- [ ] **E0282** — Singular Value Shrinkage — AUDIT — select adapter or native — `0.4.0`
- [ ] **E0283** — Trimmed Mean — AUDIT — select adapter or native — `0.4.0`
- [ ] **E0284** — Truncated SVD — AUDIT — select adapter or native — `0.4.0`

## axilentra.probability (40)

- [ ] **C0014** — Alpha-Stable Distribution (additional density evaluation cost) — ADAPTER? `scipy` — `0.5.0`
- [ ] **C0048** — Bayesian Inference (sampling) — ADAPTER? `pymc` — `0.5.0`
- [ ] **C0049** — Bayesian Model Averaging — NATIVE? — no candidate identified — `0.5.0`
- [ ] **C0050** — Bayesian Model Averaging (M models, C model cost) — NATIVE? — no candidate identified — `0.5.0`
- [ ] **C0096** — Copula Functions (empirical copula) — ADAPTER? `copulae` — `0.5.0`
- [ ] **C0117** — Dempster–Shafer Theory (exact up to O(4^d) for dense mass functions) — NATIVE? — no candidate identified — `0.5.0`
- [ ] **C0170** — Empirical Copula — ADAPTER? `copulae` — `0.5.0`
- [ ] **C0230** — Generalized Error Distribution — ADAPTER? `arch` — `0.5.0`
- [ ] **C0234** — Generalized Hyperbolic — ADAPTER? `scipy` — `0.5.0`
- [ ] **C0258** — Hellinger Distance (histogram) — NATIVE? — no candidate identified — `0.5.0`
- [ ] **C0263** — Hierarchical Bayesian Models (MCMC) — ADAPTER? `pymc` — `0.5.0`
- [ ] **C0282** — Imprecise Probability Theory — NATIVE? — no candidate identified — `0.5.0`
- [ ] **C0295** — Johnson SU — ADAPTER? `scipy` — `0.5.0`
- [ ] **C0380** — MCMC — ADAPTER? `pymc` — `0.5.0`
- [ ] **C0401** — Moment-Based Ambiguity Sets — NATIVE? — no candidate identified — `0.6.0`
- [ ] **C0431** — Normal Inverse Gaussian — ADAPTER? `scipy` — `0.5.0`
- [ ] **C0455** — P-boxes — NATIVE? — no candidate identified — `0.6.0`
- [ ] **C0468** — Pearson System — NATIVE? — no candidate identified — `0.6.0`
- [ ] **C0485** — Polynomial Chaos Expansion (basis evaluation) — ADAPTER? `chaospy` — `0.5.0`
- [ ] **C0486** — Possibility Theory — NATIVE? — no candidate identified — `0.6.0`
- [ ] **C0489** — Power Law Distributions — NATIVE? — no candidate identified — `0.6.0`
- [ ] **C0491** — Probability Boxes — NATIVE? — no candidate identified — `0.6.0`
- [ ] **C0581** — Lévy Stable Distributions — ADAPTER? `scipy` — `0.5.0`
- [ ] **C0593** — Saddlepoint Approximation — NATIVE? — no candidate identified — `0.6.0`
- [ ] **C0594** — Saddlepoint Approximation (1D, O(I C) function evaluation cost) — NATIVE? — no candidate identified — `0.6.0`
- [ ] **C0616** — Skewed Student-t — ADAPTER? `arch` — `0.5.0`
- [ ] **C0648** — Student-t — ADAPTER? `arch` — `0.5.0`
- [ ] **C0650** — Superstatistics — NATIVE? — no candidate identified — `0.6.0`
- [ ] **C0668** — Tempered Stable Distribution (additional density evaluation cost) — NATIVE? — no candidate identified — `0.6.0`
- [ ] **C0701** — Tsallis Nonextensive Statistics — NATIVE? — no candidate identified — `0.6.0`
- [ ] **C0708** — Variance Gamma — NATIVE? — no candidate identified — `0.6.0`
- [ ] **C0710** — Variational Inference (I iterations, model cost) — ADAPTER? `pymc` — `0.5.0`
- [ ] **C0715** — Vine Copulas (fixed structure O(In d²)) — ADAPTER? `pyvinecopulib` — `0.5.0`
- [ ] **E0142** — Akaike Weights — AUDIT — select adapter or native — `0.5.0`
- [ ] **E0143** — Bates–Granger Combination — AUDIT — select adapter or native — `0.5.0`
- [ ] **E0144** — Interval Intersection — AUDIT — select adapter or native — `0.5.0`
- [ ] **E0145** — Inverse Error Weighting — AUDIT — select adapter or native — `0.5.0`
- [ ] **E0146** — Minimax Combination — AUDIT — select adapter or native — `0.6.0`
- [ ] **E0147** — Prediction Envelope — AUDIT — select adapter or native — `0.6.0`
- [ ] **E0148** — Robust Forecast Combination — AUDIT — select adapter or native — `0.6.0`

## axilentra.numerical (30)

- [ ] **C0216** — Fractional Calculus (discrete convolution) — ADAPTER? `differint` — `0.7.0`
- [ ] **C0382** — Mellin Transform (kwadratura O(nk)) — NATIVE? — no candidate identified — `0.7.0`
- [ ] **E0111** — Adams–Bashforth — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0112** — Affine Arithmetic — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0113** — Aitken Δ² — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0114** — Borel Resummation — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0115** — Borel–Padé — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0116** — Brezinski Theta Algorithm — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0117** — Bulirsch–Stoer — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0118** — Chebyshev Approximation — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0119** — Continued Fractions — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0120** — Euler Method — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0121** — Interval Arithmetic — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0122** — Legendre Approximation — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0123** — Levin Transformation — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0124** — Minimal Polynomial Extrapolation — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0125** — Neville Algorithm — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0126** — Predictor–Corrector Methods — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0127** — Reduced Rank Extrapolation — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0128** — Resurgent Analysis — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0129** — Richardson Extrapolation — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0130** — Romberg Extrapolation — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0131** — Runge–Kutta Methods — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0132** — Shanks Transformation — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0133** — Symplectic Integrators — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0134** — Taylor Models — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0135** — Transseries — AUDIT — select adapter or native — `0.8.0`
- [ ] **E0136** — Vector Extrapolation — AUDIT — select adapter or native — `0.9.0`
- [ ] **E0137** — Wynn Epsilon Algorithm — AUDIT — select adapter or native — `0.9.0`
- [ ] **E0138** — Wynn Rho Algorithm — AUDIT — select adapter or native — `0.9.0`

## axilentra.validation (64)

- [ ] **C0004** — Adaptive Conformal Prediction (window sorting) — ADAPTER? `mapie` — `0.10.0`
- [ ] **C0041** — Average Run Length (simulation O(Mn)) — NATIVE? — no candidate identified — `0.10.0`
- [ ] **C0043** — Backtesting — ADAPTER? `backtrader` — `0.10.0`
- [ ] **C0056** — BDS Test — ADAPTER? `statsmodels` — `0.10.0`
- [ ] **C0057** — Benjamini–Hochberg — ADAPTER? `statsmodels` — `0.10.0`
- [ ] **C0058** — Benjamini–Yekutieli — ADAPTER? `statsmodels` — `0.10.0`
- [ ] **C0059** — Berkowitz Test (fixed model) — NATIVE? — no candidate identified — `0.10.0`
- [ ] **C0067** — Bonferroni (O(n)) — ADAPTER? `statsmodels` — `0.10.0`
- [ ] **C0082** — Christoffersen Test — NATIVE? — no candidate identified — `0.10.0`
- [ ] **C0094** — Conformal Prediction — ADAPTER? `mapie` — `0.10.0`
- [ ] **C0119** — Diebold–Mariano Test (fixed lag) — NATIVE? — no candidate identified — `0.10.0`
- [ ] **C0146** — Dynamic Quantile Test — NATIVE? — no candidate identified — `0.10.0`
- [ ] **C0147** — Dynamic Quantile Test (fixed number of regressors) — NATIVE? — no candidate identified — `0.10.0`
- [ ] **C0153** — E-BH — NATIVE? — no candidate identified — `0.10.0`
- [ ] **C0156** — E-processes (constant betting cost) — NATIVE? — no candidate identified — `0.10.0`
- [ ] **C0171** — Empirical p-values — NATIVE? — no candidate identified — `0.10.0`
- [ ] **C0204** — Fisher and Brown (aggregation O(d), additional dependence estimation) — NATIVE? — no candidate identified — `0.10.0`
- [ ] **C0208** — Fissler–Ziegel Scoring — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0269** — Hinich Bispectrum Test (FFT + frequencies) — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0273** — Holm — ADAPTER? `statsmodels` — `0.10.0`
- [ ] **C0298** — Model Calibration — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0299** — Probabilistic Calibration (fixed model) — ADAPTER? `scikit-learn` — `0.10.0`
- [ ] **C0314** — Kupiec Test — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0333** — Ljung–Box (O(nk)) — ADAPTER? `statsmodels` — `0.10.0`
- [ ] **C0336** — LORD (O(n) przy rekurencji) — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0338** — Lo–MacKinlay Variance Ratio (O(n) per horizon) — ADAPTER? `arch` — `0.10.0`
- [ ] **C0352** — MAE — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0375** — Martingale Difference Tests (fixed moment) — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0394** — Model Confidence Set (bootstrap O(M C)) — ADAPTER? `arch` — `0.10.0`
- [ ] **C0480** — PIT (znana dystrybuanta) — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0586** — Runs Test — ADAPTER? `statsmodels` — `0.10.0`
- [ ] **C0595** — SAFFRON (implementation-dependent) — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0651** — Surrogate Data Analysis — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0652** — Surrogate Data Testing (O(M C)) — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0677** — Testy pokrycia — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0714** — Ville Inequality (inequality, not an algorithm) — NATIVE? — no candidate identified — `0.11.0`
- [ ] **C0740** — Wald–Wolfowitz — ADAPTER? `statsmodels` — `0.10.0`
- [ ] **C0741** — Walk-forward — ADAPTER? `scikit-learn` — `0.10.0`
- [ ] **E0333** — Bias — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0334** — Boundary Error — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0335** — Constraint Violation Rate — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0336** — CRPS — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0337** — Derivative Error — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0338** — Directional Accuracy — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0339** — Edge Preservation Index — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0340** — False Anomaly Rate — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0341** — Frequency Response Error — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0342** — Group Delay — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0343** — Interval Coverage — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0344** — Interval Width — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0345** — Jump Localization Error — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0346** — Log Score — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0347** — MASE — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0348** — Mass Conservation Error — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0349** — Peak Amplitude Error — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0350** — Peak Localization Error — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0351** — Phase Distortion — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0352** — Pinball Loss — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0353** — PSNR — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0354** — RMSE — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0355** — Roughness Penalty — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0356** — SNR — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0357** — Spectral Distortion — AUDIT — select adapter or native — `0.12.0`
- [ ] **E0358** — Structural Similarity (SSIM) — AUDIT — select adapter or native — `0.13.0`

## axilentra.signal (51)

- [ ] **C0011** — Allan Variance (single scale) — ADAPTER? `allantools` — `0.14.0`
- [ ] **C0012** — Allan Variance (multiple scales) — ADAPTER? `allantools` — `0.14.0`
- [ ] **C0024** — Multiscale Analysis — NATIVE? — no candidate identified — `0.14.0`
- [ ] **C0079** — CEEMDAN (additional factor M) — ADAPTER? `emd-signal` — `0.14.0`
- [ ] **C0112** — CWT — ADAPTER? `pywavelets` — `0.14.0`
- [ ] **C0139** — DWT — ADAPTER? `pywavelets` — `0.14.0`
- [ ] **C0159** — EEMD (additional factor M) — ADAPTER? `emd-signal` — `0.14.0`
- [ ] **C0168** — EMD — ADAPTER? `emd-signal` — `0.14.0`
- [ ] **C0615** — Singular Spectrum Analysis — ADAPTER? `pyts` — `0.14.0`
- [ ] **C0717** — VMD — ADAPTER? `vmdpy` — `0.14.0`
- [ ] **C0753** — Wavelet Scattering — ADAPTER? `kymatio` — `0.14.0`
- [ ] **C0754** — Wavelet Transform (DWT) — ADAPTER? `pywavelets` — `0.14.0`
- [ ] **E0151** — Adaptive Wavelet Thresholding — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0152** — Adaptive Wiener Filter — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0153** — Bessel Filter — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0154** — Butterworth 2D — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0155** — Butterworth Filter — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0156** — Chebyshev Type I — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0157** — Chebyshev Type II — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0158** — Compressed Sensing — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0159** — Contourlet Transform — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0160** — Curvelet Transform — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0161** — Elliptic Filter — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0162** — FFT Band-Pass — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0163** — FFT Low-Pass — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0164** — FIR Filter — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0165** — Fourier 2D — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0166** — Fractional Fourier Filtering — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0167** — IIR Filter — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0168** — Lanczos Filter — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0169** — LMS Filter — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0170** — MODWT — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0171** — Morphological Closing — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0172** — Morphological Opening — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0173** — Moving Average Cascade — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0174** — MSSA — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0175** — NLMS Filter — AUDIT — select adapter or native — `0.15.0`
- [ ] **E0176** — Notch Filter — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0177** — RLS Filter — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0178** — S-transform Filtering — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0179** — Shearlet Transform — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0180** — Sinc Filter — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0181** — Sparse Dictionary Denoising — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0182** — SWT — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0183** — Synchrosqueezing Transform — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0184** — Wavelet Hard Thresholding — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0185** — Wavelet Packet Decomposition — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0186** — Wavelet Soft Thresholding — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0187** — Wavelet Transform 2D — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0188** — Wiener Filter — AUDIT — select adapter or native — `0.16.0`
- [ ] **E0189** — Zero-Phase Filtering — AUDIT — select adapter or native — `0.16.0`

## axilentra.smoothing (89)

- [ ] **C0187** — EWMA — ADAPTER? `pandas` — `0.17.0`
- [ ] **C0199** — Filtr Kalmana — ADAPTER? `filterpy` — `0.17.0`
- [ ] **C0248** — Hampel Filter (fixed window) — ADAPTER? `hampel` — `0.17.0`
- [ ] **C0249** — Hampel Filter (variable window) — ADAPTER? `hampel` — `0.17.0`
- [ ] **C0463** — Particle Filters — ADAPTER? `filterpy` — `0.17.0`
- [ ] **C0661** — Switching Kalman Filter (per state) — NATIVE? — no candidate identified — `0.17.0`
- [ ] **E0190** — Adaptive Bandwidth KDE — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0191** — Adaptive Moving Average — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0192** — Adaptive Total Variation — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0193** — Anisotropic Diffusion — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0194** — Bayesian Smoothing — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0195** — Biharmonic Smoothing — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0196** — Bilateral Filter — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0197** — Boundary-Corrected KDE — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0198** — Box Blur — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0199** — Centered Moving Average — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0200** — DEMA — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0201** — EMA — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0202** — Fixed-Lag Smoother — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0203** — Fractional Diffusion — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0204** — Fractional Savitzky–Golay — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0205** — Fractional Total Variation — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0206** — FRAMA — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0207** — Fused LASSO — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0208** — Gaussian Blur 2D — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0209** — Gaussian Kernel Smoothing — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0210** — Gaussian Moving Average — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0211** — Gaussian Process Regression — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0212** — Geometric Moving Average — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0213** — Graph Heat Diffusion — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0214** — Guided Filter — AUDIT — select adapter or native — `0.18.0`
- [ ] **E0215** — Harmonic Moving Average — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0216** — Heat Equation Smoothing — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0217** — Heat Kernel Smoothing — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0218** — Higher-Order Trend Filtering — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0219** — Hodge Laplacian Filtering — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0220** — Hodrick–Prescott Filter — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0221** — Holt Smoothing — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0222** — Holt–Winters — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0223** — Huber Regularization — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0224** — Kaufman Adaptive Moving Average — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0225** — L1 Trend Filtering — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0226** — L2 Trend Filtering — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0227** — Laplacian Smoothing — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0228** — Local Polynomial Regression — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0229** — Local Quantile Regression — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0230** — LOESS — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0231** — LOWESS — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0232** — Markov Switching Smoothing — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0233** — Mass-Preserving Smoothing — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0234** — Maximum Entropy Reconstruction — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0235** — Mean Curvature Flow — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0236** — Median Filter 2D — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0237** — Morse–Smale Simplification — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0238** — Moving Least Squares — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0239** — Moving Median — AUDIT — select adapter or native — `0.19.0`
- [ ] **E0240** — Mumford–Shah Functional — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0241** — Nadaraya–Watson — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0242** — Non-Local Means — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0243** — Nonlinear Scale-Space — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0244** — Nonlocal Diffusion — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0245** — P-splines — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0246** — Particle Smoother — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0247** — Perona–Malik Diffusion — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0248** — Positive Spline Approximation — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0249** — Potts Model — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0250** — Ricci Flow Smoothing — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0251** — Robust LOESS — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0252** — RTS Smoother — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0253** — Savitzky–Golay — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0254** — Scale-Space Theory — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0255** — SMA — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0256** — Smoothing Splines — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0257** — TEMA — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0258** — Tikhonov Regularization — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0259** — TMA — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0260** — Topology-Preserving Smoothing — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0261** — Total Generalized Variation — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0262** — Total Variation 2D — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0263** — Total Variation Denoising — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0264** — Trimmed Moving Mean — AUDIT — select adapter or native — `0.20.0`
- [ ] **E0265** — TV Flow — AUDIT — select adapter or native — `0.21.0`
- [ ] **E0266** — Variable Index Dynamic Average — AUDIT — select adapter or native — `0.21.0`
- [ ] **E0267** — Variational Bayesian Smoothing — AUDIT — select adapter or native — `0.21.0`
- [ ] **E0268** — Wasserstein Gradient Flow — AUDIT — select adapter or native — `0.21.0`
- [ ] **E0269** — Whittaker Smoothing — AUDIT — select adapter or native — `0.21.0`
- [ ] **E0270** — Whittaker–Henderson — AUDIT — select adapter or native — `0.21.0`
- [ ] **E0271** — Winsorized Moving Mean — AUDIT — select adapter or native — `0.21.0`
- [ ] **E0272** — WMA — AUDIT — select adapter or native — `0.21.0`

## axilentra.interpolation (15)

- [ ] **C0628** — Spline Approximation (local splines O(n)) — NATIVE? — no candidate identified — `0.22.0`
- [ ] **E0091** — Akima Interpolation — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0092** — B-splines — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0093** — Bézier Curves — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0094** — Catmull–Rom Spline — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0095** — Cubic Spline — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0096** — Hermite Interpolation — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0097** — Linear Interpolation — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0098** — Natural Cubic Spline — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0099** — NURBS — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0100** — PCHIP — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0101** — Radial Basis Functions — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0102** — Schrödinger Bridge Interpolation — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0103** — Tensor Product Splines — AUDIT — select adapter or native — `0.22.0`
- [ ] **E0104** — Thin Plate Splines — AUDIT — select adapter or native — `0.22.0`

## axilentra.extrapolation (73)

- [ ] **E0008** — AAA Algorithm — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0009** — Analytic Continuation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0010** — Arbitrage-Free Extrapolation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0011** — Asymptotic Extrapolation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0012** — Barycentric Rational Approximation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0013** — Bayesian Dynamic Linear Models — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0014** — Bounded Extrapolation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0015** — Burg Method — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0016** — Characteristic Function Extrapolation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0017** — Chebyshev Extrapolation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0018** — Constant Extrapolation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0019** — Convexity-Preserving Extrapolation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0020** — Copula Extrapolation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0021** — Damped Holt — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0022** — EMD Extrapolation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0023** — ESPRIT — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0024** — ETS — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0025** — Exponential Extrapolation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0026** — Fisher–Rao Geodesics — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0027** — Fourier Continuation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0028** — Fourier Extrapolation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0029** — Fractional Taylor Expansion — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0030** — Functional Autoregression — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0031** — Functional PCA Forecasting — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0032** — Gaussian Process Extrapolation — AUDIT — select adapter or native — `0.23.0`
- [ ] **E0033** — Gompertz Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0034** — Hankel DMD — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0035** — Harmonic Regression — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0036** — Interval Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0037** — Kalman Prediction — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0038** — Laplace Transform Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0039** — Linear Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0040** — Linear Prediction — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0041** — Local Polynomial Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0042** — Log-Euclidean Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0043** — Logarithmic Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0044** — Logistic Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0045** — Markov Switching Forecast — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0046** — Mass-Conserving Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0047** — Matrix Pencil Method — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0048** — Maximum Entropy Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0049** — Mittag-Leffler Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0050** — Monotone Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0051** — MSSA Forecasting — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0052** — Multiresolution Forecasting — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0053** — MUSIC — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0054** — Nonnegative Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0055** — Padé Approximation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0056** — Piecewise Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0057** — Polynomial Extrapolation — AUDIT — select adapter or native — `0.24.0`
- [ ] **E0058** — Positive-Definite Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0059** — Power Law Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0060** — Probability-Preserving Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0061** — Prony Method — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0062** — Quadratic Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0063** — Quantile Function Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0064** — Rational Chebyshev Approximation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0065** — Rational Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0066** — Regularized Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0067** — Riemannian Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0068** — Robust Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0069** — Set-Membership Prediction — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0070** — Set-Valued Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0071** — Shape-Preserving Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0072** — SPD Manifold Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0073** — SSA Forecasting — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0074** — Stability-Constrained Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0075** — Taylor Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0076** — Theta Method — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0077** — Trigonometric Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0078** — VMD Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0079** — Wasserstein Geodesic Extrapolation — AUDIT — select adapter or native — `0.25.0`
- [ ] **E0080** — Wavelet-Based Extrapolation — AUDIT — select adapter or native — `0.25.0`

## axilentra.timeseries (30)

- [ ] **C0026** — AR — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0029** — ARFIMA (truncated memory) — NATIVE? — no candidate identified — `0.26.0`
- [ ] **C0030** — ARIMA — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0031** — ARMA — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0034** — Autocorrelation Decay (fixed lags) — NATIVE? — no candidate identified — `0.26.0`
- [ ] **C0035** — Autocorrelation Function (FFT) — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0037** — Autokorelacja — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0055** — Bayesian VAR — NATIVE? — no candidate identified — `0.26.0`
- [ ] **C0106** — Cross-Quantilogram (one pair and lag) — ADAPTER? `qqfrontier` — `0.26.0`
- [ ] **C0107** — Cross-Quantilogram Matrix (d² pairs: O(nd²) per quantile) — NATIVE? — no candidate identified — `0.26.0`
- [ ] **C0125** — Directional Change Analysis — NATIVE? — no candidate identified — `0.26.0`
- [ ] **C0150** — Dynamic Time Warping (equal lengths) — ADAPTER? `tslearn` — `0.26.0`
- [ ] **C0184** — Event Time — NATIVE? — no candidate identified — `0.26.0`
- [ ] **C0309** — Kointegracja Johansena — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0343** — MA — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0373** — Markov Switching — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0398** — State-Space Models — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0399** — Regime Modeling — NATIVE? — no candidate identified — `0.26.0`
- [ ] **C0426** — Nonlinear Autoregression — NATIVE? — no candidate identified — `0.26.0`
- [ ] **C0461** — Partial Autocorrelation (O(k²) po ACF) — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0490** — Price Change Time — NATIVE? — no candidate identified — `0.26.0`
- [ ] **C0504** — Quantilogram (single lag) — NATIVE? — no candidate identified — `0.27.0`
- [ ] **C0505** — Quantilogram (multiple lags O(nk)) — NATIVE? — no candidate identified — `0.27.0`
- [ ] **C0597** — SARIMA — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0634** — STAR — NATIVE? — no candidate identified — `0.27.0`
- [ ] **C0666** — TAR — NATIVE? — no candidate identified — `0.27.0`
- [ ] **C0676** — Granger Causality Test — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0690** — Trade Time — NATIVE? — no candidate identified — `0.27.0`
- [ ] **C0706** — VAR — ADAPTER? `statsmodels` — `0.26.0`
- [ ] **C0711** — VECM — ADAPTER? `statsmodels` — `0.26.0`

## axilentra.stochastic (85)

- [ ] **C0003** — Absorbing Markov Chains (propagation) — ADAPTER? `quantecon` — `0.28.0`
- [ ] **C0025** — Anomalous Diffusion (local approximation) — NATIVE? — no candidate identified — `0.28.0`
- [ ] **C0038** — Autoregressive Conditional Duration — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0039** — Autoregressive Conditional Duration (O(Inp)) — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0064** — Birth-Death Processes (simulation O(n)) — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0105** — Cross-Hawkes — ADAPTER? `tick` — `0.28.0`
- [ ] **C0189** — Excursion Theory (simulation) — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0201** — First Passage Theory (Monte Carlo) — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0202** — First Passage Time — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0203** — First Passage Time (observed path) — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0209** — Fokker–Planck Equation — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0215** — Fractional Brownian Motion (Cholesky: additional O(n³)) — ADAPTER? `fbm` — `0.28.0`
- [ ] **C0221** — Freidlin–Wentzell Theory (path optimization) — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0224** — Gambler’s Ruin (simulation) — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0237** — Geometric Brownian Motion — ADAPTER? `stochastic` — `0.28.0`
- [ ] **C0251** — Hawkes Contagion Models — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0252** — Hawkes Multi-Kernel — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0253** — Hawkes Networks — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0254** — Hawkes Processes — ADAPTER? `tick` — `0.28.0`
- [ ] **C0255** — Hawkes Residuals — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0256** — Hawkes Simulation (intensity cost) — ADAPTER? `tick` — `0.28.0`
- [ ] **C0260** — Hidden Markov Models (HMM) — ADAPTER? `hmmlearn` — `0.28.0`
- [ ] **C0262** — Hidden Semi-Markov Models (HSMM) — ADAPTER? `hsmmlearn` — `0.28.0`
- [ ] **C0277** — Hydrodynamic Limits (1D grid) — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0285** — Instanton Methods — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0286** — Interacting Particle Systems (C depends on the interaction) — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0290** — Inverse Statistics — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0291** — Inverse Statistics (naive O(n²)) — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0296** — Jump Diffusion — NATIVE? — no candidate identified — `0.29.0`
- [ ] **C0312** — Kramers–Moyal Expansion (histogram) — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0334** — Local Time Theory (discretization) — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0342** — Lévy First Passage (simulation) — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0354** — Malliavin Calculus — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0355** — Malliavin Calculus (Monte Carlo) — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0360** — Marked Hawkes Processes — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0361** — Marked Point Processes — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0370** — Markov Additive Processes — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0371** — Markov Chain (propagation) — ADAPTER? `quantecon` — `0.28.0`
- [ ] **C0372** — Markov Jump Processes (event-driven simulation) — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0376** — Martingale Methods — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0383** — Merton Jump Diffusion — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0417** — Multivariate Hawkes — ADAPTER? `tick` — `0.28.0`
- [ ] **C0418** — Multivariate Hawkes Processes — ADAPTER? `tick` — `0.28.0`
- [ ] **C0430** — Nonlinear Hawkes — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0435** — Occupation Time — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0453** — Ornstein–Uhlenbeck — ADAPTER? `stochastic` — `0.28.0`
- [ ] **C0456** — P-Variation (fixed partition) — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0465** — Path Signatures — ADAPTER? `iisignature` — `0.28.0`
- [ ] **C0482** — Point Process Likelihood — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0483** — Point Process Residual Analysis — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0484** — Point Process Theory — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0492** — Poisson Process — ADAPTER? `scipy` — `0.28.0`
- [ ] **C0493** — Lévy Processes — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0494** — Markov Processes — ADAPTER? `quantecon` — `0.28.0`
- [ ] **C0498** — Quadratic Variation — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0517** — Reaction–Diffusion Models — ADAPTER? `py-pde` — `0.28.0`
- [ ] **C0540** — Renewal Reward Processes — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0541** — Renewal Theory (empirical inter-arrival times) — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0577** — Rough Hawkes Processes — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0578** — Rough Path Theory — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0579** — Rough Paths — NATIVE? — no candidate identified — `0.30.0`
- [ ] **C0584** — Brownian Motion — ADAPTER? `stochastic` — `0.28.0`
- [ ] **C0589** — Diffusion Equations — ADAPTER? `py-pde` — `0.28.0`
- [ ] **C0590** — Langevin Equation — NATIVE? — no candidate identified — `0.31.0`
- [ ] **C0591** — Navier–Stokes Equation (local explicit scheme, b = number of cells) — NATIVE? — no candidate identified — `0.31.0`
- [ ] **C0603** — SDE — ADAPTER? `sdeint` — `0.28.0`
- [ ] **C0621** — SPDE (1D local scheme) — NATIVE? — no candidate identified — `0.31.0`
- [ ] **C0635** — State Dependent Hawkes Processes — NATIVE? — no candidate identified — `0.31.0`
- [ ] **C0636** — State-Dependent Hawkes — NATIVE? — no candidate identified — `0.31.0`
- [ ] **C0673** — Queueing Theory (event-driven simulation O(n log d)) — NATIVE? — no candidate identified — `0.31.0`
- [ ] **C0679** — Time Changed Brownian Motion — NATIVE? — no candidate identified — `0.31.0`
- [ ] **C0680** — Time Rescaling — NATIVE? — no candidate identified — `0.31.0`
- [ ] **C0681** — Time Rescaling Theorem (exponential model) — NATIVE? — no candidate identified — `0.31.0`
- [ ] **E0285** — Adaptive Kalman Filter — AUDIT — select adapter or native — `0.28.0`
- [ ] **E0286** — Advection Equation — AUDIT — select adapter or native — `0.28.0`
- [ ] **E0287** — Advection–Diffusion — AUDIT — select adapter or native — `0.28.0`
- [ ] **E0288** — Alpha–Beta Filter — AUDIT — select adapter or native — `0.28.0`
- [ ] **E0289** — Alpha–Beta–Gamma Filter — AUDIT — select adapter or native — `0.28.0`
- [ ] **E0290** — Differential Inclusions — AUDIT — select adapter or native — `0.29.0`
- [ ] **E0291** — Ensemble Kalman Filter — AUDIT — select adapter or native — `0.29.0`
- [ ] **E0292** — Extended Kalman Filter — AUDIT — select adapter or native — `0.29.0`
- [ ] **E0293** — Kalman–Bucy Filter — AUDIT — select adapter or native — `0.29.0`
- [ ] **E0294** — Kolmogorov Forward Equation — AUDIT — select adapter or native — `0.29.0`
- [ ] **E0295** — Particle Prediction — AUDIT — select adapter or native — `0.30.0`
- [ ] **E0296** — Unscented Kalman Filter — AUDIT — select adapter or native — `0.31.0`

## axilentra.spectral (18)

- [ ] **C0021** — Spectral Analysis — ADAPTER? `scipy` — `0.32.0`
- [ ] **C0065** — Bispectrum (O(n²) na blok) — ADAPTER? `stingray` — `0.32.0`
- [ ] **C0098** — Copula Spectral Density — NATIVE? — no candidate identified — `0.32.0`
- [ ] **C0196** — FFT — ADAPTER? `scipy` — `0.32.0`
- [ ] **C0217** — Fractional Fourier Transform (fast variant) — NATIVE? — no candidate identified — `0.32.0`
- [ ] **C0266** — Higher-Order Spectral Analysis (order-dependent) — NATIVE? — no candidate identified — `0.32.0`
- [ ] **C0267** — Hilbert–Huang Transform (FFT adds O(kn log n)) — NATIVE? — no candidate identified — `0.32.0`
- [ ] **C0471** — Periodogram — ADAPTER? `scipy` — `0.32.0`
- [ ] **C0499** — Quantile Coherence — ADAPTER? `qqfrontier` — `0.32.0`
- [ ] **C0500** — Quantile Cross-Spectrum — NATIVE? — no candidate identified — `0.32.0`
- [ ] **C0501** — Quantile Periodogram — NATIVE? — no candidate identified — `0.32.0`
- [ ] **C0503** — Quantile Spectral Analysis (per quantile) — NATIVE? — no candidate identified — `0.32.0`
- [ ] **C0592** — S-transform — NATIVE? — no candidate identified — `0.32.0`
- [ ] **C0637** — STFT — ADAPTER? `scipy` — `0.32.0`
- [ ] **C0694** — Transformata Fouriera — ADAPTER? `scipy` — `0.32.0`
- [ ] **C0695** — Transformata Hilberta — ADAPTER? `scipy` — `0.32.0`
- [ ] **C0699** — Trispectrum (O(n³) na blok) — NATIVE? — no candidate identified — `0.32.0`
- [ ] **C0749** — Wavelet Coherence — ADAPTER? `pycwt` — `0.32.0`

## axilentra.fractals (21)

- [ ] **C0032** — Asymmetric MF-DFA — NATIVE? — no candidate identified — `0.33.0`
- [ ] **C0033** — Asymmetric Multifractality — NATIVE? — no candidate identified — `0.33.0`
- [ ] **C0099** — Correlation Dimension — ADAPTER? `nolds` — `0.33.0`
- [ ] **C0218** — Fraktale — NATIVE? — no candidate identified — `0.33.0`
- [ ] **C0233** — Generalized Hurst Exponent — ADAPTER? `fathon` — `0.33.0`
- [ ] **C0236** — Geometria fraktalna — NATIVE? — no candidate identified — `0.33.0`
- [ ] **C0276** — Hurst Exponent — ADAPTER? `hurst` — `0.33.0`
- [ ] **C0374** — Markov Switching Multifractal (aproksymacja) — NATIVE? — no candidate identified — `0.33.0`
- [ ] **C0384** — MF-DCCA — ADAPTER? `fathon` — `0.33.0`
- [ ] **C0385** — MF-DFA — ADAPTER? `fathon` — `0.33.0`
- [ ] **C0386** — MFDCCA — ADAPTER? `fathon` — `0.33.0`
- [ ] **C0387** — MFDFA — ADAPTER? `fathon` — `0.33.0`
- [ ] **C0407** — Multifractal Cascades (dense model) — NATIVE? — no candidate identified — `0.33.0`
- [ ] **C0408** — Multifractal Cross-Correlation — NATIVE? — no candidate identified — `0.33.0`
- [ ] **C0409** — Multifractal Random Walk (naive covariance, additional O(n³)) — NATIVE? — no candidate identified — `0.33.0`
- [ ] **C0410** — Multifractal Spectrum — ADAPTER? `fathon` — `0.33.0`
- [ ] **C0411** — Multifractal Spectrum Shifts — NATIVE? — no candidate identified — `0.33.0`
- [ ] **C0647** — Structure Functions — NATIVE? — no candidate identified — `0.33.0`
- [ ] **C0751** — Wavelet Leaders — NATIVE? — no candidate identified — `0.33.0`
- [ ] **C0752** — Wavelet Leaders (fixed number of filters per scale) — NATIVE? — no candidate identified — `0.33.0`
- [ ] **C0759** — WTMM — NATIVE? — no candidate identified — `0.33.0`

## axilentra.rmt (17)

- [ ] **C0161** — Effective Rank — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0163** — Eigenvalue Cleaning — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0164** — Eigenvector Dynamics — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0219** — Free Convolution — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0220** — Free Probability (numerical convolution depends on the method) — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0289** — Inverse Participation Ratio (single vector) — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0310** — Eigenvalue Concentration — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0350** — Random Matrices (RMT) — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0358** — Marchenko–Pastur (spectral analysis) — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0428** — Non-Hermitian RMT — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0443** — Operator-Valued Free Probability — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0512** — R-transform — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0514** — Random Matrix Spectral Outliers — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0576** — Rotationally Invariant Estimator — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0622** — Matrix Spectral Analysis — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0623** — Spectral Entropy (matrix) — NATIVE? — no candidate identified — `0.34.0`
- [ ] **C0689** — Tracy–Widom (spectral test) — ADAPTER? `tracywidom` — `0.34.0`

## axilentra.information (24)

- [ ] **C0091** — Conditional Mutual Information (histogram) — ADAPTER? `dit` — `0.35.0`
- [ ] **C0124** — Directed Information (truncated memory) — NATIVE? — no candidate identified — `0.35.0`
- [ ] **C0176** — Entropia Rényiego — ADAPTER? `dit` — `0.35.0`
- [ ] **C0177** — Entropia Shannona — ADAPTER? `scipy` — `0.35.0`
- [ ] **C0178** — Entropia Tsallisa — ADAPTER? `dit` — `0.35.0`
- [ ] **C0205** — Fisher Information (O(nd²)) — NATIVE? — no candidate identified — `0.35.0`
- [ ] **C0206** — Fisher Information Matrix (O(nd²)) — NATIVE? — no candidate identified — `0.35.0`
- [ ] **C0283** — Information Bottleneck (iteracyjna optymalizacja) — ADAPTER? `dit` — `0.35.0`
- [ ] **C0294** — Jensen–Shannon Divergence — ADAPTER? `scipy` — `0.35.0`
- [ ] **C0306** — KL Divergence — ADAPTER? `scipy` — `0.35.0`
- [ ] **C0379** — Maximum Mean Discrepancy (MMD) — NATIVE? — no candidate identified — `0.35.0`
- [ ] **C0415** — Multiscale Entropy (sum of per-scale costs) — NATIVE? — no candidate identified — `0.35.0`
- [ ] **C0419** — Mutual Information (histogram) — ADAPTER? `pyinform` — `0.35.0`
- [ ] **C0433** — O-information (entropy estimation) — NATIVE? — no candidate identified — `0.35.0`
- [ ] **C0452** — Ordinal Pattern Analysis — ADAPTER? `ordpy` — `0.35.0`
- [ ] **C0462** — Partial Information Decomposition (definition-dependent) — ADAPTER? `dit` — `0.35.0`
- [ ] **C0472** — Permutation Entropy — ADAPTER? `antropy` — `0.35.0`
- [ ] **C0539** — Relative Entropy — ADAPTER? `scipy` — `0.35.0`
- [ ] **C0588** — Rényi Divergence — NATIVE? — no candidate identified — `0.35.0`
- [ ] **C0596** — Sample Entropy — ADAPTER? `antropy` — `0.35.0`
- [ ] **C0624** — Spectral Entropy (of a signal) — ADAPTER? `antropy` — `0.35.0`
- [ ] **C0692** — Transfer Entropy (histogram, fixed lag) — ADAPTER? `pyinform` — `0.35.0`
- [ ] **C0693** — Transfer Entropy Matrix (d² pairs, fixed lag: O(nd²)) — NATIVE? — no candidate identified — `0.35.0`
- [ ] **C0765** — Kolmogorov Complexity — NATIVE? — no candidate identified — `0.35.0`

## axilentra.dynamics (39)

- [ ] **C0017** — Chaos Analysis — NATIVE? — no candidate identified — `0.36.0`
- [ ] **C0019** — Nonlinear Analysis — NATIVE? — no candidate identified — `0.36.0`
- [ ] **C0063** — Bifurcation Analysis (kontynuacja numeryczna) — NATIVE? — no candidate identified — `0.36.0`
- [ ] **C0076** — Catastrophe Theory (numeryczna eksploracja) — NATIVE? — no candidate identified — `0.36.0`
- [ ] **C0095** — Convergent Cross Mapping (naive nearest-neighbor search) — ADAPTER? `pyedm` — `0.36.0`
- [ ] **C0103** — Critical Slowing Down — NATIVE? — no candidate identified — `0.36.0`
- [ ] **C0104** — Critical Slowing Down (O(n) for a fixed window) — NATIVE? — no candidate identified — `0.36.0`
- [ ] **C0142** — Dynamic Mode Decomposition (DMD) — ADAPTER? `pydmd` — `0.36.0`
- [ ] **C0152** — Strange Attractors (neighbor analysis) — NATIVE? — no candidate identified — `0.36.0`
- [ ] **C0158** — EDMD — ADAPTER? `pydmd` — `0.36.0`
- [ ] **C0293** — Ising Models (Monte Carlo) — NATIVE? — no candidate identified — `0.37.0`
- [ ] **C0304** — Kernel DMD (full matrix) — ADAPTER? `pydmd` — `0.36.0`
- [ ] **C0340** — Lppl – Log-Periodic Power Law (O(In) for a fixed model) — ADAPTER? `lppls` — `0.36.0`
- [ ] **C0403** — Mori–Zwanzig Formalism (truncated memory) — NATIVE? — no candidate identified — `0.37.0`
- [ ] **C0414** — Multiresolution DMD (per window) — ADAPTER? `pydmd` — `0.36.0`
- [ ] **C0442** — Operator Koopmana (EDMD) — ADAPTER? `pykoopman` — `0.36.0`
- [ ] **C0488** — Potts Models (Monte Carlo) — NATIVE? — no candidate identified — `0.37.0`
- [ ] **C0530** — Reconstruction Phase Space (dystanse) — NATIVE? — no candidate identified — `0.37.0`
- [ ] **C0531** — Recurrence Analysis — ADAPTER? `pyrqa` — `0.36.0`
- [ ] **C0532** — Recurrence Plot — ADAPTER? `pyts` — `0.36.0`
- [ ] **C0533** — Recurrence Quantification Analysis — ADAPTER? `pyrqa` — `0.36.0`
- [ ] **C0542** — Renormalization Group — NATIVE? — no candidate identified — `0.37.0`
- [ ] **C0583** — RQA — ADAPTER? `pyrqa` — `0.36.0`
- [ ] **C0604** — Self-Organized Criticality — NATIVE? — no candidate identified — `0.37.0`
- [ ] **C0614** — SINDy (sparse regression, solver-dependent) — ADAPTER? `pysindy` — `0.36.0`
- [ ] **C0639** — Stochastic Koopman Operator (EDMD) — ADAPTER? `pykoopman` — `0.36.0`
- [ ] **C0642** — Stochastic Resonance — NATIVE? — no candidate identified — `0.37.0`
- [ ] **C0643** — Stochastic Thermodynamics (path histogram) — NATIVE? — no candidate identified — `0.37.0`
- [ ] **C0665** — Takens (rekonstrukcja i dystanse) — NATIVE? — no candidate identified — `0.37.0`
- [ ] **C0674** — Phase Transition Theory — NATIVE? — no candidate identified — `0.37.0`
- [ ] **C0675** — Teoria turbulencji — NATIVE? — no candidate identified — `0.37.0`
- [ ] **C0760** — Lyapunov Exponents (neighbor method) — ADAPTER? `nolds` — `0.36.0`
- [ ] **E0001** — Carleman Linearization — AUDIT — select adapter or native — `0.36.0`
- [ ] **E0002** — Farmer–Sidorowich Prediction — AUDIT — select adapter or native — `0.36.0`
- [ ] **E0003** — Fractional Differential Equations — AUDIT — select adapter or native — `0.36.0`
- [ ] **E0004** — Galerkin Projection — AUDIT — select adapter or native — `0.36.0`
- [ ] **E0005** — Local Analog Forecasting — AUDIT — select adapter or native — `0.37.0`
- [ ] **E0006** — Proper Orthogonal Decomposition — AUDIT — select adapter or native — `0.37.0`
- [ ] **E0007** — Volterra Equations — AUDIT — select adapter or native — `0.37.0`

## axilentra.geometry (14)

- [ ] **C0122** — Diffusion Maps (kernel construction — NATIVE? — no candidate identified — `0.38.0`
- [ ] **C0207** — Fisher–Rao Distance (for SPD: O(d³)) — NATIVE? — no candidate identified — `0.38.0`
- [ ] **C0222** — Fréchet Distance (discrete) — NATIVE? — no candidate identified — `0.38.0`
- [ ] **C0284** — Information Geometry (SPD, O(d³)) — ADAPTER? `geomstats` — `0.38.0`
- [ ] **C0356** — Manifold Learning (distance-based methods) — ADAPTER? `scikit-learn` — `0.38.0`
- [ ] **C0429** — Noncommutative Geometry (no single algorithm) — NATIVE? — no candidate identified — `0.38.0`
- [ ] **C0438** — Ollivier–Ricci Curvature — ADAPTER? `graphriccicurvature` — `0.38.0`
- [ ] **C0439** — Ollivier–Ricci Flow (per step) — ADAPTER? `graphriccicurvature` — `0.38.0`
- [ ] **C0548** — Ricci Curvature (Forman: O(E) or higher — NATIVE? — no candidate identified — `0.38.0`
- [ ] **C0700** — Tropical Geometry (problem-dependent) — NATIVE? — no candidate identified — `0.38.0`
- [ ] **E0087** — Bures–Wasserstein Geometry — AUDIT — select adapter or native — `0.38.0`
- [ ] **E0088** — Ellipsoidal Calculus — AUDIT — select adapter or native — `0.38.0`
- [ ] **E0089** — Manifold Smoothing — AUDIT — select adapter or native — `0.38.0`
- [ ] **E0090** — Riemannian Mean — AUDIT — select adapter or native — `0.38.0`

## axilentra.transport (9)

- [ ] **C0144** — Dynamic Optimal Transport (per step) — NATIVE? — no candidate identified — `0.39.0`
- [ ] **C0244** — Gromov–Wasserstein — ADAPTER? `pot` — `0.39.0`
- [ ] **C0445** — Optimal Transport — ADAPTER? `pot` — `0.39.0`
- [ ] **C0602** — Schrödinger Bridges (discrete, per step) — NATIVE? — no candidate identified — `0.39.0`
- [ ] **C0617** — Sliced Wasserstein — ADAPTER? `pot` — `0.39.0`
- [ ] **C0703** — Unbalanced Optimal Transport — ADAPTER? `pot` — `0.39.0`
- [ ] **C0742** — Wasserstein Barycenters (per distribution) — ADAPTER? `pot` — `0.39.0`
- [ ] **C0743** — Wasserstein Distance (general approximate) — ADAPTER? `pot` — `0.39.0`
- [ ] **C0747** — Wasserstein Velocity — NATIVE? — no candidate identified — `0.39.0`

## axilentra.topology (18)

- [ ] **C0022** — Spectral-Topological Analysis — NATIVE? — no candidate identified — `0.40.0`
- [ ] **C0061** — Betti Numbers (redukcja) — ADAPTER? `gudhi` — `0.40.0`
- [ ] **C0071** — Bottleneck Distance — ADAPTER? `gudhi` — `0.40.0`
- [ ] **C0149** — Dynamic TDA (per filtration) — NATIVE? — no candidate identified — `0.40.0`
- [ ] **C0271** — Hodge Decomposition (dense, O(S³)) — NATIVE? — no candidate identified — `0.40.0`
- [ ] **C0272** — Hodge Theory (dense, O(S³)) — NATIVE? — no candidate identified — `0.40.0`
- [ ] **C0357** — Mapper Algorithm (clustering-dependent) — ADAPTER? `kmapper` — `0.40.0`
- [ ] **C0404** — Morse Theory (representation-dependent) — NATIVE? — no candidate identified — `0.40.0`
- [ ] **C0473** — Persistence Diagrams — ADAPTER? `gudhi` — `0.40.0`
- [ ] **C0474** — Persistent Entropy (O(S) after reduction) — ADAPTER? `giotto-tda` — `0.40.0`
- [ ] **C0475** — Persistent Homology — ADAPTER? `gudhi` — `0.40.0`
- [ ] **C0476** — Persistent Laplacians (O(S³) per filtration) — NATIVE? — no candidate identified — `0.40.0`
- [ ] **C0608** — Sheaf Theory (complex-dependent) — NATIVE? — no candidate identified — `0.40.0`
- [ ] **C0685** — Topological Change Detection (per filtration) — NATIVE? — no candidate identified — `0.40.0`
- [ ] **C0686** — Topological Data Analysis (TDA) — NATIVE? — no candidate identified — `0.40.0`
- [ ] **C0713** — Vietoris–Rips Complex — ADAPTER? `gudhi` — `0.40.0`
- [ ] **C0744** — Wasserstein Distance for Persistence Diagrams — ADAPTER? `gudhi` — `0.40.0`
- [ ] **C0764** — Zigzag Persistent Homology (algorithm-dependent variant) — ADAPTER? `dionysus` — `0.40.0`

## axilentra.networks (25)

- [ ] **C0051** — Bayesian Networks (structure learning, potentially more difficult) — ADAPTER? `pgmpy` — `0.41.0`
- [ ] **C0062** — betweenness O(dE)) — NATIVE? — no candidate identified — `0.41.0`
- [ ] **C0080** — Centrality Measures (PageRank — NATIVE? — no candidate identified — `0.41.0`
- [ ] **C0085** — Community Detection (heurystyczna) — ADAPTER? `networkx` — `0.41.0`
- [ ] **C0140** — Dynamic Bayesian Networks (uczenie struktury) — NATIVE? — no candidate identified — `0.41.0`
- [ ] **C0143** — Dynamic Networks (na snapshot) — NATIVE? — no candidate identified — `0.41.0`
- [ ] **C0242** — Graph Signal Processing (full spectrum) — ADAPTER? `pygsp` — `0.41.0`
- [ ] **C0265** — Higher-Order Networks — ADAPTER? `xgi` — `0.41.0`
- [ ] **C0274** — Horizontal Visibility Graph (O(n) stosem) — ADAPTER? `ts2vg` — `0.41.0`
- [ ] **C0278** — Hypergraph Theory (E = number of incidences) — ADAPTER? `xgi` — `0.41.0`
- [ ] **C0392** — Minimum Spanning Tree (MST) — ADAPTER? `networkx` — `0.41.0`
- [ ] **C0412** — Multilayer Networks (per iteration) — NATIVE? — no candidate identified — `0.41.0`
- [ ] **C0457** — PageRank — ADAPTER? `networkx` — `0.41.0`
- [ ] **C0470** — Percolation Theory (union-find: O(E α(d))) — NATIVE? — no candidate identified — `0.41.0`
- [ ] **C0481** — PMFG — NATIVE? — no candidate identified — `0.41.0`
- [ ] **C0549** — Ricci Volume Networks — NATIVE? — no candidate identified — `0.41.0`
- [ ] **C0625** — Spectral Graph Theory — NATIVE? — no candidate identified — `0.41.0`
- [ ] **C0684** — TMFG (naive) — NATIVE? — no candidate identified — `0.41.0`
- [ ] **C0716** — Visibility Graph (naive) — ADAPTER? `ts2vg` — `0.41.0`
- [ ] **E0105** — Diffusion Wavelets — AUDIT — select adapter or native — `0.41.0`
- [ ] **E0106** — Graph Fourier Filtering — AUDIT — select adapter or native — `0.41.0`
- [ ] **E0107** — Graph Laplacian Regularization — AUDIT — select adapter or native — `0.41.0`
- [ ] **E0108** — Graph Wavelet Denoising — AUDIT — select adapter or native — `0.41.0`
- [ ] **E0109** — Graph Wavelets — AUDIT — select adapter or native — `0.41.0`
- [ ] **E0110** — Spectral Graph Sparsification — AUDIT — select adapter or native — `0.41.0`

## axilentra.tensors (9)

- [ ] **C0116** — Dekompozycja tensorowa — ADAPTER? `tensorly` — `0.42.0`
- [ ] **C0671** — Tensor Decomposition — ADAPTER? `tensorly` — `0.42.0`
- [ ] **C0672** — Tensor Networks (example CP compression — NATIVE? — no candidate identified — `0.42.0`
- [ ] **E0327** — CP Decomposition — AUDIT — select adapter or native — `0.42.0`
- [ ] **E0328** — Higher-Order SVD — AUDIT — select adapter or native — `0.42.0`
- [ ] **E0329** — Tensor Extrapolation — AUDIT — select adapter or native — `0.42.0`
- [ ] **E0330** — Tensor Smoothing — AUDIT — select adapter or native — `0.42.0`
- [ ] **E0331** — Tensor Train — AUDIT — select adapter or native — `0.42.0`
- [ ] **E0332** — Tucker Decomposition — AUDIT — select adapter or native — `0.42.0`

## axilentra.optimization (21)

- [ ] **C0010** — Algorytmy genetyczne — ADAPTER? `deap` — `0.43.0`
- [ ] **C0054** — Bayesian Optimization (GP: additional O(I³)) — ADAPTER? `optuna` — `0.43.0`
- [ ] **C0121** — Differential Evolution — ADAPTER? `scipy` — `0.43.0`
- [ ] **C0145** — Dynamic Programming (O(kE) na grafie) — NATIVE? — no candidate identified — `0.43.0`
- [ ] **C0247** — Hamilton–Jacobi–Bellman (dense solver) — NATIVE? — no candidate identified — `0.43.0`
- [ ] **C0381** — Mean Field Games (approximate simulation) — NATIVE? — no candidate identified — `0.43.0`
- [ ] **C0396** — Model Predictive Control — ADAPTER? `do-mpc` — `0.43.0`
- [ ] **C0444** — Optimal Control Theory (discretization) — NATIVE? — no candidate identified — `0.43.0`
- [ ] **C0446** — Optymalizacja stochastyczna — NATIVE? — no candidate identified — `0.43.0`
- [ ] **C0447** — Convex Optimization — ADAPTER? `cvxpy` — `0.43.0`
- [ ] **C0464** — Particle Swarm Optimization — ADAPTER? `pyswarms` — `0.43.0`
- [ ] **C0495** — Programowanie kwadratowe — ADAPTER? `cvxpy` — `0.43.0`
- [ ] **C0496** — Programowanie liniowe — ADAPTER? `scipy` — `0.43.0`
- [ ] **C0572** — Robust Optimization — ADAPTER? `cvxpy` — `0.43.0`
- [ ] **C0606** — Sensitivity Analysis — ADAPTER? `salib` — `0.43.0`
- [ ] **C0618** — Sobol Sensitivity Analysis — ADAPTER? `salib` — `0.43.0`
- [ ] **C0638** — Stochastic Control — NATIVE? — no candidate identified — `0.43.0`
- [ ] **C0745** — Wasserstein Distributionally Robust Optimization — NATIVE? — no candidate identified — `0.43.0`
- [ ] **E0139** — Nonnegative Least Squares — AUDIT — select adapter or native — `0.43.0`
- [ ] **E0140** — Nuclear Norm Minimization — AUDIT — select adapter or native — `0.43.0`
- [ ] **E0141** — Proximal Splitting Methods — AUDIT — select adapter or native — `0.43.0`

## axilentra.extremes (17)

- [ ] **C0090** — Conditional Extremes (fixed dimension) — NATIVE? — no candidate identified — `0.44.0`
- [ ] **C0129** — Distributionally Robust EVT — NATIVE? — no candidate identified — `0.44.0`
- [ ] **C0186** — EVT — ADAPTER? `pyextremes` — `0.44.0`
- [ ] **C0192** — Extremal Index (sorting/thresholding) — NATIVE? — no candidate identified — `0.44.0`
- [ ] **C0193** — Extreme Value Copulas (fixed model) — NATIVE? — no candidate identified — `0.44.0`
- [ ] **C0194** — Extreme Value Mixture Models — NATIVE? — no candidate identified — `0.44.0`
- [ ] **C0232** — Generalized Extreme Value — ADAPTER? `scipy` — `0.44.0`
- [ ] **C0235** — Generalized Pareto Distribution — ADAPTER? `scipy` — `0.44.0`
- [ ] **C0261** — Hidden Regular Variation (fixed dimension) — NATIVE? — no candidate identified — `0.44.0`
- [ ] **C0268** — Hill Estimator — NATIVE? — no candidate identified — `0.44.0`
- [ ] **C0317** — Large Deviation Theory (numeryczna optymalizacja) — NATIVE? — no candidate identified — `0.44.0`
- [ ] **C0416** — Multivariate EVT (model-dependent; no universal O) — NATIVE? — no candidate identified — `0.44.0`
- [ ] **C0479** — Pickands Estimator — NATIVE? — no candidate identified — `0.44.0`
- [ ] **C0487** — POT — ADAPTER? `pot` — `0.44.0`
- [ ] **C0537** — Regular Variation Theory (tail estimation) — NATIVE? — no candidate identified — `0.44.0`
- [ ] **C0663** — Tail Dependence (empirical ranks) — NATIVE? — no candidate identified — `0.44.0`
- [ ] **C0664** — Tail Dependence Matrix (d² par) — NATIVE? — no candidate identified — `0.44.0`

## axilentra.survival (9)

- [ ] **C0006** — AFT — ADAPTER? `lifelines` — `0.45.0`
- [ ] **C0086** — Competing Risks (Aalen–Johansen) — ADAPTER? `lifelines` — `0.45.0`
- [ ] **C0101** — Cox Model (after sorting, fixed number of regressors) — ADAPTER? `lifelines` — `0.45.0`
- [ ] **C0300** — Kaplan–Meier — ADAPTER? `lifelines` — `0.45.0`
- [ ] **C0653** — Survival Analysis (Cox) — ADAPTER? `lifelines` — `0.45.0`
- [ ] **C0654** — Survival Analysis (Kaplan–Meier) — ADAPTER? `lifelines` — `0.45.0`
- [ ] **C0655** — Survival Mixture Models — NATIVE? — no candidate identified — `0.45.0`
- [ ] **C0656** — Survival Random Forest — ADAPTER? `scikit-survival` — `0.45.0`
- [ ] **C0755** — Weibull AFT — ADAPTER? `lifelines` — `0.45.0`

## axilentra.anomalies (34)

- [ ] **C0042** — Aït-Sahalia–Jacod Test (fixed scales) — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0044** — Bai–Perron (O(k n²) for k changes and O(1) segment cost) — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0047** — Bayesian Change Point Detection — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0052** — Bayesian Online Change Point — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0053** — Bayesian Online Change Point Detection (full history) — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0060** — Berk–Jones Statistics — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0081** — Chauvenet Criterion (O(n)) — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0083** — Co-Jump Tests (O(nd²) for pairs) — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0084** — Combinatorial Scan Statistics (heuristic; exact method is exponential) — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0110** — CUSUM — ADAPTER? `mlfinpy` — `0.46.0`
- [ ] **C0154** — E-detectors — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0155** — E-detectors (recursive variant) — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0231** — Generalized ESD (O(kn)) — ADAPTER? `outliers` — `0.46.0`
- [ ] **C0239** — GLR (all change points, online scan O(n)) — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0246** — Grubbs Test (O(n)) — ADAPTER? `pyastronomy` — `0.46.0`
- [ ] **C0264** — Higher Criticism — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0320** — Lee–Mykland Jump Test (fixed window) — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0353** — Mahalanobis Distance (O(nd²+d³) fit, O(d²) punkt) — ADAPTER? `scipy` — `0.46.0`
- [ ] **C0377** — Matrix Profile (STOMP) — ADAPTER? `stumpy` — `0.46.0`
- [ ] **C0400** — Modified Z-score — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0405** — MOSUM (fixed window O(n)) — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0458** — Page–Hinkley — ADAPTER? `river` — `0.46.0`
- [ ] **C0469** — PELT (worst case) — ADAPTER? `ruptures` — `0.46.0`
- [ ] **C0477** — Pettitt Test (rangowy) — NATIVE? — no candidate identified — `0.46.0`
- [ ] **C0551** — Ripley’s K-function — ADAPTER? `pointpats` — `0.46.0`
- [ ] **C0598** — Scan Likelihood Ratio (all intervals) — NATIVE? — no candidate identified — `0.47.0`
- [ ] **C0599** — Scan Statistics — NATIVE? — no candidate identified — `0.47.0`
- [ ] **C0600** — Scan Statistics (all intervals using prefix sums) — NATIVE? — no candidate identified — `0.47.0`
- [ ] **C0609** — Shiryaev–Roberts (fixed model) — NATIVE? — no candidate identified — `0.47.0`
- [ ] **C0619** — Spatial Scan Statistics — NATIVE? — no candidate identified — `0.47.0`
- [ ] **C0620** — Spatial Scan Statistics (boundary pairs, cost depends on the region) — NATIVE? — no candidate identified — `0.47.0`
- [ ] **C0739** — Wald SPRT — NATIVE? — no candidate identified — `0.47.0`
- [ ] **C0746** — Wasserstein Regime Change Index — NATIVE? — no candidate identified — `0.47.0`
- [ ] **C0750** — Wavelet Jump Detection (upper bound) — NATIVE? — no candidate identified — `0.47.0`

## axilentra.causal (7)

- [ ] **C0078** — Causal Discovery — NATIVE? — no candidate identified — `0.48.0`
- [ ] **C0151** — DYNOTEARS — NATIVE? — no candidate identified — `0.48.0`
- [ ] **C0288** — Invariant Causal Prediction — NATIVE? — no candidate identified — `0.48.0`
- [ ] **C0322** — LiNGAM (DirectLiNGAM variant: O(nd³)) — ADAPTER? `lingam` — `0.48.0`
- [ ] **C0339** — LPCMCI — ADAPTER? `tigramite` — `0.48.0`
- [ ] **C0432** — NOTEARS (iterative matrix optimization) — ADAPTER? `causalnex` — `0.48.0`
- [ ] **C0467** — PCMCI+ (conditional tests, depends on the number of subsets) — ADAPTER? `tigramite` — `0.48.0`

## axilentra.synthetic (47)

- [ ] **C0005** — Adaptive Multilevel Splitting — NATIVE? — no candidate identified — `0.49.0`
- [ ] **C0007** — Agent-Based Models — ADAPTER? `mesa` — `0.49.0`
- [ ] **C0008** — Agent-Based Simulation — ADAPTER? `mesa` — `0.49.0`
- [ ] **C0009** — Agent-Based Simulation (ABM) — ADAPTER? `mesa` — `0.49.0`
- [ ] **C0066** — Block Bootstrap — ADAPTER? `arch` — `0.49.0`
- [ ] **C0070** — Bootstrap — ADAPTER? `arch` — `0.49.0`
- [ ] **C0097** — Copula Monte Carlo — NATIVE? — no candidate identified — `0.49.0`
- [ ] **C0198** — Filtered Historical Simulation — NATIVE? — no candidate identified — `0.49.0`
- [ ] **C0270** — Historical Simulation — NATIVE? — no candidate identified — `0.49.0`
- [ ] **C0281** — Importance Sampling — NATIVE? — no candidate identified — `0.49.0`
- [ ] **C0402** — Monte Carlo — NATIVE? — no candidate identified — `0.49.0`
- [ ] **C0413** — Multilevel Monte Carlo (sum of level costs) — NATIVE? — no candidate identified — `0.49.0`
- [ ] **C0507** — Quasi-Monte Carlo — ADAPTER? `scipy` — `0.49.0`
- [ ] **C0516** — Rare Event Simulation — NATIVE? — no candidate identified — `0.49.0`
- [ ] **C0601** — Scenario Tree (M = number of nodes) — NATIVE? — no candidate identified — `0.49.0`
- [ ] **C0607** — Sequential Monte Carlo — ADAPTER? `particles` — `0.49.0`
- [ ] **C0649** — Subset Simulation — NATIVE? — no candidate identified — `0.49.0`
- [ ] **E0297** — Blue Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0298** — Brown Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0299** — Chirp — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0300** — Damped Oscillator — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0301** — Duplicate Events — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0302** — Fractional Gaussian Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0303** — GARCH Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0304** — Gaussian Pulse — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0305** — Hawkes Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0306** — Heaviside Function — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0307** — Heteroskedastic Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0308** — Impulse Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0309** — Logistic Map — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0310** — Lorenz System — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0311** — Lévy Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0312** — Missing Data Injection — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0313** — Multiplicative Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0314** — Out-of-Order Events — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0315** — Packet Loss Simulation — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0316** — Pink Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0317** — Poisson Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0318** — Quantization Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0319** — Ricker Wavelet — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0320** — Salt-and-Pepper Noise — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0321** — Stale Quotes — AUDIT — select adapter or native — `0.50.0`
- [ ] **E0322** — Student-t Noise — AUDIT — select adapter or native — `0.51.0`
- [ ] **E0323** — Timestamp Jitter — AUDIT — select adapter or native — `0.51.0`
- [ ] **E0324** — Uniform Noise — AUDIT — select adapter or native — `0.51.0`
- [ ] **E0325** — Weierstrass Function — AUDIT — select adapter or native — `0.51.0`
- [ ] **E0326** — White Gaussian Noise — AUDIT — select adapter or native — `0.51.0`

## axilentra.risk (70)

- [ ] **C0046** — Barrier Crossing Probability — NATIVE? — no candidate identified — `0.52.0`
- [ ] **C0087** — Conditional Drawdown at Risk (CDaR) — ADAPTER? `riskfolio-lib` — `0.52.0`
- [ ] **C0089** — Conditional Expected Drawdown (sample of maxima) — NATIVE? — no candidate identified — `0.52.0`
- [ ] **C0100** — CoVaR (quantile regression: solver-dependent) — ADAPTER? `financetoolkit` — `0.52.0`
- [ ] **C0102** — Cramér–Lundberg — NATIVE? — no candidate identified — `0.52.0`
- [ ] **C0114** — DebtRank — NATIVE? — no candidate identified — `0.52.0`
- [ ] **C0120** — Diebold–Yilmaz Spillover Index (VAR + dekompozycja) — NATIVE? — no candidate identified — `0.52.0`
- [ ] **C0128** — Distortion Risk Measures — NATIVE? — no candidate identified — `0.52.0`
- [ ] **C0130** — Distributionally Robust Risk — NATIVE? — no candidate identified — `0.52.0`
- [ ] **C0133** — Downside Deviation — ADAPTER? `riskfolio-lib` — `0.52.0`
- [ ] **C0134** — Drawdown Distribution (single path) — NATIVE? — no candidate identified — `0.52.0`
- [ ] **C0135** — Drawdown Duration Risk — NATIVE? — no candidate identified — `0.52.0`
- [ ] **C0136** — Drawdown Processes (simulation) — NATIVE? — no candidate identified — `0.52.0`
- [ ] **C0137** — Drawdown Recovery Risk — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0138** — Drawup Distribution — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0148** — Dynamic Risk Measures via BSDE (example solver) — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0160** — Effective Number of Risk Dimensions — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0165** — Eisenberg–Noe (iterations) — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0181** — EVaR (empiryczna optymalizacja 1D) — ADAPTER? `riskfolio-lib` — `0.52.0`
- [ ] **C0190** — Expected Shortfall (ES/CVaR) — ADAPTER? `empyrical-reloaded` — `0.52.0`
- [ ] **C0200** — First Passage Risk — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0214** — Fractal Risk Analysis — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0307** — KL-Divergence Robustness — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0323** — Liquidity adjusted ES — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0325** — Liquidity adjusted VaR — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0326** — Liquidity Risk Models — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0329** — Liquidity-adjusted ES — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0331** — Liquidity-adjusted VaR — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0337** — Lower Partial Moments — ADAPTER? `riskfolio-lib` — `0.52.0`
- [ ] **C0359** — Marginal Expected Shortfall — ADAPTER? `frds` — `0.52.0`
- [ ] **C0378** — Maximum Drawdown — ADAPTER? `empyrical-reloaded` — `0.52.0`
- [ ] **C0420** — Network Contagion Models — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0440** — Omega Ratio (empiryczny) — ADAPTER? `empyrical-reloaded` — `0.52.0`
- [ ] **C0515** — Range Value at Risk — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0547** — Reverse Stress Testing — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0552** — Risk Acceleration — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0553** — Risk Aggregation — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0554** — Risk Concentration — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0555** — Risk Coupling — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0556** — Risk Curvature — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0557** — Risk Diffusion — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0558** — Risk Entropy — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0559** — Risk Entropy (empiryczna) — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0560** — Risk Half-Life (fixed model) — NATIVE? — no candidate identified — `0.53.0`
- [ ] **C0561** — Risk of Liquidation — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0562** — Risk of Ruin — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0563** — Risk of Ruin (empirical frequency) — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0564** — Risk Persistence (fixed threshold) — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0565** — Risk Resiliency — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0566** — Risk Velocity — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0567** — RMT Systemic Risk — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0570** — Robust CVaR — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0571** — Robust Distortion Risk Measures — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0585** — Ruin Theory (Monte Carlo) — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0626** — Spectral Risk — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0627** — Spectral Risk Measures — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0633** — SRISK (simulation adds O(Mn)) — ADAPTER? `frds` — `0.52.0`
- [ ] **C0640** — Stochastic Reachability — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0641** — Stochastic Reachability (Monte Carlo) — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0646** — Stress Testing — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0682** — Time Under Water — ADAPTER? `pyfolio-reloaded` — `0.52.0`
- [ ] **C0683** — Time-to-Peak — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0702** — Ulcer Index — ADAPTER? `quantstats` — `0.52.0`
- [ ] **C0704** — Upper Partial Moments — ADAPTER? `riskfolio-lib` — `0.52.0`
- [ ] **C0707** — VaR historyczny — ADAPTER? `riskfolio-lib` — `0.52.0`
- [ ] **C0712** — Viability Theory (discretization) — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0757** — Multilevel Risk Analysis — NATIVE? — no candidate identified — `0.54.0`
- [ ] **C0766** — ΔCoVaR — ADAPTER? `financetoolkit` — `0.52.0`
- [ ] **E0149** — Robust Reachability — AUDIT — select adapter or native — `0.54.0`
- [ ] **E0150** — Zonotope Reachability — AUDIT — select adapter or native — `0.54.0`

## axilentra.finance.returns (35)

- [ ] **C0001** — Abnormal Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0002** — Absolute Return Matrix — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0075** — CAR — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0093** — Conditional Return Analysis — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0108** — Cross-Sectional Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0109** — Cumulative Return — ADAPTER? `empyrical-reloaded` — `0.55.0`
- [ ] **C0132** — Downside Correlation Matrix — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0185** — Event-Based Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0188** — Excess Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0195** — Factor Neutral Return (fixed number of factors) — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0212** — Forward Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0223** — Gain/Loss Asymmetry — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0280** — Impact Adjusted Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0287** — Intraday Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0324** — Liquidity Adjusted Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0330** — Liquidity-adjusted return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0332** — Liquidity-Time Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0335** — Logarithmic Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0346** — Return Correlation Matrix — ADAPTER? `numpy` — `0.55.0`
- [ ] **C0367** — Market Neutral Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0454** — Overnight Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0518** — Real Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0544** — Residual Return — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0546** — Return-Volume Cross Matrix — NATIVE? — no candidate identified — `0.55.0`
- [ ] **C0605** — Semicovariance Matrix — NATIVE? — no candidate identified — `0.56.0`
- [ ] **C0613** — Simple Return — ADAPTER? `pandas` — `0.55.0`
- [ ] **C0629** — Spread Adjusted Return — NATIVE? — no candidate identified — `0.56.0`
- [ ] **C0632** — Squared Return Matrix — NATIVE? — no candidate identified — `0.56.0`
- [ ] **C0688** — Total Return — NATIVE? — no candidate identified — `0.56.0`
- [ ] **C0691** — Transaction Cost Adjusted Return — NATIVE? — no candidate identified — `0.56.0`
- [ ] **C0705** — Upside Correlation Matrix — NATIVE? — no candidate identified — `0.56.0`
- [ ] **C0718** — Volatility-Adjusted Return — NATIVE? — no candidate identified — `0.56.0`
- [ ] **C0719** — Volume Adjusted Return — NATIVE? — no candidate identified — `0.56.0`
- [ ] **C0736** — Volume-Time Return — NATIVE? — no candidate identified — `0.56.0`
- [ ] **C0756** — Multi-Horizon Return — NATIVE? — no candidate identified — `0.56.0`

## axilentra.finance.volume (37)

- [ ] **C0016** — Volume Absorption Analysis — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0111** — CVD — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0131** — Dollar Bars — ADAPTER? `mlfinpy` — `0.57.0`
- [ ] **C0167** — Price Elasticity with Respect to Volume — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0179** — Volume Entropy — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0210** — Footprint — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0211** — Footprint Analysis — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0302** — KDE Volume Profile — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0347** — Volume Correlation Matrix — ADAPTER? `numpy` — `0.57.0`
- [ ] **C0388** — MFE — ADAPTER? `ta-lib` — `0.57.0`
- [ ] **C0389** — MFI — ADAPTER? `ta` — `0.57.0`
- [ ] **C0434** — OBV — ADAPTER? `ta` — `0.57.0`
- [ ] **C0497** — Volume Activity Acceleration — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0568** — RMT Volume Correlation — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0587** — RVOL — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0612** — Signed Volume Autocorrelation — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0687** — Topological Volume Analysis — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0720** — Volume Bars — ADAPTER? `mlfinpy` — `0.57.0`
- [ ] **C0721** — Volume Clock — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0722** — Volume Delta — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0723** — Volume Distribution Acceleration — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0724** — Volume Distribution Entropy — NATIVE? — no candidate identified — `0.57.0`
- [ ] **C0725** — Volume Efficiency — NATIVE? — no candidate identified — `0.58.0`
- [ ] **C0726** — Volume Entropy — NATIVE? — no candidate identified — `0.58.0`
- [ ] **C0727** — Volume Imbalance — NATIVE? — no candidate identified — `0.58.0`
- [ ] **C0728** — Volume Imbalance Bars — ADAPTER? `mlfinpy` — `0.57.0`
- [ ] **C0729** — Volume Profile — NATIVE? — no candidate identified — `0.58.0`
- [ ] **C0730** — Volume Profile Entropy (O(b) after histogram construction) — NATIVE? — no candidate identified — `0.58.0`
- [ ] **C0731** — Volume Profile Migration — NATIVE? — no candidate identified — `0.58.0`
- [ ] **C0732** — Volume Profile Migration (sorted levels) — NATIVE? — no candidate identified — `0.58.0`
- [ ] **C0733** — Volume Profile Migration Velocity — NATIVE? — no candidate identified — `0.58.0`
- [ ] **C0734** — Volume Tensor Analysis — NATIVE? — no candidate identified — `0.58.0`
- [ ] **C0735** — Volume-at-Price — NATIVE? — no candidate identified — `0.58.0`
- [ ] **C0737** — VPIN (fixed buckets) — ADAPTER? `orderflow-metrics` — `0.57.0`
- [ ] **C0738** — VWAP — ADAPTER? `ta` — `0.57.0`
- [ ] **C0748** — Wasserstein Volume Distance — NATIVE? — no candidate identified — `0.58.0`
- [ ] **C0758** — Multiscale Directional Volume — NATIVE? — no candidate identified — `0.58.0`

## axilentra.finance.volatility (30)

- [ ] **C0028** — ARCH — ADAPTER? `arch` — `0.59.0`
- [ ] **C0045** — Barndorff-Nielsen–Shephard — ADAPTER? `mfe-toolbox` — `0.59.0`
- [ ] **C0162** — EGARCH — ADAPTER? `arch` — `0.59.0`
- [ ] **C0197** — FIGARCH (truncated memory) — ADAPTER? `arch` — `0.59.0`
- [ ] **C0226** — GARCH — ADAPTER? `arch` — `0.59.0`
- [ ] **C0227** — Garman–Klass — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0238** — GJR-GARCH — ADAPTER? `arch` — `0.59.0`
- [ ] **C0250** — HAR-RV (OLS O(nd²+d³)) — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0259** — Heston — ADAPTER? `quantlib` — `0.59.0`
- [ ] **C0297** — Jump Variation — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0460** — Parkinson Estimator — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0519** — Realized Bipower Variation — ADAPTER? `mfe-toolbox` — `0.59.0`
- [ ] **C0520** — Realized Covariance — ADAPTER? `mfe-toolbox` — `0.59.0`
- [ ] **C0521** — Realized Kernel (fixed kernel bandwidth) — ADAPTER? `mfe-toolbox` — `0.59.0`
- [ ] **C0522** — Realized Kurtosis — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0523** — Realized Quarticity — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0524** — Realized Semicovariance (matrix O(nd²)) — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0525** — Realized Semicovariances — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0526** — Realized Semivariance — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0527** — Realized Semivariance (asymmetry) — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0528** — Realized Skewness — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0529** — Realized Variance — ADAPTER? `mfe-toolbox` — `0.59.0`
- [ ] **C0534** — Regime Switching GARCH (aproksymacja) — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0580** — Rough Volatility — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0611** — Signed Jump Variation — NATIVE? — no candidate identified — `0.59.0`
- [ ] **C0644** — Stochastic Volatility — NATIVE? — no candidate identified — `0.60.0`
- [ ] **C0645** — Stochastic Volatility-Volume — NATIVE? — no candidate identified — `0.60.0`
- [ ] **C0678** — Threshold Realized Variance — NATIVE? — no candidate identified — `0.60.0`
- [ ] **C0698** — Tripower Variation — NATIVE? — no candidate identified — `0.60.0`
- [ ] **C0762** — Yang–Zhang — NATIVE? — no candidate identified — `0.60.0`

## axilentra.finance.orderbook (28)

- [ ] **C0068** — Book Entropy — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0069** — Book Turnover — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0072** — Cancel-to-Trade Ratio — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0073** — Cancellation Rate — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0074** — Cancellation Time — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0118** — Depth Volatility — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0182** — Event Rate — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0327** — Liquidity Turnover — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0328** — Liquidity Turnover Time — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0390** — Mid-price Change Rate — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0406** — Multi-Level OFI — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0448** — Order Book Imbalance (jeden poziom) — ADAPTER? `lobflow` — `0.61.0`
- [ ] **C0449** — Order Flow Analysis — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0450** — Order Flow Imbalance (OFI) — ADAPTER? `tickflow` — `0.61.0`
- [ ] **C0451** — Order Lifetime (dane L3) — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0508** — Queue Models — ADAPTER? `simpy` — `0.61.0`
- [ ] **C0509** — Queue-Hawkes — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0510** — Queue-Reactive Models (simulation O(n log d)) — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0511** — Quote Lifetime (dane zdarzeniowe) — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0545** — Resiliency Analysis (single event) — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0630** — Spread Analysis — NATIVE? — no candidate identified — `0.61.0`
- [ ] **C0657** — Survival-Weighted Order Book — NATIVE? — no candidate identified — `0.62.0`
- [ ] **C0658** — Survival-Weighted Order Book (O(d C)) — NATIVE? — no candidate identified — `0.62.0`
- [ ] **E0082** — Liquidity Wall Extrapolation — AUDIT — select adapter or native — `0.61.0`
- [ ] **E0083** — Parametric Surface Extrapolation — AUDIT — select adapter or native — `0.61.0`
- [ ] **E0084** — Queue Extrapolation — AUDIT — select adapter or native — `0.61.0`
- [ ] **E0085** — Resiliency Extrapolation — AUDIT — select adapter or native — `0.61.0`
- [ ] **E0086** — Spread Extrapolation — AUDIT — select adapter or native — `0.62.0`

## axilentra.finance.execution (14)

- [ ] **C0013** — Almgren–Chriss (numerical variant) — NATIVE? — no candidate identified — `0.63.0`
- [ ] **C0015** — Amihud Illiquidity — ADAPTER? `financetoolkit` — `0.63.0`
- [ ] **C0020** — Slippage Analysis — NATIVE? — no candidate identified — `0.63.0`
- [ ] **C0040** — Avellaneda–Stoikov (classical formula O(1)) — NATIVE? — no candidate identified — `0.63.0`
- [ ] **C0315** — Kyle’s Lambda (single regression) — ADAPTER? `lobflow` — `0.63.0`
- [ ] **C0362** — Market Impact — NATIVE? — no candidate identified — `0.63.0`
- [ ] **C0363** — Market Impact (empiryczny) — NATIVE? — no candidate identified — `0.63.0`
- [ ] **C0364** — Market Impact Models (dopasowanie) — NATIVE? — no candidate identified — `0.63.0`
- [ ] **C0365** — Market Impact Residual Analysis — NATIVE? — no candidate identified — `0.63.0`
- [ ] **C0366** — Market Impact Residuals — NATIVE? — no candidate identified — `0.63.0`
- [ ] **C0395** — Model Kyle’a — NATIVE? — no candidate identified — `0.63.0`
- [ ] **C0574** — Roll Measure — NATIVE? — no candidate identified — `0.63.0`
- [ ] **C0631** — Square Root Market Impact (ewaluacja O(1)) — NATIVE? — no candidate identified — `0.63.0`
- [ ] **E0081** — Bid–Ask Bounce — AUDIT — select adapter or native — `0.63.0`

## axilentra.finance (9)

- [ ] **C0018** — Fundamental Analysis — NATIVE? — no candidate identified — `0.64.0`
- [ ] **C0023** — Technical Analysis — NATIVE? — no candidate identified — `0.64.0`
- [ ] **C0027** — Statistical Arbitrage — NATIVE? — no candidate identified — `0.64.0`
- [ ] **C0183** — Event Study (single event) — NATIVE? — no candidate identified — `0.64.0`
- [ ] **C0368** — Market Profile — ADAPTER? `marketprofile` — `0.64.0`
- [ ] **C0369** — Market Profile TPO (precomputed assignments) — ADAPTER? `marketprofile` — `0.64.0`
- [ ] **C0397** — Modele czynnikowe (PCA) — ADAPTER? `scikit-learn` — `0.64.0`
- [ ] **C0459** — Pairs Trading — NATIVE? — no candidate identified — `0.64.0`
- [ ] **C0535** — Factor Regression — ADAPTER? `statsmodels` — `0.64.0`

## axilentra.ml (38)

- [ ] **C0036** — Autoencoders — NATIVE? — no candidate identified — `0.65.0`
- [ ] **C0077** — CatBoost — ADAPTER? `catboost` — `0.65.0`
- [ ] **C0113** — DBSCAN (worst-case O(n²)) — ADAPTER? `scikit-learn` — `0.65.0`
- [ ] **C0115** — DeepLOB — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0123** — Diffusion Models — ADAPTER? `diffusers` — `0.65.0`
- [ ] **C0141** — Dynamic Graph Networks (na snapshot) — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0157** — Echo State Networks (readout regression) — ADAPTER? `reservoirpy` — `0.65.0`
- [ ] **C0166** — Elastic Net — ADAPTER? `scikit-learn` — `0.65.0`
- [ ] **C0175** — Ensemble Learning — ADAPTER? `scikit-learn` — `0.65.0`
- [ ] **C0225** — GAN — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0229** — Gaussian Processes — ADAPTER? `scikit-learn` — `0.65.0`
- [ ] **C0240** — Graph Neural Networks (trening) — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0241** — Graph Neural Networks (dense analysis example only — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0245** — GRU — ADAPTER? `torch` — `0.65.0`
- [ ] **C0257** — HDBSCAN (index-dependent) — ADAPTER? `hdbscan` — `0.65.0`
- [ ] **C0318** — LASSO — ADAPTER? `scikit-learn` — `0.65.0`
- [ ] **C0321** — LightGBM — ADAPTER? `lightgbm` — `0.65.0`
- [ ] **C0341** — LSTM — ADAPTER? `torch` — `0.65.0`
- [ ] **C0393** — Mixture of Experts (sum of expert costs) — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0421** — Neural Hawkes — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0422** — Neural ODE — ADAPTER? `torchdiffeq` — `0.65.0`
- [ ] **C0423** — Neural Point Process — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0424** — Neural Point Processes — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0425** — Neural SDE — ADAPTER? `torchsde` — `0.65.0`
- [ ] **C0441** — Online Learning (O(C) per update) — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0506** — Quantum Reservoir Computing (classical simulation depends on the number of qubits) — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0513** — Random Forest (typically O(k n d log n)) — ADAPTER? `scikit-learn` — `0.65.0`
- [ ] **C0538** — Reinforcement Learning — ADAPTER? `stable-baselines3` — `0.65.0`
- [ ] **C0543** — Reservoir Computing — ADAPTER? `reservoirpy` — `0.65.0`
- [ ] **C0550** — Ridge — ADAPTER? `scikit-learn` — `0.65.0`
- [ ] **C0660** — SVM (kernel, typically O(n²)–O(n³)) — ADAPTER? `scikit-learn` — `0.65.0`
- [ ] **C0662** — Symbolic Regression — ADAPTER? `pysr` — `0.65.0`
- [ ] **C0667** — TCN — ADAPTER? `pytorch-tcn` — `0.65.0`
- [ ] **C0669** — Temporal Fusion Transformer — ADAPTER? `pytorch-forecasting` — `0.65.0`
- [ ] **C0670** — Temporal Point Process Transformers — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0696** — Transformers (attention O(n²d)) — ADAPTER? `torch` — `0.65.0`
- [ ] **C0709** — Variational Autoencoders — NATIVE? — no candidate identified — `0.66.0`
- [ ] **C0761** — XGBoost — ADAPTER? `xgboost` — `0.65.0`

## Source fragments — audit only (8)

- [ ] **C0308** — classical closed-form O(n)) — AUDIT — source fragment — `0.1.0`
- [ ] **C0311** — cost depends on the algorithm) — AUDIT — source fragment — `0.1.0`
- [ ] **C0436** — expected O(n) under certain conditions, segment cost O(1)) — AUDIT — source fragment — `0.1.0`
- [ ] **C0437** — Ollivier depends on OT) — AUDIT — source fragment — `0.1.0`
- [ ] **C0478** — full spectrum adds O(n³)) — AUDIT — source fragment — `0.1.0`
- [ ] **C0582** — fundamental solution O(k³)) — AUDIT — source fragment — `0.1.0`
- [ ] **C0610** — general networks depend on the contraction) — AUDIT — source fragment — `0.1.0`
- [ ] **C0697** — training depends on the architecture) — AUDIT — source fragment — `0.1.0`
