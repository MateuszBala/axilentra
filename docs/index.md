```{image} _static/branding/axilentra-logo.svg
:alt: Axilentra
:width: 380px
:align: center
:class: axilentra-hero
```

# Documentation

Axilentra is an open-source project building a unified Python API for
mathematical, scientific, and numerical computing.

**Project status: pre-alpha.** The first numerical methods are available: the
[arithmetic mean](theory/statistics/arithmetic_mean.md), [quantiles](theory/statistics/quantile.md), the
[interquartile range](theory/statistics/interquartile_range.md), the
[median absolute deviation](theory/statistics/median_absolute_deviation.md) and its
[rolling version](theory/statistics/rolling_median_absolute_deviation.md),
the [trimmed mean](theory/statistics/trimmed_mean.md),
conditional [distributions](theory/statistics/conditional_distribution.md) and
[quantiles](theory/statistics/conditional_quantile.md),
[z-scores](theory/statistics/zscore.md), the
[covariance](theory/statistics/covariance_matrix.md) and
[correlation](theory/statistics/correlation_matrix.md) matrices,
correlations [between two tables](theory/statistics/cross_correlation_matrix.md) and
[with a delay](theory/statistics/lagged_correlation_matrix.md),
[Hotelling's T-squared](theory/statistics/hotelling_t_squared.md), the
[singular value decomposition](theory/statistics/singular_value_decomposition.md),
[principal component analysis](theory/statistics/principal_component_analysis.md),
its [robust version](theory/statistics/robust_principal_component_analysis.md),
[low-rank approximation](theory/statistics/low_rank_approximation.md) with an
[optimal threshold](theory/statistics/optimal_singular_value_threshold.md) and
[shrinkage](theory/statistics/singular_value_shrinkage.md),
[nonnegative matrix factorization](theory/statistics/nonnegative_matrix_factorization.md),
[cumulants](theory/statistics/cumulant.md), [skewness](theory/statistics/skewness.md),
[kurtosis](theory/statistics/kurtosis.md),
[pentosis to octosis](theory/statistics/higher_normalized_cumulants.md),
[moment conversion](theory/statistics/moment_cumulant_conversion.md), [expectiles](theory/statistics/expectile.md),
[kernel density estimation](theory/statistics/kernel_density.md),
[quantile regression](theory/statistics/quantile_regression.md),
[isotonic](theory/statistics/isotonic_regression.md) and
[convex regression](theory/statistics/convex_regression.md),
the choice of a [bandwidth](theory/statistics/local_polynomial_bandwidth.md) and
[Lepski's selection](theory/statistics/lepski_selection.md) of windows,
[Ledoit–Wolf](theory/statistics/ledoit_wolf_covariance.md),
[robust](theory/statistics/minimum_covariance_determinant.md) and
[sparse](theory/statistics/graphical_lasso.md) covariance estimates,
[Gaussian mixtures](theory/statistics/gaussian_mixture.md),
[independent components](theory/statistics/independent_component_analysis.md),
[energy distance](theory/statistics/energy_distance.md),
[Kolmogorov–Smirnov](theory/statistics/kolmogorov_smirnov_distance.md),
[Cramér](theory/statistics/cramer_distance.md) and
[Lévy](theory/statistics/levy_distance.md) distances, the
[Cramér–von Mises](theory/statistics/cramer_von_mises_criterion.md) and
[Anderson–Darling](theory/statistics/anderson_darling_criterion.md) criteria, the
[empirical characteristic function](theory/statistics/empirical_characteristic_function.md),
[kernel mean embeddings](theory/statistics/kernel_mean_embedding.md), and
[distance correlation](theory/statistics/distance_correlation.md) with its
[matrix](theory/statistics/distance_correlation_matrix.md).
Other methods are planned. Start
with the [user guide](guide/guide.md), work through the
[tutorials](tutorials/tutorials.md),
or see the [roadmap](ROADMAP.md) for planned work.


## Index


```{toctree}
:caption: User guide
:maxdepth: 2

guide/guide.md
```

```{toctree}
:caption: Tutorials
:maxdepth: 2

tutorials/tutorials.md
```

```{toctree}
:caption: API reference
:maxdepth: 2

api/api.md
```

```{toctree}
:caption: Help and terminology
:maxdepth: 1

FAQ.md
glossary.md
Support <https://github.com/MateuszBala/axilentra/blob/main/SUPPORT.md>
```

```{toctree}
:caption: Theory
:maxdepth: 2

theory/theory.md
```



```{toctree}
:caption: Project conventions
:maxdepth: 1

AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md
CODE_REVIEW_CONVENTIONS.md
CODING_CONVENTIONS_PYTHON.md
CODING_CONVENTIONS_SHELL_SCRIPT.md
COMMIT_CONVENTIONS.md
CONTRIBUTION.md
IMPLEMENTATION_CHECKLIST.md
RELEASE_AUDIT_STANDARD.md
TESTING_PYTHON_CONVENTIONS.md
TUTORIALS_CONVENTIONS.md
VECTORIZATION_TESTING.md
VERSION_UPGRADE_CONVENTIONS.md
```

```{toctree}
:caption: Project policies
:maxdepth: 1

API_STABILITY_POLICY.md
SUPPORT_POLICY.md
DEPENDENCY_POLICY.md
METHOD_IDENTIFIER_POLICY.md
NUMERICAL_VALIDATION_STANDARD.md
BENCHMARKING_CONVENTIONS.md
VECTORIZATION_POLICY.md
DOCSTRING_CONVENTIONS.md
Governance <https://github.com/MateuszBala/axilentra/blob/main/GOVERNANCE.md>
```

```{toctree}
:caption: Project development
:maxdepth: 1

AGENT_SKILLS_GUIDE.md
CATALOG_STATUS.md
DEVELOPER_CHEAT_SHEET.md
IMPLEMENTATION_PROGRESS.md
MILESTONES.md
RELEASE_NOTES.md
ROADMAP.md

```

```{toctree}
:caption: ADR
:maxdepth: 2

adr/README.md
```

```{toctree}
:caption: Architecture
:maxdepth: 2

architecture/README.md
```
