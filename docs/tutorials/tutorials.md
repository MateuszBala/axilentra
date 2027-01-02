# Tutorials

The tutorials solve practical problems step by step. They are the quickest way to see what
Axilentra can do. Choose a question:

| Question | Tutorial |
| --- | --- |
| What is the mean temperature if readings are missing or faulty? | [Averaging measurements](tutorial-01-arithmetic-mean.md) |
| Which sensor readings are wrong? | [Finding unusual readings](tutorial-02-unusual-readings.md) |
| Which measurements change together, and which only seem to? | [Relating measurements](tutorial-03-related-measurements.md) |
| How many independent quantities do my sensors measure? | [Summarizing many sensors](tutorial-04-principal-components.md) |
| How much time or money should I plan? | [Describing a distribution](tutorial-05-shape-of-a-distribution.md) |
| Did a machine change? Are two quantities related although their correlation is near 0? | [Comparing samples with distances](tutorial-06-distances-between-observations.md) |
| Which limit is kept in 90% of cases, if it grows along a line or depends on several quantities? | [Predicting limits](tutorial-07-quantile-regression.md) |
| Which sensors influence each other directly? Which whole rows of my table are unusual? | [Covariance for difficult data](tutorial-08-covariance-estimates.md) |
| Which groups are in my data if nobody labeled them? | [Hidden groups and sources](tutorial-09-hidden-groups-and-sources.md) |
| Do my data look like a normal distribution? Do two data sets with the same mean and spread really behave alike? | [Measuring the shape of data](tutorial-10-measuring-shape.md) |
| How do I measure the difference between two samples? | [Choosing how to compare two samples](tutorial-11-comparing-distributions.md) |
| What is the usual value if some readings are wrong? | [Describing data with errors and changing conditions](tutorial-12-robust-and-local-summaries.md) |
| Which limit is kept in 90% of similar cases, if the relation can have any shape? | [Describing data with errors and changing conditions](tutorial-12-robust-and-local-summaries.md) |
| How likely is a value under similar conditions? | [Describing data with errors and changing conditions](tutorial-12-robust-and-local-summaries.md) |
| How long does a reaction take? | [Finding relations with a delay](tutorial-13-relations-with-a-delay.md) |
| Do several related quantities still meet their targets? | [Finding relations with a delay](tutorial-13-relations-with-a-delay.md) |
| What would my table look like without noise and wrong readings? | [Finding a simple structure in tables](tutorial-14-simple-structure-in-tables.md) |
| Which sources are mixed in my measurements? | [Finding a simple structure in tables](tutorial-14-simple-structure-in-tables.md) |
| How do I draw a curve through noisy points if I know its direction or its shape? | [Fitting curves with known shape or chosen smoothness](tutorial-15-curves-with-known-shape.md) |
| How do I reduce noise without blurring jumps? | [Fitting curves with known shape or chosen smoothness](tutorial-15-curves-with-known-shape.md) |
| How long do several tasks take together if I know only the times of single ones? | [Sums of waiting times](tutorial-16-sums-of-waiting-times.md) |
| How do I draw the distribution of a sum, and how far can I trust the curve? | [Sums of waiting times](tutorial-16-sums-of-waiting-times.md) |
| Should I trust the best forecast, or combine several? | [Combining several models](tutorial-17-combining-models.md) |
| Which curve describes my data, and how certain is a prediction where nothing was measured? | [Combining several models](tutorial-17-combining-models.md) |
| Which uncertain input matters most for my result? | [Combining several models](tutorial-17-combining-models.md) |
| Which values lie in all of several ranges? | [Combining several models](tutorial-17-combining-models.md) |
| How different are two sets of shares or probabilities? | [Combining several models](tutorial-17-combining-models.md) |
| What do several uncertain sources tell me together, and what if one of them is not always reliable? | [Deciding with incomplete knowledge](tutorial-18-incomplete-knowledge.md) |
| What profit can I expect if I know the probabilities only as ranges? | [Deciding with incomplete knowledge](tutorial-18-incomplete-knowledge.md) |
| Which of two decisions is better if I do not know the exact probabilities? | [Deciding with incomplete knowledge](tutorial-18-incomplete-knowledge.md) |
| How rare is an extreme value, such as a very large loss? | [Distributions with heavy tails](tutorial-19-distributions-with-heavy-tails.md) |
| Which distribution describes my data with extreme values, and how do I find its parameters? | [Distributions with heavy tails](tutorial-19-distributions-with-heavy-tails.md) |
| What is the limit for a month if I know the distribution of a day? | [Distributions with heavy tails](tutorial-19-distributions-with-heavy-tails.md) |
| What is the distribution of a sum if single values can be extremely large? | [Distributions with heavy tails](tutorial-19-distributions-with-heavy-tails.md) |
| How often are two quantities extreme on the same day? | [Risks that come together](tutorial-20-dependent-risks.md) |
| How do I describe the relation of several quantities, and which model should I choose? | [Risks that come together](tutorial-20-dependent-risks.md) |
| How likely are several problems at the same time under rare conditions? | [Risks that come together](tutorial-20-dependent-risks.md) |
| Are a few tests enough to be sure that a product is safe? | [Learning from few data](tutorial-21-learning-from-few-data.md) |
| Which of several similar groups is really the best, if each result is uncertain? | [Learning from few data](tutorial-21-learning-from-few-data.md) |
| What can I do if a sampler warns or fails? | [Learning from few data](tutorial-21-learning-from-few-data.md) |
| Which shop, group, or period changed the most, if I know only shares? | [Comparing changes of shares](tutorial-22-changes-of-shares.md) |
| Two pairs of histograms have cells of different widths. Which pair differs more? | [Comparing changes of shares](tutorial-22-changes-of-shares.md) |
| Is a difference between two reports more than chance? | [Comparing changes of shares](tutorial-22-changes-of-shares.md) |

