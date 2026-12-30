# Finding unusual readings

Find faulty readings, even if they distort the measure of what is usual.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks).

## Simple tutorial

**Notebook:** [Finding Unusual Readings With Quantiles And Z-Scores](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-02-unusual-readings.ipynb)

You summarize a table of temperature readings with quantiles, measure its spread in two ways, and
compare three rules for faulty readings. One of them misses a fault that the others find.

## Advanced tutorial

**Notebook:** [Finding Faults In Data That Change](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-02-unusual-readings-advanced.ipynb)

A pump switches between two states and warms up, so rules for constant data find none of its faults.
You compare each reading with its neighborhood, weigh missed faults against false alarms, and find a
sensor that got stuck.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Quantiles](../theory/statistics/quantile.md): a summary of the readings, column by column.
- [Interquartile range](../theory/statistics/interquartile_range.md): the limits of a rule for
  faulty readings.
- [Median absolute deviation](../theory/statistics/median_absolute_deviation.md): a rule that
  extreme values hardly influence.
- [Z-score](../theory/statistics/zscore.md): a simple rule, and why it can miss a fault.
