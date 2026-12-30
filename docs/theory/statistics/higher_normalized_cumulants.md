# Pentosis, hexosis, heptosis, and octosis

## Overview

These four numbers continue the series of [skewness](skewness.md) and
[kurtosis](kurtosis.md). They are the normalized [cumulants](cumulant.md) of the orders 5, 6, 7,
and 8. Each is 0 for a normal distribution and has no unit. Odd orders describe asymmetry, even
orders the tails, and a higher order looks further out into the tails.

**The names are uncommon.** Most readers do not know them, so give the definition when you
report them. **The numbers need a lot of data**: often thousands of values for order 5 and
millions for order 8.

The input is a collection of real numbers, and each function returns one number. You
need the page on [cumulants](cumulant.md).

| Name | Order | Method identifier | Catalog entry |
| --- | --- | --- | --- |
| Pentosis | 5 | `statistics.pentosis` | [E0361](../../IMPLEMENTATION_PROGRESS.md#e0361) |
| Hexosis | 6 | `statistics.hexosis` | [E0362](../../IMPLEMENTATION_PROGRESS.md#e0362) |
| Heptosis | 7 | `statistics.heptosis` | [E0363](../../IMPLEMENTATION_PROGRESS.md#e0363) |
| Octosis | 8 | `statistics.octosis` | [E0364](../../IMPLEMENTATION_PROGRESS.md#e0364) |

## Axilentra usage

```python
from axilentra.statistics import heptosis, hexosis, octosis, pentosis

fair_coin = [-1, 1]
assert [f(fair_coin) for f in (pentosis, hexosis, heptosis, octosis)] == [0, 16, 0, -272]
```

All four have the signature `pentosis(values, *, axis=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The functions are
available from version 0.4.0 and are part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_N$ | The data | $N \ge 1$ real numbers in the same units; any shape from one dimension | Required |
| `axis` | Not applicable | Array axis along which the index $i$ runs | An existing axis; negative numbers count from the last | `None`: all values form one sample |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $\lambda_n$ | Normalized cumulant of the order $n = 5, 6, 7, 8$ | Real number without a unit | `NaN` if all values are equal |

## Mathematical formulation

Let $\kappa_n$ be the [cumulants](cumulant.md) of the values. All four functions compute

$$
\lambda_n = \frac{\kappa_n}{\kappa_2^{n/2}} .
$$ (higher-definition)

With the central moments $m_n = \frac{1}{N}\sum_i (x_i - \bar{x})^n$, the cumulants are

$$
\begin{aligned}
\kappa_5 &= m_5 - 10 m_3 m_2 , \\
\kappa_6 &= m_6 - 15 m_4 m_2 - 10 m_3^2 + 30 m_2^3 , \\
\kappa_7 &= m_7 - 21 m_5 m_2 - 35 m_4 m_3 + 210 m_3 m_2^2 , \\
\kappa_8 &= m_8 - 28 m_6 m_2 - 56 m_5 m_3 - 35 m_4^2 + 420 m_4 m_2^2 + 560 m_3^2 m_2 - 630 m_2^4 .
\end{aligned}
$$ (higher-cumulants)

**Other definitions exist.** The article that uses these names divides the cumulant by any product
of lower cumulants whose orders add up to $n$, and so lists two definitions of the pentosis, three
of the hexosis, and more for the higher orders {footcite:p}`ladrem-2015`. For example, its
$\Pi_+ = \kappa_5/(\kappa_2 \kappa_3)$ is undefined for symmetric data. Axilentra uses the version with
the variance alone, which the article calls $\Pi_-$, $H_1$, $\eta_1$, and $\omega_1$. It continues
skewness and kurtosis and is defined whenever the values are not all equal.

## Theory and mathematical reasoning

### What the numbers measure

The logarithm of the average of $e^{sz}$ over the standardized values $z = (x-\bar{x})/\sqrt{\kappa_2}$ is

$$
\frac{s^2}{2} + \frac{\lambda_3}{3!} s^3 + \frac{\lambda_4}{4!} s^4 + \frac{\lambda_5}{5!} s^5
+ \frac{\lambda_6}{6!} s^6 + \cdots .
$$

Only the first term remains for a normal distribution. The $\lambda_n$ are thus corrections to
the normal distribution, order by order; see [cumulants](cumulant.md). There is no need for a separate
picture of each order.

Changing the sign of all values changes the sign of $\lambda_5$ and $\lambda_7$ and keeps
$\lambda_6$ and $\lambda_8$. So the odd orders are 0 for symmetric data.

### Sums

For the sum of $q$ independent quantities with the same distribution, the cumulants are multiplied
by $q$, so $\lambda_n$ is multiplied by $q^{1-n/2}$. For the sum of ten quantities, the skewness falls to 32% and
the octosis to 0.1%. High orders therefore vanish first.

### Why they need so much data

Take $N$ values from a normal distribution. For large $N$, the estimate of $\lambda_n$ is close
to the mean of the Hermite polynomial $He_n$ over the standardized values. This polynomial has the
mean 0 and the variance $n!$, so the estimate has the standard deviation

$$
\sqrt{\frac{n!}{N}} .
$$ (higher-noise)

| Order $n$ | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- |
| $n!$ | 6 | 24 | 120 | 720 | 5040 | 40,320 |
| Noise for 1000 normal values | 0.08 | 0.15 | 0.35 | 0.85 | 2.2 | 6.3 |

These numbers hold only for normal data. For distributions with heavier tails, the scatter is
usually far larger, as the advanced example shows. For lighter tails, such as those of a uniform
distribution, it can be smaller. In addition, the estimate is biased.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $N$ values | $O(N)$ |
| Auxiliary memory | $O(N)$, for the deviations and their powers |
| Input dimensions | Any number from 1 |

- **Extreme values:** a few values determine the result. Removing one of thousands can change
  the sign of the octosis.
- **Heavy tails:** if a moment of the distribution is infinite, the result describes only the
  given values.
- **Rounding:** the deviations are divided by the largest of them, so there is no overflow. The
  cumulants are small differences of large terms, so the last digits are uncertain. This
  error is much smaller than the random scatter.
- **Missing values and infinities:** one `NaN` or infinity makes the result of its sample
  `NaN`. Remove missing values first if that suits your problem.
- **Equal values:** without variance, the result is undefined and given as `NaN`.
- **Execution:** the calculation runs on the CPU, processes arrays in bulk, and needs all
  data in memory. There is no streaming interface.

## When, where, and why to use the method

Use these numbers when:

- a theory predicts them, and you have a simulation or an experiment with very many values. The
  source uses such ratios up to the order 6 to locate phase transitions {footcite:p}`ladrem-2015`;
- the distribution is known exactly, for example a list of outcomes with equal probabilities;
- you need further terms of an expansion around the normal distribution.

Avoid them when:

- you want to describe ordinary data. Skewness and kurtosis are better known and more
  reliable, and a [density](kernel_density.md) shows more;
- you cannot estimate their scatter. Without it, the numbers have no meaning;
- the data can contain errors.

## Illustrations of the theory

```{figure} assets/higher_normalized_cumulants_definition.svg
:alt: The terms of the average for orders 4, 6 and 8, plotted against the standardized value from 0 to 6 for a normal distribution. The curve for order 4 has its peak at 2, for order 6 at 2.45, and for order 8 at 2.8.

Where the moments of a standard normal distribution come from: the density times $|z|^n$, divided
by its largest value. The higher the order, the further out the values that matter, and the fewer
of them a sample contains.
```

The figures of this section and of the simple example are drawn by a
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/shape_methods.py).

## Worked practical example

### Problem statement

A machine failed 0, 0, 0, and 4 times in four typical weeks. This list is the complete distribution
of the example, so there is no random scatter. What are its normalized cumulants of the orders 5
to 8? The data are the same as on the page about [cumulants](cumulant.md).

### Mathematical setup

The values are $x = (0, 0, 0, 4)$ with $N = 4$. We need the central moments up to $m_8$, then
{eq}`higher-cumulants`, and then {eq}`higher-definition`.

### Step-by-step mathematical solution

The mean is 1, and the deviations are $-1, -1, -1, 3$. So $m_n = (3 \cdot (-1)^n + 3^n)/4$:

| $n$ | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $m_n$ | 3 | 6 | 21 | 60 | 183 | 546 | 1641 |

The cumulants follow:

$$
\begin{aligned}
\kappa_5 &= 60 - 180 = -120 , \\
\kappa_6 &= 183 - 945 - 360 + 810 = -312 , \\
\kappa_7 &= 546 - 3780 - 4410 + 11{,}340 = 3696 , \\
\kappa_8 &= 1641 - 15{,}372 - 20{,}160 - 15{,}435 + 79{,}380 + 60{,}480 - 51{,}030 = 39{,}504 .
\end{aligned}
$$

Dividing by $3^{n/2}$ gives the pentosis $-7.698$, the hexosis $-11.556$, the heptosis $79.03$, and
the octosis $487.7$.

The signs do not have a simple meaning: the pentosis is negative although the long tail is
on the right. Only together, as terms of a series, do the numbers describe the
distribution.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import heptosis, hexosis, octosis, pentosis

failures = [0, 0, 0, 4]
results = [method(failures) for method in (pentosis, hexosis, heptosis, octosis)]
for name, value in zip(("pentosis", "hexosis", "heptosis", "octosis"), results, strict=True):
    print(f"{name:8} {value:8.3f}")

# Compare with the solution above; allow a few roundings in double precision.
cumulants = {5: -120, 6: -312, 7: 3696, 8: 39504}
for value, (order, cumulant) in zip(results, cumulants.items(), strict=True):
    assert math.isclose(value, cumulant / 3 ** (order / 2), rel_tol=1e-12)
```

### Results and example visualizations

The program prints:

```text
pentosis   -7.698
hexosis   -11.556
heptosis   79.033
octosis   487.704
```

The numbers agree with the solution above.

```{figure} assets/higher_normalized_cumulants_example.svg
:alt: Two plots. Left, bars of the distribution: 0 failures with the share 0.75 and 4 with 0.25. Right, bars of the normalized cumulants from order 3 to 8 on a scale that is logarithmic in both directions: 1.15, minus 0.67, minus 7.7, minus 11.6, 79 and 488.

Left: the data. Right: the normalized cumulants of the orders 3 to 8.
```

**How to read the figure.** The left plot shows the shares of weeks. On the right, each bar is one
normalized cumulant. The axis is logarithmic away from 0 in both directions. The size grows with the
order, and the sign changes without a simple rule.

## Advanced example: which orders can be reported?

### Problem statement

A group measured 5000 waiting times between decays of a radioactive source. They want to
publish the normalized cumulants up to order 8 and compare them with the theory. Which of
them are reliable?

The waiting times are simulated with an exponential distribution, whose cumulants are known. To see
the scatter, the simulation repeats the measurement 200 times, which a real group cannot do. The
difficulty is that a single data set gives plausible numbers for every order.

### Mathematical setup

An exponential distribution with the mean 1 has the cumulants $\kappa_n = (n-1)!$, and its variance
is 1. So $\lambda_n = (n-1)!$. For comparison, the noise of 5000 normal values is
$\sqrt{n!/5000}$ by {eq}`higher-noise`.

### Step-by-step mathematical solution

The exact values are:

| Order $n$ | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- |
| $\lambda_n = (n-1)!$ | 2 | 6 | 24 | 120 | 720 | 5040 |

Which values matter? The average of $x^n$ gets its largest contributions where $x^n e^{-x}$ is
largest, at $x = n$. For $n = 8$, only the share $e^{-8} = 0.03\%$ of the waiting times is longer
than 8, which is 1.7 of 5000. The octosis therefore depends on one or two values that a
sample may or may not contain. For $n = 3$, 5% are longer than 3, which is 250 values.

A formula for normal data is of no use here: it gives the noise 2.8 for order 8, and the next
section shows a scatter of thousands.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.statistics import heptosis, hexosis, kurtosis, octosis, pentosis, skewness

methods = [skewness, kurtosis, pentosis, hexosis, heptosis, octosis]
generator = np.random.default_rng(5)
waiting = -np.log1p(-generator.random((200, 5000)))  # 200 data sets of 5000 waiting times

print("order  exact  first data set  middle 80% of 200 data sets  noise")
spread = {}
for order, method in enumerate(methods, start=3):
    exact = math.factorial(order - 1)
    estimates = method(waiting, axis=1)
    low, high = np.quantile(estimates, [0.1, 0.9])
    spread[order] = estimates / exact
    noise = math.sqrt(math.factorial(order) / waiting.shape[1])
    print(f"{order:5} {exact:6} {estimates[0]:15.1f} {low:14.1f} to {high:7.1f} {noise:11.2f}")

# Which part of the data determines the result of the first data set?
first = np.sort(waiting[0])
for order, method in [(4, kurtosis), (8, octosis)]:
    print(f"order {order} without the largest of 5000 values: {method(first[:-1]):.1f}")
```

### Results and example visualizations

The program prints:

```text
order  exact  first data set  middle 80% of 200 data sets  noise
    3      2             2.1            1.9 to     2.2        0.03
    4      6             6.7            4.6 to     7.6        0.07
    5     24            27.9           12.1 to    38.1        0.15
    6    120           140.2           25.6 to   231.7        0.38
    7    720           801.2          -32.9 to  1543.0        1.00
    8   5040          4744.4         -991.0 to 11329.5        2.84
order 4 without the largest of 5000 values: 5.5
order 8 without the largest of 5000 values: -1529.4
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/higher_normalized_cumulants_data.svg
:alt: Histogram of the 5000 waiting times of the first data set with a logarithmic vertical axis. The bars fall along a straight line, and beyond 8 only one value remains.

The first data set. The vertical axis is logarithmic. The dashed line marks the waiting time that
matters most for order 8.
```

**How to read the figure.** The bars fall along a straight line, as expected for waiting times. Right
of the dashed line, there is only one value. The octosis is decided there.

#### The scatter of each order

```{figure} assets/higher_normalized_cumulants_advanced.svg
:alt: Estimates of each order divided by the exact value, for 200 data sets. The points of order 3 lie close to 1. From order 5 on they spread widely, and for orders 7 and 8 many are below 0 and some above 5.

Estimates from 200 data sets, divided by the exact values. The bars contain the middle 80%.
```

**How to read the figure.** Each point is one data set, and 1 means exact. For order 3, all points are
close to 1. For order 8, even the sign is uncertain.

**What this means for the group.**

- The skewness can be reported, and the kurtosis with a clear statement of its uncertainty.
- The pentosis has the right order of magnitude at best. From order 6 on, a single data set says nothing
  about the theory.
- The first data set looks convincing: its octosis is close to the exact value. This is luck.
  Without the largest of the 5000 values, it becomes negative.
- The formula for normal data promised a noise of 2.8 for order 8. The real scatter is
  more than a thousand times larger.

**Before you use this with your own data:**

- Divide the data into parts, or draw random samples from them with replacement, and
  compare the results. Do not report an order whose sign changes.
- Compute the result again without the largest value.
- Check how many values lie where the order gets its contributions.
- Repeating a simulation is cheap. If you can, estimate the scatter that way.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Measuring the shape of data](../../tutorials/tutorial-10-measuring-shape.md): how quickly
  the reliability falls with the order.

## References and Further Reading

The article by Ladrem and others uses the names, lists the definitions, and gives their formulas with
central moments. It takes the names heptosis and octosis from an earlier master's thesis, which we did
not check. The tests of Axilentra compare the functions with one formula of each order. The formula for the noise follows from the argument on
this page.

```{footbibliography}
```
