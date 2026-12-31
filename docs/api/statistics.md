# axilentra.statistics

Statistical methods. The functions are experimental and may change between
releases. The tables list what each method does, its backends, and the page that
explains it. The identifier of a method is `statistics.` followed by its name.

If you do not know which method you need, start with the [table of
questions](../tutorials/tutorials.md).

Some methods need an *extra*, which is an optional package. This command installs all of them:

```bash
python -m pip install "axilentra[scipy,scikit-learn,picard]"
```

Without its extra, a method raises `BackendUnavailableError`, and the message names the command.

**One quantity**

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `mean` | Computes the arithmetic mean of real numbers. | `"native"` (default), `"numpy"` | — | [Arithmetic mean](../theory/statistics/arithmetic_mean.md) |
| `trimmed_mean` | Computes the mean without the smallest and largest values. | `"numpy"` | — | [Trimmed mean](../theory/statistics/trimmed_mean.md) |
| `quantile` | Computes empirical quantiles with linear interpolation. | `"numpy"` | — | [Empirical quantiles](../theory/statistics/quantile.md) |
| `expectile` | Computes an expectile, a generalization of the mean. | `"scipy"` | `scipy` | [Expectiles](../theory/statistics/expectile.md) |
| `interquartile_range` | Computes the difference between the third and first quartiles. | `"numpy"` | — | [Interquartile range](../theory/statistics/interquartile_range.md) |
| `median_absolute_deviation` | Computes the median absolute deviation from the median. | `"numpy"` | — | [Median absolute deviation](../theory/statistics/median_absolute_deviation.md) |
| `rolling_median_absolute_deviation` | Computes the median absolute deviation of each window of values. | `"numpy"` | — | [Rolling median absolute deviation](../theory/statistics/rolling_median_absolute_deviation.md) |
| `zscore` | Computes deviations from the mean in standard deviations. | `"numpy"` | — | [Z-score](../theory/statistics/zscore.md) |
| `cumulant` | Computes a cumulant of any order from the central moments. | `"numpy"` | — | [Cumulants](../theory/statistics/cumulant.md) |
| `skewness` | Computes the skewness, the normalized cumulant of order 3. | `"numpy"` | — | [Skewness](../theory/statistics/skewness.md) |
| `kurtosis` | Computes the excess kurtosis, the normalized cumulant of order 4. | `"numpy"` | — | [Kurtosis](../theory/statistics/kurtosis.md) |
| `pentosis` | Computes the pentosis, the normalized cumulant of order 5. | `"numpy"` | — | [Pentosis, hexosis, heptosis, and octosis](../theory/statistics/higher_normalized_cumulants.md) |
| `hexosis` | Computes the hexosis, the normalized cumulant of order 6. | `"numpy"` | — | [Pentosis, hexosis, heptosis, and octosis](../theory/statistics/higher_normalized_cumulants.md) |
| `heptosis` | Computes the heptosis, the normalized cumulant of order 7. | `"numpy"` | — | [Pentosis, hexosis, heptosis, and octosis](../theory/statistics/higher_normalized_cumulants.md) |
| `octosis` | Computes the octosis, the normalized cumulant of order 8. | `"numpy"` | — | [Pentosis, hexosis, heptosis, and octosis](../theory/statistics/higher_normalized_cumulants.md) |
| `moment_cumulant_conversion` | Converts moments into cumulants and cumulants into moments. | `"numpy"` | — | [Conversion between moments and cumulants](../theory/statistics/moment_cumulant_conversion.md) |
| `kernel_density` | Estimates a probability density with Gaussian kernels. | `"scipy"` | `scipy` | [Kernel density estimation](../theory/statistics/kernel_density.md) |
| `empirical_characteristic_function` | Computes the characteristic function of a sample. | `"numpy"` | — | [Empirical characteristic function](../theory/statistics/empirical_characteristic_function.md) |

**Comparing samples**

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `energy_distance` | Computes the energy distance between the distributions of two samples. | `"numpy"` | — | [Energy distance](../theory/statistics/energy_distance.md) |
| `kolmogorov_smirnov_distance` | Computes the largest difference between two empirical distribution functions. | `"numpy"` | — | [Kolmogorov–Smirnov distance](../theory/statistics/kolmogorov_smirnov_distance.md) |
| `cramer_distance` | Computes the root of the integrated squared difference of two distributions. | `"numpy"` | — | [Cramér distance](../theory/statistics/cramer_distance.md) |
| `levy_distance` | Computes the Lévy distance between the distributions of two samples. | `"numpy"` | — | [Lévy distance](../theory/statistics/levy_distance.md) |
| `cramer_von_mises_criterion` | Computes the two-sample Cramér-von Mises criterion. | `"numpy"` | — | [Cramér–von Mises criterion](../theory/statistics/cramer_von_mises_criterion.md) |
| `anderson_darling_criterion` | Computes the two-sample Anderson-Darling criterion. | `"numpy"` | — | [Anderson–Darling criterion](../theory/statistics/anderson_darling_criterion.md) |
| `kernel_mean_embedding` | Computes the mean similarity between a sample and each point. | `"numpy"` | — | [Kernel mean embedding](../theory/statistics/kernel_mean_embedding.md) |
| `hotelling_t_squared` | Computes Hotelling's T-squared statistic of one sample. | `"numpy"` | — | [Hotelling's T-squared](../theory/statistics/hotelling_t_squared.md) |