```{toctree}
:hidden:
:maxdepth: 1

tutorial-01-arithmetic-mean.md
tutorial-02-unusual-readings.md
tutorial-03-related-measurements.md
tutorial-04-principal-components.md
tutorial-05-shape-of-a-distribution.md
tutorial-06-distances-between-observations.md
tutorial-07-quantile-regression.md
tutorial-08-covariance-estimates.md
tutorial-09-hidden-groups-and-sources.md
tutorial-10-measuring-shape.md
tutorial-11-comparing-distributions.md
tutorial-12-robust-and-local-summaries.md
tutorial-13-relations-with-a-delay.md
tutorial-14-simple-structure-in-tables.md
tutorial-15-curves-with-known-shape.md
tutorial-16-sums-of-waiting-times.md
tutorial-17-combining-models.md
tutorial-18-incomplete-knowledge.md
tutorial-19-distributions-with-heavy-tails.md
tutorial-20-dependent-risks.md
tutorial-21-learning-from-few-data.md
tutorial-22-changes-of-shares.md
```

## Simple and advanced notebooks

Every topic has two Jupyter notebooks. The simple one gives the basic intuition with little
data. The advanced one checks your understanding with a problem that is closer to real use. Start with the simple one.

For the mathematics behind a method, continue with its [theory page](../theory/theory.md). For all
arguments and errors, see the [API reference](../api/api.md).

## Find a tutorial by method

