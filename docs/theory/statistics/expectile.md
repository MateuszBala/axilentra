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
:alt: Two plots. Left, the demand on five days, 2 to 10 MWh, with horizontal lines at the mean, 6, and the expectile, 7.33. Right, total cost against the prepared heat from 2 to 10 MWh. The curve is lowest at 7.33 MWh. The mean, 6 MWh, is marked and has a higher cost.

The demand of the five days (left), and their total cost for every possible amount (right). The
minimum is at the expectile, not at the mean.
```

On the left, a point above a line is a day with a shortage. With the expectile, two days have a
shortage and three a surplus. On the right, each position is a possible amount, and the height is its
cost. Moving left from the minimum raises the cost faster than moving right, because shortages are
more expensive.

## Advanced example: heat for cold and mild days

### Problem statement

The heating plant of the simple example now has the data of 600 days: the outside temperature
and the demand for heat in MWh. A shortage is nine times as bad as a surplus, and the cost grows
with the square of the error. How much heat should the plant prepare on a day whose temperature
is known?

The data are simulated. The demand rises by 0.4 MWh per degree of cold, and it is less
predictable below 0 °C.

In the simple example, all days were comparable. Here, the days differ in their usual demand and
in their uncertainty.

### Mathematical setup

The costs have the ratio $\alpha : (1 - \alpha) = 9 : 1$, so $\alpha = 0.9$. Split the demand
into a part that the temperature $T$ explains, and a rest:

$$
\text{demand} = \text{trend}(T) + \text{rest} .
$$

If the rest has the same distribution on all days, the best amount is
$\text{trend}(T) + e_{0.9}(\text{rest})$. The expectile is the *reserve*. If the rest varies
more on cold days, each group needs its own reserve. The plans are compared by their mean cost
on 5000 new days.

### Step-by-step mathematical solution

*Shifting and scaling.* If all values are multiplied by $c > 0$ and increased by $d$, both sides
of {eq}`expectile-definition` are multiplied by $c$ at the point $c\,t + d$. So
$e_\alpha(c x + d) = c\, e_\alpha(x) + d$. A group that varies three times as much needs three
times the reserve.

*The reserve for a normal distribution.* For the standard normal distribution with the density
$\varphi$ and the distribution function $\Phi$, equation {eq}`expectile-definition` becomes

$$
0.9\, \bigl(\varphi(t) - t\,(1 - \Phi(t))\bigr) = 0.1\, \bigl(\varphi(t) + t\, \Phi(t)\bigr) .
$$

The solution is $t \approx 0.862$: there, $\varphi = 0.2752$ and $\Phi = 0.8057$, so the left
side is $0.9 \cdot 0.1077 = 0.097$ and the right side $0.1 \cdot 0.9697 = 0.097$. The standard
deviations of the simulation are 1.6 MWh on cold days and 0.5 MWh on mild days, so the best
reserves are $1.6 \cdot 0.862 = 1.38$ and $0.5 \cdot 0.862 = 0.43$ MWh.

*Shortages.* At $t = 0.862$, a share of $1 - 0.806 = 19\%$ of the days has a shortage. The level
0.9 does not mean 10%.

### Reproduction with Python and Axilentra

```python
import random

import numpy as np

from axilentra.statistics import expectile, mean, quantile

generator = random.Random(15)


def simulate(count):
    outside = np.array([generator.uniform(-10, 15) for _ in range(count)])
    spread = np.where(outside < 0, 1.6, 0.5)
    noise = np.array([generator.gauss(0, 1) for _ in range(count)])
    demand = 14 - 0.4 * outside + spread * noise
    return outside, demand


def cost(demand, prepared):
    """Count a shortage with the weight 0.9 and a surplus with 0.1."""
    difference = demand - prepared
    return np.mean(np.where(difference > 0, 0.9, 0.1) * difference**2)


outside, demand = simulate(600)
new_outside, new_demand = simulate(5000)
trend = np.polynomial.Polynomial.fit(outside, demand, 1)
rest, cold = demand - trend(outside), outside < 0
new_cold = new_outside < 0

