# Conditional empirical distribution

## Overview

This method answers questions such as: "If the building has about 3 floors, which share of the deliveries takes at most 4 minutes?" It selects the
observations whose `x` is close to a given value and computes the share of their `y` up to a threshold.

The input is pairs of numbers. The result is a share between 0 and 1 for each threshold and each condition. No model of the relation is needed.

You need the idea of a distribution function, explained on the page of the
[Kolmogorov–Smirnov distance](kolmogorov_smirnov_distance.md).

In Axilentra, the method identifier is `statistics.conditional_distribution`. The source catalog entry is
[C0088](../../IMPLEMENTATION_PROGRESS.md#c0088).

## Axilentra usage

```python
from axilentra.statistics import conditional_distribution

assert conditional_distribution([1, 1, 2], [5, 7, 9], points=1, thresholds=6, radius=0) == 0.5
```

The full signature is `conditional_distribution(x, y, points, thresholds, *, radius, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_1, \dots, x_n$ | Condition of each observation | $n \ge 1$ finite numbers; shape $(n,)$ | Required |
| `y` | $y_1, \dots, y_n$ | Observed quantity | $n$ numbers; shape $(n,)$ | Required |
| `points` | $x_0$ | Conditions for which the result is wanted | One finite number, or $m$ of them | Required |
| `thresholds` | $t$ | Largest `y` that is counted | One number, or $k$ of them; $\pm\infty$ allowed | Required |
| `radius` | $r$ | Largest distance between $x_i$ and $x_0$ | $0 \le r < \infty$, in the unit of `x` | Required; `0`: only equal values |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $\hat F(t \mid x_0)$ | Share of the neighbors with $y_i \le t$ | 0 to 1; shape of `thresholds`, then shape of `points` | — |

## Mathematical formulation

Let $S(x_0) = \{ i : |x_i - x_0| \le r \}$ be the *neighborhood* of $x_0$, and $N$ the number of its members. For $N > 0$,

$$
\hat F(t \mid x_0) = \frac{1}{N}\, \#\{ i \in S(x_0) : y_i \le t \} .
$$ (conditional-definition)

This is the average of the numbers 1 (for $y_i \le t$) and 0 (otherwise) with equal weights. Hansen {footcite:p}`hansen-2004` describes the same estimate with general
weights that fall with the distance.

## Theory and mathematical reasoning

### Radius zero: groups

With $r = 0$, only observations with exactly the same $x$ count. The result is the ordinary distribution function of a group. Use this if `x` is a category
with a number, such as the number of floors.

### What the radius does

Assume independent observations. Under the condition that a neighborhood has $N$ members, they are independent draws from the
distribution of $Y$ among all cases with $|X - x_0| \le r$. Let $p_r$ be the probability of $Y \le t$ among these cases. The number of small values has a
binomial distribution, so

$$
\text{mean of } \hat F = p_r , \qquad \text{variance of } \hat F = \frac{p_r (1 - p_r)}{N} .
$$ (conditional-errors)

There are two errors with opposite wishes:

- *Bias:* $p_r$ differs from the wanted probability $F$ at $x_0$. This error usually grows with the radius and **does not shrink with more data**.
- *Noise:* it is at most $1/(2\sqrt{N})$ and shrinks if the radius includes more observations.

### Size of the bias

Let $g$ be the density of $X$, and let primes mean derivatives with respect to $x$. Assume that $F$ and $g$ are smooth, $g(x_0) > 0$, and the whole neighborhood
lies inside the range of the data. Expand $p_r$, the average of $F(t \mid x)$ over the neighborhood with the weight
$g$, for a small $r$. Inside the range of the data, the linear terms of both sides cancel, and

$$
p_r - F \approx \frac{r^2}{6} \Big( F'' + 2 F' \frac{g'}{g} \Big) .
$$ (conditional-bias)

At the left end of the data, all neighbors are on the right side, at the mean distance $r/2$. Nothing cancels:

$$
p_r - F \approx \frac{r}{2} F' .
$$ (conditional-edge)

At the right end, the sign is reversed. For a small $r$, this error is much larger, and there are only half as many neighbors. **Results at the ends of the data
need a smaller radius and are less accurate.**

## Properties, computational characteristics, and limitations

For $n$ observations, $m$ points, and $k$ thresholds:

| Property | Value |
| --- | --- |
| Time | $O((n + m) \log n + k(n + m))$; the size of the neighborhoods does not matter |
| Auxiliary memory | $O(n + m)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes |

- **A distribution function:** for fixed $x_0$, the result never falls with $t$ and goes from 0 to 1.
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

- you need the probability of a limit under a given condition, such as a delay at a given traffic;
- the relation can have any shape, and there are many observations near each point.

Avoid it, or take care, when:

- the point lies at the end of the data or outside;
- there are several conditions. This function takes one `x`;
- you want to know what *would happen* if `x` changed. The result describes a relation, not a cause.

## Illustrations of the theory

```{figure} assets/conditional_distribution_definition.svg
:alt: Left, a cloud of points with a gray vertical band around x0; the points in the band are orange. Right, two step functions: the distribution of the orange points and that of all points, which differs clearly.

Left: the band contains the neighborhood of $x_0 = 0.7$ with the radius 0.1. Right: distribution of `y` in the band and in all data.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/robust_methods.py).

