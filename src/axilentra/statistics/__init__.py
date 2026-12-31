"""Statistical methods."""

from axilentra.statistics._anderson_darling_criterion import anderson_darling_criterion
from axilentra.statistics._conditional_distribution import conditional_distribution
from axilentra.statistics._conditional_quantile import conditional_quantile
from axilentra.statistics._convex_regression import convex_regression
from axilentra.statistics._correlation_matrix import correlation_matrix
from axilentra.statistics._covariance_matrix import covariance_matrix
from axilentra.statistics._cramer_distance import cramer_distance
from axilentra.statistics._cramer_von_mises_criterion import cramer_von_mises_criterion
from axilentra.statistics._cross_correlation_matrix import cross_correlation_matrix
from axilentra.statistics._cumulant import cumulant
from axilentra.statistics._distance_correlation import distance_correlation
from axilentra.statistics._distance_correlation_matrix import distance_correlation_matrix
from axilentra.statistics._empirical_characteristic_function import (
    empirical_characteristic_function,
)
from axilentra.statistics._energy_distance import energy_distance
from axilentra.statistics._expectile import expectile
from axilentra.statistics._gaussian_mixture import gaussian_mixture
from axilentra.statistics._graphical_lasso import graphical_lasso
from axilentra.statistics._heptosis import heptosis
from axilentra.statistics._hexosis import hexosis
from axilentra.statistics._hotelling_t_squared import hotelling_t_squared
from axilentra.statistics._independent_component_analysis import (
    independent_component_analysis,
)
from axilentra.statistics._interquartile_range import interquartile_range
from axilentra.statistics._isotonic_regression import isotonic_regression
from axilentra.statistics._kernel_density import kernel_density
from axilentra.statistics._kernel_mean_embedding import kernel_mean_embedding
from axilentra.statistics._kolmogorov_smirnov_distance import kolmogorov_smirnov_distance
from axilentra.statistics._kurtosis import kurtosis
from axilentra.statistics._lagged_correlation_matrix import lagged_correlation_matrix
from axilentra.statistics._ledoit_wolf_covariance import ledoit_wolf_covariance
from axilentra.statistics._lepski_selection import lepski_selection
from axilentra.statistics._levy_distance import levy_distance
from axilentra.statistics._local_polynomial_bandwidth import local_polynomial_bandwidth
from axilentra.statistics._low_rank_approximation import low_rank_approximation
from axilentra.statistics._mean import mean
from axilentra.statistics._median_absolute_deviation import median_absolute_deviation
from axilentra.statistics._minimum_covariance_determinant import minimum_covariance_determinant
from axilentra.statistics._moment_cumulant_conversion import moment_cumulant_conversion
from axilentra.statistics._nonnegative_matrix_factorization import (
    nonnegative_matrix_factorization,
)
from axilentra.statistics._octosis import octosis
from axilentra.statistics._optimal_singular_value_threshold import (
    optimal_singular_value_threshold,
)
from axilentra.statistics._pentosis import pentosis
from axilentra.statistics._principal_component_analysis import principal_component_analysis
from axilentra.statistics._quantile import quantile
from axilentra.statistics._quantile_regression import quantile_regression
from axilentra.statistics._robust_principal_component_analysis import (
    robust_principal_component_analysis,
)
from axilentra.statistics._rolling_median_absolute_deviation import (
    rolling_median_absolute_deviation,
)
from axilentra.statistics._singular_value_decomposition import singular_value_decomposition
from axilentra.statistics._singular_value_shrinkage import singular_value_shrinkage
from axilentra.statistics._skewness import skewness
from axilentra.statistics._trimmed_mean import trimmed_mean
from axilentra.statistics._zscore import zscore

__all__ = [
    "conditional_distribution",
    "conditional_quantile",
    "convex_regression",
    "correlation_matrix",
    "covariance_matrix",
    "cross_correlation_matrix",
    "lagged_correlation_matrix",
    "hotelling_t_squared",
    "cumulant",
    "skewness",
    "kurtosis",
    "pentosis",
    "hexosis",
    "heptosis",
    "octosis",
    "moment_cumulant_conversion",
    "expectile",
    "energy_distance",
    "kolmogorov_smirnov_distance",
    "cramer_distance",
    "lepski_selection",
    "levy_distance",
    "cramer_von_mises_criterion",
    "anderson_darling_criterion",
    "empirical_characteristic_function",
    "kernel_mean_embedding",
    "distance_correlation",
    "distance_correlation_matrix",
    "gaussian_mixture",
    "graphical_lasso",
    "independent_component_analysis",
    "interquartile_range",
    "isotonic_regression",
    "kernel_density",
    "ledoit_wolf_covariance",
    "local_polynomial_bandwidth",
    "low_rank_approximation",
    "mean",
    "median_absolute_deviation",
    "minimum_covariance_determinant",
    "nonnegative_matrix_factorization",
    "optimal_singular_value_threshold",
    "principal_component_analysis",
    "quantile",
    "quantile_regression",
    "robust_principal_component_analysis",
    "rolling_median_absolute_deviation",
    "singular_value_decomposition",
    "singular_value_shrinkage",
    "trimmed_mean",
    "zscore",
]
