# Comparing samples with distances

Compare whole distributions, and find relations that a correlation misses.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks).

## Simple tutorial

**Notebook:** [Comparing Samples And Finding Dependence With Distances](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-06-distances-between-observations.ipynb)

Two machines make parts with the same mean and spread, but work differently. You compare them, find
a relation although the correlation is 0, and check both results with random orders.

## Advanced tutorial

**Notebook:** [Comparing Periods When Observations Depend On Each Other](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-06-distances-between-observations-advanced.ipynb)

Readings that depend on each other cause false alarms in such a check. You measure how many, repair
the test with blocks, and follow a detected change to the relation that caused it.

[Choosing how to compare two samples](tutorial-11-comparing-distributions.md) shows more methods for samples of one variable. For
one variable, the energy distance is the Cramér distance times the square root of 2, so the two are not separate evidence.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Energy distance](../theory/statistics/energy_distance.md): the comparison of two samples, with a
  permutation test.
- [Distance correlation](../theory/statistics/distance_correlation.md): relations that are not
  linear.
- [Distance correlation matrix](../theory/statistics/distance_correlation_matrix.md): a table of all
  relations, next to the ordinary correlations.
