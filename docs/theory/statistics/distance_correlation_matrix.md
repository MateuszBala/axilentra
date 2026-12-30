# Distance correlation matrix

## Overview

The distance correlation matrix contains the
[distance correlation](distance_correlation.md) of each pair of variables in a table. It is the
counterpart of the [correlation matrix](correlation_matrix.md) for relations of any form.
Comparing both matrices shows which variables are related in a way that is not linear.

The input is a table of real numbers. Each row is an observation and each column a variable. The
result is a square matrix with one row and column per variable.

Read the page on the [distance correlation](distance_correlation.md) first.

In Axilentra, the method identifier is `statistics.distance_correlation_matrix` and the source
catalog entry is [C0127](../../IMPLEMENTATION_PROGRESS.md#c0127).

## Axilentra usage

```python
from axilentra.statistics import distance_correlation_matrix

matrix = distance_correlation_matrix([[-1, 1], [0, 0], [1, 1]])
assert matrix.round(4).tolist() == [[1.0, 0.5623], [0.5623, 1.0]]
```

The full signature is `distance_correlation_matrix(values, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.3.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_{kj}$ | Observation $k$ of variable $j$ | Real numbers; shape $(n, d)$ with $n, d \ge 1$ | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $R_{ij}$ | Distance correlation of the variables $i$ and $j$ | $0 \le R_{ij} \le 1$, no units; shape $(d, d)$ | — |

## Mathematical formulation

For each variable $j$, let $A^{(j)}_{kl}$ be the distances $|x_{kj} - x_{lj}|$ after the means of the rows
and columns are subtracted and the overall mean is added. With the definition of Székely, Rizzo,
and Bakirov {footcite:p}`szekely-2007`,

$$
P_{ij} = \sum_{k,l=1}^{n} A^{(i)}_{kl} A^{(j)}_{kl}, \qquad
R_{ij} = \sqrt{ \frac{P_{ij}}{\sqrt{P_{ii}\, P_{jj}}} } .
$$ (dcor-matrix)

If a variable $j$ is constant, all its results are 0, also $R_{jj}$.

## Theory and mathematical reasoning

### One matrix product

Write all $n^2$ numbers $A^{(j)}_{kl}$ of a variable into one long row. The $d$ rows form a matrix $T$, and
$P = T T^{\mathsf T}$. One matrix product thus gives all pairs of variables. $T$ is large, so
Axilentra computes it in blocks of observations and adds the products of the blocks.

### Differences from the correlation matrix

The matrix is symmetric, and its diagonal is 1 except for constant variables. All elements are at
least 0, so it does not show the direction of a relation. $R_{ij}$ is not a covariance of the
variables themselves. It must not be used in formulas that need a covariance or correlation matrix,
such as the variance of a sum.

### Many pairs

A table with $d$ variables has $d(d-1)/2$ different pairs. For independent variables, all $R_{ij}$
are above 0 in a finite sample, and the largest of many is clearly larger than a typical one. With
50 variables, there are 1225 pairs. Judge the largest values with random orders of the rows and
take the number of pairs into account.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ observations of $d$ variables | $O(n^2 d^2)$ |
| Auxiliary memory | $O(n d)$ |
| Input dimensions | 2 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** they give `NaN` in the row and column of their variable. The
  other results are not affected.
- **Units:** each variable can have its own units; they do not change the result.
- **Bias:** all elements for independent variables are positive, as explained on the page of the
  [distance correlation](distance_correlation.md).
- **Groups of variables:** each column is one variable. To relate groups of columns, call
  `distance_correlation` with two tables.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

## When, where, and why to use the method

Use the distance correlation matrix when:

- you explore a table and do not want to miss curved relations;
- you choose variables for a model that can use relations of any form.

Avoid it, or take care, when:

- a covariance or correlation matrix is needed for further calculation. Use the
  [covariance matrix](covariance_matrix.md);
- the table has more than about 10,000 rows. The time grows with the square of this number. A random
  selection of rows is often enough;
- you want to know whether two variables are related directly or only through a third one. The matrix
  does not show the difference.

## Illustrations of the theory

```{figure} assets/distance_correlation_matrix_definition.svg
:alt: Distance correlation of independent normal variables against the number of observations from 10 to 3000, on logarithmic axes. The average of the pairs falls from about 0.5 to 0.03 and the largest of 45 pairs from about 0.8 to 0.05, both almost along straight lines.

Results for ten independent variables, with 45 pairs. They become small only for many
observations, and the largest is clearly above the average.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/distance_methods.py).

## Worked practical example

### Problem statement

Three measurements of a cold store contain the deviation of the temperature in °C, the number of
corrections, and the pressure in kPa: $(-1, 1, 10)$, $(0, 0, 12)$, and $(1, 1, 14)$. Which quantities
are related, and which relations are linear? The data are constructed for this example.

### Mathematical setup

The table has $n = 3$ observations of $d = 3$ variables. The first two variables are those of the
example for the [distance correlation](distance_correlation.md).

### Step-by-step mathematical solution

The pressure is $12 + 2x$, where $x$ is the deviation of the temperature. All its distances are twice as
large as those of $x$, so $A^{(3)} = 2 A^{(1)}$ and

$$
R_{13} = \sqrt{\frac{2 P_{11}}{\sqrt{P_{11} \cdot 4 P_{11}}}} = 1 .
$$

For the corrections, the other example gives $R_{12} = 10^{-1/4} \approx 0.562$. The factor 2 cancels, so
$R_{23}$ is the same:

$$
R = \begin{pmatrix} 1 & 0.562 & 1 \\ 0.562 & 1 & 0.562 \\ 1 & 0.562 & 1 \end{pmatrix} .
$$

The ordinary correlation of the corrections with the other two variables is 0. Temperature and
pressure have a linear relation. The corrections are related to both, but not linearly.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import correlation_matrix, distance_correlation_matrix

table = [[-1, 1, 10], [0, 0, 12], [1, 1, 14]]

distance = distance_correlation_matrix(table)
linear = correlation_matrix(table)
print(distance.round(3))

# Compare with the solution above; allow a few roundings in double precision.
c = 10 ** (-1 / 4)
np.testing.assert_allclose(distance, [[1, c, 1], [c, 1, c], [1, c, 1]], rtol=1e-14)
np.testing.assert_allclose(linear, [[1, 0, 1], [0, 1, 0], [1, 0, 1]], atol=1e-15)
```

The example needs only Axilentra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
[[1.    0.562 1.   ]
 [0.562 1.    0.562]
 [1.    0.562 1.   ]]
```

The numbers agree with the solution above.

```{figure} assets/distance_correlation_matrix_example.svg
:alt: Two heat maps for temperature, corrections and pressure. In the correlation matrix, the corrections have 0 with the other variables. In the distance correlation matrix, these elements are 0.56. Temperature and pressure have 1 in both.

Correlation matrix (left) and distance correlation matrix (right) of the example. They differ where a
relation is not linear.
```

## References and Further Reading

The article by Székely, Rizzo, and Bakirov supports the definition for each pair of variables.

```{footbibliography}
```
