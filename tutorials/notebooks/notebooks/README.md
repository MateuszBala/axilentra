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
| [Finding Hidden Groups And Separating Mixed Signals](simple/tutorial-09-hidden-groups-and-sources.ipynb) | Find groups without labels, choose their number, and separate two mixed signals (needs the `scikit-learn` extra) |
| [Measuring The Shape Of Data With Skewness And Kurtosis](simple/tutorial-10-measuring-shape.ipynb) | Measure asymmetry and heavy tails, make skewed data symmetric, and use the moments in a report |
| [Choosing How To Compare Two Samples](simple/tutorial-11-comparing-distributions.ipynb) | Compare five measures of the difference between two samples, and test a small slowdown with random divisions |
| [Describing Measurements With Errors](simple/tutorial-12-robust-and-local-summaries.ipynb) | Average readings that contain errors, follow a changing noise level, and find the errors |
| [Finding How Long A Reaction Takes](simple/tutorial-13-relations-with-a-delay.ipynb) | Relate two tables, search for a delay with lagged correlations, and check it |
| [Cleaning A Table That Follows A Few Patterns](simple/tutorial-14-simple-structure-in-tables.ipynb) | Find the number of patterns in a noisy table, reduce the noise, and repair wrong readings |
| [Drawing A Curve Through Noisy Measurements](simple/tutorial-15-curves-with-known-shape.ipynb) | Fit curves from their direction, their shape, or their smoothness, and see what wrong knowledge does (needs the `scipy` extra) |
| [Finding How Long Several Requests Take Together](simple/tutorial-16-sums-of-waiting-times.ipynb) | Draw the density of a total from the cumulants of its parts, compare three methods, and handle negative values |
| [Combining Three Weather Forecasts](simple/tutorial-17-combining-models.ipynb) | Weight forecasts by their past errors, judge them on new days, and find where several ranges agree |
| [Finding A Fault With Incomplete Evidence](simple/tutorial-18-incomplete-knowledge.ipynb) | Combine two sensors that each point to several faults, and find the limits of an expected profit from ranges of probabilities |
| [Estimating How Rare A Large Loss Is](simple/tutorial-19-distributions-with-heavy-tails.ipynb) | Compare the normal distribution with one that has heavy tails, find limits, and check them with data (needs the `scipy` extra) |
| [Do Strong Wind And High Waves Come Together?](simple/tutorial-20-dependent-risks.ipynb) | Count how often two quantities are extreme on the same day, and compare the result with chance |
| [Will The New Seals Hold?](simple/tutorial-21-learning-from-few-data.ipynb) | Learn a failure rate from 60 tests with a model in PyMC, draw a curve with its uncertainty, and decide (needs the `pymc` extra) |
| [Which Shop Changed The Most?](simple/tutorial-22-changes-of-shares.ipynb) | Compare shares with three distances, and choose the one that fits your question |

### Advanced

Continue here after the simple notebook with the same number. These notebooks use more data and
problems whose interpretation is less obvious.

