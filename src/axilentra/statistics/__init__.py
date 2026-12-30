"""Statistical methods."""

from axilentra.statistics._correlation_matrix import correlation_matrix
from axilentra.statistics._covariance_matrix import covariance_matrix
from axilentra.statistics._cumulant import cumulant
from axilentra.statistics._distance_correlation import distance_correlation
from axilentra.statistics._distance_correlation_matrix import distance_correlation_matrix
from axilentra.statistics._energy_distance import energy_distance
from axilentra.statistics._expectile import expectile
from axilentra.statistics._interquartile_range import interquartile_range
from axilentra.statistics._kernel_density import kernel_density
from axilentra.statistics._mean import mean
from axilentra.statistics._median_absolute_deviation import median_absolute_deviation
from axilentra.statistics._principal_component_analysis import principal_component_analysis
from axilentra.statistics._quantile import quantile
from axilentra.statistics._quantile_regression import quantile_regression
from axilentra.statistics._singular_value_decomposition import singular_value_decomposition
from axilentra.statistics._zscore import zscore

__all__ = [
    "correlation_matrix",
    "covariance_matrix",
    "cumulant",
    "expectile",
    "energy_distance",
    "distance_correlation",
    "distance_correlation_matrix",
    "interquartile_range",
    "kernel_density",
    "mean",
    "median_absolute_deviation",
    "principal_component_analysis",
    "quantile",
    "quantile_regression",
    "singular_value_decomposition",
    "zscore",
]
