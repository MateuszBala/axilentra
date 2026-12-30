# Cross-correlation matrix

## Overview

This method relates two groups of quantities: for example, the settings of a machine and the properties of its products. It computes the
[Pearson correlation](correlation_matrix.md) of each column of one table with each column of another.

The input is two tables whose rows belong together: row 7 of both describes the same product. The result is a table with one row per column of the
first input and one column per column of the second. All numbers lie between −1 and 1 and have no unit.

In signal processing, a *cross-correlation* is often a sum of products for several delays, without a subtracted mean. This method has no delay. For
delays, see the [lagged correlation matrix](lagged_correlation_matrix.md).

In Axilentra, the method identifier is `statistics.cross_correlation_matrix`. The source catalog entry is
[C0345](../../IMPLEMENTATION_PROGRESS.md#c0345).

## Axilentra usage

```python
from axilentra.statistics import cross_correlation_matrix

result = cross_correlation_matrix([[1], [2], [3]], [[6, 1], [4, 2], [2, 3]])
assert result.round(12).tolist() == [[-1.0, 1.0]]
```

The full signature is `cross_correlation_matrix(x, y, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_{ij}$ | First table: observation $i$ of variable $j$ | Numbers; shape $(n, p)$ with $n, p \ge 1$ | Required |
| `y` | $y_{ik}$ | Second table: observation $i$ of variable $k$ | Numbers; shape $(n, q)$ with $q \ge 1$ | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $C = (r_{jk})$ | Correlations between both tables | Shape $(p, q)$; no units; $-1 \le r_{jk} \le 1$ | — |

## Mathematical formulation

Let $\bar x_j$ and $\bar y_k$ be the means of the columns. The result is

$$
r_{jk} = \frac{\sum_{i=1}^{n} (x_{ij} - \bar x_j)(y_{ik} - \bar y_k)}
{\sqrt{\sum_{i=1}^{n} (x_{ij} - \bar x_j)^2}\, \sqrt{\sum_{i=1}^{n} (y_{ik} - \bar y_k)^2}} .
$$ (cross-correlation-definition)

Each element is an ordinary Pearson correlation {footcite:p}`nist-correlation`. If a column is constant, its sum of squares is 0 and its correlations are
undefined.

## Theory and mathematical reasoning

### A block of a larger matrix

Put both tables next to each other, so that there are $p + q$ columns. Their correlation matrix has four blocks:

$$
\begin{pmatrix} R_{xx} & C \\ C^\mathsf{T} & R_{yy} \end{pmatrix} .
$$ (cross-correlation-block)

This method calculates only the block $C$, because {eq}`cross-correlation-definition` is the same formula for the same pairs of columns. The block is
usually not square and not symmetric. Swapping the tables gives $C^\mathsf{T}$.

### Units and range

Divide the deviations of each column by the root of their sum of squares, so that they have the length 1. Then $r_{jk}$ is the product of two such columns. By the
Cauchy–Schwarz inequality, it lies between −1 and 1. The limits are reached only if one column is a linear function of the other.

If a column is replaced by $a + b x_{ij}$ with $b \ne 0$, the length cancels $|b|$. Only the sign can change.

### Many numbers and chance

The result contains $pq$ numbers. For unrelated, normally distributed variables, each has a standard deviation of about $1/\sqrt{n}$, so about 5% of the numbers are beyond
$\pm 1.96/\sqrt{n}$. Among many numbers, some large ones are therefore expected.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(npq)$ |
| Auxiliary memory | $O(n(p + q))$ |
| Output | $pq$ numbers |
| Input dimensions | Exactly 2 for each table |
| Processes arrays in bulk | Yes |

- **Matching rows:** rows are matched by their position. The function does not compare the index of pandas objects.
- **Constant variable:** its row or column is `NaN`, without a warning. This includes every variable if there is one observation.
- **Missing values:** a `NaN` or an infinity makes the row or the column of its variable `NaN`. The other results are not affected.
- **The same column in both tables** can give 0.9999999999999998 instead of 1, because of rounding.
- **`numpy.corrcoef(x, y)`** returns the whole matrix {eq}`cross-correlation-block` and expects variables in rows.

## When, where, and why to use the method

Use it when:

- there are two groups of variables, such as causes and results, and the relations within a group do not matter;
- the tables have many columns. The full correlation matrix would then be much larger.

Avoid it, or take care, when:

- the relation can be curved. Use the [distance correlation](distance_correlation.md) and plot the data;
- the rows are times, and one quantity reacts later. Use the [lagged correlation matrix](lagged_correlation_matrix.md);
- a correlation is to prove a cause. A third quantity can influence both.

## Illustrations of the theory

```{figure} assets/cross_correlation_matrix_definition.svg
:alt: A square of five rows and five columns, divided into four blocks. The upper right block with two rows and three columns is highlighted and labeled C. The blocks on the diagonal are labeled R of x and R of y.

The method calculates only the block $C$ of the correlation matrix of both tables, here for $p = 2$ and $q = 3$.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/dependence_methods.py).

