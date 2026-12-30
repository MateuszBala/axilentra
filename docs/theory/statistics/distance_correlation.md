# Distance correlation

## Overview

The distance correlation measures how strongly two data sets depend on each other. The
ordinary [correlation](correlation_matrix.md) finds only relations that are close to a
straight line. The distance correlation also finds curves and other forms. For
distributions, it is 0 only if there is no dependence at all.

The input is two data sets with the same observations. Each can have one or several
variables. The result is one number from 0 to 1.

You need the [arithmetic mean](arithmetic_mean.md) and the Euclidean distance.

In Axilentra, the method identifier is `statistics.distance_correlation` and the source
catalog entry is [C0126](../../IMPLEMENTATION_PROGRESS.md#c0126).

## Axilentra usage

```python
from axilentra.statistics import distance_correlation

assert round(distance_correlation([-1, 0, 1], [1, 0, 1]), 4) == 0.5623
```

The full signature is `distance_correlation(x, y, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is
available from version 0.3.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_1, \dots, x_n$ | First data set | $n \ge 1$ observations of $p$ variables; shape $(n,)$ for $p = 1$ or $(n, p)$ | Required |
| `y` | $y_1, \dots, y_n$ | Second data set | The same $n$ observations of $q$ variables; shape $(n,)$ or $(n, q)$ | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $R$ | Distance correlation | $0 \le R \le 1$, no units | — |

## Mathematical formulation

Let $a_{kl} = |x_k - x_l|$ be the Euclidean distances within the first data set. Subtract the
mean of each row and column and add the mean of all distances:

$$
A_{kl} = a_{kl} - \bar{a}_{k\cdot} - \bar{a}_{\cdot l} + \bar{a}_{\cdot\cdot} .
$$ (dcor-centered)

Compute $B_{kl}$ from $b_{kl} = |y_k - y_l|$ in the same way. The *distance covariance* $V(x, y)$ and
the distance correlation $R$ are given by {footcite:p}`szekely-2007`

$$
V^2(x, y) = \frac{1}{n^2} \sum_{k,l=1}^{n} A_{kl} B_{kl}, \qquad
R^2 = \frac{V^2(x, y)}{\sqrt{V^2(x, x)\, V^2(y, y)}} .
$$ (dcor-definition)

If all observations of a data set are equal, the denominator is 0, and $R = 0$ by
definition. The function returns $R$. Some sources call $R^2$ the distance correlation.

## Theory and mathematical reasoning

### Why distances

The covariance multiplies deviations from the mean. For $y = x^2$ with symmetric $x$, positive
and negative products cancel, and the correlation is 0. The distance covariance asks another
question: does the distance of two observations in $x$ say something about their distance in $y$?
For $y = x^2$ it does, because observations that are close in $x$ are also close in $y$.

### Zero means independence

For distributions, $V^2$ is an integral of the squared difference between the joint
characteristic function and the product of the two separate ones, with a positive weight. This
difference is 0 everywhere only for independent quantities. Székely, Rizzo, and Bakirov
prove the following for distributions with finite means and for samples
{footcite:p}`szekely-2007`:

- $0 \le R \le 1$.
- For distributions, $R = 0$ if and only if the quantities are independent.
- For samples, $R = 1$ implies that $y$ follows from $x$ by a shift, a rotation or reflection, and
  one common factor.

### Comparison with the ordinary correlation

For two normal variables with the correlation $\rho$, the same article shows that
$R \le |\rho|$ and that $R/|\rho|$ is between 0.89 and 1. For such data, both measures say the same.
$R$ has no sign, so it does not show whether $y$ rises or falls with $x$.

### Samples have a positive bias

For independent data, $R$ is 0 only for the whole distribution. A sample gives a positive
number, because $V^2 \ge 0$ and random differences do not cancel. The value shrinks only like $n^{-1/2}$,
and it is larger for more variables. For three observations, a value of 0.6 means
nothing.

Do not read $R$ of a small sample alone. Compare it with the values after the rows of `y` are put in
random order, many times. If few of them reach the original value, there is a dependence.

### Calculation

Storing all distances needs memory for $n^2$ numbers. Axilentra computes them twice in blocks:
first for the means, then for the products. The memory stays small, and the time grows with $n^2$.
Each data set is first multiplied by a power of two, which does not change $R$ but avoids overflow.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ observations, $p + q$ variables | $O(n^2 (p + q))$ |
| Auxiliary memory | $O(n (p + q))$ |
| Input dimensions | 1 or 2 for each data set |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** the result is `NaN`.
- **Constant data:** the result is 0. The ordinary correlation gives `NaN` in this case.
- **Units:** a factor for a whole data set does not change the result. Different factors for its
  variables do. Scale variables with different units first.
- **Precision:** if the values are large compared with their spread, the differences lose digits.
- **Outliers:** the result uses the distances themselves, so extreme values have influence.
- **Cost:** 10,000 observations mean 100 million pairs, and ten times as many observations take a
  hundred times longer.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

## When, where, and why to use the method

Use the distance correlation when:

- a relation can have an unknown form, and you want to know if there is one;
- you relate groups of variables, for example three coordinates and two temperatures;
- the ordinary correlation is close to 0 and you want to check for other relations.

Avoid it, or take care, when:

- the direction of a linear relation matters. Use the [correlation](correlation_matrix.md);
- the sample is small. See the bias above;
- observations depend on each other, as in time series. A random order of the rows then does not show
  what independent data would give;
- you look for causes. A dependence does not show which quantity influences the other.

## Illustrations of the theory

```{figure} assets/distance_correlation_definition.svg
:alt: Four scatter plots of 200 points. A line with noise has both correlations close to 1. A parabola and a circle have correlations near 0 but distance correlations of about 0.5 and 0.2. Independent points have a correlation near 0 and a distance correlation of about 0.1.

Correlation $r$ and distance correlation $R$ for four relations. $R$ finds the parabola and the
circle. It is not 0 for the independent points, because the sample is finite.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/distance_methods.py).

