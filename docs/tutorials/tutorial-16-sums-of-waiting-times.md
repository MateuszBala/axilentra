# Sums of waiting times

Find out how long several requests take together, and decide how far you can trust the resulting curve.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks).

## Simple tutorial

**Notebook:** [Finding How Long Several Requests Take Together](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-16-sums-of-waiting-times.ipynb)

You draw the density of a total time with three methods and compare them with the truth. You see why more
requests improve the result, and what to do if a curve falls below 0. The notebook needs no extras.

## Advanced tutorial

**Notebook:** [Choosing The Number Of Cumulants For Measured Times](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-16-sums-of-waiting-times-advanced.ipynb)

You have only 1000 measured times, so the cumulants are uncertain. You find out how many of them to use
without knowing the truth, and draw data with two groups, for which cumulants fail. The notebook needs the
`scipy` extra: `pip install "axilentra[scipy]"`.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Edgeworth expansion](../theory/probability/edgeworth_expansion.md): a density from cumulants, suited to
  sums of many parts.
- [Gram–Charlier expansion](../theory/probability/gram_charlier_expansion.md): the same cumulants in a different
  order, and why more of them can make the curve worse.
- [Gauss–Hermite series](../theory/probability/gauss_hermite_series.md): a density directly from data.
- [Cumulants](../theory/statistics/cumulant.md): the numbers that describe the parts and add up for a sum.
- [Kernel density estimation](../theory/statistics/kernel_density.md): a density from data that is never negative.
