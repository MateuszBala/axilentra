# Kurtosis

## Overview

The kurtosis measures how much of the spread of data comes from rare, very large deviations.
Axilentra computes the *excess kurtosis*: it is 0 for a normal distribution, positive if the
tails are heavier, and negative if they are lighter. It has no unit.

The idea: the fourth power makes large deviations count far more than small ones. Two data
sets with the same variance can get it from many moderate deviations or from a few huge ones,
and the kurtosis tells them apart.

The input is a collection of real numbers, and the result is one number. You need the
[arithmetic mean](arithmetic_mean.md) and the variance. The excess kurtosis is the normalized
[cumulant](cumulant.md) of order 4.

In Axilentra, the method identifier is `statistics.kurtosis` and the source catalog
entry is [E0360](../../IMPLEMENTATION_PROGRESS.md#e0360).

## Axilentra usage

```python
from axilentra.statistics import kurtosis

assert kurtosis([-1, 1]) == -2.0
```

The full signature is `kurtosis(values, *, axis=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is
available from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_N$ | The data | $N \ge 1$ real numbers in the same units; any shape from one dimension | Required |
| `axis` | Not applicable | Array axis along which the index $i$ runs | An existing axis; negative numbers count from the last | `None`: all values form one sample |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $\lambda_4$ | Excess kurtosis | Real number without a unit, at least $-2$ | `NaN` if all values are equal |

## Mathematical formulation

With the mean $\bar{x}$ and the central moments

$$
m_n = \frac{1}{N} \sum_{i=1}^{N} (x_i - \bar{x})^n ,
$$ (kurtosis-moments)

the excess kurtosis is

$$
\lambda_4 = \frac{m_4}{m_2^2} - 3 .
$$ (kurtosis-definition)

**Two conventions exist.** Some sources and programs report $m_4/m_2^2$ without subtracting 3,
so a normal distribution gets 3 {footcite:p}`nist-shape`. Check which one is meant before you
compare numbers. To convert the result of Axilentra, add 3.

## Theory and mathematical reasoning

### Why 3 is subtracted

For a normal distribution, $m_4 = 3 m_2^2$. Subtracting 3 thus makes the normal distribution
the point of comparison. The difference $m_4 - 3 m_2^2$ is also the fourth
[cumulant](cumulant.md), which is 0 for a normal distribution and adds up for independent
quantities. The sum of $q$ independent quantities with the same distribution therefore has the
excess kurtosis $\lambda_4 / q$.

### Tails, not peaks

Write $z_i = (x_i - \bar{x})/\sqrt{m_2}$. Then $\lambda_4 + 3$ is the mean of $z_i^4$. A value
within one standard deviation contributes at most 1 to this sum, but a value at 5 standard
deviations contributes 625. The kurtosis therefore describes the tails. It says little
about the shape of the peak, although it is often explained that way. The NIST handbook also
relates it to the tails {footcite:p}`nist-shape`.

### The smallest value

The mean of $z_i^2$ is 1. The mean of the squares of these numbers, $z_i^4$, is at least the
square of their mean. So $\lambda_4 + 3 \ge 1$ and $\lambda_4 \ge -2$. The minimum is reached
if every $z_i^2$ equals 1: two values that are equally frequent.

### Mixtures have heavy tails

Let the data come from normal distributions with the same mean but different variances $v$. For
one variance, $m_4 = 3v^2$. Over all of them, $m_4 = 3 \langle v^2 \rangle$ and
$m_2 = \langle v \rangle$, where $\langle \cdot \rangle$ is the average over the data. So

$$
\lambda_4 = 3 \left( \frac{\langle v^2 \rangle}{\langle v \rangle^2} - 1 \right) \ge 0 .
$$ (kurtosis-mixture)

A positive kurtosis can thus mean that the spread changes, and not that single values are
unusual. The advanced example shows such a case.

### Values or population

The result describes the given values. As an estimate for a population, it is biased. For $N$
values from a normal distribution, its mean is $-6/(N+1)$ instead of 0. This has a short proof. For
normal data, the standardized values are independent of $m_2$, so the mean of a product is the product
of the means:

$$
\operatorname{E}\left[ \frac{m_4}{m_2^2} \right]
= \frac{\operatorname{E}[m_4]}{\operatorname{E}[m_2^2]}
= \frac{3\,(N-1)^2 / N^2}{(N-1)(N+1) / N^2} = 3 - \frac{6}{N+1} .
$$

The numerator holds for $\sigma = 1$, because each $x_i - \bar{x}$ is normal with the variance $(N-1)/N$.
The denominator holds because $N m_2$ has a chi-squared distribution with $N - 1$ degrees of freedom.

The standard deviation is about $\sqrt{24/N}$ for large $N$, because the estimate is then close to the mean of the Hermite
polynomial $z^4 - 6z^2 + 3$, whose variance is $4! = 24$.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $N$ values | $O(N)$ |
| Auxiliary memory | $O(N)$, for the deviations and their powers |
| Input dimensions | Any number from 1 |

- **Extreme values:** a single value can determine the result, even more than for the
  [skewness](skewness.md).
- **Heavy tails:** for some distributions the fourth moment is infinite. The result then
  keeps growing with the number of values and describes no property of the distribution.
- **Rounding:** the deviations are divided by the largest of them before the powers are
  taken, so very large or small units cause no overflow.
- **Missing values and infinities:** one `NaN` or infinity makes the result of its sample
  `NaN`. Remove missing values first if that suits your problem.
- **Equal values:** without variance, the result is undefined and given as `NaN`.
- **Execution:** the calculation runs on the CPU, processes arrays in bulk, and needs all
  data in memory. There is no streaming interface.

## When, where, and why to use the method

Use the kurtosis when:

- you want to know whether limits based on a normal distribution are too narrow;
- you check whether errors have a constant spread;
- you compare the tails of quantities with different units.

Avoid it, or take care, when:

- the data can contain errors. Compare outer and inner [quantiles](quantile.md) instead;
- the observations depend on one another, for example in calm and turbulent periods. The scatter
  is then larger than $\sqrt{24/N}$;
- the sample is small. With 100 values, the scatter for normal data is already about 0.5.

## Illustrations of the theory

```{figure} assets/kurtosis_definition.svg
:alt: Densities of three distributions with mean 0 and variance 1, with a linear scale on the left and a logarithmic one on the right. The uniform density ends at 1.7 and has kurtosis minus 1.2, the normal one has 0, and the Laplace density with kurtosis 3 is far above the normal one beyond 3.

Three densities with the mean 0 and the variance 1. The logarithmic scale on the right shows the
tails: at 4 standard deviations, the density with the kurtosis 3 is about 18 times the normal one.
```

The figures of this section and of the simple example are drawn by a
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/shape_methods.py).

## Worked practical example

### Problem statement

A scale was tested eight times with the same weight. The errors were $-2$, six times 0, and 2 grams.
Are large errors more frequent than for a normal distribution with the same spread? The data
are constructed for this example.

### Mathematical setup

Here, $N = 8$. We need $m_2$ and $m_4$ from {eq}`kurtosis-moments` and then
{eq}`kurtosis-definition`.

### Step-by-step mathematical solution

The mean is 0, so the deviations are the errors themselves:

$$
m_2 = \frac{4 + 4}{8} = 1, \qquad m_4 = \frac{16 + 16}{8} = 4 .
$$

The excess kurtosis is $4 / 1^2 - 3 = 1$. It is positive: the spread comes from two large errors,
and the other six are 0. With only eight values, this describes the test, but it proves
nothing about the scale.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import kurtosis

deviations = [-2, 0, 0, 0, 0, 0, 0, 2]
result = kurtosis(deviations)
print(f"excess kurtosis {result:.1f}")

# Compare with the solution above; allow a few roundings in double precision.
assert math.isclose(result, 1, rel_tol=1e-14)
```

### Results and example visualizations

The program prints:

```text
excess kurtosis 1.0
```

The number agrees with the solution above.

```{figure} assets/kurtosis_example.svg
:alt: Two plots. Left, the eight errors: one at minus 2, six at 0 and one at 2 grams. Right, the fourth powers: 16 for the first and the last test and 0 for the others.

Left: the data. Right: the terms of $m_4$.
```

**How to read the figure.** On the left, each point is a test. On the right, only the two large errors
contribute to $m_4$. A normal distribution with the same variance would have $m_4 = 3$, and here
it is 4.

## Advanced example: heavy tails from changing noise

### Problem statement

A temperature sensor was read 50 times a day for 60 days. The errors of the readings, in °C, have a high kurtosis.
Does the sensor produce single faulty readings, which a filter could remove, or is something else
wrong?

The data are simulated. All errors are normal, but on some days the noise is four times as strong as
usual. The difficulty is that the kurtosis of all errors together does not show this
cause.

### Mathematical setup

Let $v$ be the variance of a day: $0.5^2 = 0.25$ on quiet and $2^2 = 4$ on noisy days. With the
share $p$ of noisy days, {eq}`kurtosis-mixture` gives the kurtosis of all errors. To separate the two
explanations, compute the kurtosis also for each day alone.

### Step-by-step mathematical solution

The simulation has 11 noisy days, so $p = 11/60 = 0.183$. Then

$$
\langle v \rangle = 0.183 \cdot 4 + 0.817 \cdot 0.25 = 0.94, \qquad
\langle v^2 \rangle = 0.183 \cdot 16 + 0.817 \cdot 0.0625 = 2.98 ,
$$

and $\lambda_4 = 3\,(2.98/0.94^2 - 1) = 7.2$, although no single error is unusual for its day. The
result for the simulated errors is lower, because 550 noisy readings still scatter a
lot.

Within a day, the errors are normal. For 50 values, the mean of the kurtosis is then
$-6/51 = -0.12$.

### Reproduction with Python and Axilentra

```python
import math
import random

import numpy as np

from axilentra.statistics import kurtosis, zscore

generator = random.Random(8)
days, readings = 60, 50
spreads = [2.0 if generator.random() < 0.15 else 0.5 for _ in range(days)]
errors = np.array([[generator.gauss(0, s) for _ in range(readings)] for s in spreads])

count = errors.size
print(f"all {count} errors:          kurtosis {kurtosis(errors):5.2f}")
print(f"usual range for normal data: +-{2 * math.sqrt(24 / count):.2f}")

# Is each day unusual, or only the mixture of the days?
by_day = kurtosis(errors, axis=1)
print(f"mean of the single days:     kurtosis {by_day.mean():5.2f}")
print(f"expected for 50 normal values:        {-6 / (readings + 1):5.2f}")

# Divide each day by its own standard deviation.
scaled = zscore(errors, axis=1)
print(f"scaled day by day:           kurtosis {kurtosis(scaled):5.2f}")

# How often is an error beyond three standard deviations?
overall = zscore(errors)
print(f"beyond 3 deviations: {np.mean(np.abs(overall) > 3):.2%} (normal: 0.27%)")
noisy = np.array(spreads) == 2.0
day_of_error = np.nonzero(np.abs(overall) > 3)[0]
print(f"of these, on the {noisy.sum()} noisy days: {np.mean(noisy[day_of_error]):.0%}")
```

### Results and example visualizations

The program prints:

```text
all 3000 errors:          kurtosis  6.13
usual range for normal data: +-0.18
mean of the single days:     kurtosis -0.13
expected for 50 normal values:        -0.12
scaled day by day:           kurtosis -0.13
beyond 3 deviations: 2.47% (normal: 0.27%)
of these, on the 11 noisy days: 100%
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/kurtosis_data.svg
:alt: The 3000 errors in the order of the readings. Most lie between minus 1.5 and 1.5. On a few separate days they spread between minus 5 and 5.

All 3000 errors in the order in which they were read. Noisy days are drawn in orange.
```

**How to read the figure.** Each point is a reading. If single readings were faulty, isolated points
would lie far outside. Instead, the large errors come in blocks of one day.

#### The kurtosis of all errors and of each day

```{figure} assets/kurtosis_advanced.svg
:alt: Two plots. Left, histogram of all errors with a logarithmic axis and the normal density with the same variance. The bars are far above the curve beyond 3 units. Right, the kurtosis of each day, scattered around minus 0.12 between minus 1 and 1.5, and the kurtosis of all errors as a line far above.

Left: all errors and the normal density with the same variance. Right: the kurtosis of each day
and of all errors together.
```

**How to read the figure.** On the left, the bars at both ends lie far above the curve, which is what
the high kurtosis measures. On the right, each point is one day. The points scatter around the dashed
line, the value expected for normal data, and all lie far below the solid line.

**What this means for the sensor.** The readings of each day are normal. The noise itself changes from
day to day. A filter for single faulty readings would remove correct readings on noisy days and miss
the cause. The sensor needs a check of what differs on these days, and limits that are
computed for each day.

**Before you use this with your own data:**

- Draw the data in the order of time before you interpret a kurtosis.
- Compute the kurtosis for parts of the data. If it is much smaller in the parts, the spread
  changes between them.
- Choose parts with enough values. The kurtosis of single days scatters by about
  $\sqrt{24/50} = 0.7$ here, so only their mean is informative.
- Limits of three standard deviations do not keep their promise for such data. Count how often
  they are exceeded.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Measuring the shape of data](../../tutorials/tutorial-10-measuring-shape.md): the weight of
  the tails, and what a mixture of groups does to it.

## References and Further Reading

The NIST handbook supports the definition, both conventions, and the relation to the tails. The
SciPy documentation describes the same two conventions {footcite:p}`scipy-kurtosis`. The
bound, the mixture formula, the mean for normal samples, and the scatter follow from the arguments
on this page.

```{footbibliography}
```
