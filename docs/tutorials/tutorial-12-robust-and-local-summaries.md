# Describing data with errors and changing conditions

Describe measurements that contain errors, and answer questions of the form "what is usual if the situation is
like this one?".

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks). They need no extras.

## Simple tutorial

**Notebook:** [Describing Measurements With Errors](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-12-robust-and-local-summaries.ipynb)

You average the readings of a meter although some are wrong, follow a noise level that changes, and find the
errors with a threshold that follows the noise.

## Advanced tutorial

**Notebook:** [Planning Waiting Times From The Number Of Patients](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-12-robust-and-local-summaries-advanced.ipynb)

You estimate a waiting time that is enough for 90% of the patients, choose the size of the neighborhood with later
data, check the promise for quiet and busy times, and combine the forecasts of several hospitals.

The limit for the patients uses only similar cases, so its curve can have any shape. If it grows along a line or depends on
several quantities, [Predicting limits](tutorial-07-quantile-regression.md) needs less data.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Trimmed mean](../theory/statistics/trimmed_mean.md): an average that ignores the smallest and largest values.
- [Rolling median absolute deviation](../theory/statistics/rolling_median_absolute_deviation.md): the noise level along a series.
- [Conditional empirical distribution](../theory/statistics/conditional_distribution.md): probabilities under a condition.
- [Conditional empirical quantile](../theory/statistics/conditional_quantile.md): limits that hold for a given share of similar cases.
- [Quantile](../theory/statistics/quantile.md#combining-forecasts-with-the-median): the median of several forecasts.