## Worked practical example

### Problem statement

Seven deliveries went to buildings with 1, 2, 2, 3, 3, 4, and 6 floors and took 5, 1, 4, 2, 8, 6, and 9 minutes. Which share of the deliveries to buildings with
2 or 3 floors takes at most 4 minutes? The data are constructed for this example.

### Mathematical setup

The point $x_0 = 2.5$ with the radius $r = 1$ selects 2 and 3 floors. Apply {eq}`conditional-definition` with $t = 4$.

### Step-by-step mathematical solution

1. The neighbors have $1.5 \le x_i \le 3.5$: the floors 2, 2, 3, 3 with 1, 4, 2, and 8 minutes. So $N = 4$.
2. The times 1, 4, and 2 are at most 4 minutes.
3. $\hat F(4 \mid 2.5) = 3/4$.

Among all seven deliveries, the share is $3/7 \approx 0.43$.

### Reproduction with Python and Axilentra

```python
from axilentra.statistics import conditional_distribution

floors = [1, 2, 2, 3, 3, 4, 6]
minutes = [5, 1, 4, 2, 8, 6, 9]

share = conditional_distribution(floors, minutes, 2.5, 4, radius=1)
groups = conditional_distribution(floors, minutes, [2, 3], 4, radius=0)
print(f"2 or 3 floors: {share}, separately: {groups.tolist()}")

assert share == 3 / 4
```

### Results and example visualizations

The program prints:

```text
2 or 3 floors: 0.75, separately: [1.0, 0.5]
```

```{figure} assets/conditional_distribution_example.svg
:alt: Seven points, floors against minutes. A gray band covers 1.5 to 3.5 floors, and a horizontal line marks 4 minutes. Three of the four points in the band lie on or below the line.

The four neighbors lie in the gray band, three of them on or below the line at 4 minutes.
```

**How to read the figure.** Count only the points in the band. A wider band would include the slower deliveries to higher buildings.

## Advanced example: how large should the radius be?

### Problem statement

A company has 2000 trips with the traffic from 0 (empty road) to 1 (full road) and the delay in minutes. It asks for two probabilities: a delay of at most 1 minute at the traffic 0.5, and
of at most 2 minutes on a full road. Which radius is suitable?

The simple example had an obvious group. Here, `x` is continuous, the radius must be chosen, and the second question lies at the end of the data. The data
are simulated, so the true answers are known.

### Mathematical setup

The delay at the traffic $x$ is normally distributed with the mean $10(x - 0.5)^2$ and the standard deviation $0.3 + x$. Compute
{eq}`conditional-definition` for radii from 0.005 to 1.

### Step-by-step mathematical solution

*True values.* With the distribution function $\Phi$ of the standard normal distribution:

$$
F(1 \mid 0.5) = \Phi\Big( \frac{1 - 0}{0.8} \Big) = 0.894 , \qquad
F(2 \mid 1) = \Phi\Big( \frac{2 - 2.5}{1.3} \Big) = 0.350 .
$$

