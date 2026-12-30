# Measuring the shape of data

Describe what the mean and the standard deviation do not show, and judge how reliable the
description is.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks). They need no extras.

## Simple tutorial

**Notebook:** [Measuring The Shape Of Data With Skewness And Kurtosis](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-10-measuring-shape.ipynb)

You compare three machines with the same mean and standard deviation, make skewed costs symmetric with
a logarithm, and find the skewness of a sum from the moments in a report.

## Advanced tutorial

**Notebook:** [Judging The Filling Of Bottles From Several Nozzles](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-10-measuring-shape-advanced.ipynb)

A quality report looks harmless because it mixes eight nozzles. You find the tail of each nozzle, state
the uncertainty of the results, set a limit that comes close to the intended share, and combine groups from their
moments.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Skewness](../theory/statistics/skewness.md): asymmetry, and what one wrong value does to it.
- [Kurtosis](../theory/statistics/kurtosis.md): heavy tails, and tails that come from changing noise.
- [Pentosis, hexosis, heptosis, and octosis](../theory/statistics/higher_normalized_cumulants.md):
  the orders 5 to 8, and how much data they need.
- [Conversion between moments and cumulants](../theory/statistics/moment_cumulant_conversion.md):
  sums of quantities of which only the moments are known.
