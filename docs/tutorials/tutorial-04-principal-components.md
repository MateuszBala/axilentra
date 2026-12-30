# Summarizing many sensors

Reduce a wide table to the few quantities behind it.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks).

## Simple tutorial

**Notebook:** [Summarizing Many Sensors With Principal Components](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-04-principal-components.ipynb)

Six sensors watch one machine. You count the components that describe them, interpret components and
scores, reduce noise, and decide when to standardize.

## Advanced tutorial

**Notebook:** [Choosing The Number Of Principal Components](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-04-principal-components-advanced.ipynb)

Twelve noisy sensors have different units, and two common rules for the number of components
disagree. You choose the number by predicting sensors that were left out, apply the components to
new data, and recognize one that describes only a faulty value.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Principal component analysis](../theory/statistics/principal_component_analysis.md): the
  components of the sensors, their number, and noise reduction.
- [Singular value decomposition](../theory/statistics/singular_value_decomposition.md): a column
  that only repeats others, and the calculation behind the components.
- [Z-score](../theory/statistics/zscore.md): variables with different units on a common scale.
