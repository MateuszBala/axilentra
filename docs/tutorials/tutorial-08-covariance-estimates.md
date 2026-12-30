# Covariance for difficult data

Estimate relations from data with faults, from few rows, and between many variables.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks). The notebooks need the `scipy` and `scikit-learn` extras:
`pip install "axilentra[scipy,scikit-learn]"`.

## Simple tutorial

**Notebook:** [Covariance Matrices For Faulty, Few, And Many Measurements](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-08-covariance-estimates.ipynb)

Six sensors sit along a pipe. You find faulty rows, estimate a covariance matrix from few rows,
separate direct from indirect relations, and choose between the three estimates.

## Advanced tutorial

**Notebook:** [From Faulty Readings To A Monitoring Rule](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-08-covariance-estimates-advanced.ipynb)

On a branched pipe, all three problems occur together, and the order of the steps decides the
result. You clean the data first, find the connections, and monitor the pipe after a rebuild with
few new readings.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Covariance matrix](../theory/statistics/covariance_matrix.md): the usual estimate, and where it
  fails.
- [Ledoit–Wolf covariance](../theory/statistics/ledoit_wolf_covariance.md): an estimate from few
  rows.
- [Minimum covariance determinant](../theory/statistics/minimum_covariance_determinant.md): faulty
  rows that are found by their distance.
- [Graphical LASSO](../theory/statistics/graphical_lasso.md): direct connections between sensors.
