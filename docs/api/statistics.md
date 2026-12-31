# axilentra.statistics

Statistical methods. The functions are experimental and may change between
releases. The table lists the methods, their backends, and the page that
explains each method.

| Method | Identifier | Backends | Theory |
| --- | --- | --- | --- |
| `mean` | `statistics.mean` | `"native"` (default), `"numpy"` | [Arithmetic mean](../theory/statistics/arithmetic_mean.md) |
| `quantile` | `statistics.quantile` | `"numpy"` | [Empirical quantiles](../theory/statistics/quantile.md) |
| `interquartile_range` | `statistics.interquartile_range` | `"numpy"` | [Interquartile range](../theory/statistics/interquartile_range.md) |
| `median_absolute_deviation` | `statistics.median_absolute_deviation` | `"numpy"` | [Median absolute deviation](../theory/statistics/median_absolute_deviation.md) |
| `trimmed_mean` | `statistics.trimmed_mean` | `"numpy"` | [Trimmed mean](../theory/statistics/trimmed_mean.md) |
| `rolling_median_absolute_deviation` | `statistics.rolling_median_absolute_deviation` | `"numpy"` | [Rolling median absolute deviation](../theory/statistics/rolling_median_absolute_deviation.md) |
| `zscore` | `statistics.zscore` | `"numpy"` | [Z-score](../theory/statistics/zscore.md) |
| `covariance_matrix` | `statistics.covariance_matrix` | `"numpy"` | [Covariance matrix](../theory/statistics/covariance_matrix.md) |
| `correlation_matrix` | `statistics.correlation_matrix` | `"numpy"` | [Correlation matrix](../theory/statistics/correlation_matrix.md) |
| `cross_correlation_matrix` | `statistics.cross_correlation_matrix` | `"numpy"` | [Cross-correlation matrix](../theory/statistics/cross_correlation_matrix.md) |
| `lagged_correlation_matrix` | `statistics.lagged_correlation_matrix` | `"numpy"` | [Lagged correlation matrix](../theory/statistics/lagged_correlation_matrix.md) |
| `hotelling_t_squared` | `statistics.hotelling_t_squared` | `"numpy"` | [Hotelling's T-squared](../theory/statistics/hotelling_t_squared.md) |
| `singular_value_decomposition` | `statistics.singular_value_decomposition` | `"numpy"` | [Singular value decomposition](../theory/statistics/singular_value_decomposition.md) |
| `principal_component_analysis` | `statistics.principal_component_analysis` | `"numpy"` | [Principal component analysis](../theory/statistics/principal_component_analysis.md) |
| `low_rank_approximation` | `statistics.low_rank_approximation` | `"numpy"` | [Low-rank approximation](../theory/statistics/low_rank_approximation.md) |
| `optimal_singular_value_threshold` | `statistics.optimal_singular_value_threshold` | `"numpy"` | [Optimal singular value threshold](../theory/statistics/optimal_singular_value_threshold.md) |
| `singular_value_shrinkage` | `statistics.singular_value_shrinkage` | `"numpy"` | [Singular value shrinkage](../theory/statistics/singular_value_shrinkage.md) |
| `robust_principal_component_analysis` | `statistics.robust_principal_component_analysis` | `"numpy"` | [Robust principal component analysis](../theory/statistics/robust_principal_component_analysis.md) |
| `nonnegative_matrix_factorization` | `statistics.nonnegative_matrix_factorization` | `"sklearn"` | [Nonnegative matrix factorization](../theory/statistics/nonnegative_matrix_factorization.md) |
| `cumulant` | `statistics.cumulant` | `"numpy"` | [Cumulants](../theory/statistics/cumulant.md) |
| `skewness` | `statistics.skewness` | `"numpy"` | [Skewness](../theory/statistics/skewness.md) |
| `kurtosis` | `statistics.kurtosis` | `"numpy"` | [Kurtosis](../theory/statistics/kurtosis.md) |
| `pentosis` | `statistics.pentosis` | `"numpy"` | [Pentosis, hexosis, heptosis, and octosis](../theory/statistics/higher_normalized_cumulants.md) |
| `hexosis` | `statistics.hexosis` | `"numpy"` | [Pentosis, hexosis, heptosis, and octosis](../theory/statistics/higher_normalized_cumulants.md) |
| `heptosis` | `statistics.heptosis` | `"numpy"` | [Pentosis, hexosis, heptosis, and octosis](../theory/statistics/higher_normalized_cumulants.md) |
| `octosis` | `statistics.octosis` | `"numpy"` | [Pentosis, hexosis, heptosis, and octosis](../theory/statistics/higher_normalized_cumulants.md) |
| `moment_cumulant_conversion` | `statistics.moment_cumulant_conversion` | `"numpy"` | [Conversion between moments and cumulants](../theory/statistics/moment_cumulant_conversion.md) |
| `expectile` | `statistics.expectile` | `"scipy"` | [Expectiles](../theory/statistics/expectile.md) |
| `kernel_density` | `statistics.kernel_density` | `"scipy"` | [Kernel density estimation](../theory/statistics/kernel_density.md) |
| `quantile_regression` | `statistics.quantile_regression` | `"scipy"` | [Quantile regression](../theory/statistics/quantile_regression.md) |
| `isotonic_regression` | `statistics.isotonic_regression` | `"scipy"` | [Isotonic regression](../theory/statistics/isotonic_regression.md) |
| `convex_regression` | `statistics.convex_regression` | `"scipy"` | [Convex regression](../theory/statistics/convex_regression.md) |
| `local_polynomial_bandwidth` | `statistics.local_polynomial_bandwidth` | `"numpy"` | [Bandwidth for local polynomial regression](../theory/statistics/local_polynomial_bandwidth.md) |
| `lepski_selection` | `statistics.lepski_selection` | `"numpy"` | [Lepski's selection](../theory/statistics/lepski_selection.md) |
| `conditional_distribution` | `statistics.conditional_distribution` | `"numpy"` | [Conditional empirical distribution](../theory/statistics/conditional_distribution.md) |
| `conditional_quantile` | `statistics.conditional_quantile` | `"numpy"` | [Conditional empirical quantile](../theory/statistics/conditional_quantile.md) |
| `ledoit_wolf_covariance` | `statistics.ledoit_wolf_covariance` | `"sklearn"` | [Ledoit–Wolf covariance estimate](../theory/statistics/ledoit_wolf_covariance.md) |
| `minimum_covariance_determinant` | `statistics.minimum_covariance_determinant` | `"scipy"` | [Minimum covariance determinant](../theory/statistics/minimum_covariance_determinant.md) |
| `graphical_lasso` | `statistics.graphical_lasso` | `"sklearn"` | [Graphical lasso](../theory/statistics/graphical_lasso.md) |
| `gaussian_mixture` | `statistics.gaussian_mixture` | `"sklearn"` | [Gaussian mixture model](../theory/statistics/gaussian_mixture.md) |
| `independent_component_analysis` | `statistics.independent_component_analysis` | `"numpy"`, `"picard"` | [Independent component analysis](../theory/statistics/independent_component_analysis.md) |
| `energy_distance` | `statistics.energy_distance` | `"numpy"` | [Energy distance](../theory/statistics/energy_distance.md) |
| `kolmogorov_smirnov_distance` | `statistics.kolmogorov_smirnov_distance` | `"numpy"` | [Kolmogorov–Smirnov distance](../theory/statistics/kolmogorov_smirnov_distance.md) |
| `cramer_distance` | `statistics.cramer_distance` | `"numpy"` | [Cramér distance](../theory/statistics/cramer_distance.md) |
| `levy_distance` | `statistics.levy_distance` | `"numpy"` | [Lévy distance](../theory/statistics/levy_distance.md) |
| `cramer_von_mises_criterion` | `statistics.cramer_von_mises_criterion` | `"numpy"` | [Cramér–von Mises criterion](../theory/statistics/cramer_von_mises_criterion.md) |
| `anderson_darling_criterion` | `statistics.anderson_darling_criterion` | `"numpy"` | [Anderson–Darling criterion](../theory/statistics/anderson_darling_criterion.md) |
| `empirical_characteristic_function` | `statistics.empirical_characteristic_function` | `"numpy"` | [Empirical characteristic function](../theory/statistics/empirical_characteristic_function.md) |
| `kernel_mean_embedding` | `statistics.kernel_mean_embedding` | `"numpy"` | [Kernel mean embedding](../theory/statistics/kernel_mean_embedding.md) |
| `distance_correlation` | `statistics.distance_correlation` | `"numpy"` | [Distance correlation](../theory/statistics/distance_correlation.md) |
| `distance_correlation_matrix` | `statistics.distance_correlation_matrix` | `"numpy"` | [Distance correlation matrix](../theory/statistics/distance_correlation_matrix.md) |

The `"scipy"` backend needs the `scipy` extra: `pip install "axilentra[scipy]"`. The
`"sklearn"` backend needs the `scikit-learn` extra: `pip install "axilentra[scikit-learn]"`. The
`"picard"` backend needs the `picard` extra: `pip install "axilentra[picard]"`.
Without it, the function raises `BackendUnavailableError`.

These rules hold for every function:

- The input is not modified.
- A pandas `DataFrame` with `pandas.NA` in one of several columns raises `TypeError`. In a
  `Series`, `pandas.NA` counts as `NaN`; the exceptions of `mean` are described below.

```{eval-rst}
.. autofunction:: axilentra.statistics.mean

.. autofunction:: axilentra.statistics.quantile

.. autofunction:: axilentra.statistics.interquartile_range

.. autofunction:: axilentra.statistics.median_absolute_deviation

.. autofunction:: axilentra.statistics.trimmed_mean

.. autofunction:: axilentra.statistics.rolling_median_absolute_deviation

.. autofunction:: axilentra.statistics.zscore

.. autofunction:: axilentra.statistics.covariance_matrix

.. autofunction:: axilentra.statistics.correlation_matrix

.. autofunction:: axilentra.statistics.cross_correlation_matrix

.. autofunction:: axilentra.statistics.lagged_correlation_matrix

.. autofunction:: axilentra.statistics.hotelling_t_squared

.. autofunction:: axilentra.statistics.singular_value_decomposition

.. autofunction:: axilentra.statistics.principal_component_analysis

.. autofunction:: axilentra.statistics.low_rank_approximation

.. autofunction:: axilentra.statistics.optimal_singular_value_threshold

.. autofunction:: axilentra.statistics.singular_value_shrinkage

.. autofunction:: axilentra.statistics.robust_principal_component_analysis

.. autofunction:: axilentra.statistics.nonnegative_matrix_factorization

.. autofunction:: axilentra.statistics.cumulant

.. autofunction:: axilentra.statistics.skewness

.. autofunction:: axilentra.statistics.kurtosis

.. autofunction:: axilentra.statistics.pentosis

.. autofunction:: axilentra.statistics.hexosis

.. autofunction:: axilentra.statistics.heptosis

.. autofunction:: axilentra.statistics.octosis

.. autofunction:: axilentra.statistics.moment_cumulant_conversion

.. autofunction:: axilentra.statistics.expectile

.. autofunction:: axilentra.statistics.kernel_density

.. autofunction:: axilentra.statistics.quantile_regression

.. autofunction:: axilentra.statistics.isotonic_regression

.. autofunction:: axilentra.statistics.convex_regression

.. autofunction:: axilentra.statistics.local_polynomial_bandwidth

.. autofunction:: axilentra.statistics.lepski_selection

.. autofunction:: axilentra.statistics.conditional_distribution

.. autofunction:: axilentra.statistics.conditional_quantile

.. autofunction:: axilentra.statistics.ledoit_wolf_covariance

.. autofunction:: axilentra.statistics.minimum_covariance_determinant

.. autofunction:: axilentra.statistics.graphical_lasso

.. autofunction:: axilentra.statistics.gaussian_mixture

.. autofunction:: axilentra.statistics.independent_component_analysis

.. autofunction:: axilentra.statistics.energy_distance

.. autofunction:: axilentra.statistics.kolmogorov_smirnov_distance

.. autofunction:: axilentra.statistics.cramer_distance

.. autofunction:: axilentra.statistics.levy_distance

.. autofunction:: axilentra.statistics.cramer_von_mises_criterion

.. autofunction:: axilentra.statistics.anderson_darling_criterion

.. autofunction:: axilentra.statistics.empirical_characteristic_function

.. autofunction:: axilentra.statistics.kernel_mean_embedding

.. autofunction:: axilentra.statistics.distance_correlation

.. autofunction:: axilentra.statistics.distance_correlation_matrix
```

## Result types

Methods with several results return one of these objects from `axilentra.results`.

```{eval-rst}
.. autoclass:: axilentra.results.SingularValueDecomposition

.. autoclass:: axilentra.results.PrincipalComponentAnalysis

.. autoclass:: axilentra.results.RobustPrincipalComponentAnalysis

.. autoclass:: axilentra.results.NonnegativeMatrixFactorization

.. autoclass:: axilentra.results.QuantileRegression

.. autoclass:: axilentra.results.LocalPolynomialBandwidth

.. autoclass:: axilentra.results.LedoitWolfCovariance

.. autoclass:: axilentra.results.MinimumCovarianceDeterminant

.. autoclass:: axilentra.results.GraphicalLasso

.. autoclass:: axilentra.results.GaussianMixture

.. autoclass:: axilentra.results.IndependentComponentAnalysis
```