| Notebook | What you learn |
| --- | --- |
| [Averaging A Year Of Readings With Gaps](advanced/tutorial-01-arithmetic-mean-advanced.ipynb) | Average data whose gaps depend on the values, state limits, and judge how exact the mean is |
| [Finding Faults In Data That Change](advanced/tutorial-02-unusual-readings-advanced.ipynb) | Compare readings with their neighborhood, weigh missed faults against false alarms, and find a stuck sensor |
| [Relating Measurements That Share A Daily Cycle](advanced/tutorial-03-related-measurements-advanced.ipynb) | Remove a common daily cycle, find a delay, and compare it with chance |
| [Choosing The Number Of Principal Components](advanced/tutorial-04-principal-components-advanced.ipynb) | Choose the number of components on new data, and recognize a component made by one wrong value |
| [Planning A Budget For Rare Large Costs](advanced/tutorial-05-shape-of-a-distribution-advanced.ipynb) | Estimate a skewed density, set a limit for a total, and see what wrongly assumed independence costs (needs the `scipy` extra) |
| [Comparing Periods When Observations Depend On Each Other](advanced/tutorial-06-distances-between-observations-advanced.ipynb) | Repair a test for observations that depend on each other, and find the relation that changed |
| [Promising Delivery Times For Different Situations](advanced/tutorial-07-quantile-regression-advanced.ipynb) | Check a promise for every group, let one variable change the slope of another, and find crossing lines (needs the `scipy` extra) |
| [From Faulty Readings To A Monitoring Rule](advanced/tutorial-08-covariance-estimates-advanced.ipynb) | Combine three estimates in the right order: clean, find connections, and monitor with few readings (needs the `scipy` and `scikit-learn` extras) |
| [Finding The States Of A Machine Behind Mixed Sensors](advanced/tutorial-09-hidden-groups-and-sources-advanced.ipynb) | Separate the sources of five sensors before looking for groups, and apply the model to new readings (needs the `scikit-learn` extra) |
| [Judging The Filling Of Bottles From Several Nozzles](advanced/tutorial-10-measuring-shape-advanced.ipynb) | Recognize that a mixture hides the shape of its groups, state uncertainties, and correct a limit for the skewness |
| [Checking A Replacement For A River Sensor](advanced/tutorial-11-comparing-distributions-advanced.ipynb) | Find hidden rounding, test the tails, and use a second variable to tell a faulty sensor from a changed river |
| [Planning Waiting Times From The Number Of Patients](advanced/tutorial-12-robust-and-local-summaries-advanced.ipynb) | Estimate probabilities and quantiles under a condition, choose the radius with later data, and combine forecasts |
| [Checking Relations In Slowly Changing Data](advanced/tutorial-13-relations-with-a-delay-advanced.ipynb) | Avoid false alarms from slow changes, confirm a delay, and compare several means with targets (needs the `scipy` extra) |
| [Finding The Sources Behind Air Pollution](advanced/tutorial-14-simple-structure-in-tables-advanced.ipynb) | Repair wrong readings and unequal errors, count the sources of a mixture, and find them without negative numbers (needs the `scikit-learn` extra) |
| [Removing Noise But Keeping Jumps](advanced/tutorial-15-curves-with-known-shape-advanced.ipynb) | Estimate the noise, choose a window for each minute, and find a threshold by simulation |
| [Choosing The Number Of Cumulants For Measured Times](advanced/tutorial-16-sums-of-waiting-times-advanced.ipynb) | Choose the number of measured cumulants without knowing the truth, and draw data with two groups (needs the `scipy` extra) |
| [Choosing Between Curves, Or Using All Of Them](advanced/tutorial-17-combining-models-advanced.ipynb) | Weight models of different complexity, combine their predictions with an honest uncertainty, and find which input matters most |
| [Deciding When The Sources Contradict Each Other](advanced/tutorial-18-incomplete-knowledge-advanced.ipynb) | Weaken a source that sometimes says nothing useful, recognize evidence counted twice, and compare decisions whose limits overlap |
| [Choosing A Distribution For Extreme Values](advanced/tutorial-19-distributions-with-heavy-tails-advanced.ipynb) | Find the parameters of seven distributions, compare them on new days, and add up days and very large claims (needs the `scipy` extra) |
| [Planning For A Storm: How Many Ferries Are Late Together?](advanced/tutorial-20-dependent-risks-advanced.ipynb) | Build a model of four related columns, choose its structure and its criterion, check it, and turn it into a decision (needs the `pyvinecopulib` and `scipy` extras) |
| [Which School Has The Best Course?](advanced/tutorial-21-learning-from-few-data-advanced.ipynb) | Combine uncertain results of eight schools, write the same model in two forms, and find out why one of them fails (needs the `pymc` extra) |
| [Two Clinics With Different Reports](advanced/tutorial-22-changes-of-shares-advanced.ipynb) | Compare reports with cells of different widths, separate a change from chance, and plan the number of observations |

To write a new one, start from [`template.ipynb`](template.ipynb) and follow the
[contributor instructions](../README.md#writing-a-tutorial). Add a link and a
short description here when you publish a notebook.

## Shared Helpers

The [notebook tools](tools/README.md) cover local output paths, environment
information, and plotting. Store generated files under `.tmp/` and keep
tutorial datasets out of the repository.