**Relations between variables**

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `covariance_matrix` | Computes the covariance matrix of the columns of a table. | `"numpy"` | — | [Covariance matrix](../theory/statistics/covariance_matrix.md) |
| `correlation_matrix` | Computes the Pearson correlation matrix of the columns of a table. | `"numpy"` | — | [Correlation matrix](../theory/statistics/correlation_matrix.md) |
| `cross_correlation_matrix` | Computes the correlations between the columns of two tables. | `"numpy"` | — | [Cross-correlation matrix](../theory/statistics/cross_correlation_matrix.md) |
| `lagged_correlation_matrix` | Computes correlations between the columns of a table with a time lag. | `"numpy"` | — | [Lagged correlation matrix](../theory/statistics/lagged_correlation_matrix.md) |
| `distance_correlation` | Computes the distance correlation of two data sets. | `"numpy"` | — | [Distance correlation](../theory/statistics/distance_correlation.md) |
| `distance_correlation_matrix` | Computes the distance correlation matrix of the columns of a table. | `"numpy"` | — | [Distance correlation matrix](../theory/statistics/distance_correlation_matrix.md) |
| `ledoit_wolf_covariance` | Computes the covariance estimate of Ledoit and Wolf. | `"sklearn"` | `scikit-learn` | [Ledoit–Wolf covariance estimate](../theory/statistics/ledoit_wolf_covariance.md) |
| `minimum_covariance_determinant` | Estimates a center and a covariance matrix that resist outliers. | `"scipy"` | `scipy` | [Minimum covariance determinant](../theory/statistics/minimum_covariance_determinant.md) |
| `graphical_lasso` | Estimates a covariance matrix whose inverse contains zeros. | `"sklearn"` | `scikit-learn` | [Graphical lasso](../theory/statistics/graphical_lasso.md) |

**Structure in tables**

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `singular_value_decomposition` | Computes the reduced singular value decomposition of a matrix. | `"numpy"` | — | [Singular value decomposition](../theory/statistics/singular_value_decomposition.md) |
| `principal_component_analysis` | Finds the directions of the largest variance in a table. | `"numpy"` | — | [Principal component analysis](../theory/statistics/principal_component_analysis.md) |
| `low_rank_approximation` | Computes the closest matrix of a given rank. | `"numpy"` | — | [Low-rank approximation](../theory/statistics/low_rank_approximation.md) |
| `optimal_singular_value_threshold` | Computes the limit between singular values of a signal and of noise. | `"numpy"` | — | [Optimal singular value threshold](../theory/statistics/optimal_singular_value_threshold.md) |
| `singular_value_shrinkage` | Removes noise from a matrix by reducing its singular values. | `"numpy"` | — | [Singular value shrinkage](../theory/statistics/singular_value_shrinkage.md) |
| `robust_principal_component_analysis` | Splits a matrix into a part of low rank and a few large errors. | `"numpy"` | — | [Robust principal component analysis](../theory/statistics/robust_principal_component_analysis.md) |
| `nonnegative_matrix_factorization` | Describes a table as a sum of parts without negative numbers. | `"sklearn"` | `scikit-learn` | [Nonnegative matrix factorization](../theory/statistics/nonnegative_matrix_factorization.md) |
| `independent_component_analysis` | Separates a table into sources that are as independent as possible. | `"numpy"`, `"picard"` | `picard`, only for `"picard"` | [Independent component analysis](../theory/statistics/independent_component_analysis.md) |
| `gaussian_mixture` | Fits a mixture of normal distributions with diagonal covariances. | `"sklearn"` | `scikit-learn` | [Gaussian mixture model](../theory/statistics/gaussian_mixture.md) |

**Curves, limits, and conditions**

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `quantile_regression` | Fits a linear model for a quantile of the response. | `"scipy"` | `scipy` | [Quantile regression](../theory/statistics/quantile_regression.md) |
| `conditional_distribution` | Computes the distribution of y for observations with a similar x. | `"numpy"` | — | [Conditional empirical distribution](../theory/statistics/conditional_distribution.md) |
| `conditional_quantile` | Computes quantiles of y for observations with a similar x. | `"numpy"` | — | [Conditional empirical quantile](../theory/statistics/conditional_quantile.md) |
| `isotonic_regression` | Fits values that never decrease when x increases. | `"scipy"` | `scipy` | [Isotonic regression](../theory/statistics/isotonic_regression.md) |
| `convex_regression` | Fits values on a curve whose slope never decreases. | `"scipy"` | `scipy` | [Convex regression](../theory/statistics/convex_regression.md) |
| `local_polynomial_bandwidth` | Selects the bandwidth that best predicts observations from their neighbors. | `"numpy"` | — | [Bandwidth for local polynomial regression](../theory/statistics/local_polynomial_bandwidth.md) |
| `lepski_selection` | Selects the widest window up to which all estimates agree. | `"numpy"` | — | [Lepski's selection](../theory/statistics/lepski_selection.md) |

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
