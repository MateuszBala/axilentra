# Covariance matrix

## Overview

The covariance tells whether two quantities tend to move together. It is positive
if one is usually above its mean when the other is, negative if one is usually
above while the other is below, and near zero if there is no such linear
tendency. The *covariance matrix* collects the covariances of all pairs of
variables in a table, with the variances on its diagonal.

The input is a table: each row is one observation, such as a day, and each column
one variable, such as the demand for a product. The result is a square table with
one row and one column per variable.

You need the [arithmetic mean](arithmetic_mean.md) and the idea of a matrix as a
table of numbers.

In Axilentra, the method identifier is `statistics.covariance_matrix` and the
source catalog entry is [C0348](../../IMPLEMENTATION_PROGRESS.md#c0348).

## Axilentra usage

```python
from axilentra.statistics import covariance_matrix

result = covariance_matrix([[1, 2], [2, 4], [3, 9]])
assert result.tolist() == [[1.0, 3.5], [3.5, 13.0]]
```

The full signature is `covariance_matrix(values, *, ddof=1, backend=None)`. See
the [API reference](../../api/statistics.md) for accepted types and errors. The
function is available from version 0.3.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_{ij}$ | Value of variable $j$ in observation $i$ | Real numbers; shape $(n, p)$ with $n, p \ge 1$. Each column has its own units | Required |
| `ddof` | $d$ | Number subtracted from $n$ in the divisor | Integer, $0 \le d < n$ | 1: estimate the covariance of a population; 0: describe the given observations |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $S = (s_{jk})$ | Covariance matrix | Shape $(p, p)$; $s_{jk}$ has the units of column $j$ times those of column $k$ | — |

`numpy.cov` expects variables in rows by default. Axilentra always expects them in
columns.

## Mathematical formulation

Let $\bar{x}_j = \frac{1}{n}\sum_{i=1}^{n} x_{ij}$ be the mean of column $j$. The
covariance of the variables $j$ and $k$ is

$$
s_{jk} = \frac{1}{n - d} \sum_{i=1}^{n} (x_{ij} - \bar{x}_j)(x_{ik} - \bar{x}_k) .
$$ (covariance-definition)

In words: multiply the deviations of both variables in each observation, add the
products, and divide by $n - d$. With $d = 1$ this is the definition of the NIST
handbook {footcite:p}`nist-covariance`.

For $j = k$, the products are squares and $s_{jj}$ is the variance of variable
$j$. With the matrix $C$ of all deviations $c_{ij} = x_{ij} - \bar{x}_j$, the whole
result is one matrix product:

$$
S = \frac{1}{n - d}\, C^{\mathsf T} C .
$$ (covariance-product)

## Theory and mathematical reasoning

### Why the product of deviations

The product $(x_{ij} - \bar{x}_j)(x_{ik} - \bar{x}_k)$ is positive if both values
lie on the same side of their means, and negative if they lie on opposite sides.
Its size is the area of a rectangle between the observation and the point of
means. The covariance adds these signed areas.

### Symmetry and variances of sums

The factors in {eq}`covariance-definition` can be swapped, so $s_{jk} = s_{kj}$.

Let $w_1, \dots, w_p$ be fixed weights and $y_i = \sum_j w_j x_{ij}$ the weighted
sum in observation $i$. Its deviation from the mean is $\sum_j w_j c_{ij}$.
Squaring, adding over $i$, and dividing by $n - d$ gives the variance of $y$:

$$
s_y^2 = \sum_{j=1}^{p} \sum_{k=1}^{p} w_j w_k s_{jk} .
$$ (covariance-sum)

For two variables with weights 1, this is $s_{11} + s_{22} + 2 s_{12}$. The
variances alone are not enough to know how much a sum varies: a negative
covariance makes the sum steadier than its parts.

A variance is never negative, so {eq}`covariance-sum` is not negative for any
weights. A symmetric matrix with this property is called *positive semidefinite*.

### When the matrix cannot be inverted

The columns of deviations add up to zero, so at most $n - 1$ rows of $C$ are
linearly independent. If $n \le p$, some weights that are not all zero therefore
give a sum with variance 0, and $S$ has no inverse. The same happens for any $n$
if one column is a linear combination of others.

### Why divide by $n - 1$

If the observations are drawn independently from one population, the mean
$\bar{x}_j$ is computed from the same data and lies closer to them than the
population mean. The products are then too small on average, by the factor
$(n-1)/n$. Dividing by $n - 1$ corrects this, so $d = 1$ gives the right value on
average. Choose $d = 0$ if the observations are the whole group of interest.

### Units

If column $j$ is multiplied by $b$, its covariances are multiplied by $b$ and its
variance by $b^2$. Adding a constant changes nothing. The size of a covariance
thus depends on the units and says little about the strength of a relation. The
[correlation matrix](correlation_matrix.md) removes the units.

### Rounding

Each column of deviations is divided by its largest magnitude before the matrix
product, and the result is multiplied by the same numbers afterwards. This does
not change {eq}`covariance-product`, but variables of very different size can be
combined. After the division, the mean of the deviations is subtracted once more,
which removes most of the rounding error of $\bar{x}_j$.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ observations of $p$ variables | $O(n p^2)$ |
| Auxiliary memory | $O(n p)$, for the deviations |
| Output | $p^2$ numbers |
| Input dimensions | Exactly 2 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** a `NaN` or an infinity makes the row and the
  column of its variable `NaN`. The other results are not affected. Observations
  are never skipped.
- **Constant variable:** its variance and covariances are exactly 0.
- **Too few observations:** $d \ge n$ raises `ValueError`, so the default needs at
  least two observations.
- **Overflow:** if a covariance of finite values, a sum of a column, or a
  deviation exceeds about $1.8 \cdot 10^{308}$, the function raises
  `OverflowError`.
- **Precision:** values are converted to double precision first. Integers beyond
  $2^{53}$ can be rounded in that step.
- **Extreme values:** one extreme observation can determine the whole result.
- **Execution:** the calculation runs on the CPU and needs all data in memory.
  There is no streaming interface.

## When, where, and why to use the method

Use the covariance matrix when:

- you need the variance of a sum or a weighted sum of variables, for example of a
  portfolio or a total demand;
- a later method takes it as input, such as principal component analysis;
- the variables share the same units, so that their covariances can be compared.

Avoid it, or take care, when:

- you want to compare the strength of relations between variables with different
  units. Use the [correlation matrix](correlation_matrix.md);
- there are few observations compared with the variables. The estimate is then
  unreliable, and has no inverse if $n \le p$;
- the relation is not linear, or the data contain extreme values;
- you want to draw conclusions about causes. Covariance only describes how values
  occur together.

## Illustrations of the theory

```{figure} assets/covariance_definition.svg
:alt: Five points around the crossing of two dashed lines that mark the means. Rectangles join each point with the crossing. Those in the upper right and lower left are blue and marked as positive, and the one in the upper left is orange and marked as negative.

The products in {eq}`covariance-definition` as signed areas. Blue rectangles count
as positive and orange ones as negative. The blue area is larger, so the
covariance is positive.
```

The figures on this page are calculated from the values named in them, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/covariance_methods.py).

