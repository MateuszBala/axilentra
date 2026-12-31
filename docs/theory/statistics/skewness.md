# Skewness

## Overview

The skewness measures how asymmetric data are around their mean. It is 0 for symmetric
data, usually positive if the tail with large values is longer, and usually negative if the tail
with small values is longer. It has no unit, so you can compare quantities that are measured in
different units.

The idea: deviations from the mean always add up to 0, but their third powers do not. A few
large deviations on one side weigh more than many small ones on the other side, and the
cube keeps their sign.

The input is a collection of real numbers, and the result is one number. You need the
[arithmetic mean](arithmetic_mean.md) and the variance. The skewness is the normalized
[cumulant](cumulant.md) of order 3.

In Axilentra, the method identifier is `statistics.skewness` and the source catalog
entry is [E0359](../../IMPLEMENTATION_PROGRESS.md#e0359).

## Axilentra usage

```python
from axilentra.statistics import skewness

assert round(skewness([2, 3, 3, 4, 8]), 2) == 1.17
```

The full signature is `skewness(values, *, axis=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is
available from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_N$ | The data | $N \ge 1$ real numbers in the same units; any shape from one dimension | Required |
| `axis` | Not applicable | Array axis along which the index $i$ runs | An existing axis; negative numbers count from the last | `None`: all values form one sample |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $\lambda_3$ | Skewness | Real number without a unit | `NaN` if all values are equal |

## Mathematical formulation

Let $\bar{x}$ be the mean of the $N$ values. Their central moments are

$$
m_n = \frac{1}{N} \sum_{i=1}^{N} (x_i - \bar{x})^n .
$$ (skewness-moments)

$m_2$ is the variance with the divisor $N$. The skewness is

$$
\lambda_3 = \frac{m_3}{m_2^{3/2}} .
$$ (skewness-definition)

This is the coefficient of Fisher and Pearson, which many sources call $g_1$
{footcite:p}`nist-shape`.

## Theory and mathematical reasoning

### Why the third power

$m_1$ is always 0, and $m_2$ has no negative terms, so neither can show a direction. The
third power is the first one that keeps the sign and does not cancel. If the data are
symmetric around $\bar{x}$, each term $(x_i - \bar{x})^3$ has a partner with the opposite
sign, so $m_3 = 0$.

The reverse is false: $m_3$ can also be 0 for asymmetric data, if a long thin tail on one
side balances a short thick one on the other.

### Why the division

$m_3$ has the cubed unit of the data, and so does $m_2^{3/2}$. Their ratio has no unit. For
$y_i = a + b x_i$ with $b > 0$, $m_3$ grows by $b^3$ and $m_2^{3/2}$ also, so
$\lambda_3$ stays the same. For $b < 0$, only its sign changes.

### Sums become symmetric

The third central moment equals the third cumulant, and cumulants of independent quantities
add up; see [cumulants](cumulant.md). The sum of $q$ independent quantities with the same
distribution therefore has the skewness

$$
\frac{q\, m_3}{(q\, m_2)^{3/2}} = \frac{\lambda_3}{\sqrt{q}} .
$$ (skewness-sum)

### Values or population

The result describes the given values. As an estimate for a population, it is biased. The
*adjusted* version multiplies it by $\sqrt{N(N-1)}/(N-2)$ for $N > 2$
{footcite:p}`nist-shape`. The factor is 1.49 for 5 values and 1.02 for 100. Axilentra does
not apply it.

### Random scatter

Even samples from a normal distribution have a skewness other than 0. For large $N$, its
standard deviation is about $\sqrt{6/N}$. The reason: for normal data, the estimate is
close to the mean of the Hermite polynomial $z^3 - 3z$ over the standardized values $z$, and
this polynomial has the variance $3! = 6$. A value within $\pm 2\sqrt{6/N}$ is thus no
evidence of asymmetry. This is a rule of thumb, not an exact test.

### The largest possible value

For standardized values $z_i$, the sums of $z_i$ and $z_i^2$ are fixed: 0 and $N$. Where the sum of $z_i^3$
is largest under these two conditions, the method of Lagrange multipliers gives a quadratic
equation, the same for every $z_i$. So the values take only two levels. If the upper level contains
the share $p$ of the values, the skewness is

$$
\frac{1 - 2p}{\sqrt{p\,(1 - p)}} .
$$

It grows as $p$ falls. The smallest possible share is one value, $p = 1/N$, which gives

$$
\lambda_3 \le \frac{N - 2}{\sqrt{N - 1}} .
$$ (skewness-bound)

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $N$ values | $O(N)$ |
| Auxiliary memory | $O(N)$, for the deviations and their powers |
| Input dimensions | Any number from 1 |

- **Extreme values:** one wrong value can determine the result. In a sample of $N$ values, the
  largest possible skewness is given by {eq}`skewness-bound`. A single value far from all others
  comes close to it.
- **Rounding:** the deviations are divided by the largest of them before the powers are
  taken, so very large or small units cause no overflow.
- **Missing values and infinities:** one `NaN` or infinity makes the result of its sample
  `NaN`. Remove missing values first if that suits your problem.
- **Equal values:** without variance, the result is undefined and given as `NaN`.
- **Execution:** the calculation runs on the CPU, processes arrays in bulk, and needs all
  data in memory. There is no streaming interface.

## When, where, and why to use the method

Use the skewness when:

- you want to know whether a transformation, such as a logarithm, made data symmetric;
- a formula corrects a normal approximation, as for the
  [total of insurance claims](cumulant.md#advanced-example-a-reserve-for-40-insurance-claims);
- you compare the asymmetry of quantities with different units.

Avoid it, or take care, when:

- the data can contain errors. Compare the distances of the
  [quantiles](quantile.md) from the median instead: they resist extreme values;
- the data have several peaks. One number cannot describe them; draw a
  [density](kernel_density.md);
- the sample is small. With 20 values, the scatter for normal data is already about 0.5.

## Illustrations of the theory

```{figure} assets/skewness_definition.svg
:alt: Three densities with their mean as a dashed line. The left one has a long tail to the left and skewness minus 1.41, the middle one is symmetric with skewness 0, and the right one has a long tail to the right and skewness 1.41.

Densities with the mean 0 and the variance 1. Here, the sign of the skewness shows
the side of the longer tail. The mean, drawn as a dashed line, is pulled to that side of the peak.
```

The figures of this section and of the simple example are drawn by a
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/shape_methods.py).

## Worked practical example

### Problem statement

A help desk answered five calls after 2, 3, 3, 4, and 8 minutes. Is the distribution of the
waiting times symmetric? The data are constructed for this example.

### Mathematical setup

Here, $N = 5$ and $x = (2, 3, 3, 4, 8)$. We need the mean, then $m_2$ and $m_3$ from
{eq}`skewness-moments`, and finally {eq}`skewness-definition`.

### Step-by-step mathematical solution

The mean is $20 / 5 = 4$, so the deviations are $-2, -1, -1, 0, 4$. Then

$$
m_2 = \frac{4 + 1 + 1 + 0 + 16}{5} = 4.4, \qquad
m_3 = \frac{-8 - 1 - 1 + 0 + 64}{5} = 10.8 .
$$

The skewness is $10.8 / 4.4^{3/2} = 10.8 / 9.230 \approx 1.170$. It is positive: the one
long wait outweighs the three short ones, although it is only one of five values.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import skewness

minutes = [2, 3, 3, 4, 8]
result = skewness(minutes)
print(f"skewness {result:.3f}")

# Compare with the solution above; allow a few roundings in double precision.
assert math.isclose(result, 10.8 / 4.4**1.5, rel_tol=1e-14)
```

### Results and example visualizations

The program prints:

```text
skewness 1.170
```

The number agrees with the solution above.

```{figure} assets/skewness_example.svg
:alt: Two plots. Left, the five waiting times as points on a line, with the mean at 4 minutes. Right, bars of the third powers of the deviations: minus 8, minus 1, minus 1, 0 and 64.

Left: the data and their mean. Right: the terms of $m_3$.
```

**How to read the figure.** On the left, three of the five points lie left of the mean, and the
one at 8 minutes lies far to the right. On the right, each bar is the third power of a
deviation. The last bar is much larger than the others together, so the sum is positive.

## Advanced example: a measurement in the wrong unit

### Problem statement

A laboratory measured the concentration of a substance in 400 samples, in milligrams per liter.
Later calculations assume symmetric data. Should the laboratory use the concentrations or
their logarithms? One result was accidentally entered in micrograms, which nobody knows yet.

The data are simulated with a lognormal distribution, so the logarithms are symmetric by
construction. The difficulty is that the wrong value distorts the number on which the
decision is based.

### Mathematical setup

The skewness is computed for $x_i$ and for $\log x_i$. For normal data, values within
$\pm 2\sqrt{6/400} = \pm 0.24$ are usual. A unit error multiplies one value by 1000. On
the logarithmic scale, it adds $\log 1000 = 6.9$.

### Step-by-step mathematical solution

One value $D$ standard deviations from the others changes $m_3$ by about $D^3/N$. The
logarithms have a standard deviation of 0.8, so $D \approx 6.9/0.8 = 8.6$, and the change of the
skewness is about $8.6^3 / 400 = 1.6$, reduced to about 1.2 because $m_2$ also grows, by
the factor $1 + 8.6^2/400 = 1.19$, and $1.19^{3/2} = 1.29$. A single value out of 400
would thus hide that the logarithms are symmetric.

For the concentrations themselves, the effect is far larger. The wrong value is so extreme that
the skewness almost reaches its largest possible value,
$398/\sqrt{399} = 19.9$, whatever the other 399 values are.

The remedy: first find the wrong value with a method that resists it, here the distance from the
median compared with the [interquartile range](interquartile_range.md), and then
compute the skewness again.

### Reproduction with Python and Axilentra

```python
import math
import random

import numpy as np

from axilentra.statistics import quantile, skewness

generator = random.Random(3)
correct = [generator.lognormvariate(1, 0.8) for _ in range(399)]
# One result was entered in micrograms instead of milligrams.
wrong = 1000 * generator.lognormvariate(1, 0.8)
samples = np.array([*correct, wrong])
limit = 2 * math.sqrt(6 / len(samples))
print(f"usual range for normal data: -{limit:.2f} to {limit:.2f}")


def report(name, values):
    print(f"{name:30} {skewness(values):6.2f}")


report("all values", samples)
report("logarithms", np.log(samples))

# Find the wrong value on the logarithmic scale, where the others are symmetric.
logs = np.log(samples)
low, middle, high = quantile(logs, [0.25, 0.5, 0.75])
suspicious = np.abs(logs - middle) > 3 * (high - low)
print("suspicious values:", np.round(samples[suspicious]).tolist())

kept = samples[~suspicious]
report("without the wrong value", kept)
report("logarithms without it", np.log(kept))
```

### Results and example visualizations

The program prints:

```text
usual range for normal data: -0.24 to 0.24
all values                      19.87
logarithms                       1.15
suspicious values: [1637.0]
without the wrong value          2.74
logarithms without it            0.12
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/skewness_data.svg
:alt: Two histograms of the 400 samples. Left, the concentrations up to 26 milligrams per liter with a long tail to the right, and a note that one value at 1637 lies outside. Right, the logarithms, which form a symmetric hill around 1, and one separate value at 7.4.

The 400 results. Left: concentrations; the wrong value lies far outside the plot. Right: their
logarithms.
```

**How to read the figure.** The left histogram falls slowly to the right, which is the asymmetry
of the correct values. In the right histogram, the hill is symmetric, and one value stands alone
far to the right.

#### The skewness with and without the wrong value

```{figure} assets/skewness_advanced.svg
:alt: Four bars. With the wrong value, the skewness is 19.87 for the concentrations and 1.15 for the logarithms. Without it, it is 2.74 and 0.12. Only the last bar lies in the shaded area, which ends at 0.24.

Skewness of the concentrations and of their logarithms. The vertical axis is logarithmic. The
shaded area marks the positive part of the usual range for normal data.
```

**How to read the figure.** Compare each bar with the shaded area. Only the logarithms without the
wrong value lie in it.

**What this means for the laboratory.** Working with logarithms is right, but the first number,
1.15, seemed to speak against it. The skewness of 19.87 says nothing about the concentrations. It
only says that one value is far from all others.

**Before you use this with your own data:**

- Draw the data first. A skewness close to $(N-2)/\sqrt{N-1}$ points to a single value.
- Compute the skewness with and without suspicious values, and report both.
- Correct a wrong value at its source if you can. Do not remove a value only because it is
  extreme.
- A skewness near 0 does not prove a normal distribution. Look at the
  [kurtosis](kurtosis.md) and at a plot as well.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Measuring the shape of data](../../tutorials/tutorial-10-measuring-shape.md): asymmetry of data
  before and after a transformation.

## References and Further Reading

The NIST handbook supports the definition, the adjusted version, and its factors. The value for
the scatter of normal samples and the bound of the skewness follow from the arguments on this
page.

```{footbibliography}
```