| Method | Tutorials |
| --- | --- |
| [Arithmetic mean](../theory/statistics/arithmetic_mean.md) | [Averaging measurements](tutorial-01-arithmetic-mean.md) |
| [Quantiles](../theory/statistics/quantile.md) | [Finding unusual readings](tutorial-02-unusual-readings.md) |
| [Interquartile range](../theory/statistics/interquartile_range.md) | [Finding unusual readings](tutorial-02-unusual-readings.md) |
| [Median absolute deviation](../theory/statistics/median_absolute_deviation.md) | [Finding unusual readings](tutorial-02-unusual-readings.md) |
| [Trimmed mean](../theory/statistics/trimmed_mean.md) | [Describing data with errors and changing conditions](tutorial-12-robust-and-local-summaries.md) |
| [Rolling median absolute deviation](../theory/statistics/rolling_median_absolute_deviation.md) | [Describing data with errors and changing conditions](tutorial-12-robust-and-local-summaries.md) |
| [Z-score](../theory/statistics/zscore.md) | [Finding unusual readings](tutorial-02-unusual-readings.md), [Summarizing many sensors](tutorial-04-principal-components.md) |
| [Covariance matrix](../theory/statistics/covariance_matrix.md) | [Relating measurements](tutorial-03-related-measurements.md), [Covariance for difficult data](tutorial-08-covariance-estimates.md) |
| [Correlation matrix](../theory/statistics/correlation_matrix.md) | [Relating measurements](tutorial-03-related-measurements.md) |
| [Cross-correlation matrix](../theory/statistics/cross_correlation_matrix.md) | [Finding relations with a delay](tutorial-13-relations-with-a-delay.md) |
| [Lagged correlation matrix](../theory/statistics/lagged_correlation_matrix.md) | [Finding relations with a delay](tutorial-13-relations-with-a-delay.md) |
| [Hotelling's T-squared](../theory/statistics/hotelling_t_squared.md) | [Finding relations with a delay](tutorial-13-relations-with-a-delay.md) |
| [Singular value decomposition](../theory/statistics/singular_value_decomposition.md) | [Summarizing many sensors](tutorial-04-principal-components.md) |
| [Principal component analysis](../theory/statistics/principal_component_analysis.md) | [Summarizing many sensors](tutorial-04-principal-components.md), [Hidden groups and sources](tutorial-09-hidden-groups-and-sources.md) |
| [Low-rank approximation](../theory/statistics/low_rank_approximation.md) | [Finding a simple structure in tables](tutorial-14-simple-structure-in-tables.md) |
| [Optimal singular value threshold](../theory/statistics/optimal_singular_value_threshold.md) | [Finding a simple structure in tables](tutorial-14-simple-structure-in-tables.md) |
| [Singular value shrinkage](../theory/statistics/singular_value_shrinkage.md) | [Finding a simple structure in tables](tutorial-14-simple-structure-in-tables.md) |
| [Robust principal component analysis](../theory/statistics/robust_principal_component_analysis.md) | [Finding a simple structure in tables](tutorial-14-simple-structure-in-tables.md) |
| [Nonnegative matrix factorization](../theory/statistics/nonnegative_matrix_factorization.md) | [Finding a simple structure in tables](tutorial-14-simple-structure-in-tables.md) |
| [Isotonic regression](../theory/statistics/isotonic_regression.md) | [Fitting curves with known shape or chosen smoothness](tutorial-15-curves-with-known-shape.md) |
| [Convex regression](../theory/statistics/convex_regression.md) | [Fitting curves with known shape or chosen smoothness](tutorial-15-curves-with-known-shape.md) |
| [Bandwidth for local polynomial regression](../theory/statistics/local_polynomial_bandwidth.md) | [Fitting curves with known shape or chosen smoothness](tutorial-15-curves-with-known-shape.md) |
| [Lepski's selection](../theory/statistics/lepski_selection.md) | [Fitting curves with known shape or chosen smoothness](tutorial-15-curves-with-known-shape.md) |
| [Cumulants](../theory/statistics/cumulant.md) | [Describing a distribution](tutorial-05-shape-of-a-distribution.md), [Sums of waiting times](tutorial-16-sums-of-waiting-times.md) |
| [Skewness](../theory/statistics/skewness.md) | [Measuring the shape of data](tutorial-10-measuring-shape.md) |
| [Kurtosis](../theory/statistics/kurtosis.md) | [Measuring the shape of data](tutorial-10-measuring-shape.md) |
| [Pentosis, hexosis, heptosis, and octosis](../theory/statistics/higher_normalized_cumulants.md) | [Measuring the shape of data](tutorial-10-measuring-shape.md) |
| [Conversion between moments and cumulants](../theory/statistics/moment_cumulant_conversion.md) | [Measuring the shape of data](tutorial-10-measuring-shape.md) |
| [Expectiles](../theory/statistics/expectile.md) | [Describing a distribution](tutorial-05-shape-of-a-distribution.md) |
| [Kernel density estimation](../theory/statistics/kernel_density.md) | [Describing a distribution](tutorial-05-shape-of-a-distribution.md), [Sums of waiting times](tutorial-16-sums-of-waiting-times.md) |
| [Quantile regression](../theory/statistics/quantile_regression.md) | [Predicting limits](tutorial-07-quantile-regression.md) |
| [Conditional empirical distribution](../theory/statistics/conditional_distribution.md) | [Describing data with errors and changing conditions](tutorial-12-robust-and-local-summaries.md) |
| [Conditional empirical quantile](../theory/statistics/conditional_quantile.md) | [Describing data with errors and changing conditions](tutorial-12-robust-and-local-summaries.md) |
| [Ledoit–Wolf covariance](../theory/statistics/ledoit_wolf_covariance.md) | [Covariance for difficult data](tutorial-08-covariance-estimates.md) |
| [Minimum covariance determinant](../theory/statistics/minimum_covariance_determinant.md) | [Covariance for difficult data](tutorial-08-covariance-estimates.md) |
| [Graphical LASSO](../theory/statistics/graphical_lasso.md) | [Covariance for difficult data](tutorial-08-covariance-estimates.md) |
| [Gaussian mixture model](../theory/statistics/gaussian_mixture.md) | [Hidden groups and sources](tutorial-09-hidden-groups-and-sources.md) |
| [Independent component analysis](../theory/statistics/independent_component_analysis.md) | [Hidden groups and sources](tutorial-09-hidden-groups-and-sources.md) |
| [Energy distance](../theory/statistics/energy_distance.md) | [Comparing samples with distances](tutorial-06-distances-between-observations.md) |
| [Kolmogorov–Smirnov distance](../theory/statistics/kolmogorov_smirnov_distance.md) | [Choosing how to compare two samples](tutorial-11-comparing-distributions.md) |
| [Cramér distance](../theory/statistics/cramer_distance.md) | [Choosing how to compare two samples](tutorial-11-comparing-distributions.md) |
| [Lévy distance](../theory/statistics/levy_distance.md) | [Choosing how to compare two samples](tutorial-11-comparing-distributions.md) |
| [Cramér–von Mises criterion](../theory/statistics/cramer_von_mises_criterion.md) | [Choosing how to compare two samples](tutorial-11-comparing-distributions.md) |
| [Anderson–Darling criterion](../theory/statistics/anderson_darling_criterion.md) | [Choosing how to compare two samples](tutorial-11-comparing-distributions.md) |
| [Empirical characteristic function](../theory/statistics/empirical_characteristic_function.md) | [Choosing how to compare two samples](tutorial-11-comparing-distributions.md) |
| [Kernel mean embedding](../theory/statistics/kernel_mean_embedding.md) | [Choosing how to compare two samples](tutorial-11-comparing-distributions.md) |
| [Distance correlation](../theory/statistics/distance_correlation.md) | [Comparing samples with distances](tutorial-06-distances-between-observations.md) |
| [Distance correlation matrix](../theory/statistics/distance_correlation_matrix.md) | [Comparing samples with distances](tutorial-06-distances-between-observations.md) |
| [Edgeworth expansion](../theory/probability/edgeworth_expansion.md) | [Sums of waiting times](tutorial-16-sums-of-waiting-times.md) |
| [Gram–Charlier expansion](../theory/probability/gram_charlier_expansion.md) | [Sums of waiting times](tutorial-16-sums-of-waiting-times.md) |
| [Gauss–Hermite series](../theory/probability/gauss_hermite_series.md) | [Sums of waiting times](tutorial-16-sums-of-waiting-times.md) |
| [Hellinger distance](../theory/probability/hellinger_distance.md) | [Combining several models](tutorial-17-combining-models.md) |
| [Akaike weights](../theory/probability/akaike_weights.md) | [Combining several models](tutorial-17-combining-models.md), [Distributions with heavy tails](tutorial-19-distributions-with-heavy-tails.md) |
| [Bayesian model averaging](../theory/probability/bayesian_model_averaging.md) | [Combining several models](tutorial-17-combining-models.md) |
| [Inverse error weighting](../theory/probability/inverse_error_weighting.md) | [Combining several models](tutorial-17-combining-models.md) |
| [Bates–Granger combination](../theory/probability/bates_granger_combination.md) | [Combining several models](tutorial-17-combining-models.md) |
| [Interval intersection](../theory/probability/interval_intersection.md) | [Combining several models](tutorial-17-combining-models.md) |
| [Polynomial chaos basis](../theory/probability/polynomial_chaos_basis.md) | [Combining several models](tutorial-17-combining-models.md) |
| [Dempster–Shafer combination](../theory/probability/dempster_shafer_combination.md) | [Deciding with incomplete knowledge](tutorial-18-incomplete-knowledge.md) |
| [Interval probability expectation](../theory/probability/interval_probability_expectation.md) | [Deciding with incomplete knowledge](tutorial-18-incomplete-knowledge.md) |
| [Student's t-distribution](../theory/probability/student_t_distribution.md) | [Distributions with heavy tails](tutorial-19-distributions-with-heavy-tails.md) |
| [Skewed t-distribution](../theory/probability/skewed_student_t_distribution.md) | [Distributions with heavy tails](tutorial-19-distributions-with-heavy-tails.md) |
| [Generalized error distribution](../theory/probability/generalized_error_distribution.md) | [Distributions with heavy tails](tutorial-19-distributions-with-heavy-tails.md) |
| [Johnson SU distribution](../theory/probability/johnson_su_distribution.md) | [Distributions with heavy tails](tutorial-19-distributions-with-heavy-tails.md) |
| [Generalized hyperbolic distribution](../theory/probability/generalized_hyperbolic_distribution.md) | [Distributions with heavy tails](tutorial-19-distributions-with-heavy-tails.md) |
| [Normal inverse Gaussian distribution](../theory/probability/normal_inverse_gaussian_distribution.md) | [Distributions with heavy tails](tutorial-19-distributions-with-heavy-tails.md) |
| [Stable distribution](../theory/probability/stable_distribution.md) | [Distributions with heavy tails](tutorial-19-distributions-with-heavy-tails.md) |
| [Empirical copula](../theory/probability/empirical_copula.md) | [Risks that come together](tutorial-20-dependent-risks.md) |
| [Vine copula](../theory/probability/vine_copula.md) | [Risks that come together](tutorial-20-dependent-risks.md) |
| [No-U-turn sampling](../theory/probability/no_u_turn_sampling.md) | [Learning from few data](tutorial-21-learning-from-few-data.md) |
| [Hierarchical normal model](../theory/probability/hierarchical_normal_model.md) | [Learning from few data](tutorial-21-learning-from-few-data.md) |
| [Gaussian variational inference](../theory/probability/gaussian_variational_inference.md) | [Learning from few data](tutorial-21-learning-from-few-data.md) |
| [Total variation distance](../theory/probability/total_variation_distance.md) | [Comparing changes of shares](tutorial-22-changes-of-shares.md) |
| [Bhattacharyya distance](../theory/probability/bhattacharyya_distance.md) | [Comparing changes of shares](tutorial-22-changes-of-shares.md) |
| [Minkowski distance](../theory/probability/minkowski_distance.md) | [Comparing changes of shares](tutorial-22-changes-of-shares.md) |

## Run the notebooks

You can read all notebooks with their results on GitHub, without installing anything. To run
them, you need a copy of the repository, because the PyPI package does not contain them. Follow the
[notebook setup](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/README.md#quick-start).