plans = {
    "one amount for all days": np.full(5000, expectile(demand, 0.9)),
    "trend + mean": trend(new_outside) + mean(rest),
    "trend + quantile": trend(new_outside) + quantile(rest, 0.9),
    "trend + expectile": trend(new_outside) + expectile(rest, 0.9),
    "trend + two expectiles": trend(new_outside)
    + np.where(new_cold, expectile(rest[cold], 0.9), expectile(rest[~cold], 0.9)),
}
for name, prepared in plans.items():
    short = np.mean(new_demand > prepared)
    print(f"{name:24} cost {cost(new_demand, prepared):.2f}, shortage on {short:.0%} of the days")
print(
    f"reserve on cold days {expectile(rest[cold], 0.9):.2f} MWh, "
    f"on mild days {expectile(rest[~cold], 0.9):.2f} MWh"
)
```

### Results and example visualizations

The program prints:

```text
one amount for all days  cost 2.48, shortage on 24% of the days
trend + mean             cost 0.62, shortage on 49% of the days
trend + quantile         cost 0.38, shortage on 11% of the days
trend + expectile        cost 0.38, shortage on 13% of the days
trend + two expectiles   cost 0.31, shortage on 18% of the days
reserve on cold days 1.38 MWh, on mild days 0.43 MWh
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/expectile_data.svg
:alt: Demand against the outside temperature for 600 days. The demand falls along a line from about 18 MWh at minus 10 degrees to 8 at 15 degrees. The points spread widely around the line below 0 degrees and closely above.

The 600 known days. Each point is one day.
```

**How to read the figure.** The falling band shows how the demand depends on the temperature.
Its width shows the uncertainty: at the dashed line, 0 °C, it becomes clearly narrower. One
amount for all days would be a horizontal line, far too high on mild days and too low on cold
ones.

#### The plans

```{figure} assets/expectile_advanced.svg
:alt: Two plots. Left, the rest of the demand after the trend against the temperature. One reserve is a horizontal line at about 0.9; two reserves are at 1.38 below 0 degrees and at 0.43 above. Right, bars of the mean cost on new days: 2.48 for one amount, 0.62 for trend and mean, 0.38 for the quantile, 0.38 for one expectile, 0.31 for two expectiles.

Left: what the trend does not explain, and the reserves. Right: mean cost of each plan on 5000
new days.
```

**How to read the figure.** On the left, the zero line is the trend, and a point above it is a
day with more demand than usual. The common reserve is too low for the cold days and higher than
necessary for the mild ones. The two steps fit both groups. On the right, a shorter bar is a
cheaper plan.

**What this means for the plant.**

- Using the temperature matters most: it reduces the cost from 2.48 to 0.38.
- Two reserves instead of one reduce it further to 0.31. They are 1.38 and 0.43 MWh, as
  calculated.
- The best plan has a shortage on 18% of the days, more than the plan with one quantile. This is
  right for this cost: many small shortages are cheaper than a large surplus every day.
- The 0.9 quantile costs almost the same as the single expectile here. This is a coincidence of
  these data, not a rule. It minimizes a different cost, in which the size of an error counts
  linearly.

**Before you use this with your own data:**

- Write down the cost of an error first. If the cost grows linearly with the error, use a
  [quantile](quantile.md). If a shortage must be rare, use a quantile too.
- Remove what is known in advance, such as the temperature, before you compute a reserve.
- Check whether the rest varies equally for all conditions. If not, use groups, but keep enough
  days in each.
- Compare the plans on days that were not used to choose the reserve.
- The trend used the known temperature. In reality, the plant has a forecast, whose errors
  require a larger reserve.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Describing a distribution](../../tutorials/tutorial-05-shape-of-a-distribution.md): a plan for
  errors that are worse in one direction.

## References and Further Reading

The SciPy documentation supports the definition and the connection with unequal
costs. It names the original articles, which were not consulted for this page.

```{footbibliography}
```
