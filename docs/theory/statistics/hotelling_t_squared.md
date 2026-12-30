# Hotelling's T-squared

## Overview

A machine should produce parts with a given length and weight. Does the mean of a sample agree with both targets **together**? Checking each quantity alone can miss a
problem: if long parts are normally heavy, parts that are slightly too long *and* slightly too light are suspicious. Hotelling's $T^2$ measures the distance between a mean and
the targets, and takes the relations between the quantities into account.

The input is a table with one observation per row, and one target per column. The result is one number without a unit: 0 if the mean equals the targets, and larger if the
difference is less typical. It is not a probability.

You need the [covariance matrix](covariance_matrix.md).

In Axilentra, the method identifier is `statistics.hotelling_t_squared`. The source catalog entry is
[C0275](../../IMPLEMENTATION_PROGRESS.md#c0275).

## Axilentra usage

```python
from axilentra.statistics import hotelling_t_squared

result = hotelling_t_squared([[1, 1], [2, 3], [3, 2]], [1, 1])
assert round(result, 12) == 4
```

The full signature is `hotelling_t_squared(values, mean, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_n$ | Observations of $p$ variables | Finite numbers; shape $(n, p)$ with $n > p \ge 1$ | Required |
| `mean` | $\mu$ | Means to compare with | $p$ finite numbers in the units and the order of the columns | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $T^2$ | Statistic | `float`, at least 0; no unit | — |

## Mathematical formulation

Let $\bar x$ be the mean of the observations and $S$ their covariance matrix with the divisor $n - 1$ {footcite:p}`nist-covariance`. Then {footcite:p}`nist-hotelling`

$$
T^2 = n (\bar x - \mu)^\mathsf{T} S^{-1} (\bar x - \mu) .
$$ (hotelling-definition)

$S$ must have an inverse. This requires $n > p$, no constant variable, and no variable that is a linear function of the others.

## Theory and mathematical reasoning

### One variable

For $p = 1$, $S$ is the variance $s^2$ and $T^2 = n(\bar x - \mu)^2 / s^2$. This is the square of the t statistic.

### The largest t statistic of all combinations

Combine the variables with the weights $a$ into one number $a^\mathsf{T} x$. Its squared t statistic is $n (a^\mathsf{T} \delta)^2 / (a^\mathsf{T} S a)$ with $\delta = \bar x - \mu$. By the Cauchy–Schwarz inequality for $S^{1/2} a$ and $S^{-1/2} \delta$,

$$
\frac{n (a^\mathsf{T} \delta)^2}{a^\mathsf{T} S a} \le n\, \delta^\mathsf{T} S^{-1} \delta = T^2 ,
$$ (hotelling-maximum)

with equality for $a = S^{-1} \delta$. So $T^2$ is at least as large as the squared t statistic of each single variable. It must not be compared with the limit for one variable.

### Units do not matter

Let $y = Ax + c$ with an invertible matrix $A$, and change $\mu$ in the same way. Then $\delta$ becomes $A\delta$ and $S$ becomes $ASA^\mathsf{T}$, and

$$
(A\delta)^\mathsf{T} (A S A^\mathsf{T})^{-1} A\delta = \delta^\mathsf{T} S^{-1} \delta .
$$

Other units, or sums and differences of the variables, give the same $T^2$.

### From the statistic to a decision

If the observations are independent and normally distributed with the mean $\mu$, then {footcite:p}`nist-hotelling`

$$
\frac{n - p}{p (n - 1)}\, T^2
$$ (hotelling-f)

follows an F distribution with $p$ and $n - p$ degrees of freedom. With SciPy, the p-value is `scipy.stats.f.sf((n - p) / (p * (n - 1)) * result, p, n - p)`.

For large $n$, the chi-squared distribution with $p$ degrees of freedom is a common approximation of the distribution of $T^2$. For small samples, it gives too many false alarms: about 13.7% instead of 5% for $n = 15$ and $p = 3$.

### The calculation

The function does not calculate $S^{-1}$. It divides the deviations of each column by their length and decomposes them as $Z = U \Sigma V^\mathsf{T}$. With $w$, the difference $\delta$ divided by the same lengths,

$$
T^2 = n(n - 1) \sum_{k=1}^{p} \Big( \frac{(V^\mathsf{T} w)_k}{\sigma_k} \Big)^2 .
$$ (hotelling-svd)

This follows from $S = D Z^\mathsf{T} Z D / (n - 1)$ with the diagonal matrix $D$ of the lengths. It loses only half as many digits as a calculation with $S$ if the variables are strongly related.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(np^2)$ |
| Auxiliary memory | $O(np)$ |
| Input dimensions | Exactly 2; give one variable as a table with one column |
| Processes arrays in bulk | Yes |

- **Constant or dependent variables:** the function raises `ValueError` if the smallest $\sigma_k$ is at most $10^{-10}$ times the largest one. Percentages that add up to 100 are a common case. Remove one of them yourself: if they are rounded, they add up to 99.9 or 100.1 in some rows, and the function does not detect the dependence. Targets that do not add up to exactly 100 then give a very large result.
- **Order of the targets:** the function cannot check it. A very large result can mean that two targets are exchanged.
- **Hidden dependence:** for data with a large offset, such as $10^9$ with a spread of 1, rounding of the data hides that a column is a sum of others. The result is then meaningless.
- **Missing values:** a `NaN` or an infinity raises `ValueError`.
- **Sample size:** $T^2$ grows with $n$ if the means differ. It does not measure how large the difference is.
- **No culprit:** the result does not say which variable is wrong.
- **Extreme values:** a single one changes $\bar x$ and $S$. See the [minimum covariance determinant](minimum_covariance_determinant.md).

## When, where, and why to use the method

Use it when:

- several related quantities have targets, and you want one answer;
- the direction of a possible difference is not known.

Avoid it, or take care, when:

- the observations are a time series. Neighboring values are then related, and false alarms become frequent;
- there are few more observations than variables. The result then varies strongly;
- you need the position of single observations. $T^2$ judges the mean.

## Illustrations of the theory

```{figure} assets/hotelling_t_squared_definition.svg
:alt: Left, a tilted cloud of points with ellipses around the mean. Two marked points have the same distance from the mean; the one along the cloud lies just inside the inner ellipse and the one across it far outside both. Right, the density of the statistic for 15 observations of three variables, with the limits of the F and of the chi-squared distribution; the first is larger.

Left: on each ellipse, all targets give the same $T^2$. Right: the distribution of $T^2$ for $n = 15$ and $p = 3$ in a simulation, with both limits for 5%.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/dependence_methods.py).

