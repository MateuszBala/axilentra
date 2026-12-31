# Correlation matrix

## Overview

The Pearson correlation measures how closely two quantities follow a straight
line. It is 1 if all points lie on a rising line, −1 if they lie on a falling
line, and near 0 if there is no linear tendency. It has no units, so relations
between different kinds of quantities can be compared. The *correlation matrix*
collects the correlations of all pairs of variables in a table.

The input is a table: each row is one observation and each column one variable.
The result is a square table with one row and one column per variable.

You need the [covariance matrix](covariance_matrix.md).

In Axilentra, the method identifier is `statistics.correlation_matrix` and the
source catalog entry is [C0344](../../IMPLEMENTATION_PROGRESS.md#c0344).

## Axilentra usage

```python
from axilentra.statistics import correlation_matrix

result = correlation_matrix([[1, 6], [2, 4], [3, 2]])
assert result.round(12).tolist() == [[1.0, -1.0], [-1.0, 1.0]]
```

The full signature is `correlation_matrix(values, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The
function is available from version 0.3.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_{ij}$ | Value of variable $j$ in observation $i$ | Real numbers; shape $(n, p)$ with $n, p \ge 1$. Each column has its own units | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $R = (r_{jk})$ | Correlation matrix | Shape $(p, p)$; no units; $-1 \le r_{jk} \le 1$ | — |

`numpy.corrcoef` expects variables in rows by default. Axilentra always expects
them in columns.

## Mathematical formulation

Let $c_{ij} = x_{ij} - \bar{x}_j$ be the deviation from the mean of column $j$. The
correlation of the variables $j$ and $k$ is

$$
r_{jk} = \frac{\sum_{i=1}^{n} c_{ij} c_{ik}}
{\sqrt{\sum_{i=1}^{n} c_{ij}^2}\,\sqrt{\sum_{i=1}^{n} c_{ik}^2}} .
$$ (correlation-definition)

This is the definition of the NIST Dataplot manual {footcite:p}`nist-correlation`.
Dividing the numerator and the denominator by $n - d$ shows that it equals the
covariance divided by both standard deviations,

$$
r_{jk} = \frac{s_{jk}}{\sqrt{s_{jj}}\,\sqrt{s_{kk}}} .
$$ (correlation-covariance)

The divisor $n - d$ cancels, so there is no `ddof` argument. The correlation is
undefined if one of the variables is constant, because its sum of squares is 0.

## Theory and mathematical reasoning

### Why the result lies between −1 and 1

Scale the deviations of each variable to $u_{ij} = c_{ij} / \sqrt{\sum_i c_{ij}^2}$.
Then $\sum_i u_{ij}^2 = 1$ and $r_{jk} = \sum_i u_{ij} u_{ik}$. A sum of squares is
not negative, so

$$
0 \le \sum_{i=1}^{n} (u_{ij} \mp u_{ik})^2 = 2 \mp 2 r_{jk} .
$$ (correlation-bound)

The upper signs give $r_{jk} \le 1$ and the lower ones $r_{jk} \ge -1$.

The limit 1 is reached only if $u_{ij} = u_{ik}$ for all $i$. The deviations are
then proportional with a positive factor, so all points lie on one rising line. In
the same way, −1 means a falling line.

### Independence of units

Replace column $j$ by $a + b x_{ij}$ with $b \ne 0$. The deviations are multiplied
by $b$ and the root in the denominator by $|b|$. The correlations stay the same if
$b > 0$ and change their sign if $b < 0$. The correlation matrix is therefore the
covariance matrix of the [z-scores](zscore.md), if both use the same $d$.

### Zero correlation does not mean independence

The correlation sees only linear tendencies. For $x = -2, -1, 0, 1, 2$ and
$y = x^2$, the second variable is completely determined by the first, but the
products of the deviations cancel and $r = 0$.

### Rounding

The calculation scales the deviations as above and multiplies them as matrices.
Rounding could move a result slightly beyond the limits, so it is clipped to
$[-1, 1]$, and the diagonal is set to exactly 1. Points on a line can give a value
such as 0.9999999999999998 instead of 1.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ observations of $p$ variables | $O(n p^2)$ |
| Auxiliary memory | $O(n p + p^2)$, for the deviations and products |
| Output | $p^2$ numbers |
| Input dimensions | Exactly 2 |
| Processes arrays in bulk | Yes |

- **Constant variable:** its row and column are `NaN`, also on the diagonal and
  without a warning. This includes every variable if there is one observation.
- **Two observations:** two points always lie on a line, so every defined
  correlation is 1 or −1 and says nothing.
- **Missing values and infinities:** a `NaN` or an infinity makes the row and the
  column of its variable `NaN`. The other results are not affected. Observations
  are never skipped.
- **Overflow:** if a sum of a column of finite values or a deviation exceeds about
  $1.8 \cdot 10^{308}$, the function raises `OverflowError`. Otherwise, variables of
  any size can be combined.
- **Precision:** values are converted to double precision first. Integers beyond
  $2^{53}$ can be rounded in that step.
- **Significance:** the function does not test whether a correlation could be
  chance.
- **Execution:** the calculation runs on the CPU and needs all data in memory.
  There is no streaming interface.

## When, where, and why to use the method

Use the correlation matrix when:

- you want an overview of the linear relations between many variables;
- the variables have different units or very different spreads;
- you look for variables that carry nearly the same information.

Avoid it, or take care, when:

- the relation may be curved. Plot the data first, or use the
  [distance correlation](distance_correlation.md);
- the data contain extreme values. One point can create or hide a correlation;
- there are few observations and many variables. Some correlations are then large
  by chance;
- you want to draw conclusions about causes. Two variables can be correlated
  because a third one influences both;
- one variable reacts later than another. Use the
  [lagged correlation matrix](lagged_correlation_matrix.md). For two separate
  tables, use the [cross-correlation matrix](cross_correlation_matrix.md);
- you need the variance of a sum. Use the
  [covariance matrix](covariance_matrix.md).

## Illustrations of the theory

```{figure} assets/correlation_definition.svg
:alt: Four charts with points. Points on a rising line have r = 1. Scattered points with a falling tendency have r = minus 0.75. Points without a tendency have r near 0. Points on a parabola also have r = 0.

Correlations of four constructed data sets. The last one is fully determined by a
curve, but has no linear tendency.
```

The figures on this page are calculated from constructed values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/covariance_methods.py).

## Worked practical example

### Problem statement

A machine ran at five loads. Its power and its vibration were measured:

| Measurement | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Load (t) | 1 | 2 | 3 | 4 | 5 |
| Power (kW) | 2 | 1 | 4 | 3 | 5 |
| Vibration (mm/s) | 4 | 1 | 0 | 1 | 4 |

Which quantity is related to the load? The data are constructed for this example.
The units differ, so correlations are suitable and covariances are not.

### Mathematical setup

There are $n = 5$ observations and $p = 3$ variables: load (1), power (2), and
vibration (3). The answer is in the first row of $R$.

### Step-by-step mathematical solution

The means are 3 t, 3 kW, and 2 mm/s. The deviations are:

| Measurement | 1 | 2 | 3 | 4 | 5 | Sum of squares |
| --- | --- | --- | --- | --- | --- | --- |
| Load, $c_{i1}$ | −2 | −1 | 0 | 1 | 2 | 10 |
| Power, $c_{i2}$ | −1 | −2 | 1 | 0 | 2 | 10 |
| Vibration, $c_{i3}$ | 2 | −1 | −2 | −1 | 2 | 14 |

The sums of products are $2 + 2 + 0 + 0 + 4 = 8$ for load and power,
$-4 + 1 + 0 - 1 + 4 = 0$ for load and vibration, and $-2 + 2 - 2 + 0 + 4 = 2$ for
power and vibration. By {eq}`correlation-definition`,

$$
r_{12} = \frac{8}{\sqrt{10}\sqrt{10}} = 0.8, \qquad
r_{13} = 0, \qquad
r_{23} = \frac{2}{\sqrt{10}\sqrt{14}} \approx 0.169 .
$$

Power rises with the load. The correlation of 0 seems to say that vibration has
nothing to do with the load. The table shows the opposite: vibration is smallest
at 3 t and grows in both directions. The relation is strong, but not linear.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.statistics import correlation_matrix

measurements = [[1, 2, 4], [2, 1, 1], [3, 4, 0], [4, 3, 1], [5, 5, 4]]

correlation = correlation_matrix(measurements)

names = ["load", "power", "vibration"]
for name, value in zip(names, correlation[0], strict=True):
    print(f"load and {name}: {abs(value):.3f}")

# Compare with the solution above; allow a few roundings in double precision.
other = 2 / math.sqrt(140)
expected = [[1, 0.8, 0], [0.8, 1, other], [0, other, 1]]
np.testing.assert_allclose(correlation, expected, rtol=0, atol=1e-15)
```

The example needs only Axilentra, which installs NumPy. The project's tests run
it. It prints magnitudes, because a rounded zero can have a minus sign.

### Results and example visualizations

The program prints:

```text
load and load: 1.000
load and power: 0.800
load and vibration: 0.000
```

The numbers agree with the solution above.

```{figure} assets/correlation_example.svg
:alt: Two charts against the load from 1 to 5 tonnes. Left, power rises from about 2 to 5 kilowatts with r = 0.8. Right, vibration falls from 4 to 0 and rises to 4 again with r = 0.

The measurements. Only the plot reveals that vibration depends on the load.
```

**How to read the figure.** Each point is one measurement. On the left, the points rise from left to right
but not exactly along a line, which gives 0.8. On the right, they form a V. The falling half and the
rising half cancel in the sum of the products, so the correlation is 0. A flat cloud without any
relation would also give 0. The number cannot tell these cases apart, but the plot can.

## Advanced example: ice cream, accidents, and the season

### Problem statement

A town has the monthly sales of ice cream, the number of bicycle accidents, and the spending on
ice cream advertising for ten years. Ice cream and accidents have a correlation of 0.80, ice
cream and advertising only 0.23. Does ice cream have more to do with accidents than with
advertising?

The data are simulated. Ice cream and accidents both follow the season but do not influence each
other. Advertising increases the sales of ice cream.

The simple example showed a relation that the correlation misses. This one shows the opposite: a
strong correlation without a direct relation, and a weak one that hides an influence.

### Mathematical setup

There are $n = 120$ months and $p = 3$ variables. To remove the season, subtract from each value
the mean of its calendar month over the ten years. What remains says, for example, whether a
July was better than other Julys. Then compute the correlation of these differences.

If two variables are not related, the correlation of $m$ independent values lies within about
$\pm 2/\sqrt{m}$ in 95% of cases. Twelve means per variable were estimated from the 120 values,
so use $m = 120 - 12 = 108$. The limit is 0.19.

### Step-by-step mathematical solution

In the simulation, the sales are $100 + 40 q + 4 (w - 10) + e$ and the accidents
$50 + 15 q + f$, where $q$ is the season between −1 and 1 with the variance $\tfrac12$, $w$ the
advertising with the variance 4, and $e$ and $f$ random deviations with the variances 64 and 25.
The exact correlations follow from the variances and covariances:

| | Raw | Without the season |
| --- | --- | --- |
| Variance of the sales | $800 + 64 + 64 = 928$ | $64 + 64 = 128$ |
| Variance of the accidents | $112.5 + 25 = 137.5$ | $25$ |
| Covariance of both | $40 \cdot 15 \cdot \tfrac12 = 300$ | $0$ |
| Correlation of both | $300 / \sqrt{928 \cdot 137.5} = 0.84$ | $0$ |
| Covariance of sales and advertising | $4 \cdot 4 = 16$ | $16$ |
| Correlation of both | $16 / \sqrt{928 \cdot 4} = 0.26$ | $16 / \sqrt{128 \cdot 4} = 0.71$ |

The season creates the first correlation. In the second one, it only increases the variance of
the sales, which makes the influence of advertising look small.

### Reproduction with Python and Axilentra

```python
import math
import random

import numpy as np

from axilentra.statistics import correlation_matrix, mean

generator = random.Random(9)
names = ["ice cream", "accidents", "advertising"]
months = np.arange(120)
season = -np.cos(2 * math.pi * months / 12)
advertising = np.array([generator.gauss(10, 2) for _ in months])
ice_cream = 100 + 40 * season + 4 * (advertising - 10) + [generator.gauss(0, 8) for _ in months]
accidents = 50 + 15 * season + [generator.gauss(0, 5) for _ in months]
table = np.column_stack([ice_cream, accidents, advertising])

raw = correlation_matrix(table)
# Subtract from each value the mean of its calendar month over the ten years.
by_month = table.reshape(10, 12, 3)
adjusted = (by_month - mean(by_month, axis=0, backend="numpy")).reshape(120, 3)
within = correlation_matrix(adjusted)

print("pair                        raw  without season")
for j, k in [(0, 1), (0, 2), (1, 2)]:
    print(f"{names[j] + ' and ' + names[k]:25} {raw[j, k]:5.2f} {within[j, k]:15.2f}")

# Without a relation, a correlation of n values is within about 2 / sqrt(n) of 0.
# The means of 12 months were estimated, so 108 values remain.
print("limit for chance:", round(2 / math.sqrt(108), 2))
```

### Results and example visualizations

The program prints:

```text
pair                        raw  without season
ice cream and accidents    0.80           -0.05
ice cream and advertising  0.23            0.71
accidents and advertising -0.05            0.12
limit for chance: 0.19
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/correlation_matrix_data.svg
:alt: Three plots of 120 months. Ice cream sales and accidents both show ten regular waves with their peaks in summer. Advertising varies irregularly between about 5 and 16 without waves.

The three variables over ten years.
```

**How to read the figure.** Each wave is one year. Ice cream and accidents rise and fall
together with the season, which explains their correlation. Advertising shows no season, and no
relation is visible by eye.

#### The relations

```{figure} assets/correlation_matrix_advanced.svg
:alt: Four scatter plots. Top, raw values: ice cream against accidents forms a rising cloud with r = 0.80, ice cream against advertising a wide cloud with r = 0.23. Bottom, without the season: the first cloud has no direction, r = −0.05, and the second one rises clearly, r = 0.71.

Accidents and advertising against the sales of ice cream, before (top) and after (bottom) the
season was removed.
```

**How to read the figure.** Each point is one month. A cloud that rises from left to right means
a positive correlation. Compare the plots in each column from top to bottom: on the left, the
direction disappears together with the season; on the right, it appears.

**What this means for the town.** Within the same calendar month, more ice cream does not mean
more accidents: −0.05 is inside the limits for chance. The correlation of 0.80 is real and would
help to *predict* accidents from sales, but forbidding ice cream would prevent none.
Advertising, which seemed unimportant, has a clear relation to the sales, 0.71. The correlation
of accidents and advertising, 0.12, is inside the limits too.

**Before you use this with your own data:**

- Plot values over time before you correlate them. A common season or trend creates correlations
  between unrelated quantities.
- Remove a season or trend from all variables in the same way, and say so in the report.
- Removing the season does not prove a cause. Another common influence, such as warm days within
  a month, could remain.
- The limit $2/\sqrt{m}$ holds for one pair and independent values. With many pairs, some exceed
  it by chance; and values that follow one another are often similar, which makes the limit too
  small.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Relating measurements](../../tutorials/tutorial-03-related-measurements.md): the relations
  between columns, and what can distort them.

## References and Further Reading

The NIST Dataplot manual supports the definition.

```{footbibliography}
```
