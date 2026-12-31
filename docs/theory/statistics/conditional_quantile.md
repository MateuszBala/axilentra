# Conditional empirical quantile

## Overview

This method answers questions such as: "On a full road, which delay is exceeded by only 10% of the trips?" It selects the observations whose `x` is close to a
given value and computes a [quantile](quantile.md) of their `y`.

The input is pairs of numbers. The result is a number in the unit of `y` for each probability and each condition. Unlike
[quantile regression](quantile_regression.md), the method assumes no straight line.

In Axilentra, the method identifier is `statistics.conditional_quantile`. The source catalog entry is
[C0092](../../IMPLEMENTATION_PROGRESS.md#c0092).

## Axilentra usage

```python
from axilentra.statistics import conditional_quantile

assert conditional_quantile([1, 1, 2], [5, 7, 9], points=1, probabilities=0.5, radius=0) == 6
```

The full signature is `conditional_quantile(x, y, points, probabilities, *, radius, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_1, \dots, x_n$ | Condition of each observation | $n \ge 1$ finite numbers; shape $(n,)$ | Required |
| `y` | $y_1, \dots, y_n$ | Observed quantity | $n$ numbers; shape $(n,)$ | Required |
| `points` | $x_0$ | Conditions for which the result is wanted | One finite number, or $m$ of them | Required |
| `probabilities` | $p$ | Share of the neighbors below the result | One number from 0 to 1, or $k$ of them | Required |
| `radius` | $r$ | Largest distance between $x_i$ and $x_0$ | $0 \le r < \infty$, in the unit of `x` | Required; `0`: only equal values |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $\hat Q(p \mid x_0)$ | Quantile of the neighbors | Unit of `y`; shape of `probabilities`, then shape of `points` | — |

## Mathematical formulation

Let $S(x_0) = \{ i : |x_i - x_0| \le r \}$ be the *neighborhood* of $x_0$, with $N > 0$ members. Order their values of $y$ as $y_{(1)} \le \dots \le y_{(N)}$. With the
position $s = 1 + p(N - 1)$ and its integer part $j$,

$$
\hat Q(p \mid x_0) = y_{(j)} + (s - j) \big( y_{(j+1)} - y_{(j)} \big) .
$$ (conditional-quantile-definition)

For $s = N$, the result is $y_{(N)}$. This is the definition of [`quantile`](quantile.md), applied to the neighborhood.

A common other definition minimizes the loss of [quantile regression](quantile_regression.md) for a constant in the neighborhood {footcite:p}`spokoiny-2013`. For different values, the
minimum is an observation, or any number between two of them. Interpolation can give a number next to it. For the median, it always gives a minimum.

## Theory and mathematical reasoning

### Not the exact inverse of the distribution

One could expect that exactly the share $p$ of the neighbors lies at or below $\hat Q(p)$. Because of the interpolation, this is only almost true. For different values and $0 < p < 1$, this share is
$j/N$. From $s - 1 < j \le s$ follows

$$
p - \frac{p}{N} < \frac{j}{N} \le p + \frac{1 - p}{N} ,
$$ (conditional-quantile-inverse)

so the difference is less than $1/N$. For equal values, it can be much larger: if ten neighbors have the same $y$, the share at the 10% quantile is 1.

### What the radius does

The two errors of the [conditional distribution](conditional_distribution.md) appear here too. Let $q$ be the true quantile, and $f$ the density of $Y$ at $q$ under the
condition $x_0$. Near $q$, the distribution function rises with the slope $f$. An error of the share by $\delta$ therefore moves the quantile by about $-\delta / f$:

- *Noise:* the standard deviation is about $\sqrt{p(1-p)/N}\, / f$.
- *Bias:* it is the bias of the share, divided by $-f$. It grows with $r^2$ inside the data and with $r$ at its ends.

Far out in the tails, $f$ is usually small, so the noise is large there. The bias need not be: at the ends of the data, it is about $r/2$ times the slope of the true
quantile curve, whatever $f$ is.

### Extreme probabilities

About $Np$ neighbors lie below the quantile and $N(1 - p)$ above. If one of these numbers is below about 5, the result depends on a few extreme observations.

## Properties, computational characteristics, and limitations

For $n$ observations and $m$ points, let $\Sigma$ be the number of neighbors of all points together:

| Property | Value |
| --- | --- |
| Time | $O((n + m) \log(n + m) + \Sigma)$ for a fixed number of probabilities; $\Sigma$ can reach $nm$ |
| Auxiliary memory | $O(n + m)$ for a fixed number of probabilities; the neighborhoods are processed in blocks |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes |

- **Order:** for fixed $x_0$, a larger probability never gives a smaller result.
- **Jumps:** along $x_0$, the result jumps when an observation enters or leaves the neighborhood.
- **Points without observations:** the function raises `ValueError` and names the first such point. It does not guess.
- **Missing values:** a `NaN` in `y` gives `NaN` for the points that have it within the radius. A `NaN` in `x` raises
  `ValueError`, because its neighborhood is not known.
- **Limits of the radius:** the numbers $x_0 - r$ and $x_0 + r$ are rounded to double precision. If `x` lies on a grid such as 0.1, 0.2, …, a
  neighbor exactly at the limit can be missing. Choose a radius between two distances, such as 0.35 instead of 0.3.
- **Units:** the radius has the unit of `x`. If you change meters to centimeters, change the radius too.
- **Accuracy:** it depends on the number of neighbors, which is not returned. For a NumPy array `x`, count them with
  `np.count_nonzero((x >= x0 - r) & (x <= x0 + r))`. Convert `float32` data with `x.astype(float)` first, as the function does.

## When, where, and why to use the method

Use it when:

- you need a limit that holds for a given share of the cases under a condition, such as a delivery time to promise;
- the relation is not a straight line.

Avoid it, or take care, when:

- there are few observations near the point;
- a straight line fits. [Quantile regression](quantile_regression.md) then uses all data and is more accurate;
- the point lies at the end of the data or outside.

## Illustrations of the theory

```{figure} assets/conditional_quantile_definition.svg
:alt: Left, a cloud of points with three curves for the 10%, 50%, and 90% quantiles; the distance between the curves grows to the right. Right, a step function of four values with a point at the probability 0.3, which lies between two steps.

Left: quantiles for 10%, 50%, and 90% along the data, with the radius 0.05. Right: the result for $p = 0.3$ of four values lies between two observations, and only a quarter of them is smaller.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/robust_methods.py).