## Worked practical example

### Problem statement

Three parts are 1, 2, and 3 mm longer than a reference and 1, 3, and 2 g heavier. Compare their mean with the targets (1, 1) and (1, 3). The data are constructed for this example.

### Mathematical setup

There are $n = 3$ observations of $p = 2$ variables. Apply {eq}`hotelling-definition` to each target.

### Step-by-step mathematical solution

1. The mean is $(2, 2)$. The deviations are $(-1, -1)$, $(0, 1)$, and $(1, 0)$.
2. The covariance matrix and its inverse are

   $$
   S = \begin{pmatrix} 1 & 0.5 \\ 0.5 & 1 \end{pmatrix}, \qquad S^{-1} = \frac{2}{3} \begin{pmatrix} 2 & -1 \\ -1 & 2 \end{pmatrix} .
   $$

3. For the target $(1, 1)$, $\delta = (1, 1)$ and $\delta^\mathsf{T} S^{-1} \delta = \frac23 (2 - 1 - 1 + 2) = \frac43$, so $T^2 = 3 \cdot \frac43 = 4$.
4. For the target $(1, 3)$, $\delta = (1, -1)$ and $\delta^\mathsf{T} S^{-1} \delta = \frac23 (2 + 1 + 1 + 2) = 4$, so $T^2 = 12$.
5. Each variable alone gives $t^2 = 3 \cdot 1 / 1 = 3$ in both cases.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import hotelling_t_squared

parts = [[1, 1], [2, 3], [3, 2]]  # length, weight
along = hotelling_t_squared(parts, [1, 1])
across = hotelling_t_squared(parts, [1, 3])
print(f"target (1, 1): {along:.1f}, target (1, 3): {across:.1f}")

assert math.isclose(along, 4)
assert math.isclose(across, 12)
```

### Results and example visualizations

The program prints:

```text
target (1, 1): 4.0, target (1, 3): 12.0
```

```{figure} assets/hotelling_t_squared_example.svg
:alt: Three points, their mean at (2, 2), and two targets at (1, 1) and (1, 3). An ellipse that rises to the right passes through (1, 1). The target (1, 3) lies outside of it.

