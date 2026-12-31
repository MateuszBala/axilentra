# Predicting limits

Predict a limit that is kept in 90% of cases, instead of an average.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks). The notebooks need the `scipy` extra: `pip install
"axilentra[scipy]"`.

## Simple tutorial

**Notebook:** [Predicting Limits With Quantile Regression](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-07-quantile-regression.ipynb)

You fit the median and a 90% limit for the delivery time over the distance, check on new data how
often the limit is kept, and compare the effect of an extreme value with least squares.

## Advanced tutorial

**Notebook:** [Promising Delivery Times For Different Situations](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-07-quantile-regression-advanced.ipynb)

A promise can be kept on average and still fail in the rush hour. You check it for each group, let a
second variable change the slope, and see where such a model has too little data.

This method needs a formula for the limit, such as a straight line. If you do not know one, but have many similar cases, see
[Describing data with errors and changing conditions](tutorial-12-robust-and-local-summaries.md).

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Quantile regression](../theory/statistics/quantile_regression.md): delivery times that depend on
  the distance and the traffic.
