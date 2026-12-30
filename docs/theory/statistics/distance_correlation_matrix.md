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
| Auxiliary memory | $O(n d + d^2)$ |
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
:alt: Three plots. Left, corrections and pressure against the temperature: the corrections form a V, and the pressure rises along a line. Right, two heat maps for temperature, corrections and pressure. In the correlation matrix, the corrections have 0 with the other variables. In the distance correlation matrix, these elements are 0.56. Temperature and pressure have 1 in both.

The observations, their correlation matrix (middle), and their distance correlation matrix (right). The
matrices differ where a relation is not linear.
```

The left plot shows the data. The crosses of the pressure lie on a rising line, and both matrices contain
1 for this pair. The points of the corrections form a V. For them, the middle matrix contains 0, while the
right one shows that they depend on the temperature.

## Advanced example: which of eight machine variables belong together?

### Problem statement

A machine reports eight variables: speed, pressure, load, vibration, noise, heat, humidity, and
the number of the shift. For 200 hours, all of them are known, as deviations from their usual
values. Which of the 28 pairs are related?

The data are simulated: the load follows the pressure, the vibration grows with the *square* of
the speed, the noise follows the vibration, and the heat follows the *product* of load and
speed. Humidity and shift have nothing to do with the rest.

In the simple example, three variables could be compared by eye. With 28 pairs, some look
related by chance, and the limit has to take this into account.

### Mathematical setup

There are $n = 200$ observations and $d = 8$ variables. To find out which values occur by
chance, put every column in its own random order, which removes all relations, and compute the
matrix. Repeat this 200 times.

- *Limit for one pair:* the value that a given pair exceeds in 5% of the repetitions.
- *Limit for all pairs:* take the *largest* of the 28 values in each repetition. The limit is
  the value that this maximum exceeds in 5% of the repetitions.

Do the same with the absolute values of the ordinary correlation matrix.

### Step-by-step mathematical solution

*Why the limit for one pair is not enough.* If no variables were related, each pair would exceed
its limit with the probability 5%. For 28 pairs, this gives $28 \cdot 0.05 = 1.4$ false
relations on average. If the pairs were independent of one another, at least one would appear
with the probability $1 - 0.95^{28} = 76\%$. With the limit for all pairs, this probability is
5%.

*Which relations a correlation can see.* The covariance of the speed $v$ and its square is the
mean of $v^3$, which is 0 for a symmetric distribution. So the ordinary correlation cannot show
the relation between speed and vibration. The distance correlation can.

*What a pair cannot show.* The heat is $l \cdot v$ plus noise. If only the speed is known, the
heat is still 0 on average, because the load is positive as often as negative. Only the *spread*
of the heat depends on the speed. This is a weak dependence of the pair, although both variables
together determine the heat almost completely.

### Reproduction with Python and Axilentra

```python
import random

import numpy as np

from axilentra.statistics import correlation_matrix, distance_correlation_matrix

generator = random.Random(22)
names = ["speed", "pressure", "load", "vibration", "noise", "heat", "humidity", "shift"]
rows = []
for _ in range(200):
    speed, pressure, humidity, shift = (generator.gauss(0, 1) for _ in range(4))
    load = 0.8 * pressure + generator.gauss(0, 0.6)
    vibration = speed**2 + generator.gauss(0, 0.7)
    noise = 0.7 * vibration + generator.gauss(0, 0.7)
    heat = load * speed + generator.gauss(0, 0.5)
    rows.append([speed, pressure, load, vibration, noise, heat, humidity, shift])
table = np.array(rows)
pairs = [(j, k) for j in range(8) for k in range(j + 1, 8)]


def shuffle_columns(values):
    """Put each column in its own random order, which removes every relation."""
    columns = [values[:, j].tolist() for j in range(values.shape[1])]
    for column in columns:
        generator.shuffle(column)
    return np.array(columns).T


found = {}
for name, matrix in [
    ("correlation", lambda values: np.abs(correlation_matrix(values))),
    ("distance correlation", distance_correlation_matrix),
]:
    random_results = np.array([matrix(shuffle_columns(table)) for _ in range(200)])
    upper = np.array([[result[pair] for pair in pairs] for result in random_results])
    single = np.sort(upper[:, 0])[190]
    largest = np.sort(upper.max(axis=1))[190]
    result = matrix(table)
    found[name] = result, largest
    selected = [f"{names[j]}-{names[k]}" for j, k in pairs if result[j, k] > largest]
    print(f"{name}: limit for one pair {single:.2f}, for all 28 pairs {largest:.2f}")
    print("  above the limit:", ", ".join(selected))
    print("  pairs above the limit for one pair:", sum(result[pair] > single for pair in pairs))
```

### Results and example visualizations

The program prints:

```text
correlation: limit for one pair 0.14, for all 28 pairs 0.22
  above the limit: pressure-load, vibration-noise
  pairs above the limit for one pair: 3
distance correlation: limit for one pair 0.16, for all 28 pairs 0.23
  above the limit: speed-vibration, speed-noise, pressure-load, vibration-noise
  pairs above the limit for one pair: 9
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/distance_correlation_matrix_data.svg
:alt: Six scatter plots of pairs. Speed and vibration form a parabola. Pressure and load form a rising band. Vibration and noise rise together. Speed and heat form a shape like a bow tie, narrow in the middle. Load and heat look the same. Humidity and shift form a round cloud.

Six of the 28 pairs. Each point is one hour.
```

**How to read the figure.** A round cloud, as for humidity and shift, means no relation. A band
means a linear relation, and the parabola a relation that is not linear. In the two plots of the
heat, the center of the points stays at 0, but their spread grows to both sides. This is a
relation too, but one that is hard to see in pairs.

#### The matrices

```{figure} assets/distance_correlation_matrix_advanced.svg
:alt: Two 8 by 8 matrices. In the ordinary correlation matrix, only pressure with load and vibration with noise are outlined as above the limit. In the distance correlation matrix, speed with vibration and speed with noise are outlined as well. The pairs with heat are slightly darker than the rest but not outlined.

Absolute correlations (left) and distance correlations (right). The outlined pairs exceed the
limit for all 28 pairs.
```

**How to read the figure.** Each field is one pair, and a darker field means a stronger
relation. The matrices are symmetric, so every pair appears twice. Look only at the outlined
fields. The others can come from chance, even if they are darker than their neighbors.

**What this means for the machine.**

- The distance correlation finds four relations, two more than the ordinary one. Speed and noise
  are related only through the vibration: the matrix does not separate direct from indirect
  relations.
- With the limit for one pair, nine pairs would be selected. Some of them are true, such as
  those with the heat, but nobody could tell them from chance.
- Neither matrix finds the origin of the heat. It depends on two variables *together*. The
  distance correlation of the heat with a table of both, using
  [`distance_correlation`](distance_correlation.md), would be the next step.

**Before you use this with your own data:**

- Count the pairs that you test, and use a limit for all of them.
- A pair below the limit is not proven to be unrelated. It can be weak, or it can depend on a
  third variable.
- Plot every pair that exceeds the limit. The matrix does not show the shape of the relation.
- Random orders assume independent rows. If the values change slowly over time, as temperatures
  do, the limits are too low.
- The time grows with the square of the number of observations. For many rows, test with a
  random part of them.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Comparing samples with distances](../../tutorials/tutorial-06-distances-between-observations.md):
  a table of all relations, next to the ordinary correlations.

## References and Further Reading

The article by Székely, Rizzo, and Bakirov supports the definition for each pair of variables.

```{footbibliography}
```