The ellipse contains all targets with $T^2 = 4$.
```

**How to read the figure.** Both targets have the same distance from the mean. Because longer parts tend to be heavier, a difference along this direction is less surprising than one across it. With three parts, neither is evidence: for
$T^2 = 12$, {eq}`hotelling-f` gives 3 with 2 and 1 degrees of freedom, and a p-value of 0.38.

## Advanced example: does the machine meet both targets?

### Problem statement

A machine makes parts with the target length 100 mm and the target weight 0.5 kg. Long parts are heavy: the correlation is 0.9. A sample has 30 parts. Do the targets hold, and when is $T^2$ better than checking both quantities alone?

The simple example compared two targets. Here, the statistic becomes a decision, and repeated data show when it helps. The data are simulated, and the seed was chosen so that both ways disagree. The example needs SciPy.

### Mathematical setup

The standard deviations are 2 mm and 0.001 kg. In the sample, the true mean is 0.15 standard deviations too long and 0.15 too light. Use {eq}`hotelling-f` with the limit 5%. For the separate checks, use two t tests with the limit 2.5% each, so that both together give at most 5% false alarms.

### Step-by-step mathematical solution

For $n = 30$ and $p = 2$, the factor in {eq}`hotelling-f` is $28 / (2 \cdot 29) = 0.483$.

*Expected size.* In standard deviations, $\delta = (0.15, -0.15)$. The combination $x_1 - x_2$ has the variance $2 - 2 \cdot 0.9 = 0.2$, so its squared difference is $0.3^2 / 0.2 = 0.45$ variances. For a single variable, it is only
$0.15^2 = 0.0225$, 20 times less.

### Reproduction with Python and Axilentra

```python
import numpy as np
from scipy.stats import f, ttest_1samp

from axilentra.statistics import hotelling_t_squared

target = [100, 0.5]  # mm, kg


def make_parts(generator, shift):
    """Draw 30 parts; the shift is in standard deviations."""
    unit = generator.multivariate_normal(shift, [[1, 0.9], [0.9, 1]], size=30)
    return target + unit * [2, 0.001]


def check(parts):
    """Return T-squared, its p-value, and the p-values of each quantity."""
    n, p = parts.shape
    result = hotelling_t_squared(parts, target)
    together = f.sf((n - p) / (p * (n - 1)) * result, p, n - p)
    return result, together, ttest_1samp(parts, target).pvalue


parts = make_parts(np.random.default_rng(8), [0.15, -0.15])
result, together, alone = check(parts)
print(f"T-squared {result:.1f}, p-value {together:.3f}")
print(f"alone: length {alone[0]:.3f}, weight {alone[1]:.3f}")

shifts = {"no shift": [0, 0], "against the relation": [0.15, -0.15], "along it": [0.3, 0.3]}
rates = {}
for k, (name, shift) in enumerate(shifts.items()):
    generator = np.random.default_rng([4, k])
    checks = [check(make_parts(generator, shift)) for _ in range(1000)]
    rates[name] = (
        np.mean([together < 0.05 for _, together, _ in checks]),
        np.mean([alone.min() < 0.025 for _, _, alone in checks]),
    )
    print(f"{name:20}  alarms: T-squared {rates[name][0]:.0%}, alone {rates[name][1]:.0%}")
```

### Results and example visualizations

The program prints:

```text
T-squared 7.6, p-value 0.038
alone: length 0.058, weight 0.298
no shift              alarms: T-squared 5%, alone 4%
against the relation  alarms: T-squared 90%, alone 13%
along it              alarms: T-squared 31%, alone 35%
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/hotelling_t_squared_data.svg
:alt: Scatter plot of weight against length, a narrow rising band. A small tilted ellipse surrounds the mean of the sample. The target lies slightly outside the ellipse, above it.

The 30 parts, their mean, and the ellipse of all targets with a p-value above 5%. The target lies just outside.
```

**How to read the figure.** The target is close to the mean in length and in weight. But it lies on the upper side of the band: in this sample, parts of the target length are on average lighter than the target weight. By chance, the mean weight of the sample is slightly above the target, although the true mean is below it.

#### When does it help?

```{figure} assets/hotelling_t_squared_advanced.svg
:alt: Bars for three situations. Without a shift, both ways give about 5 percent alarms. For the shift against the relation, T-squared gives almost 90 percent and the separate checks 13 percent. For the shift along the relation, T-squared gives 31 percent and the separate checks 35 percent.

Share of 1000 repeated samples with an alarm.
```

**What this means for the decision.** The sample speaks against the targets, although neither quantity alone does. Because 0.038 is close to the limit, measure more parts before you adjust the machine.

The repetitions show the reason. A shift against the relation is found in most samples by $T^2$, but rarely by the separate checks. A shift along the relation is found by both in only about a third of the samples, although it is twice as large.
$T^2$ is not better for every difference.

**Before you use this with your own data:**

- Plot the variables. Extreme values and curved relations change the result.
- The F distribution needs independent observations that are roughly normal.
- After an alarm, look at each variable and at the plot to find the cause.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Finding relations with a delay](../../tutorials/tutorial-13-relations-with-a-delay.md):
  a check whether several quantities still agree with their targets.

## References and Further Reading

The NIST handbook gives the statistic and its F distribution; the usual condition for it is independent, normally distributed observations. The maximum over combinations and the calculation are derived above.

```{footbibliography}
```
