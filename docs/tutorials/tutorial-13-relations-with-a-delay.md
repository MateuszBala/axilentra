# Finding relations with a delay

Find out how much later one quantity reacts to another, and learn when such a relation is only an accident.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks).

## Simple tutorial

**Notebook:** [Finding How Long A Reaction Takes](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-13-relations-with-a-delay.ipynb)

You measure how many hours after the rain a river rises in two places. The notebook needs no extras.

## Advanced tutorial

**Notebook:** [Checking Relations In Slowly Changing Data](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-13-relations-with-a-delay-advanced.ipynb)

You find the only real relation among three slowly changing quantities, confirm it with later data, and check whether their means still
meet the targets. The notebook needs the `scipy` extra:
`pip install "axilentra[scipy]"`.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Cross-correlation matrix](../theory/statistics/cross_correlation_matrix.md): relations between two groups of quantities.
- [Lagged correlation matrix](../theory/statistics/lagged_correlation_matrix.md): relations with a delay.
- [Hotelling's T-squared](../theory/statistics/hotelling_t_squared.md): several means and their targets.