## Worked practical example

### Problem statement

A shop keeps umbrellas and ice cream in the same storage room. The number of boxes
sold on five days was:

| Day | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Umbrellas (boxes) | 2 | 4 | 6 | 8 | 10 |
| Ice cream (boxes) | 9 | 8 | 7 | 3 | 3 |

How much does the total number of boxes vary from day to day, compared with each
product? The data are constructed for this example.

### Mathematical setup

There are $n = 5$ observations and $p = 2$ variables with the same units. The days
are a sample of the shop's business, so $d = 1$. The variance of the total follows
from {eq}`covariance-sum` with $w_1 = w_2 = 1$.

### Step-by-step mathematical solution

Both means are $30/5 = 6$. The deviations and their products are:

| Day | 1 | 2 | 3 | 4 | 5 | Sum |
| --- | --- | --- | --- | --- | --- | --- |
| Umbrellas, $c_{i1}$ | −4 | −2 | 0 | 2 | 4 | 0 |
| Ice cream, $c_{i2}$ | 3 | 2 | 1 | −3 | −3 | 0 |
| $c_{i1}^2$ | 16 | 4 | 0 | 4 | 16 | 40 |
| $c_{i2}^2$ | 9 | 4 | 1 | 9 | 9 | 32 |
| $c_{i1} c_{i2}$ | −12 | −4 | 0 | −6 | −12 | −34 |

Dividing the sums by $n - 1 = 4$ gives

$$
S = \begin{pmatrix} 10 & -8.5 \\ -8.5 & 8 \end{pmatrix} .
$$

The variance of the total is $10 + 8 + 2 \cdot (-8.5) = 1$, and its standard
deviation is 1 box. The products alone have standard deviations of
$\sqrt{10} \approx 3.2$ and $\sqrt{8} \approx 2.8$ boxes.

Days with many umbrellas have little ice cream, so the total stays between 11 and
13 boxes. Planning the room for the highest sales of both products, $10 + 9 = 19$
boxes, would have wasted space on these days. Five days are too few to rely on
this in general.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.statistics import covariance_matrix

sales = [[2, 9], [4, 8], [6, 7], [8, 3], [10, 3]]  # umbrellas, ice cream

covariance = covariance_matrix(sales)
total_variance = covariance.sum()

print(covariance)
print(f"variance of the total: {total_variance:.3f}")

# Compare with the solution above; allow a few roundings in double precision.
np.testing.assert_allclose(covariance, [[10, -8.5], [-8.5, 8]], rtol=1e-14)
assert math.isclose(total_variance, 1, rel_tol=1e-13)
```

The example needs only Axilentra, which installs NumPy. The project's tests run
it.

### Results and example visualizations

The program prints:

```text
[[10.  -8.5]
 [-8.5  8. ]]
variance of the total: 1.000
```

The numbers agree with the solution above.

```{figure} assets/covariance_example.svg
:alt: Lines for five days. Umbrellas rise from 2 to 10 boxes, ice cream falls from 9 to 3 boxes, and their total stays between 11 and 13 boxes.

Sales per day. The two products vary strongly, but in opposite directions, so
their total hardly changes.
```

## References and Further Reading

The NIST handbook supports the definition with $d = 1$.

```{footbibliography}
```
