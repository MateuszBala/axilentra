# Describing a distribution

Look at the shape of data, and not only at their mean.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks). The notebooks need the `scipy` extra: `pip install
"axilentra[scipy]"`.

## Simple tutorial

**Notebook:** [Describing A Distribution With Densities, Cumulants And Expectiles](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-05-shape-of-a-distribution.ipynb)

You draw the density of repair times, choose its bandwidth, describe a total with cumulants, and
plan with an expectile when delays cost more than idle time.

## Advanced tutorial

**Notebook:** [Planning A Budget For Rare Large Costs](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-05-shape-of-a-distribution-advanced.ipynb)

Most repairs cost little, a few cost a lot, and storms cause many on one day. You estimate a density
for skewed positive data, set a limit for a monthly total, and see how much is missing if repairs
are wrongly treated as independent.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Kernel density estimation](../theory/statistics/kernel_density.md): the density of skewed data,
  and the choice of the bandwidth.
- [Cumulants](../theory/statistics/cumulant.md): the mean, variance, and asymmetry of a total.
- [Expectiles](../theory/statistics/expectile.md): a plan for errors that are worse in one
  direction.