## Worked practical example

### Problem statement

A cold store was 1 °C too cold, exactly right, and 1 °C too warm. Its control system made 1, 0, and 1
corrections. How strong is the dependence between the deviation and the corrections? The data are
constructed for this example.

### Mathematical setup

The observations are $x = (-1, 0, 1)$ and $y = (1, 0, 1)$. The ordinary correlation is 0, because the
products of the deviations, $-1/3$, $0$, and $1/3$, cancel.

### Step-by-step mathematical solution

The distances are

$$
a = \begin{pmatrix} 0 & 1 & 2 \\ 1 & 0 & 1 \\ 2 & 1 & 0 \end{pmatrix}, \qquad
b = \begin{pmatrix} 0 & 1 & 0 \\ 1 & 0 & 1 \\ 0 & 1 & 0 \end{pmatrix} .
$$

The row means are $(1, \tfrac23, 1)$ and $(\tfrac13, \tfrac23, \tfrac13)$, and the overall means
$\tfrac89$ and $\tfrac49$. Equation {eq}`dcor-centered` gives

$$
A = \frac{2}{9} \begin{pmatrix} -5 & 1 & 4 \\ 1 & -2 & 1 \\ 4 & 1 & -5 \end{pmatrix}, \qquad
B = \frac{2}{9} \begin{pmatrix} -1 & 2 & -1 \\ 2 & -4 & 2 \\ -1 & 2 & -1 \end{pmatrix} .
$$

Without the common factor $\tfrac{4}{81}$, the sums of the products are $18$ for $AB$, $90$ for $AA$,
and $36$ for $BB$. So

$$
R^2 = \frac{18}{\sqrt{90 \cdot 36}} = \frac{1}{\sqrt{10}}, \qquad
R = 10^{-1/4} \approx 0.562 .
$$

The distance correlation shows a relation that the ordinary correlation misses. Three observations
show how to calculate, but they prove nothing.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import correlation_matrix, distance_correlation

deviations = [-1, 0, 1]
corrections = [1, 0, 1]

linear = correlation_matrix(list(zip(deviations, corrections)))[0, 1]
distance = distance_correlation(deviations, corrections)
print(f"correlation {abs(linear):.3f}, distance correlation {distance:.3f}")

# Compare with the solution above; allow a few roundings in double precision.
assert math.isclose(linear, 0, abs_tol=1e-15)
assert math.isclose(distance, 10 ** (-1 / 4), rel_tol=1e-14)
```

The example needs only Axilentra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
correlation 0.000, distance correlation 0.562
```

The numbers agree with the solution above.

```{figure} assets/distance_correlation_example.svg
:alt: Heat maps of the matrices A and B from the example with their numbers. Both have negative values on the diagonal. They differ in the corners, where A is positive and B is negative.

The matrices $A$ and $B$. They agree in sign except in two corners: the first and the last
observation are far apart in temperature but have the same number of corrections.
```

## References and Further Reading

The article by Székely, Rizzo, and Bakirov introduces the method. It supports the definitions,
the properties, and the comparison for normal variables.

```{footbibliography}
```
