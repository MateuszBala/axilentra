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
| Auxiliary memory | $O(n p + p^2)$, for the deviations and products |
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

**How to read the figure.** Each line follows one quantity over the days. The two products move in opposite
directions: when one line rises, the other falls. This is the negative covariance, −8.5. The top line
is their sum. It stays almost flat, because on each day the high sales of one product balance the low
sales of the other. Its small variation is the variance of 1.

## Advanced example: a second wind farm

### Problem statement

A company runs a wind farm at the site north 1 and wants to build a second one. Its customers
need a steady supply, so the total power should vary as little as possible. Four sites are
available, and the daily power of all of them is known for one year. Which site is best?

The data are simulated. All farms produce 40 MW on average. The two northern sites have the same
weather, the southern ones have their own, and south 2 tends to be calm when it is windy in the
north.

The simple example used a covariance matrix to explain a total. Here, it is used for a decision,
and the obvious choice is wrong.

### Mathematical setup

There are $n = 365$ observations and $p = 5$ variables. For the total of the sites 1 and $k$,
{eq}`covariance-sum` gives the variance

$$
s_{11} + s_{kk} + 2 s_{1k} .
$$

In general, with a weight $w_j$ for each site, it is $w^{\mathsf T} S w$. The first term is the
same for all candidates, so the best site has the smallest $s_{kk} + 2 s_{1k}$. All variables
have the same unit, MW, so the covariances can be added.

### Step-by-step mathematical solution

In the simulation, one day at north 1 is $40 + 9 a + 3 e$, where $a$ is the weather in the north
and $e$ a local deviation, both with the variance 1. This gives the exact values:

| Second site | Weather | $s_{kk}$ | $s_{1k}$ | $s_{11} + s_{kk} + 2 s_{1k}$ | Deviation of the total |
| --- | --- | --- | --- | --- | --- |
| north 2 | $8a$ | $64 + 9 = 73$ | $9 \cdot 8 = 72$ | $90 + 73 + 144 = 307$ | 17.5 MW |
| south 2 | $-3a + 11c$ | $9 + 121 + 9 = 139$ | $9 \cdot (-3) = -27$ | $90 + 139 - 54 = 175$ | 13.2 MW |

The site north 2 varies least by itself, but its good days are the good days of north 1. South 2
varies most by itself, but part of its variation cancels that of north 1.

### Reproduction with Python and Axilentra

```python
import random

import numpy as np

from axilentra.statistics import covariance_matrix

generator = random.Random(6)
names = ["north 1", "north 2", "coast", "south 1", "south 2"]
# Reaction of each site to the weather in the north, on the coast, and in the south.
reactions = np.array([[9, 0, 0], [8, 0, 0], [3, 8, 0], [0, 2, 10], [-3, 0, 11]])


def simulate(days):
    weather = np.array([[generator.gauss(0, 1) for _ in range(3)] for _ in range(days)])
    local = np.array([[generator.gauss(0, 3) for _ in range(5)] for _ in range(days)])
    return 40 + weather @ reactions.T + local


known, later = simulate(365), simulate(365)
covariance = covariance_matrix(known)
print("deviation of each site:", np.sqrt(np.diag(covariance)).round(1))

owned = [0, 0, 0, 0, 0]
owned[0] = 1  # The company already runs one farm at the first site.
print("second site  own deviation  deviation of the total  next year")
for site in range(1, 5):
    weights = np.array(owned)
    weights[site] = 1
    total = np.sqrt(weights @ covariance @ weights)
    # The formula and the variance of the daily totals agree.
    assert np.isclose(total, (known @ weights).std(ddof=1))
    print(
        f"{names[site]:11} {np.sqrt(covariance[site, site]):14.1f} {total:23.1f} "
        f"{(later @ weights).std(ddof=1):10.1f}"
    )
```

### Results and example visualizations

The program prints:

```text
deviation of each site: [ 9.5  8.6  9.  10.1 11. ]
second site  own deviation  deviation of the total  next year
north 2                8.6                    17.7       18.6
coast                  9.0                    14.9       15.9
south 1               10.1                    14.1       15.7
south 2               11.0                    13.1       14.0
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/covariance_matrix_data.svg
:alt: Two plots. Left, the daily power of the sites north 1, north 2, and south 2 during the first 60 days. The two northern curves rise and fall together; south 2 often moves the other way. Right, the 5 by 5 correlation matrix. North 1 and north 2 have 0.9, the southern sites 0.9 with each other, and north 1 and south 2 are negative.

The first 60 of 365 days for three of the five sites, and the correlations of all sites over the
year.
```

**How to read the figure.** On the left, follow the two northern curves: they have their high
and low days together. The third curve often goes the other way. On the right, each field shows
the correlation of two sites. Red means that they have good days together, and blue that one
tends to be strong when the other is weak. For a steady total, look for pale or blue fields in
the first row.

#### The totals

```{figure} assets/covariance_matrix_advanced.svg
:alt: Bars for the four possible second sites. The deviation of the site itself rises from 8.6 at north 2 to 11.0 at south 2. The deviation of the total falls from 17.7 to 13.1 in the same order. Markers for the next year lie slightly above but in the same order.

Standard deviations in MW: of each site, and of its total with north 1 in the known and in the
next year.
```

**How to read the figure.** For each site, the light bar shows how much it varies by itself, and
the dark bar how much the total varies. Low dark bars are good. From left to right, the light
bars rise while the dark ones fall. The markers show the totals in the following year, which was
not used for the decision.

**What this means for the company.** The best site is south 2, the one with the *largest*
variation of its own. The total then varies by 13.1 MW instead of 17.7 MW at north 2. The next
year confirms the order, although all totals varied a little more. If the company wanted the
steadiest single farm, north 2 would be right: the answer depends on what it already owns.

**Before you use this with your own data:**

- Write down the quantity you want to be steady, and compute its variance. The variances of the
  parts do not answer the question.
- Use the covariance, not the correlation, if the parts are added and have the same unit.
- Check the result with data from another period. Covariances are estimates and change.
- A steady total on average does not exclude days without wind everywhere. Look at the worst
  days as well.
- With many candidates and few observations, the best one looks better than it is; see the
  [Ledoit–Wolf estimate](ledoit_wolf_covariance.md).

## Tutorials

These tutorials use the method in practice, each with a simple and an advanced notebook:

- [Relating measurements](../../tutorials/tutorial-03-related-measurements.md): the variance of a
  sum of related quantities.
- [Covariance for difficult data](../../tutorials/tutorial-08-covariance-estimates.md): the usual
  estimate, and where it fails.

## References and Further Reading

The NIST handbook supports the definition with $d = 1$.

```{footbibliography}
```
