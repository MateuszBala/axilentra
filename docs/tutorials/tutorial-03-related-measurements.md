# Relating measurements

Find related columns of a table, and recognize relations that mislead.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks).

## Simple tutorial

**Notebook:** [Relating Measurements With Covariance And Correlation](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-03-related-measurements.ipynb)

You relate the measurements of a building, compute the variance of its total power, and see how a
curved relation and one faulty reading distort a correlation.

## Advanced tutorial

**Notebook:** [Relating Measurements That Share A Daily Cycle](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-03-related-measurements-advanced.ipynb)

Outdoor temperature, heating, and machines all follow the hour of the day, so all of them are
correlated. You remove the daily cycle, find how late the heating reacts, and test the result
without assuming independent hours.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Covariance matrix](../theory/statistics/covariance_matrix.md): the variance of a sum of related
  quantities.
- [Correlation matrix](../theory/statistics/correlation_matrix.md): the relations between columns,
  and what can distort them.
