"""Statistical methods."""

from axilentra.statistics._interquartile_range import interquartile_range
from axilentra.statistics._mean import mean
from axilentra.statistics._median_absolute_deviation import median_absolute_deviation
from axilentra.statistics._quantile import quantile
from axilentra.statistics._zscore import zscore

__all__ = ["interquartile_range", "mean", "median_absolute_deviation", "quantile", "zscore"]
