# Jupyter Notebook Index

Use this index to find worked Axilentra notebooks by topic.

## Table Of Contents

- [Setup](#setup)
- [Available Notebooks](#available-notebooks)
- [Shared Helpers](#shared-helpers)

## Setup

Follow the [Jupyter setup instructions](../README.md#quick-start) to launch JupyterLab.

## Available Notebooks

### Simple

Start here. These notebooks give the basic intuition for each topic.

| Notebook | What you learn |
| --- | --- |
| [Averaging Measurements With `mean`](simple/tutorial-01-arithmetic-mean.ipynb) | Average readings along an axis, choose a backend, and handle missing or faulty values |
| [Finding Unusual Readings With Quantiles And Z-Scores](simple/tutorial-02-unusual-readings.ipynb) | Summarize a table with quantiles, measure spread, and compare three rules for faulty readings |
| [Relating Measurements With Covariance And Correlation](simple/tutorial-03-related-measurements.ipynb) | Find related columns of a table, compute the variance of a sum, and recognize misleading correlations |
| [Summarizing Many Sensors With Principal Components](simple/tutorial-04-principal-components.ipynb) | Count the independent quantities in a table, reduce noise, and decide when to standardize |
| [Describing A Distribution With Densities, Cumulants And Expectiles](simple/tutorial-05-shape-of-a-distribution.ipynb) | Draw a density, compute the shape of a sum, and plan when errors in one direction are worse (needs the `scipy` extra) |
| [Comparing Samples And Finding Dependence With Distances](simple/tutorial-06-distances-between-observations.ipynb) | Compare whole distributions, find relations that are not linear, and test both with random orders |
| [Predicting Limits With Quantile Regression](simple/tutorial-07-quantile-regression.ipynb) | Fit a delivery time that is kept in 90% of cases, check it on new data, and see what an extreme value does (needs the `scipy` extra) |
| [Covariance Matrices For Faulty, Few, And Many Measurements](simple/tutorial-08-covariance-estimates.ipynb) | Find faulty rows, estimate from few rows, and separate direct from indirect relations (needs the `scipy` and `scikit-learn` extras) |

### Advanced

These notebooks will use more data and problems whose interpretation is less obvious. None has
been written yet.

To write a new one, start from [`template.ipynb`](template.ipynb) and follow the
[contributor instructions](../README.md#writing-a-tutorial). Add a link and a
short description here when you publish a notebook.

## Shared Helpers

The [notebook tools](tools/README.md) cover local output paths, environment
information, and plotting. Store generated files under `.tmp/` and keep
tutorial datasets out of the repository.