## Worked practical example

### Problem statement

In five test drives of an electric car, the driver chose the speed levels 1, 2, 3, 4, 5 and the loads 5, 2, 1, 4, 3 (in 100 kg). Afterward, the wear of the tires was 5, 2, 1, 4, 3 points,
and the charge left in the battery was 8, 6, 4, 2, 0 units. Which choice is related to which result? The data are constructed for this example.

### Mathematical setup

The first table has the columns speed and load, and the second one wear and charge. Apply {eq}`cross-correlation-definition`.

### Step-by-step mathematical solution

1. The means are 3 for the speed, the load, and the wear, and 4 for the charge.
2. The deviations are $(-2, -1, 0, 1, 2)$ for the speed, $(2, -1, -2, 1, 0)$ for the load and the wear, and $(4, 2, 0, -2, -4)$ for the charge.
3. The sums of squares are 10, 10, 10, and 40.
4. Speed and wear: the sum of products is $-4 + 1 + 0 + 1 + 0 = -2$, so $r = -2/10 = -0.2$.
5. Speed and charge: $-8 - 2 + 0 - 2 - 8 = -20$, so $r = -20 / \sqrt{10 \cdot 40} = -1$.
6. Load and wear have the same deviations, so $r = 1$. Load and charge: $8 - 2 + 0 - 2 + 0 = 4$, so $r = 4/20 = 0.2$.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import cross_correlation_matrix

choices = [[1, 5], [2, 2], [3, 1], [4, 4], [5, 3]]  # speed, load
results = [[5, 8], [2, 6], [1, 4], [4, 2], [3, 0]]  # wear, charge

correlations = cross_correlation_matrix(choices, results)
for name, row in zip(("speed", "load"), correlations):
    print(f"{name:5}  wear {row[0]:5.2f}  charge {row[1]:5.2f}")

np.testing.assert_allclose(correlations, [[-0.2, -1], [1, 0.2]])
```

### Results and example visualizations

The program prints:

```text
speed  wear -0.20  charge -1.00
load   wear  1.00  charge  0.20
```

```{figure} assets/cross_correlation_matrix_example.svg
:alt: Four small scatter plots in two rows and two columns. Speed against charge is a falling line, and load against wear a rising line. The other two plots show no line.

