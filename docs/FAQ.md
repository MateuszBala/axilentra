# Frequently asked questions

## What can I use today?

You can [install Axilentra](guide/installation.md) and calculate
the [arithmetic mean](theory/statistics/arithmetic_mean.md), [quantiles](theory/statistics/quantile.md), the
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
[kurtosis](theory/statistics/kurtosis.md), their
[higher orders](theory/statistics/higher_normalized_cumulants.md),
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
The package is pre-alpha, and these are its only numerical methods. See the [API reference](api/api.md) for what is available.

## How is Axilentra different from SciPy?

Axilentra aims to offer a consistent interface to methods from multiple
scientific libraries and to provide its own implementations where suitable
ones are missing. It does not aim to replace SciPy or to provide a
drop-in-compatible API. For numerical work today, use the appropriate
established library directly.

## Why can't I import a module listed in the roadmap?

Names in the [roadmap](ROADMAP.md) and
[implementation checklist](IMPLEMENTATION_PROGRESS.md) describe planned
modules and catalog entries, not necessarily import paths. Check the
[API reference](api/api.md) before relying on them in your code.

## Does Axilentra support GPUs or parallel execution?

No. The available backends run on the CPU, without parallel or streaming
execution of their own. The [performance guide](guide/performance.md) explains
how to compare them.

## How do I request a method or report an incorrect result?

Search the [implementation checklist](IMPLEMENTATION_PROGRESS.md) for an
existing catalog ID. If you request a method, include a use case and a
reference for its definition if you have one. If you report an incorrect
result, include a minimal reproducer and the expected and actual results.
Follow the [issue reporting guide](CONTRIBUTION.md#reporting-an-issue).

## What is the license?

Axilentra is distributed under the
[MIT License](https://github.com/MateuszBala/axilentra/blob/main/LICENSE).
NumPy, which Axilentra requires, and other external projects that an adapter
uses retain their own licenses.
