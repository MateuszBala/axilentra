# Changelog

This file records user-facing changes to Axilentra. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/). During the `0.x` development
series, the public API may change between releases.

## [Unreleased]

### Added

- `axilentra.probability.total_variation_distance`: the share of probability that differs between two
  discrete distributions (#59).
- `axilentra.probability.bhattacharyya_distance`: how little two discrete distributions overlap. It is
  infinite if they have no common cell (#59).
- `axilentra.probability.minkowski_distance`: how much two discrete distributions differ, for a power from 1
  to infinity. With the widths of the cells, it compares densities (#59).
- `axilentra.array_tools.check_distribution_pair`: a shared check of two discrete distributions (#59).

## [0.5.0] - 2027-01-02

This release adds the module `axilentra.probability` with 24 methods: probability distributions, copulas,
approximations of a density, weights for several models, uncertain knowledge, and Bayesian models. New guides
explain copulas, the choice between BIC and AIC, and the Bayesian methods step by step. Ten methods need an
optional extra: `scipy`, `pyvinecopulib`, or `pymc`. Python 3.12 is no longer supported. No function was removed.

### Added

- `axilentra.probability`: a new module with methods for probability distributions and
  uncertainty (#49).
- `axilentra.probability.edgeworth_expansion` and
  `axilentra.probability.gram_charlier_expansion`: an approximate density from cumulants. They
  accept at most 90 cumulants, and raise `ValueError` if rounding errors could spoil the result (#49).
- `axilentra.probability.gauss_hermite_series`: an estimate of a density from data by a sum of
  Hermite functions (#49).
- `axilentra.probability.akaike_weights`, `axilentra.probability.inverse_error_weighting`, and
  `axilentra.probability.bates_granger_combination`: weights for a combination of several models (#50).
- `axilentra.probability.bayesian_model_averaging`: the mean and the variance of several models
  together, returned as `axilentra.results.BayesianModelAveraging`. It is also the method for the
  catalog entry C0050 (#50).
- `axilentra.probability.interval_intersection`: the numbers that belong to all given intervals,
  returned as `axilentra.results.Interval` (#50).
- `axilentra.probability.hellinger_distance`: how much two discrete distributions differ (#50).
- `axilentra.probability.polynomial_chaos_basis`: the polynomials of a polynomial chaos expansion,
  returned as `axilentra.results.PolynomialChaosBasis` (#50).
- `axilentra.probability.dempster_shafer_combination`: the combined evidence of independent
  sources about sets of outcomes, returned as `axilentra.results.DempsterShaferCombination` (#51).
- `axilentra.probability.interval_probability_expectation`: the limits of an expected value if
  probabilities are known only as intervals, returned as `axilentra.results.Interval` (#51).
- `axilentra.probability.student_t_distribution`, `axilentra.probability.skewed_student_t_distribution`,
  `axilentra.probability.generalized_error_distribution`, `axilentra.probability.johnson_su_distribution`,
  `axilentra.probability.generalized_hyperbolic_distribution`, and
  `axilentra.probability.normal_inverse_gaussian_distribution`: distributions of one variable. They
  return `axilentra.results.Distribution` and need the extra `scipy` (#52).
- `axilentra.probability.stable_distribution`: stable distributions, also for the catalog entry C0581.
  The default backend is an own algorithm that needs only NumPy. The backend `"scipy"` is optional (#52).
- `axilentra.probability.distribution_density`, `axilentra.probability.distribution_cumulative`, and
  `axilentra.probability.distribution_quantile`: the density, the probability of a value up to a
  point, and the quantile of such a distribution (#52).
- `axilentra.probability.empirical_copula`: how often several variables are low at the same time. It is
  also the method for the catalog entry C0096 (#53).
- `axilentra.probability.vine_copula`: a model of the dependence of several variables, with one copula
  for each pair. It returns `axilentra.results.VineCopula`, which contains an
  `axilentra.results.VinePair` for each pair, and needs the new extra `pyvinecopulib` (#53).
- `axilentra.probability.no_u_turn_sampling`: draws from the posterior distribution of a PyMC model, and
  checks of their reliability, returned as `axilentra.results.MarkovChainSample`. It needs the new extra
  `pymc`. This extra does not work with NumPy 2.6 yet, so its installation replaces a newer NumPy with
  version 2.5 (#54).
- `axilentra.probability.hierarchical_normal_model`: better estimates for similar groups, such as
  schools or studies, returned as `axilentra.results.HierarchicalNormalModel`. It needs the extra `pymc`
  (#54).
- `axilentra.probability.gaussian_variational_inference`: a normal approximation of the posterior
  distribution of a PyMC model, returned as `axilentra.results.GaussianVariationalInference`. It needs
  the extra `pymc` (#54).
- `axilentra.errors.ConvergenceWarning`: a warning that the result of an iterative calculation may be
  inaccurate (#54).
- The attribute `result` of `axilentra.errors.ConvergenceError`: the unreliable result, for methods that
  document it (#54).
- `axilentra.array_tools.check_distribution` and `axilentra.array_tools.PROBABILITY_TOLERANCE`: a
  check of probabilities that must have the sum 1, and its tolerance (#50).
- `axilentra.array_tools.check_choice` and `axilentra.array_tools.to_double_array`: a check of an option
  given as text, and a conversion that rejects booleans (#56).
- `axilentra.array_tools.scale_sample_and_points`: a sample and points relative to the mean and
  the spread of the sample, without overflow (#49).

### Changed

- **BREAKING:** Axilentra needs Python 3.13 or newer. Python 3.12 is no longer supported, because it has
  received only security fixes since April 2025. With Python 3.12, `pip` and `uv` install version 0.4.0, which
  has no `axilentra.probability`. To use newer versions, create an environment with Python 3.13 or 3.14 (#57).
- The error messages for an empty sample, for a single number instead of a sequence, for rows of
  different lengths, and for text are clearer (#49).
- `axilentra.array_tools.check_single_variable` and `axilentra.array_tools.check_table` have the new
  optional parameter `advice` for the error message (#51).
- `axilentra.array_tools.to_real_array` converts a pandas table with the data type `boolean` to booleans, and
  not to `float64`, as for a NumPy array of booleans (#56).

### Fixed

- `axilentra.statistics.kernel_density` returned 0 at a point whose difference from the mean
  exceeds double precision, although the density is larger than 0 (#49).
- With NumPy 2.1 and 2.2, arguments that must be integers, such as `axis`, accepted the NumPy booleans
  `numpy.True_` and `numpy.False_`. They now raise `TypeError`, as with newer versions of NumPy (#53).

## [0.4.0] - 2026-12-31

This release adds 30 statistical methods for the shape of data, comparisons of two samples, robust and
conditional summaries, relations with a delay, simple structure in tables, and curves with a known shape.
Three of them need an optional extra: `isotonic_regression` and `convex_regression` need `scipy`, and
`nonnegative_matrix_factorization` needs `scikit-learn`. Existing functions keep their signatures.

### Added

- `axilentra.statistics.skewness` and `axilentra.statistics.kurtosis`: the asymmetry of data
  and the weight of their tails. The kurtosis of a normal distribution is 0
  (#41).
- `axilentra.statistics.pentosis`, `axilentra.statistics.hexosis`,
  `axilentra.statistics.heptosis`, and `axilentra.statistics.octosis`: the normalized cumulants
  of the orders 5 to 8. They need a lot of data (#41).
- `axilentra.statistics.moment_cumulant_conversion`: cumulants from moments, and moments from
  cumulants (#41).
- `axilentra.array_tools.moments_of_deviations`, `axilentra.array_tools.moments_to_cumulants`, and
  `axilentra.array_tools.cumulants_to_moments`: the shared calculations of these methods
  (#41).
- `axilentra.statistics.kolmogorov_smirnov_distance`, `axilentra.statistics.cramer_distance`, and
  `axilentra.statistics.levy_distance`: distances between the distributions of two samples of one
  variable
  (#42).
- `axilentra.statistics.cramer_von_mises_criterion` and
  `axilentra.statistics.anderson_darling_criterion`: two-sample criteria that depend only on the
  order of the values. They return no p-value
  (#42).
- `axilentra.statistics.empirical_characteristic_function`: the characteristic function of a sample
  (#42).
- `axilentra.statistics.kernel_mean_embedding`: the mean similarity between a sample and given
  points, with a Gaussian or Laplacian kernel
  (#42).
- `axilentra.statistics.trimmed_mean`: the mean without the smallest and largest values. A product of the
  proportion and the number of values that is an integer except for rounding counts as this integer, unlike
  in `scipy.stats.trim_mean`
  (#43).
- `axilentra.statistics.rolling_median_absolute_deviation`: the median absolute deviation of each full window
  of a series
  (#43).
- `axilentra.statistics.conditional_distribution` and `axilentra.statistics.conditional_quantile`: the
  distribution and the quantiles of `y` among observations with a similar `x`
  (#43).
- The catalog entries Median Ensemble (E0279) and one-variable quantile regression (C0502) are covered by
  `axilentra.statistics.quantile` and `axilentra.statistics.quantile_regression`
  (#43).
- `axilentra.array_tools.to_numbers` and `axilentra.array_tools.check_single_variable`: shared checks of
  points and samples. `axilentra.array_tools.check_number` accepts a smallest allowed value
  (#43).
- `axilentra.statistics.cross_correlation_matrix`: the Pearson correlations between the columns of two
  tables
  (#44).
- `axilentra.statistics.lagged_correlation_matrix`: correlations between the columns of a table with one or
  several time lags. It also covers the catalog entry for a single lag (C0349)
  (#44).
- `axilentra.statistics.hotelling_t_squared`: a comparison of the mean of several variables with given
  numbers. It returns the statistic, not a p-value
  (#44).
- `axilentra.array_tools.normalize_deviations` and `axilentra.array_tools.check_table`: shared parts of
  these methods
  (#44).
- `axilentra.statistics.low_rank_approximation`: the closest matrix of a given rank
  (#45).
- `axilentra.statistics.optimal_singular_value_threshold`: the smallest singular value worth keeping in noisy
  data. The noise level is estimated if it is not given
  (#45).
- `axilentra.statistics.singular_value_shrinkage`: an estimate of a matrix of low rank from noisy data
  (#45).
- `axilentra.statistics.robust_principal_component_analysis` and
  `axilentra.results.RobustPrincipalComponentAnalysis`: a matrix split into a part of low rank and a
  part with few errors
  (#45).
- `axilentra.statistics.nonnegative_matrix_factorization` and
  `axilentra.results.NonnegativeMatrixFactorization`: a table as a sum of parts without negative numbers.
  It needs the `scikit-learn` extra
  (#45).
- `axilentra.statistics.isotonic_regression`: a curve through noisy data that never falls, or never rises.
  It needs the `scipy` extra
  (#46).
- `axilentra.statistics.convex_regression`: a curve that bends in only one direction. It needs the `scipy`
  extra
  (#46).
- `axilentra.statistics.lepski_selection`: the widest window up to which all estimates agree
  (#46).
- `axilentra.statistics.local_polynomial_bandwidth` and
  `axilentra.results.LocalPolynomialBandwidth`: the window width that best predicts observations from
  their neighbors
  (#46).
- `axilentra.array_tools.fit_local_polynomials`: weighted polynomials for the neighbors of many points
  (#46).
- The catalog entries Truncated SVD (E0284) and PCA Reconstruction (E0281) are covered by
  `axilentra.statistics.singular_value_decomposition` and
  `axilentra.statistics.principal_component_analysis`
  (#45).
- `axilentra.array_tools.compare_distribution_functions`,
  `axilentra.array_tools.integrate_squared_difference`, and
  `axilentra.array_tools.to_sample_and_points`: the shared calculations and checks of these methods
  (#42).

### Changed

- Errors about an unsupported number of dimensions name the supported numbers
  (#47).
- Errors about an unsupported type name the wrong argument, such as `mean` or `y`, instead of `values`, in the
  methods with several inputs. `axilentra.array_tools.check_declared_type`,
  `axilentra.array_tools.check_real_elements`, `axilentra.array_tools.count_dimensions`, and
  `axilentra.array_tools.to_real_array` accept this name
  (#44).

### Fixed

- `axilentra.statistics.correlation_matrix` and `axilentra.statistics.covariance_matrix` no longer raise
  `FloatingPointError` for numbers near the smallest double after `numpy.seterr(all="raise")`
  (#44).
- `axilentra.statistics.energy_distance` of one variable gave 0 or an inaccurate result if the samples
  differed only in values about 300 orders of magnitude smaller than the largest one.
  Other results change by at most a few units in the last digit. One call takes about 0.02 ms longer, and
  large samples without equal values take about 10% more time and 40% more memory
  (#42).
- `axilentra.statistics.quantile_regression` raises `TypeError` instead of `ValueError` if `y` is `None`, an iterator, or
  another unsupported type, as documented
  (#47).
- `axilentra.statistics.cumulant` of order 1 no longer raises `FloatingPointError` for numbers near the smallest
  double after `numpy.seterr(under="raise")`
  (#47).
- `axilentra.statistics.gaussian_mixture`, `axilentra.statistics.graphical_lasso`, and
  `axilentra.statistics.independent_component_analysis` with `"picard"` no longer leave the warning filters of
  the program changed if several threads call them. The threads now wait for each other in these steps
  (#47).
- `axilentra.statistics.energy_distance` no longer raises `FloatingPointError` for valid samples after
  `numpy.seterr(under="raise")`
  (#42).

## [0.3.0] - 2026-12-30

This release adds 20 statistical methods, from quantiles to independent component analysis.
Some of them need the new optional extras `scipy`, `scikit-learn`, or `picard`. Existing
functions are unchanged.

### Added

- `axilentra.statistics.quantile`: quantiles with linear interpolation, for one or
  several probabilities (#26).
- `axilentra.statistics.interquartile_range` and
  `axilentra.statistics.median_absolute_deviation`: measures of spread that resist
  extreme values. They are not scaled to estimate a standard deviation
  (#26).
- `axilentra.statistics.zscore`: deviations from the mean in standard deviations
  (#26).
- `axilentra.statistics.covariance_matrix` and
  `axilentra.statistics.correlation_matrix`: relations between the columns of a
  table whose rows are observations (#27).
- `axilentra.statistics.singular_value_decomposition` and
  `axilentra.statistics.principal_component_analysis`, with the result types
  `SingularValueDecomposition` and `PrincipalComponentAnalysis` in
  `axilentra.results` (#28).
- `axilentra.statistics.cumulant`: cumulants of any order (#29).
- `axilentra.statistics.expectile` and `axilentra.statistics.kernel_density`, based
  on SciPy (#29).
- `axilentra.statistics.quantile_regression`, based on SciPy, with the result type
  `axilentra.results.QuantileRegression`: linear models for a quantile of a response
  (#32).
- `axilentra.errors.ConvergenceError` for calculations that end without a solution
  (#32).
- `axilentra.statistics.ledoit_wolf_covariance` and
  `axilentra.statistics.graphical_lasso`, based on scikit-learn: covariance matrices for
  few observations, and with zeros in their inverse (#33).
- `axilentra.statistics.minimum_covariance_determinant`, which uses SciPy: a center and a
  covariance matrix that resist outliers, and the distance of each observation (#33).
- `axilentra.statistics.gaussian_mixture`, based on scikit-learn: groups with normal
  distributions, and the probability that an observation belongs to each (#36).
- `axilentra.statistics.independent_component_analysis`: independent sources of mixed
  quantities, with a NumPy backend that also uses the asymmetry of the sources, and the
  Picard-O algorithm as an alternative (#36, #37).
- The result types `GaussianMixture` and `IndependentComponentAnalysis` in
  `axilentra.results` (#36).
- The result types `LedoitWolfCovariance`, `MinimumCovarianceDeterminant`, and
  `GraphicalLasso` in `axilentra.results` (#33).
- The `scikit-learn` extra, which installs scikit-learn 1.8.0 or newer for the methods that
  need it. scikit-learn stays optional (#33).
- The `picard` extra, which installs python-picard 0.8.1 or newer for the alternative backend
  of the independent component analysis. It stays optional (#37).
- The `scipy` extra, which installs SciPy 1.18.0 or newer for the methods that need
  it. SciPy stays optional (#29).
- `axilentra.statistics.energy_distance`: a distance between the distributions of two
  samples, for one or several variables (#30).
- `axilentra.statistics.distance_correlation` and
  `axilentra.statistics.distance_correlation_matrix`: a measure of dependence that also
  finds relations that are not linear (#30).
- `axilentra.array_tools`: `check_integer`, `check_probabilities`, and
  `check_overflow` (#26); `to_observations` and `scale_deviations`
  (#27); `check_finite` (#28);
  `check_number` (#29); `to_sample`, `scale_to_unit`, and `pairwise_distances`
  (#30).

## [0.2.2] - 2026-12-29

This release corrects wrong means of numbers mixed with times, restores support
for pandas tables with nullable columns, and makes NumPy a required dependency.

### Added

- `axilentra.array_tools`: experimental functions that check and convert numerical
  input, such as `to_real_array`. The methods of Axilentra use them (#23).

### Changed

- **BREAKING:** NumPy 2.1 or newer is now a required dependency. The `numpy`
  extra is empty; `axilentra[numpy]` still works, but `axilentra` is enough.
  In `axilentra.registry`, the `"numpy"` backend of `statistics.mean` no longer
  has a `dependency` (#24).
- `axilentra.statistics.mean`: the `"numpy"` backend always searches lists for
  masked arrays and times, not only when `numpy.ma` is loaded. This makes
  lists slower; arrays are not affected (#24).

### Fixed

- `axilentra.statistics.mean`: the `"numpy"` backend again accepts a pandas
  `DataFrame` with several columns of which at least one has a nullable type,
  such as `Int64`, if every value is a number. Version 0.2.1 raised `TypeError`.
  The same applies to other objects whose `__array__` method returns an object
  array of numbers (#19).
- `axilentra.statistics.mean`: the error for an unsupported value in such data
  names the type of the value, for example `NAType` (#19).
- `axilentra.statistics.mean`: the `"numpy"` backend rejects times in a list with
  numbers. Earlier versions could average times such as `timedelta64[ns]` and
  `datetime64[ns]` as plain integers without a unit, for example in
  `mean([[1.0, 2.0], times], backend="numpy")`. Check the results of such calls (#22).
- `axilentra.statistics.mean`: a pandas `DataFrame` with labels such as `dtype` and
  `kind` no longer causes an unrelated error (#22).

## [0.2.1] - 2026-12-29

This patch release makes `axilentra.statistics.mean` stricter with unusual input
and lets type checkers use the annotations of the package.

### Added

- The package includes the `py.typed` marker, so type checkers use its type
  annotations (#16). The `axis` parameter of `axilentra.statistics.mean` is annotated
  to accept NumPy integers, which already worked.

### Changed

- **BREAKING:** `axilentra.statistics.mean`: the `"numpy"` backend now raises
  `TypeError` for masked arrays and object arrays that an `__array__` method
  returns, and for object arrays inside a sequence. Version 0.2.0 could return a
  value for such data, although the documentation does not allow it. A pandas
  `DataFrame` with several columns is affected if at least one has a nullable
  type, such as `Int64`, because pandas converts it to an object array (#16).
  Migration: convert the data first, for example with
  `frame.to_numpy(dtype=float)` or `array.astype(float)`.
- `axilentra.statistics.mean`: the `"numpy"` backend is faster for lists with
  many short rows when `numpy.ma` is loaded (#16).

### Fixed

- `axilentra.statistics.mean`: the `"native"` backend no longer returns `NaN`
  when an input element raises `ValueError`; the error is passed on. It also
  accepts zero-dimensional arrays as elements, like the `"numpy"` backend (#16).
- `axilentra.statistics.mean`: the `"numpy"` backend accepts integers beyond 64
  bits next to zero-dimensional arrays (#16).

## [0.2.0] - 2026-12-29

First release with a numerical method, the arithmetic mean, and with selectable
backends. The new interfaces are experimental.

### Added

- `axilentra.registry`: experimental, read-only functions `list_methods()` and
  `get_method()` that describe the provided methods and their backends without
  importing optional dependencies (#8).
- `axilentra.errors.UnknownMethodError`: an experimental error raised when no
  available method has the requested identifier (#8).
- `axilentra.errors.UnknownBackendError` and
  `axilentra.errors.UnsupportedCapabilityError`: experimental errors for an
  unknown backend and for a call that the selected backend does not support
  (#9).
- `axilentra.statistics.mean`: the arithmetic mean, the first numerical method
  (experimental). The default `"native"` backend needs no other package and
  avoids the accumulation of rounding errors. The `"numpy"` backend supports
  several dimensions and an `axis` (#10).
- The `numpy` extra, which installs NumPy 2.1 or newer:
  `python -m pip install "axilentra[numpy]"` (#10).

### Changed

- `axilentra.errors.BackendUnavailableError` now means that the optional
  dependency of a backend is not installed (#9).

## [0.1.0] - 2026-12-29

First release of the project foundation. It contains experimental interfaces
only; no numerical methods or computational backends are provided yet.

### Added

- `axilentra.vectorization_checks`: experimental diagnostics that look for
  signs of unvectorized array code. They use only the standard library and are
  heuristics, not proofs of vectorization.
- `axilentra.errors.AxilentraError` and
  `axilentra.errors.BackendUnavailableError`: experimental error types. No
  backend raises them yet.
- `axilentra.results.OptimizationResult`: an experimental type for successful
  optimization results. No optimization method returns it yet.