One plot for each element of the matrix.
```

**How to read the figure.** The rows are the choices and the columns the results, as in the matrix. The charge depends on the speed, and the wear on the load. With only five drives, the values
±0.2 mean nothing.

## Advanced example: which setting influences the quality?

### Problem statement

A machine has three settings: temperature, pressure, and speed. They vary around their targets. For 300 products, the thickness and the number of defects per meter are recorded. Which
settings should be controlled more closely?

The simple example had only relations on a line. Here, one relation is a curve, and one must decide which of six numbers can be chance. The data are simulated, so the true relations are
known.

### Mathematical setup

The settings are independent and normally distributed, in standard deviations from the target. The thickness is twice the temperature plus noise with the standard deviation 1. The defects are the square of the pressure:
a deviation in either direction does harm. The speed has no effect. Compute {eq}`cross-correlation-definition` and compare it with the limit for chance.

### Step-by-step mathematical solution

*Temperature and thickness.* The covariance is 2 and the variance of the thickness is $4 + 1$, so the true correlation is $2/\sqrt 5 = 0.89$.

*Pressure and defects.* For a symmetric distribution, $\operatorname{Cov}(X, X^2) = \operatorname{E} X^3 = 0$. The true correlation is 0, although the pressure determines the defects completely.

*Chance.* The limit is $1.96/\sqrt{300} = 0.113$ for two independent variables. Four of the six pairs are independent. At least one of them is beyond the limit with a probability of about $1 - 0.95^4 = 0.19$.

The limit does not fit pressure and defects: they are uncorrelated but not independent. Their number varies more and is beyond 0.113 in about 38% of all data sets.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import cross_correlation_matrix, distance_correlation

generator = np.random.default_rng(5)

# Settings in standard deviations from their targets, and results.
names = ["temperature", "pressure", "speed"]
settings = generator.normal(size=(300, 3))
thickness = 2 * settings[:, 0] + generator.normal(size=300)
defects = settings[:, 1] ** 2
results = np.column_stack((thickness, defects))

correlations = cross_correlation_matrix(settings, results)
curved = [distance_correlation(setting, defects) for setting in settings.T]
print(f"limit for chance: {1.96 / 300**0.5:.3f}")
for name, row, distance in zip(names, correlations, curved):
    print(f"{name:11}  thickness {row[0]:5.2f}  defects {row[1]:5.2f}, distance {distance:.2f}")
```

### Results and example visualizations

The program prints:

```text
limit for chance: 0.113
temperature  thickness  0.91  defects -0.07, distance 0.11
pressure     thickness  0.06  defects  0.01, distance 0.54
speed        thickness -0.14  defects  0.05, distance 0.13
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/cross_correlation_matrix_data.svg
:alt: Two scatter plots. Left, thickness against temperature, a rising band. Right, defects against pressure, a parabola with its lowest point at 0.

Two of the six pairs. Left: a relation on a line. Right: a relation on a curve.
```

**How to read the figure.** Both settings matter. But on the right, high and low pressures do the same harm, so there is no rising or falling tendency.

#### The correlations

```{figure} assets/cross_correlation_matrix_advanced.svg
:alt: Table of six colored cells with three rows for the settings and two columns for the results. Only temperature and thickness has a strong color, 0.91. The others are between minus 0.14 and 0.06.

The cross-correlation matrix. The color shows the sign and the size.
```

**How to read the figure.** Only one number is large. The number for speed and thickness is −0.14 and beyond the limit 0.113, although the speed has no effect. With four independent pairs, this happens in about a fifth of all
data sets.

**What this means for the decision.** Control the temperature to keep the thickness constant. Control the pressure too: the correlation 0.01 suggests no relation, but the plot and the
distance correlation 0.54 show a strong one. Unrelated data of this size give a distance correlation of about 0.1, not 0, so 0.11 and 0.13 mean nothing. Do not act on the speed; check it with new data first.

**Before you use this with your own data:**

- Plot each pair that matters. A number near 0 excludes only a relation on a line.
- Count the numbers in the matrix before you judge the largest one.
- Check that the rows of both tables are in the same order.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Finding relations with a delay](../../tutorials/tutorial-13-relations-with-a-delay.md):
  relations between two groups of quantities, also with a delay.

## References and Further Reading

The NIST manual defines the correlation of two variables. The view as a block of a larger matrix is derived above.

```{footbibliography}
```
