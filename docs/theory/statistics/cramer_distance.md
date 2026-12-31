# Cramér distance

## Overview

The Cramér distance adds up how much two distribution functions differ, over all values. Unlike a largest
difference, it grows when the samples move further apart.

The input is two samples of one variable, which can have different sizes. The result is one number,
at least 0. Its unit is the square root of the unit of the data.

You need the idea of a distribution function, explained on the page of the
[Kolmogorov–Smirnov distance](kolmogorov_smirnov_distance.md), and the area under a curve.

In Axilentra, the method identifier is `statistics.cramer_distance`. The source catalog entry is
[E0367](../../IMPLEMENTATION_PROGRESS.md#e0367).

## Axilentra usage

```python
from axilentra.statistics import cramer_distance

assert cramer_distance([0, 0], [4, 4, 4]) == 2.0
```

The full signature is `cramer_distance(x, y, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_1, \dots, x_n$ | First sample | $n \ge 1$ numbers; shape $(n,)$ | Required |
| `y` | $y_1, \dots, y_m$ | Second sample | $m \ge 1$ numbers in the same unit; shape $(m,)$ | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $C$ | Cramér distance | $C \ge 0$; square root of the unit of the data | — |

## Mathematical formulation

Let $F(t)$ be the share of the values $x_1, \dots, x_n$ that are at most $t$, and $G(t)$ the same share
for $y_1, \dots, y_m$. These are the empirical distribution functions of the samples. The distance is

$$
C = \sqrt{ \int_{-\infty}^{\infty} \big( F(t) - G(t) \big)^2 \, dt } .
$$ (cramer-definition)

**The name differs between sources.** Székely and Rizzo call the integral without the root the
Cramér distance {footcite:p}`szekely-2017,rizzo-2016`. Axilentra takes the root, because only then the
triangle inequality holds. Square the result to compare it with these sources.

## Theory and mathematical reasoning

### A finite sum

Let $z_1 < \dots < z_K$ be the different values of both samples together. Between two of them, $F$ and $G$ are
constant, so the integral is a sum of rectangles:

$$
C^2 = \sum_{k=1}^{K-1} \big( F(z_k) - G(z_k) \big)^2 \, (z_{k+1} - z_k) .
$$ (cramer-sum)

No term is negative, so nothing cancels. Outside the values, the functions agree.

### Relation to the energy distance

For one variable, the squared [energy distance](energy_distance.md) is exactly twice the integral
{footcite:p}`rizzo-2016`. So

$$
\text{energy distance} = \sqrt{2} \; C .
$$

Both methods therefore carry the same information for one variable. The relation does not hold for several
variables, where only the energy distance is available.

### Units

Multiplying all values by $c$ multiplies each width by $|c|$, and thus $C$ by $\sqrt{|c|}$. A change from
hours to minutes multiplies the distance by $\sqrt{60} \approx 7.7$, not by 60. A common shift of both samples
changes nothing.

## Properties, computational characteristics, and limitations

Let $N = n + m$ be the number of all observations.

| Property | Value |
| --- | --- |
| Time | $O(N \log N)$, for sorting |
| Auxiliary memory | $O(N)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** the result is `NaN`.
- **Precision:** the relative error is a few roundings, also for small differences next to very large
  values.
- **Metric:** the distance is symmetric, meets the triangle inequality, and is 0 only for equal shares
  of all values.
- **Not a test:** the function returns no p-value.

## When, where, and why to use the method

Use the distance when:

- it matters how far the values are apart, not only their order;
- you rank forecasts or models by their difference from observations in the same unit.

Avoid it, or take care, when:

- results in different units are compared;
- the unit has no meaning, as for school grades. Use the
  [Kolmogorov–Smirnov distance](kolmogorov_smirnov_distance.md);
- there are several variables. Use the [energy distance](energy_distance.md);
- the data are shares of categories without an order. Use the [Hellinger
  distance](../probability/hellinger_distance.md).

## Illustrations of the theory

```{figure} assets/cramer_distance_definition.svg
:alt: Distance against the shift of a normal distribution, from 0 to 10 standard deviations. The Kolmogorov-Smirnov distance rises quickly to 1 and stays there. The Cramér distance keeps growing, like a square root.

Distances between 1000 quantiles of a normal distribution and their shifted copy. The Kolmogorov–Smirnov distance
is almost 1 as soon as the distributions hardly overlap. The Cramér distance keeps growing.
```

The figures on this page are calculated from constructed values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/comparison_methods.py).

## Worked practical example

### Problem statement

Three parcels of carrier A arrived after 1, 2, and 4 days, and two parcels of carrier B after 2 and 3 days.
How large is the Cramér distance of the delivery times? The data are constructed for this example.

### Mathematical setup

The different values are 1, 2, 3, and 4 days, so {eq}`cramer-sum` has three terms, each with the width 1.

### Step-by-step mathematical solution

| From – to (days) | $F$ | $G$ | $(F - G)^2$ | Width |
| --- | --- | --- | --- | --- |
| 1 – 2 | $1/3$ | $0$ | $1/9$ | 1 |
| 2 – 3 | $2/3$ | $1/2$ | $1/36$ | 1 |
| 3 – 4 | $2/3$ | $1$ | $1/9$ | 1 |

$$
C^2 = \tfrac19 + \tfrac1{36} + \tfrac19 = \tfrac14, \qquad C = \tfrac12 .
$$

The unit is the square root of a day. The energy distance is $\sqrt{2} \cdot \tfrac12 \approx 0.707$.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import cramer_distance, energy_distance

carrier_a, carrier_b = [1, 2, 4], [2, 3]

distance = cramer_distance(carrier_a, carrier_b)
print(f"Cramér: {distance:.3f}, energy: {energy_distance(carrier_a, carrier_b):.3f}")

assert math.isclose(distance, 1 / 2)
assert math.isclose(energy_distance(carrier_a, carrier_b), math.sqrt(2) * distance)
```

### Results and example visualizations

The program prints:

```text
Cramér: 0.500, energy: 0.707
```

```{figure} assets/cramer_distance_example.svg
:alt: Two plots. Left, the step functions of both carriers with the area between them shaded from 1 to 4 days. Right, the squared difference as bars: one ninth from 1 to 2, one thirty-sixth from 2 to 3, and one ninth from 3 to 4 days.

Left: distribution functions. Right: their squared difference, whose area is $C^2$.
```

**How to read the figure.** The gray areas on the left show where the carriers differ. On the right, each height
is squared, so the small difference between 2 and 3 days almost disappears. The area of the three bars is
$1/4$, and its root is the distance.

## Advanced example: a bad forecast and a much worse one

### Problem statement

Three services predict how long deliveries take. The predictions of service A are 1 minute too long on average,
those of service B 15 minutes, and those of service C 60 minutes. Which measure ranks the services in a useful way? The data are simulated, with 200 deliveries.

The simple example had two carriers and one distance. Here, two distances are compared, and the unit changes.

### Mathematical setup

Compare the predicted with the actual durations, with {eq}`cramer-definition` and with the
[Kolmogorov–Smirnov distance](kolmogorov_smirnov_distance.md). Then repeat the Cramér distance in seconds.

### Step-by-step mathematical solution

*Samples that do not overlap.* Let all values of $y$ be larger than all values of $x$. Between the largest $x$
and the smallest $y$, $F - G = 1$. The largest difference is 1, however wide this gap is. In {eq}`cramer-sum`,
the gap adds its full width. For a large shift $s$, therefore, $C \approx \sqrt{s}$, minus a correction for the
spread of the values. For $s = 60$, $\sqrt{60} = 7.75$.

*Seconds.* All widths are multiplied by 60, so $C$ is multiplied by $\sqrt{60} = 7.746$.

### Reproduction with Python and Axilentra

```python
import random

from axilentra.statistics import cramer_distance, kolmogorov_smirnov_distance

generator = random.Random(4)

# Durations in minutes. The services predict too long durations.
actual = [generator.gauss(30, 2) for _ in range(200)]
errors = {"A": 1, "B": 15, "C": 60}
forecasts = {
    name: [generator.gauss(30 + error, 2) for _ in range(200)] for name, error in errors.items()
}

results = {}
for name, forecast in forecasts.items():
    largest = kolmogorov_smirnov_distance(actual, forecast)
    cramer = cramer_distance(actual, forecast)
    seconds = cramer_distance([60 * t for t in actual], [60 * t for t in forecast])
    results[name] = (largest, cramer)
    print(f"{name}: KS {largest:.3f}, Cramér {cramer:.3f}, in seconds {seconds:.3f}")
```

### Results and example visualizations

The program prints:

```text
A: KS 0.255, Cramér 0.368, in seconds 2.849
B: KS 1.000, Cramér 3.573, in seconds 27.676
C: KS 1.000, Cramér 7.599, in seconds 58.863
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/cramer_distance_data.svg
:alt: Histograms of durations. The actual durations and service A overlap around 30 minutes. Service B lies around 45 minutes and service C around 90 minutes, both without overlap with the actual durations.

Actual and predicted durations.
```

**How to read the figure.** Service A almost covers the actual durations. Services B and C do not touch them, and C is
four times as far away as B.

#### The distances

```{figure} assets/cramer_distance_advanced.svg
:alt: Two bar charts for the services A, B, and C. Left, Kolmogorov-Smirnov distances 0.26, 1, and 1. Right, Cramér distances 0.37, 3.57, and 7.60.

Both distances between the predicted and the actual durations.
```

**What this means for the decision.** The Kolmogorov–Smirnov distance rates B and C as equally bad. The Cramér distance ranks
them, and shows that C is worse. The distance of C is only about twice that of B, although its error is four times as
large, because the distance grows like a square root.

**Before you use this with your own data:**

- State the unit with the result. In seconds, all numbers are 7.75 times as large.
- The distance compares distributions, not pairs. A service that predicts the right durations for the wrong
  deliveries still gets a small distance.
- Compare the results of samples with other sizes with care: small samples have larger distances by chance.

## Tutorials

This tutorial compares the methods in practice, with a simple and an advanced notebook:

- [Choosing how to compare two samples](../../tutorials/tutorial-11-comparing-distributions.md):
  why two forecasts that are both wrong can still be ranked.

## References and Further Reading

Rizzo and Székely (2016) state the relation to the energy distance. Székely and Rizzo (2017) define the integral
without the root.

```{footbibliography}
```
