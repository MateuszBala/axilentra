# Expectiles

## Overview

An expectile is a mean that treats values above and below it differently. At the
level 0.5 it is the ordinary mean. At a higher level, distances to larger values get
more weight, so the result moves up. Expectiles relate to the mean as
[quantiles](quantile.md) relate to the median.

The input is a collection of real numbers and a level between 0 and 1. The result is
one number with the same units.

You need the [arithmetic mean](arithmetic_mean.md).

In Axilentra, the method identifier is `statistics.expectile` and the source catalog
entry is [C0191](../../IMPLEMENTATION_PROGRESS.md#c0191).

## Axilentra usage

The function needs SciPy, which the `scipy` extra installs:

```bash
python -m pip install "axilentra[scipy]"
```

```python
from axilentra.statistics import expectile

assert round(expectile([0, 0, 4], 0.8), 6) == 2.666667
```

The full signature is `expectile(values, level, *, axis=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function
is available from version 0.3.0.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_n$ | The data | $n \ge 1$ real numbers in the same units; any shape from one dimension | Required |
| `level` | $\alpha$ | Weight of the distances to larger values | $0 < \alpha < 1$ | Required |
| `axis` | Not applicable | Array axis along which the index $i$ runs | An existing axis; negative numbers count from the last | `None`: all values form one sample |
| `backend` | Not applicable | Implementation that performs the calculation | `"scipy"` | `None`: `"scipy"` |
| Return value | $e_\alpha$ | Expectile | Units of the data; a number, or an array without `axis` | — |

## Mathematical formulation

The expectile $e_\alpha$ is the number $t$ that solves

$$
\alpha \sum_{i=1}^{n} \max(x_i - t, 0) = (1 - \alpha) \sum_{i=1}^{n} \max(t - x_i, 0) .
$$ (expectile-definition)

In words: the total distance to the larger values, weighted with $\alpha$, balances
the total distance to the smaller values, weighted with $1 - \alpha$
{footcite:p}`scipy-expectile`.

## Theory and mathematical reasoning

### The equation has one solution

Let $g(t)$ be the left side of {eq}`expectile-definition` minus the right side. Each
term decreases or stays constant as $t$ grows, and for every $t$ and every
$x_i \ne t$ one of its two terms strictly decreases. So $g$ is continuous and
strictly decreasing, except if all values equal $t$. It is not negative at the
smallest value and not positive at the largest. There is exactly one solution, and it
lies between them.

For $\alpha = 0$ or $\alpha = 1$, one side vanishes and every number on one side of
the data is a solution. Axilentra therefore rejects these levels.

### A weighted mean

Give the values above $t$ the weight $\alpha$ and the others the weight $1 - \alpha$.
Solving {eq}`expectile-definition` for $t$ gives

$$
t = \frac{(1 - \alpha) \sum_{x_i \le t} x_i + \alpha \sum_{x_i > t} x_i}
{(1 - \alpha)\,\#\{x_i \le t\} + \alpha\,\#\{x_i > t\}} ,
$$ (expectile-mean)

where $\#$ counts the values. For $\alpha = 0.5$ all weights are equal and $t$ is the
mean. The formula also solves the equation by hand: guess which values lie above $t$,
calculate $t$, and check the guess.

### The best prediction for unequal costs

Suppose that you predict $t$ and pay the cost $w\,(x_i - t)^2$, with the weight
$w = \alpha$ if the prediction was too low and $w = 1 - \alpha$ if it was too high.
The derivative of the total cost by $t$ is $-2 g(t)$. The cost is smallest where
$g(t) = 0$: the expectile is the best single prediction.

### Comparison with quantiles

A quantile only counts how many values lie on each side. An expectile uses their
distances. If the largest value grows, the expectile grows too, while most quantiles
stay the same. This makes expectiles sensitive to the size of extreme values, for
better or worse.

### Calculation

SciPy searches for the zero of $g$ between the smallest and the largest value and
narrows the interval step by step. Axilentra first multiplies the values by a power
of two, so that sums cannot overflow. This does not change the solution, because
expectiles scale with the data.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ values | $O(n)$ per step; the number of steps does not grow with $n$ |
| Auxiliary memory | $O(n)$ |
| Input dimensions | Any number from 1 |
| Processes arrays in bulk | Yes |

- **Missing values:** one `NaN` makes the result of its sample `NaN`.
- **Infinities:** with infinities of one sign, the result is that infinity; with both
  signs, it is `NaN`.
- **Level:** increasing $\alpha$ never decreases the expectile.
- **Precision:** the result agrees with the exact solution up to a few roundings,
  relative to the largest magnitude of the values. Integers beyond $2^{53}$ can be
  rounded when they are converted to double precision.
- **Weights:** weights of single observations are not supported.
- **Execution:** the calculation runs on the CPU and needs all data in memory. There
  is no streaming interface.

## When, where, and why to use the method

Use expectiles when:

- predictions that are too low cost more or less than predictions that are too high,
  and large errors are much worse than small ones;
- the size of extreme values matters, not only how often they occur.

Avoid them, or take care, when:

- the data contain measurement errors. One of them can move the result;
- you need a statement such as "90% of the values are below". Use a
  [quantile](quantile.md). An expectile at the level 0.9 does not have this meaning;
- the cost grows with the error and not with its square. The best prediction is then
  a quantile.

## Illustrations of the theory

```{figure} assets/expectile_definition.svg
:alt: Expectiles and quantiles of the values 2, 4, 6, 8, 10 against the level from 0 to 1. Both curves rise from 2 to 10 and meet at 6 for the level 0.5. The expectile curve is flatter in the middle and steeper near the ends.

Expectiles and quantiles of the values in the example below. They agree at the level
0.5 only because these values are symmetric.
```

The figures on this page are calculated from the values of the example, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/distribution_methods.py).

## Worked practical example

### Problem statement

A heating plant decides each day how much heat to prepare. On five comparable days,
the demand was 2, 4, 6, 8, and 10 MWh. Preparing too little is three times as bad as
preparing too much, and the cost grows with the square of the error. How much heat
should the plant prepare? The data are constructed for this example.

### Mathematical setup

The costs have the ratio $\alpha : (1 - \alpha) = 3 : 1$, so $\alpha = 0.75$. The best
amount is $e_{0.75}$.

### Step-by-step mathematical solution

Guess that the solution lies between 6 and 8. The values 2, 4, and 6 then have the
weight 0.25, and 8 and 10 the weight 0.75. Equation {eq}`expectile-mean` gives

$$
t = \frac{0.25 \cdot 12 + 0.75 \cdot 18}{0.25 \cdot 3 + 0.75 \cdot 2}
= \frac{16.5}{2.25} = \frac{22}{3} \approx 7.333 .
$$

This lies between 6 and 8, so the guess was right. The plant should prepare about
7.3 MWh, which is 1.3 MWh more than the mean of 6 MWh.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import expectile

demand = [2, 4, 6, 8, 10]

amount = expectile(demand, 0.75)
print(f"prepare {amount:.3f} MWh")

# Compare with the solution above; allow a few roundings in double precision.
assert math.isclose(amount, 22 / 3, rel_tol=1e-14)
```

The example needs the `scipy` extra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
prepare 7.333 MWh
```

The number agrees with the solution above.

```{figure} assets/expectile_example.svg
:alt: Total cost against the prepared heat from 2 to 10 MWh. The curve is lowest at 7.33 MWh. The mean, 6 MWh, is marked and has a higher cost.

Total cost of the five days for every possible amount. The minimum is at the
expectile, not at the mean.
```

## References and Further Reading

The SciPy documentation supports the definition and the connection with unequal
costs. It names the original articles, which were not consulted for this page.

```{footbibliography}
```
