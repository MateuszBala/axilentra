# Principal component analysis

## Overview

Principal component analysis (PCA) finds the directions in which the rows of a
table vary most. If several variables change together, a few new variables, the
*components*, can describe most of the variation. This helps to plot tables with
many columns, to find common causes, and to reduce the amount of data.

The input is a table: each row is one observation and each column one variable. The
result contains the directions, the variance along each of them, and the
coordinates of the observations in the new directions, called *scores*.

You need the [covariance matrix](covariance_matrix.md) and the
[singular value decomposition](singular_value_decomposition.md).

In Axilentra, the method identifier is `statistics.principal_component_analysis`
and the source catalog entry is [C0466](../../IMPLEMENTATION_PROGRESS.md#c0466).
The method also covers the entry [E0281](../../IMPLEMENTATION_PROGRESS.md#e0281), the
[reconstruction](#leaving-components-out) of data from a few components.

## Axilentra usage

```python
from axilentra.statistics import principal_component_analysis

result = principal_component_analysis([[1, 1], [2, 2], [3, 3]])
assert result.variance_shares.round(12).tolist() == [1.0, 0.0]
assert result.components[:, 0].round(4).tolist() == [0.7071, 0.7071]
```

The full signature is `principal_component_analysis(values, *, backend=None)`. See
the [API reference](../../api/statistics.md) for accepted types and errors. The
function is available from version 0.3.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_{ij}$ | Value of variable $j$ in observation $i$ | Finite real numbers; shape $(n, p)$ with $n \ge 2$, $p \ge 1$ | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| `result.mean` | $\bar{x}$ | Mean of each variable | Shape $(p,)$; units of the variables | — |
| `result.components` | $V$, columns $v_c$ | Directions of the components | Shape $(p, k)$ with $k = \min(n, p)$; no units | — |
| `result.variances` | $\lambda_1 \ge \dots \ge \lambda_k \ge 0$ | Variances along the components | Shape $(k,)$; squared units of the variables | — |
| `result.variance_shares` | $\lambda_c / \sum_j \lambda_j$ | Shares of the total variance | Shape $(k,)$; from 0 to 1 | — |
| `result.scores` | $T = (t_{ic})$ | Coordinates of the observations | Shape $(n, k)$; units of the variables | — |

Some libraries store the components as rows. Axilentra stores them as columns. To
keep only the first $q$ components, use `result.components[:, :q]` and
`result.scores[:, :q]`.

## Mathematical formulation

Let $C$ be the matrix of the deviations $c_{ij} = x_{ij} - \bar{x}_j$ from the mean,
and $S = \frac{1}{n-1} C^{\mathsf T} C$ the covariance matrix. The first component
is the direction $v$ of length 1 for which the variance of the coordinates $C v$ is
largest:

$$
v_1 = \operatorname*{arg\,max}_{\lVert v \rVert = 1} \; v^{\mathsf T} S\, v .
$$ (pca-definition)

Each further component maximizes the same expression among the directions that are
perpendicular to the previous ones {footcite:p}`nist-pca`. The components follow
from the singular value decomposition $C = U \operatorname{diag}(s) V^{\mathsf T}$:

$$
\lambda_c = \frac{s_c^2}{n - 1}, \qquad T = C V = U \operatorname{diag}(s) .
$$ (pca-svd)

The data can be computed back from the result:
$x_i = \bar{x} + \sum_{c} t_{ic} v_c$.

The NIST handbook applies the method to *standardized* variables with mean 0 and
variance 1. Axilentra only subtracts the mean. Standardize the table first if you
want the version of the handbook; see [Scaling](#scaling).

## Theory and mathematical reasoning

### Why the singular vectors solve the problem

By {eq}`covariance-sum`, $v^{\mathsf T} S v$ is the variance of the weighted sum of
the variables with the weights $v$. It equals $\lVert C v \rVert^2 / (n - 1)$.
Equation {eq}`svd-stretching` shows that $\lVert C v \rVert$ is largest for the first
right singular vector, with the value $s_1$. Among the directions perpendicular to
$v_1$, the same argument gives $v_2$, and so on.

### Uncorrelated scores and total variance

The covariance matrix of the scores is
$\frac{1}{n-1} T^{\mathsf T} T = \operatorname{diag}(\lambda_1, \dots, \lambda_k)$,
because $U^{\mathsf T} U = I$. Scores of different components are therefore
uncorrelated.

A rotation does not change the length of the rows of $C$. The sum of all variances
is thus the same before and after:

$$
\sum_{j=1}^{p} s_{jj} = \sum_{c=1}^{k} \lambda_c .
$$ (pca-total)

This is why a component can be described by its *share* of the total variance.

### Leaving components out

If only the first $q$ components are kept, the squared error of the data, summed
over all values and divided by $n - 1$, is $\lambda_{q+1} + \dots + \lambda_k$. The
error is small if the remaining shares are small.

The data described by $q$ components are the mean plus the product of the scores and the directions:

```python
import numpy as np

from axilentra.statistics import principal_component_analysis

values = np.array([[1, 2], [3, 5], [5, 9]])
result = principal_component_analysis(values)
q = 1
rebuilt = result.mean + result.scores[:, :q] @ result.components[:, :q].T
assert np.allclose(rebuilt, values, atol=0.2)
```

If the input was standardized with `zscore` first, multiply the result by the standard
deviations of the original columns, and then add their means. Use the same `ddof` for `zscore` and for
the standard deviations.

(scaling)=
### Scaling

The variance of a variable depends on its units. A length has a million times larger
variance in millimeters than in meters, and would then dominate the first component.
If the variables have different units, standardize them:

```python
from axilentra.statistics import principal_component_analysis, zscore

table = [[1.60, 55], [1.75, 80], [1.82, 72], [1.68, 64]]  # meters, kilograms
result = principal_component_analysis(zscore(table, axis=0, ddof=1))
assert result.variances.sum().round(12) == 2  # every variable has variance 1
```

The components are then those of the [correlation matrix](correlation_matrix.md). If
all variables have the same units, standardizing is a choice: without it, variables
that vary more have more influence.

### Signs

If a component and its scores change their sign, the data do not change. Axilentra
uses the rule of the [singular value decomposition](singular_value_decomposition.md):
the first of the elements of $v_c$ with the largest magnitude is positive.

### Calculation

The function decomposes $C$ and does not form $S$. R's `prcomp` does the same,
because this is generally more accurate {footcite:p}`r-prcomp`: squaring the data
would lose variances below about $10^{-16} \lambda_1$.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ observations of $p$ variables | $O(n p k)$ |
| Auxiliary memory | $O(n p)$ |
| Output | $(n + p + 2)\,k + p$ numbers |
| Input dimensions | Exactly 2 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** they raise `ValueError`, because one of them
  would affect the whole result.
- **Few observations:** fewer than two raise `ValueError`. The deviations of $n$
  observations span at most $n - 1$ directions, so for $n \le p$ at least the last
  variance is zero up to rounding, and its component has no meaning.
- **Equal variances:** their components are not unique; any rotation within their
  common plane is equally valid.
- **Constant variables:** they get the weight 0 in all components with a positive
  variance. If all variables are constant, the shares are `NaN`, without a warning.
- **Overflow:** if a variance or a sum of a column exceeds about
  $1.8 \cdot 10^{308}$, the function raises `OverflowError`.
- **No convergence:** as for the singular value decomposition, this is very rare and
  raises `axilentra.errors.ConvergenceError`.
- **Extreme values:** one extreme observation can determine the first component.
- **Execution:** the calculation runs on the CPU and needs all data in memory. There
  is no streaming interface.

## When, where, and why to use the method

Use principal component analysis when:

- many variables are correlated and you want to describe them with fewer numbers;
- you want to plot observations with many variables in two dimensions;
- a later method needs uncorrelated inputs.

Avoid it, or take care, when:

- the relations between the variables are not linear;
- the variables have different units and are not standardized;
- the data contain extreme values. Look for them first;
- you need new variables that are easy to name. A component mixes all variables;
- you select components for a prediction. A component with a small variance can still
  be the one that matters.

There is no universal rule for the number of components. Look at the shares, and
check whether the result of your later step still changes. If the noise is equally strong in all
variables, an [optimal threshold](optimal_singular_value_threshold.md) of the centered data can
count them. If single values are completely wrong, use the [robust
version](robust_principal_component_analysis.md).

## Illustrations of the theory

```{figure} assets/principal_component_analysis_definition.svg
:alt: Variance of the coordinates against the angle of the direction from 0 to 180 degrees. It has its maximum of 4.5 at 45 degrees, marked as the first component, and its minimum of 0.5 at 135 degrees, marked as the second.

Variance of the data of the example below along all directions. The first component
is the direction of the maximum in {eq}`pca-definition`; the second one is
perpendicular to it.
```

The figures on this page are calculated from the values of the example, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/decomposition_methods.py).

## Worked practical example

### Problem statement

Two thermometers measure the temperature of the same machine:

| Reading | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Thermometer A (°C) | 48 | 49 | 50 | 51 | 52 |
| Thermometer B (°C) | 49 | 48 | 50 | 52 | 51 |

How much of the variation do both thermometers share, and how much is a difference
between them? The data are constructed for this example.

### Mathematical setup

There are $n = 5$ observations of $p = 2$ variables with the same units, so they are
not standardized.

### Step-by-step mathematical solution

Both means are 50 °C. The deviations are $(-2, -1)$, $(-1, -2)$, $(0, 0)$, $(1, 2)$,
and $(2, 1)$. Both columns have the sum of squares 10, and the sum of products is 8,
so

$$
S = \frac{1}{4} \begin{pmatrix} 10 & 8 \\ 8 & 10 \end{pmatrix}
= \begin{pmatrix} 2.5 & 2 \\ 2 & 2.5 \end{pmatrix} .
$$

The eigenvalues solve $(2.5 - \lambda)^2 = 2^2$: $\lambda_1 = 4.5$ and
$\lambda_2 = 0.5$. The eigenvectors with length 1 and the signs of the rule are

$$
v_1 = \frac{1}{\sqrt 2} \begin{pmatrix} 1 \\ 1 \end{pmatrix}, \qquad
v_2 = \frac{1}{\sqrt 2} \begin{pmatrix} 1 \\ -1 \end{pmatrix} .
$$

The shares are $4.5/5 = 0.9$ and $0.5/5 = 0.1$. The scores of the first component are
the sums of both deviations divided by $\sqrt 2$: $-3, -3, 0, 3, 3$ over $\sqrt 2$.
Those of the second are the differences: $-1, 1, 0, -1, 1$ over $\sqrt 2$.

Both elements of $v_1$ are equal, so the first component is the common temperature.
It explains 90% of the variance. The second component is the difference between the
thermometers, with 10%.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import principal_component_analysis

readings = [[48, 49], [49, 48], [50, 50], [51, 52], [52, 51]]

result = principal_component_analysis(readings)
for number, (share, component) in enumerate(
    zip(result.variance_shares, result.components.T, strict=True), start=1
):
    print(f"component {number}: {share:.0%} along {component.round(3)}")

# Compare with the solution above; allow a few roundings in double precision.
root = np.sqrt(2)
scores = np.array([[-3, -1], [-3, 1], [0, 0], [3, -1], [3, 1]]) / root
np.testing.assert_allclose(result.variances, [4.5, 0.5], rtol=1e-13)
np.testing.assert_allclose(result.components, np.array([[1, 1], [1, -1]]) / root, atol=1e-14)
np.testing.assert_allclose(result.scores, scores, atol=1e-13)
```

The example needs only Axilentra, which installs NumPy. The project's tests run
it.

### Results and example visualizations

The program prints:

```text
component 1: 90% along [0.707 0.707]
component 2: 10% along [ 0.707 -0.707]
```

The numbers agree with the solution above.

```{figure} assets/principal_component_analysis_example.svg
:alt: Two charts. Left, the five readings of thermometer B against A with two perpendicular arrows from the mean; the long one points to the upper right and the short one to the lower right. Right, the same points in the coordinates of the components, spread widely along the first and little along the second.

The readings and their scores. The arrows show the components, with lengths of one
standard deviation. The scores are the same points, rotated and with the mean at 0.
```

**How to read the figure.** Each point is one reading of both thermometers. On the left, the long arrow
points along the line on which both agree, and the short one across it. On the right, the same points
are turned so that the arrows become the axes. The horizontal position is the common temperature, and
the vertical one the difference between the thermometers. The points spread much more horizontally:
this is the 90%.

## Advanced example: a slow fault among eight sensors

### Problem statement

Eight sensors measure the temperature in a cooling system once per day. After 200 days, sensor 4
starts to read 1.5 °C too little. No value is unusual by itself, because the load and the
weather change all temperatures by several degrees. Can principal components reveal the fault?

The 300 days are simulated. The first 150 days are known to be normal and serve as a reference.

In the simple example, the important component was the one with the largest variance. Here, the
answer is in the part that explains almost nothing.

### Mathematical setup

All sensors report °C, so the variables are not standardized. Compute the components from the
first 150 days only. With the mean $\bar{x}$ and the matrix $V_2$ of the first two components,
split each day into two parts:

$$
x - \bar{x} = \underbrace{V_2 V_2^{\mathsf T} (x - \bar{x})}_{\text{in the plane}} + \underbrace{r}_{\text{the rest}} .
$$ (pca-residual)

The first part describes the usual common changes. The length $\lVert r \rVert$ is the distance
from the plane of these changes. As the limit for an alarm, use the 99% quantile of the
distances in the reference.

### Step-by-step mathematical solution

*A small instance.* Two sensors always change together, so the first component is
$v_1 = (1, 1)/\sqrt{2}$. The common temperature has a standard deviation of 3 °C, and each
sensor has an error of 0.3 °C. The scores then have the standard deviation $3\sqrt{2} = 4.2$.
Now sensor 2 reads 1.5 °C too little, which adds $(0, -1.5)$:

- The score changes by $-1.5/\sqrt{2} = -1.06$. This is a quarter of its standard deviation and
  cannot be noticed.
- The distance from the line changes by $1.5/\sqrt{2} = 1.06$. Without a fault, this distance
  has the standard deviation 0.3, so the change is 3.5 times as large.

The same fault is invisible along the component with the large variance and clear in the
direction with the small one.

*The cooling system.* Two causes, load and weather, change all eight sensors. So two components
should explain nearly everything, and the other six contain only the errors of the sensors.

### Reproduction with Python and Axilentra

```python
import math
import random

import numpy as np

from axilentra.statistics import principal_component_analysis, quantile

generator = random.Random(12)
days = 300
load = np.array([generator.gauss(0, 1) for _ in range(days)])
outside = np.array([generator.gauss(0, 1) for _ in range(days)])
effects = np.array(
    [[3.0, 2.5, 2.0, 2.8, 0.5, 0.2, 1.0, 1.5], [0.3, 0.8, 1.5, 0.1, 2.5, 2.8, 2.0, 1.0]]
)
noise = np.array([[generator.gauss(0, 0.3) for _ in range(8)] for _ in range(days)])
temperatures = 60 + np.column_stack([load, outside]) @ effects + noise
temperatures[200:, 3] -= 1.5  # From day 201, sensor 4 reads too little.

normal = principal_component_analysis(temperatures[:150])
print("shares of the variance:", normal.variance_shares.round(3))


def split(readings):
    """Return the scores of two components and the distance from their plane."""
    deviations = readings - normal.mean
    plane = normal.components[:, :2]
    scores = deviations @ plane
    return scores, np.sqrt(np.sum((deviations - scores @ plane.T) ** 2, axis=1))


scores, distances = split(temperatures)
size = np.sqrt(np.sum(scores**2 / normal.variances[:2], axis=1))
sensor = temperatures[:, 3]
low, high = quantile(sensor[:150], [0.005, 0.995])
rules = {
    "sensor 4 alone": (sensor < low) | (sensor > high),
    "two components": size > quantile(size[:150], 0.99),
    "distance from the plane": distances > quantile(distances[:150], 0.99),
}
for name, alarm in rules.items():
    print(
        f"{name:24} days 151-200: {alarm[150:200].mean():4.0%}, days 201-300: {alarm[200:].mean():4.0%}"
    )

rest = temperatures[200:] - normal.mean - scores[200:] @ normal.components[:, :2].T
print("mean remaining deviation per sensor:", rest.mean(axis=0).round(1))
```

### Results and example visualizations

The program prints:

```text
shares of the variance: [0.752 0.238 0.002 0.002 0.002 0.001 0.001 0.001]
sensor 4 alone           days 151-200:   0%, days 201-300:   0%
two components           days 151-200:   0%, days 201-300:   3%
distance from the plane  days 151-200:   2%, days 201-300:  77%
mean remaining deviation per sensor: [ 0.5  0.3  0.3 -1.1 -0.1 -0.2  0.1  0.1]
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/principal_component_analysis_data.svg
:alt: Two plots. Left, the readings of sensors 1, 4, and 6 over 300 days. All vary between about 52 and 70 degrees; the readings of sensor 4 after day 200 look like those before. Right, sensor 4 against sensor 1: a narrow rising band, and the points after day 200 lie slightly below it.

Three of the eight sensors over time, and sensors 1 and 4 against each other.
```

**How to read the figure.** On the left, the shaded part shows the days with the fault. Its
values lie in the usual range of sensor 4, and the line shows no step. On the right, each point
is one day. Both sensors react to the load, so the points form a band. The days with the fault
lie at its lower edge, but this pair of sensors alone does not separate them.

#### Components and distances

```{figure} assets/principal_component_analysis_advanced.svg
:alt: Two plots over the days. Top, the size of the first two scores: it varies irregularly and does not change at day 200. Bottom, the distance from the plane: it is almost always below the limit until day 200 and mostly above it afterwards.

Two measures for each day, each with the limit from the 150 reference days.
```

**How to read the figure.** Each point is one day, and the dashed lines are the limits. A few
points above a limit are expected. Look for a lasting change. In the upper plot, there is none:
the usual changes continue as before. In the lower plot, the points move up at day 200, and
most of them stay above the limit.

**What this means for the cooling system.**

- Two components explain 99% of the variance. Somebody who keeps only them, as is common for
  plots, removes the fault from the data.
- The distance from the plane gives an alarm on 77% of the days with the fault, but on only 2%
  of days 151 to 200. A single alarm means little, a series of them a lot.
- The mean of the rest per sensor has the largest deviation, −1.1 °C, at sensor 4. The other
  sensors deviate too, because the plane distributes the error among them. The largest deviation
  is a hint where to look first, not a proof.

**Before you use this with your own data:**

- Compute the components from data that are known to be normal. A fault in the reference becomes
  part of the "usual" changes.
- A small share of the variance does not mean that a component is unimportant. It depends on the
  question.
- Check the limit with normal days that were not used for the components, as days 151 to 200
  here.
- New but harmless conditions, such as a hotter summer than in the reference, can also increase
  the distance if the sensors react differently.
- Standardize the variables first if their units differ.

## Tutorials

These tutorials use the method in practice, each with a simple and an advanced notebook:

- [Summarizing many sensors](../../tutorials/tutorial-04-principal-components.md): the components of
  the sensors, their number, and noise reduction.
- [Hidden groups and sources](../../tutorials/tutorial-09-hidden-groups-and-sources.md): the number
  of sources in noisy sensors (advanced notebook).

## References and Further Reading

The NIST handbook supports the definition by maximal variance, for standardized
variables. The R documentation supports the calculation with the singular value
decomposition and the divisor $n - 1$.

```{footbibliography}
```