## Worked practical example

### Problem statement

Seven deliveries went to buildings with 1, 2, 2, 3, 3, 4, and 6 floors and took 5, 1, 4, 2, 8, 6, and 9 minutes. What is the median time for buildings with 2 or 3
floors, and the time for the probability 0.3? The data are constructed for this example.

### Mathematical setup

The point $x_0 = 2.5$ with the radius $r = 1$ selects 2 and 3 floors. Apply {eq}`conditional-quantile-definition`.

### Step-by-step mathematical solution

1. The neighbors took 1, 4, 2, and 8 minutes. In order: 1, 2, 4, 8, so $N = 4$.
2. For $p = 0.5$, the position is $s = 1 + 0.5 \cdot 3 = 2.5$. The result is $2 + 0.5 \cdot (4 - 2) = 3$ minutes.
3. For $p = 0.3$, $s = 1.9$. The result is $1 + 0.9 \cdot (2 - 1) = 1.9$ minutes. One of four deliveries is faster, a share of 0.25 instead of 0.3. This agrees with {eq}`conditional-quantile-inverse`.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import conditional_distribution, conditional_quantile

floors = [1, 2, 2, 3, 3, 4, 6]
minutes = [5, 1, 4, 2, 8, 6, 9]

low, median = conditional_quantile(floors, minutes, 2.5, [0.3, 0.5], radius=1)
share = conditional_distribution(floors, minutes, 2.5, low, radius=1)
print(f"median: {median}, for 0.3: {low:.1f}, share up to it: {share}")

assert median == 3
assert math.isclose(low, 1.9)
```

### Results and example visualizations

The program prints:

```text
median: 3.0, for 0.3: 1.9, share up to it: 0.25
```

```{figure} assets/conditional_quantile_example.svg
:alt: Seven points, floors against minutes. A gray band covers 1.5 to 3.5 floors. Two short horizontal lines in the band mark 1.9 and 3 minutes.

The four neighbors lie in the gray band. The lines mark both quantiles.
```

**How to read the figure.** The median line has two neighbors below and two above. Points outside the band do not count.

## Advanced example: which delay should be planned?

### Problem statement

A company has 2000 trips with the traffic from 0 (empty road) to 1 (full road) and the delay in minutes. It wants to plan a reserve that is enough for 90% of the trips at the traffic 0.5 and on a
full road. Is a straight line good enough?

The simple example had an obvious group. Here, the method is compared with [quantile regression](quantile_regression.md), and the error of several radii is measured with repeated data. The data are
simulated, so the true quantiles are known.

### Mathematical setup

The delay at the traffic $x$ is normally distributed with the mean $10(x - 0.5)^2$ and the standard deviation $0.3 + x$. Compute {eq}`conditional-quantile-definition` for $p = 0.9$.

### Step-by-step mathematical solution

*True values.* The 90% quantile of the standard normal distribution is 1.2816. So

$$
q(0.5) = 0 + 0.8 \cdot 1.2816 = 1.03 , \qquad q(1) = 2.5 + 1.3 \cdot 1.2816 = 4.17 .
$$

*Noise.* The density at the 90% quantile is $0.1755$ divided by the standard deviation. For the traffic 0.5 and the radius 0.05, about $N = 200$ neighbors are expected. The standard deviation of the result is about
$\sqrt{0.09/200} \cdot 0.8 / 0.1755 = 0.10$ minutes.

### Reproduction with Python and Axilentra

```python
import random

