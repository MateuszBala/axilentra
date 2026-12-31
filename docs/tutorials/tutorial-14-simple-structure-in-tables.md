# Finding a simple structure in tables

Describe a large table by a few patterns, remove noise and wrong readings, and find the sources of mixtures.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks).

## Which method do I need?

| Situation | Method |
| --- | --- |
| The number of patterns is known | [Low-rank approximation](../theory/statistics/low_rank_approximation.md) |
| The number of patterns is unknown and of interest | [Optimal singular value threshold](../theory/statistics/optimal_singular_value_threshold.md) |
| Only a table with less noise is needed | [Singular value shrinkage](../theory/statistics/singular_value_shrinkage.md) |
| Single readings are completely wrong | [Robust principal component analysis](../theory/statistics/robust_principal_component_analysis.md) |
| The patterns must not contain negative numbers | [Nonnegative matrix factorization](../theory/statistics/nonnegative_matrix_factorization.md) |

These methods do not subtract the mean, so a large mean counts as one pattern. To describe how the rows differ from their mean,
subtract the column means first, or use [principal components](tutorial-04-principal-components.md).

## Simple tutorial

**Notebook:** [Cleaning A Table That Follows A Few Patterns](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-14-simple-structure-in-tables.ipynb)

You estimate the true power use of 60 houses from inexact and partly wrong readings. The notebook needs no extras.

## Advanced tutorial

**Notebook:** [Finding The Sources Behind Air Pollution](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-14-simple-structure-in-tables-advanced.ipynb)

You find out how many sources pollute the air, what they emit, and how much each adds per day. The notebook needs the `scikit-learn` extra:
`pip install "axilentra[scikit-learn]"`.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Low-rank approximation](../theory/statistics/low_rank_approximation.md): a table of few patterns.
- [Optimal singular value threshold](../theory/statistics/optimal_singular_value_threshold.md): the number of patterns.
- [Singular value shrinkage](../theory/statistics/singular_value_shrinkage.md): less noise.
- [Robust principal component analysis](../theory/statistics/robust_principal_component_analysis.md): wrong readings.
- [Nonnegative matrix factorization](../theory/statistics/nonnegative_matrix_factorization.md): parts without negative numbers.
