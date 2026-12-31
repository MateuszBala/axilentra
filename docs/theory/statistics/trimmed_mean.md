# Trimmed mean

## Overview

The trimmed mean removes the smallest and the largest values and averages the rest. A few wrong values, such as typing errors or
failures of a sensor, then do little harm. It is a compromise between the [mean](arithmetic_mean.md), which uses all
values, and the median, which uses only the middle. Its value need not lie between these two.

The input is one sample, or a table. For a table, choose the direction: `axis=0` gives one number per column, and `axis=1` one per row. Without `axis`, all
values together are one sample. The result has the unit of the data.

In Axilentra, the method identifier is `statistics.trimmed_mean`. The source catalog entry is
[E0283](../../IMPLEMENTATION_PROGRESS.md#e0283).

## Axilentra usage

```python
from axilentra.statistics import trimmed_mean

assert trimmed_mean([2, 3, 4, 95], 0.25) == 3.5

table = [[1, 10], [2, 20], [3, 30], [4, 40], [900, 50]]
assert trimmed_mean(table, 0.2, axis=0).tolist() == [3, 30]
```

The full signature is `trimmed_mean(values, proportion, *, axis=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_n$ | Sample | $n \ge 1$ numbers, or an array with one sample along `axis` | Required |
| `proportion` | $\alpha$ | Share of the values to remove from **each** side | $0 \le \alpha < 0.5$ | Required |
| `axis` | Not applicable | Direction of a sample in an array | Integer or `None` | `None`: all values are one sample |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $T$ | Trimmed mean | Unit of the data; `float`, or an array without `axis` | — |

## Mathematical formulation

Let $x_{(1)} \le \dots \le x_{(n)}$ be the ordered values. Remove $g$ values from each side and average the others
{footcite:p}`oliveira-2025`:

$$
T = \frac{1}{n - 2g} \sum_{i=g+1}^{n-g} x_{(i)}, \qquad g = \lfloor n \alpha \rfloor .
$$ (trimmed-definition)

The brackets mean rounding down. At least one value always remains, because $g \le n\alpha < n/2$.

With rounding to the nearest integer instead, $\alpha = 0.4$ would remove all of 4
values.

## Theory and mathematical reasoning

### How many errors the method resists

Replace $m$ of the $n$ values by arbitrary numbers.

*Up to $g$ errors have a limited effect.* Among the $g + 1$ smallest values, at least one is correct. So $x_{(g+1)}$ is at least
the smallest correct value. In the same way, $x_{(n-g)}$ is at most the largest correct one. The result lies between them.
The errors can still shift it a little: if all are too large, the trimming on the other side removes correct small values.

*With $g + 1$ errors, there is no limit.* Move $g + 1$ values to a number $M$. One of them remains in the average, so the result
grows with $M$ without limit.

The method therefore resists exactly $g$ errors, also if all of them are on one side. For $n = 25$ and $\alpha = 0.1$, these are
2 errors.

### What it estimates

If the distribution is symmetric about a center, reflecting the sample about it also reflects $T$. So $T$ is not biased to either side
and estimates the center.

For skewed data, the long tail loses more than the short one. The trimmed mean then estimates the mean of the middle of the
distribution, which is a different quantity from the mean. **Do not multiply it by the number of values to get a total.**

### The price of trimming

For normally distributed data, the mean varies least. The trimmed mean of a large sample needs slightly more data for
the same accuracy. For data with heavy tails, it needs less. For a density $f$ that is symmetric about 0, with the quantile $q$ at $1 - \alpha$, the variance of the
trimmed mean of a large sample approaches

$$
\operatorname{Var} T \approx \frac{1}{n (1 - 2\alpha)^2} \Big( \int_{-q}^{q} x^2 f(x)\, dx + 2 \alpha q^2 \Big) .
$$

The ratio of the variances of the mean and the trimmed mean, from numerical integration:

| $\alpha$ | Normal distribution | Student's $t$ distribution with 3 degrees of freedom |
| --- | --- | --- |
| 0.05 | 0.97 | 1.70 |
| 0.10 | 0.94 | 1.86 |
| 0.20 | 0.87 | 1.97 |

A value of 0.94 means that the trimmed mean of 100 values varies as much as the mean of 94 values.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(n)$; the values are divided at two places and not sorted |
| Auxiliary memory | $O(n)$ |
| Input dimensions | 1 or more |
| Processes arrays in bulk | Yes |

- **Units:** $T(a + bx) = a + b\,T(x)$ for all numbers $a$ and $b$.
- **Small samples:** if $n\alpha < 1$, nothing is removed, except if rounding explains the difference from 1. For $\alpha = 0.1$, you need at least 10 values.
- **Rounding of $n\alpha$:** `0.29 * 100` is 28.999999999999996 in double precision. A product this close to an integer
  counts as the integer, so 29 values are removed from each side. `scipy.stats.trim_mean` removes 28.
- **Missing values:** a `NaN` gives `NaN`. It is not counted as an extreme value.
- **Infinities:** they are ordered like other values and matter only if they remain.
- **Large values:** the sum does not overflow.

## When, where, and why to use the method

Use the trimmed mean when:

- a small share of the values can be wrong, and you know an upper limit of this share;
- the distribution without the errors is roughly symmetric.

Avoid it, or take care, when:

- you need a total or a cost per case. Use the [mean](arithmetic_mean.md);
- the data are skewed, such as incomes;
- more than a quarter of the values can be wrong. Use the median, which is the [quantile](quantile.md) at 0.5;
- the extreme values are the topic, such as floods.

## Illustrations of the theory

```{figure} assets/trimmed_mean_definition.svg
:alt: Left, ten ordered values as points; the smallest and the largest one are gray crosses, and a line marks the mean of the others. Right, the result against the size of one wrong value: the mean grows along a line without limit, the trimmed mean and the median become constant.

Left: with $n = 10$ and $\alpha = 0.1$, one value is removed from each side. Right: one of the ten values moves to the right.
```

The figures on this page are calculated from constructed values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/robust_methods.py).

## Worked practical example

### Problem statement

Ten customers were served in 2, 3, 5, 6, 8, 9, 10, 12, 14, and 95 minutes. The last number is probably a typing error. How long
does a typical service take? The data are constructed for this example.

### Mathematical setup

One of ten values can be wrong, so choose $\alpha = 0.1$ and apply {eq}`trimmed-definition`.

### Step-by-step mathematical solution

1. $g = \lfloor 10 \cdot 0.1 \rfloor = 1$. Remove 2 and 95.
2. The sum of the other values is $3 + 5 + 6 + 8 + 9 + 10 + 12 + 14 = 67$.
3. $T = 67/8 = 8.375$ minutes.

The mean of all values is $164/10 = 16.4$ minutes, longer than 9 of the 10 services.

### Reproduction with Python and Axilentra

```python
from axilentra.statistics import mean, quantile, trimmed_mean

minutes = [2, 3, 5, 6, 8, 9, 10, 12, 14, 95]

typical = trimmed_mean(minutes, 0.1)
print(f"trimmed: {typical}, mean: {mean(minutes)}, median: {quantile(minutes, 0.5)}")

assert typical == 67 / 8
```

### Results and example visualizations

The program prints:

```text
trimmed: 8.375, mean: 16.4, median: 8.5
```

```{figure} assets/trimmed_mean_example.svg
:alt: Ten service times on a line, nine of them up to 14 minutes and one at 95. The trimmed mean and the median lie among the nine values, the mean lies to the right of them.

Service times with three averages. Crosses mark the removed values.
```

**How to read the figure.** The single value at 95 moves the mean out of the group of the other values. The trimmed mean stays
inside.

## Advanced example: how much must be trimmed?

### Problem statement

A thermometer at 20 °C gives 200 readings. In 10 of them, it fails and reports 200 °C. Which proportion is enough to remove the
errors?

The simple example had one error among ten values and a given proportion. Here, the proportion must be chosen, and a second sample
shows what trimming does to correct but skewed data. The data are simulated.

### Mathematical setup

Compute {eq}`trimmed-definition` for the proportions 0.02, 0.05, 0.1, and 0.2. Then do the same with 5000 repair costs from a
log-normal distribution, whose mean is $e^{1/2} \approx 1.649$.

### Step-by-step mathematical solution

*The errors.* They are 5% of the values, all on one side. The proportion counts per side, so $g \ge 10$ is needed, that is
$\alpha \ge 10/200 = 0.05$. With $\alpha = 0.02$, $g = 4$. Six errors remain among 192 values and move the result by about
$6 \cdot 180 / 192 \approx 5.6$ °C.

*The costs.* Let $z = 1.2816$ be the 90% quantile of the standard normal distribution $\Phi$. The mean of the middle 80% is

$$
\frac{1}{0.8} \int_{-z}^{z} e^u \varphi(u)\, du = \frac{e^{1/2}}{0.8} \big( \Phi(z - 1) - \Phi(-z - 1) \big) \approx 1.236 ,
$$

where $\varphi$ is the density of the distribution. This is a quarter less than the mean.

### Reproduction with Python and Axilentra

```python
import random

from axilentra.statistics import mean, quantile, trimmed_mean

generator = random.Random(40)

readings = [generator.gauss(20, 2) for _ in range(190)] + [200] * 10
print(f"readings: mean {mean(readings):.2f}, median {quantile(readings, 0.5):.2f}")
proportions = [0.02, 0.05, 0.1, 0.2]
results = [trimmed_mean(readings, proportion) for proportion in proportions]
for proportion, result in zip(proportions, results, strict=True):
    print(f"  proportion {proportion:<4}  {result:.2f}")

costs = [generator.lognormvariate(0, 1) for _ in range(5000)]
print(f"costs: mean {mean(costs):.3f}, trimmed {trimmed_mean(costs, 0.1):.3f}")
```

### Results and example visualizations

The program prints:

```text
readings: mean 29.19, median 20.39
  proportion 0.02  25.92
  proportion 0.05  20.43
  proportion 0.1   20.38
  proportion 0.2   20.33
costs: mean 1.648, trimmed 1.237
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/trimmed_mean_data.svg
:alt: Left, a histogram of the readings with a group around 20 degrees and a small separate bar at 200 degrees. Right, a histogram of the costs with a peak near 0.5 and a long tail to the right; the trimmed mean lies to the left of the mean.

Left: readings of the thermometer. Right: repair costs with both averages.
```

**How to read the figure.** On the left, the errors are clearly separate, so removing them is right. On the right, no value is separate. The tail
belongs to the data.

#### The choice of the proportion

```{figure} assets/trimmed_mean_advanced.svg
:alt: Trimmed mean of the readings against the proportion from 0 to 0.49. It falls from 29 degrees and reaches about 20 degrees at the proportion 0.05, marked by a vertical line. Then it stays almost constant.

Trimmed mean of the readings for all proportions. The vertical line marks the share of the errors.
```

**What this means for the decision.** From 0.05 on, the result is about 0.4 °C too high and hardly depends on the proportion. About half of this comes from the
errors on one side, which also more data would not remove. The rest is chance. Choose a slightly larger one, such
as 0.1, because the share of the errors is not known exactly. It costs little accuracy.

For the costs, the trimmed mean is about a quarter too low. A budget calculated from it would not cover the repairs.

**Before you use this with your own data:**

- Choose the proportion from the expected share of errors on **one** side, before you see the result.
- Report the proportion together with the result. "10% trimmed" can also mean 5% per side elsewhere.
- Do not compute a standard error from the remaining values as if they were a sample of their own.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Describing data with errors and changing conditions](../../tutorials/tutorial-12-robust-and-local-summaries.md):
  which average still describes most values if some are wrong.

## References and Further Reading

Oliveira, Orenstein, and Rico define the trimmed mean and study its error for finite samples. The number of errors that it
resists is derived above. The efficiencies are calculated for this page.

```{footbibliography}
```