from axilentra.statistics import conditional_quantile, quantile_regression

generator = random.Random(8)

# Traffic from 0 (empty road) to 1 (full road), and the delay in minutes.
# A negative delay means an early arrival.
traffic = [generator.random() for _ in range(2000)]
delay = [10 * (t - 0.5) ** 2 + (0.3 + t) * generator.gauss(0, 1) for t in traffic]

places, true = [0.5, 1], [1.03, 4.17]
line = quantile_regression(traffic, delay, 0.9)
fitted = [line.intercept + line.coefficients[0] * place for place in places]
local = conditional_quantile(traffic, delay, places, 0.9, radius=0.05)
for name, result in (("true", true), ("line", fitted), ("radius 0.05", local)):
    print(f"{name:12}  middle {result[0]:.2f}, end {result[1]:.2f}")

# Repeat the data to measure the typical error of each radius.
radii = [0.005, 0.02, 0.05, 0.1, 0.2]
squares = {radius: [0, 0] for radius in radii}
for _ in range(100):
    x = [generator.random() for _ in range(2000)]
    y = [10 * (t - 0.5) ** 2 + (0.3 + t) * generator.gauss(0, 1) for t in x]
    for radius in radii:
        result = conditional_quantile(x, y, places, 0.9, radius=radius)
        for k in range(2):
            squares[radius][k] += (result[k] - true[k]) ** 2 / 100
errors = {radius: [value**0.5 for value in squares[radius]] for radius in radii}
for radius, (middle, end) in errors.items():
    print(f"radius {radius:<5}  typical error: middle {middle:.2f}, end {end:.2f}")
```

### Results and example visualizations

The program prints:

```text
true          middle 1.03, end 4.17
line          middle 2.36, end 2.62
radius 0.05   middle 1.07, end 3.87
radius 0.005  typical error: middle 0.30, end 0.67
radius 0.02   typical error: middle 0.18, end 0.39
radius 0.05   typical error: middle 0.10, end 0.37
radius 0.1    typical error: middle 0.08, end 0.54
radius 0.2    typical error: middle 0.14, end 0.88
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/conditional_quantile_data.svg
:alt: Scatter plot of the delay against the traffic, a valley with its bottom at 0.5. The local 90% quantile follows the upper edge of the points. The straight line of the quantile regression rises slightly, too high in the middle and too low at both ends.

The trips with the local 90% quantile (orange), the true one (black, dashed), and the line of the quantile regression (blue).
```

**How to read the figure.** About 90% of the points lie below each line, over the whole range. But the straight line does not have this property at each traffic: far more than 90% lie below it in
the middle, and far fewer at the ends. The local quantile comes close to it, except at the ends, where it is too low.

#### The error of each radius

```{figure} assets/conditional_quantile_advanced.svg
:alt: Typical error against the radius on logarithmic axes, for the middle and for the end of the data. Both curves fall and then rise. The one for the end is two to seven times higher, and its lowest point is at a smaller radius.

Typical error (root of the mean square) in 100 repetitions.
```

**What this means for the decision.** The straight line is not good enough. It plans 2.36 minutes in the middle, where 1.03 would do, and 2.62 minutes on a full road, where
4.17 are needed. The local quantile with the radius 0.05 is close in the middle and about 0.3 minutes too low at the end.

The repetitions show why one radius does not fit both places. In the middle, 0.1 is best. At the end, the best of these radii is 0.05, and its error is still almost five times as large. Add a margin to the reserve for
full roads.

**Before you use this with your own data:**

- Plot the data first. If a line fits, use it.
- No radius is best everywhere. Choose smaller ones where the data change quickly.
- With real data, the true quantile is unknown. Compare several radii, and check the share of later trips below the reserve.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Describing data with errors and changing conditions](../../tutorials/tutorial-12-robust-and-local-summaries.md):
  limits that hold for most cases under a condition.

## References and Further Reading

Spokoiny, Wang, and Härdle define local quantiles by the loss of quantile regression and choose the size of the neighborhood for each point. The page cites the freely
available version. The relation to interpolation is derived above.

```{footbibliography}
```
