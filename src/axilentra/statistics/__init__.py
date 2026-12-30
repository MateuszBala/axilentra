"""Statistical methods."""

from axilentra.statistics._correlation_matrix import correlation_matrix
from axilentra.statistics._covariance_matrix import covariance_matrix
from axilentra.statistics._interquartile_range import interquartile_range
from axilentra.statistics._mean import mean
from axilentra.statistics._median_absolute_deviation import median_absolute_deviation
from axilentra.statistics._quantile import quantile
from axilentra.statistics._zscore import zscore

__all__ = [
    "correlation_matrix",
    "covariance_matrix",
    "interquartile_range",
    "mean",
    "median_absolute_deviation",
    "quantile",
    "zscore",
]
