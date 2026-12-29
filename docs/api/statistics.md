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
| `zscore` | `statistics.zscore` | `"numpy"` | [Z-score](../theory/statistics/zscore.md) |
| `covariance_matrix` | `statistics.covariance_matrix` | `"numpy"` | [Covariance matrix](../theory/statistics/covariance_matrix.md) |
| `correlation_matrix` | `statistics.correlation_matrix` | `"numpy"` | [Correlation matrix](../theory/statistics/correlation_matrix.md) |

```{eval-rst}
.. autofunction:: axilentra.statistics.mean

.. autofunction:: axilentra.statistics.quantile

.. autofunction:: axilentra.statistics.interquartile_range

.. autofunction:: axilentra.statistics.median_absolute_deviation

.. autofunction:: axilentra.statistics.zscore

.. autofunction:: axilentra.statistics.covariance_matrix

.. autofunction:: axilentra.statistics.correlation_matrix
```