*Noise.* With the radius 0.005, about $2000 \cdot 0.01 = 20$ neighbors are expected in the middle, and 10 at the end. By {eq}`conditional-errors`, the standard deviation at the end is about
$\sqrt{0.35 \cdot 0.65 / 10} = 0.15$.

*Bias at the end.* Near a full road, the mean delay falls quickly for less traffic. Between the traffic 0.9 and 1, $F(2 \mid x)$ falls from 0.63 to 0.35. With the radius 0.1, the result is roughly the average, near 0.5.

### Reproduction with Python and Axilentra

```python
import random

import numpy as np

from axilentra.statistics import conditional_distribution

generator = random.Random(8)

# Traffic from 0 (empty road) to 1 (full road), and the delay in minutes.
# A negative delay means an early arrival.
traffic = [generator.random() for _ in range(2000)]
delay = [10 * (t - 0.5) ** 2 + (0.3 + t) * generator.gauss(0, 1) for t in traffic]

radii = [0.005, 0.05, 0.3, 1]
middle = [conditional_distribution(traffic, delay, 0.5, 1, radius=r) for r in radii]
end = [conditional_distribution(traffic, delay, 1, 2, radius=r) for r in radii]

x = np.array(traffic)
print("radius  middle (true 0.894)  end (true 0.350)")
for r, first, second in zip(radii, middle, end, strict=True):
    counts = [np.count_nonzero((x >= p - r) & (x <= p + r)) for p in (0.5, 1)]
    print(f"{r:<6}  {first:.3f} from {counts[0]:4}      {second:.3f} from {counts[1]:4}")
```

### Results and example visualizations

The program prints:

```text
radius  middle (true 0.894)  end (true 0.350)
0.005   0.941 from   17      0.400 from   10
0.05    0.882 from  203      0.443 from  106
0.3     0.818 from 1209      0.715 from  576
1       0.590 from 2000      0.856 from 2000
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/conditional_distribution_data.svg
:alt: Scatter plot of the delay against the traffic. The points form a valley with the lowest delays at the traffic 0.5, and they scatter more on the right. Bands with the radius 0.05 are marked at 0.5 and at 1; the second one extends beyond the data.

The 2000 trips with the neighborhoods of the radius 0.05. At the end, half of the band is empty.
```

**How to read the figure.** In the middle, the delay is almost constant within the band. At the end, it rises steeply, and all neighbors are on the left.

#### The choice of the radius

```{figure} assets/conditional_distribution_advanced.svg
:alt: Two plots of the estimated share against the radius on a logarithmic axis. In the middle, the estimate is up to 0.09 too high for radii below about 0.04, close to the true value up to about 0.15, and then falls. At the end of the data, it varies for small radii and leaves the true value upwards from a radius of about 0.02.

Estimated share for each radius, with the true value (dashed). The gray area shows one standard deviation of the noise around the estimate, from {eq}`conditional-errors`.
```

**How to read the figure.** For small radii, the estimate in the middle is too high by chance. The gray area is too narrow there, because it is calculated
from an estimate close to 1. At the end, the rise for large radii is not chance but bias.

**What this means for the decision.** In the middle, the radius 0.05 is suitable: 203 neighbors give 0.882, and the noise is about 0.02. The radius 0.3 is already too
large, although its noise is only 0.01.

On a full road, the same radius gives 0.443 instead of 0.350. This is about two standard deviations of the noise (0.05), and mostly bias. A smaller radius has a smaller bias but only a few
trips. The honest answer is a rough one: "between 0.3 and 0.5". More trips on full roads would help, more trips on empty ones would not.

**Before you use this with your own data:**

- Try several radii. If the result changes by more than about twice the noise of the smaller radius, the larger one is probably too large. Use
  the upper limit $1/(2\sqrt{N})$ for the noise, because the formula with the estimated share gives too little near 0 and 1.
- State the radius and the number of neighbors with each result.
- Be careful at the ends of the data.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Describing data with errors and changing conditions](../../tutorials/tutorial-12-robust-and-local-summaries.md):
  probabilities under given conditions.

## References and Further Reading

Hansen studies estimates of conditional distributions with general weights. There, a local line instead of a local average reduces the bias, and smoothing in
the direction of $y$ reduces the variance. The page cites the version of May 2004. The errors of the
version with equal weights are derived above.

```{footbibliography}
```
