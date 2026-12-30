# Lévy distance

## Overview

The Lévy distance allows two kinds of differences at once: a small shift of the values and a small difference
of the shares. It is therefore small if the values changed only a little, for example by rounding, where the
Kolmogorov–Smirnov distance can be large.

The input is two samples of one variable, which can have different sizes. The result is one number
between 0 and 1. **It depends on the unit of the data.**

You need the idea of a distribution function, explained on the page of the
[Kolmogorov–Smirnov distance](kolmogorov_smirnov_distance.md).

In Axilentra, the method identifier is `statistics.levy_distance`. The source catalog entry is
[E0368](../../IMPLEMENTATION_PROGRESS.md#e0368).

## Axilentra usage

```python
from axilentra.statistics import levy_distance

assert levy_distance([0, 0], [0.25, 0.25]) == 0.25
```

The full signature is `levy_distance(x, y, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_1, \dots, x_n$ | First sample | $n \ge 1$ numbers; shape $(n,)$ | Required |
| `y` | $y_1, \dots, y_m$ | Second sample | $m \ge 1$ numbers in the same unit; shape $(m,)$ | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $L$ | Lévy distance | $0 \le L \le 1$; compares the unit of the data with a share | — |

## Mathematical formulation

Let $F(t)$ be the share of the values $x_1, \dots, x_n$ that are at most $t$, and $G(t)$ the same share
for $y_1, \dots, y_m$. These are the empirical distribution functions of the samples. The distance is the smallest number $h \ge 0$ with

$$
G(t - h) - h \;\le\; F(t) \;\le\; G(t + h) + h \qquad \text{for every } t
$$ (levy-definition)

{footcite:p}`klesov-2013`. In words: move $G$ by $h$ to the left and up, and by $h$ to the right and down. $F$ must
lie between the two moved copies. The source also requires $h \le 1$. This is always possible, as shown below.

## Theory and mathematical reasoning

### Two one-sided conditions

With $s = t - h$, the left inequality becomes $G(s) \le F(s + h) + h$. This is the right one with exchanged
samples. If a number $h$ meets the right inequality, every larger number does too, because $G$ does not fall. So

$$
L = \max(L_{xy}, L_{yx}),
$$

where $L_{xy}$ is the smallest $h$ for the right inequality, and $L_{yx}$ the one after exchanging the samples.

### An exact formula

Between two values of the first sample, $F$ is constant and $G(t + h)$ does not fall. The right inequality is
hardest to meet at the values $x_i$ themselves. Let $F_i = F(x_i)$, let $y_1 < \dots < y_J$ be the different values
of the second sample with $G_j = G(y_j)$, and let $y_0 = -\infty$ with $G_0 = 0$. Then

$$
L_{xy} = \max_i \; \min_{j \ge 0} \; \max\big( 0,\; y_j - x_i,\; F_i - G_j \big) .
$$ (levy-exact)

*Each term is large enough.* If $h \ge y_j - x_i$ and $h \ge F_i - G_j$, then
$G(x_i + h) + h \ge G_j + (F_i - G_j) = F_i$.

*Nothing smaller is.* Let $h \ge 0$ meet the condition at $x_i$, and let $j$ be the largest index with
$y_j \le x_i + h$. Then $G(x_i + h) = G_j$, so $h \ge F_i - G_j$ and $h \ge y_j - x_i$. So $h$ is at least the term
of this $j$.

The term $j = 0$ is $F_i \le 1$, so $L \le 1$. The first difference grows with $j$ and the second one falls.
Axilentra searches the place where they cross for all $x_i$ at once. No iteration approximates the result.

### Never larger than the Kolmogorov–Smirnov distance

Let $\Delta$ be the largest difference of the functions. Then $F(t) \le G(t) + \Delta \le G(t + \Delta) + \Delta$, so
$h = \Delta$ meets the condition and $L \le \Delta$. The Kolmogorov–Smirnov distance allows no shift.

### The unit decides

The number $h$ is a shift and a share at the same time. This compares, for example, one minute with
100% of the observations. Multiplying all values by $c$ changes what a shift costs:

- For a small $c$, shifts cost almost nothing, and $L$ approaches 0.
- If the smallest gap between different values is at least $\Delta$, shifts do not help, and $L = \Delta$.

Choose the unit so that a shift by 1 is as serious as a difference of all observations. Axilentra does not
scale the values, because this would change the definition.

## Properties, computational characteristics, and limitations

Let $N = n + m$ be the number of all observations.

| Property | Value |
| --- | --- |
| Time | $O(N \log N)$, for sorting |
| Auxiliary memory | $O(N)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** the result is `NaN`.
- **Precision:** the result is the correctly rounded value of {eq}`levy-exact` if $nm < 2^{53}$.
- **Metric:** the distance is symmetric, meets the triangle inequality, and is 0 only for equal shares
  of all values.
- **Not a test:** the function returns no p-value.

## When, where, and why to use the method

Use the distance when:

- small changes of the values are harmless, such as rounding or the resolution of a sensor;
- you can say which shift is as serious as which share.

Avoid it, or take care, when:

- the unit is arbitrary. Use the [Kolmogorov–Smirnov distance](kolmogorov_smirnov_distance.md);
- large shifts must be told apart. The result is never above 1. Use the
  [Cramér distance](cramer_distance.md).

## Illustrations of the theory

```{figure} assets/levy_distance_definition.svg
:alt: Left, two step functions with a gray band around the second one; the first one lies inside the band and touches its edge. Right, the Lévy distance against the factor of the unit from 0.001 to 100 on a logarithmic axis: it rises from almost 0 to the constant Kolmogorov-Smirnov distance.

Left: the band contains all functions whose Lévy distance to the dashed function is at most $h$. The solid
function just fits into it. Right: the same data in different units.
```

The figures on this page are calculated from constructed values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/comparison_methods.py).

## Worked practical example

### Problem statement

Three pumps react after 0.1, 0.2, and 0.4 seconds. Two pumps of another type react after 0.2 and 0.3 seconds. How
different are the types, if a shift by one second is as serious as a difference of all pumps? The data are
constructed for this example.

### Mathematical setup

The requirement fits the unit second, so the values can be used directly. Apply {eq}`levy-exact` in both
directions.

### Step-by-step mathematical solution

*From the first type to the second.* The shares are $F = \tfrac13, \tfrac23, 1$ and $G = \tfrac12, 1$.

| $x_i$ | $F_i$ | Best choice | $h$ |
| --- | --- | --- | --- |
| 0.1 | $1/3$ | $y = 0.2$: shift $0.1$, share $\tfrac13 - \tfrac12 < 0$ | $0.1$ |
| 0.2 | $2/3$ | $y = 0.3$: shift $0.1$, share $\tfrac23 - 1 < 0$ | $0.1$ |
| 0.4 | $1$ | $y = 0.3$: no shift, share $0$ | $0$ |

*Back.* For $y = 0.2$, the share $\tfrac12$ is already covered by $F(0.2) = \tfrac23$, so $h = 0$. For $y = 0.3$, the
share $1$ needs $x = 0.4$ and the shift $0.1$.

So $L = 0.1$. The Kolmogorov–Smirnov distance is $1/3$: without a shift, a third of the pumps
differs. In tenths of a second, the values are 1, 2, 4 and 2, 3. A shift by 1 now costs as much as all
pumps, and $L$ is $1/3$ too.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import kolmogorov_smirnov_distance, levy_distance

first, second = [0.1, 0.2, 0.4], [0.2, 0.3]

distance = levy_distance(first, second)
tenths = levy_distance([1, 2, 4], [2, 3])
largest = kolmogorov_smirnov_distance(first, second)
print(f"Lévy: {distance:.3f}, in tenths of a second: {tenths:.3f}, KS: {largest:.3f}")

# The subtraction 0.4 - 0.3 is rounded in double precision.
assert math.isclose(distance, 0.1, rel_tol=1e-14)
assert tenths == largest == 1 / 3
```

### Results and example visualizations

The program prints:

```text
Lévy: 0.100, in tenths of a second: 0.333, KS: 0.333
```

```{figure} assets/levy_distance_example.svg
:alt: Step functions of the reaction times of both pump types. Horizontal arrows of the length 0.1 seconds connect steps of the first type with steps of the second type.

Shares of the pumps that have reacted. The arrows show the shifts by 0.1 seconds that are needed.
```

**How to read the figure.** The arrows are horizontal: a shift by 0.1 seconds is enough to cover the
steps, and no share is left over. In a smaller unit, the arrows would become longer and the vertical gap would become the
cheaper way.

## Advanced example: does rounding change the measurements?

### Problem statement

A sensor measures 300 temperatures around 20 °C. To save memory, the values are rounded to steps of 1, 0.1, or
0.01 °C. Which step keeps the distribution? A deviation of 1 °C counts as serious as a wrong share of 100%.

The simple example had five pumps. Here, the same values are compared before and after a change, and the unit is
tested. The data are simulated.

### Mathematical setup

Compare the measured with the rounded values, with {eq}`levy-definition` and with the
[Kolmogorov–Smirnov distance](kolmogorov_smirnov_distance.md). Then multiply all values by 0.001 and by 1000 to see the effect
of the unit.

### Step-by-step mathematical solution

*A limit for rounding.* Rounding to the step $r$ moves each value by at most $r/2$. So all values up to $t$ are at
most $t + r/2$ after rounding, and

$$
F(t) \le G(t + r/2), \qquad G(t) \le F(t + r/2) .
$$

The definition is met for $h = r/2$, so $L \le r/2$. For the steps 1, 0.1, and 0.01, the limits are 0.5, 0.05, and 0.005.

*No such limit for the largest difference.* With the step 1, all values between 19.5 and 20.5 become 20. Just below
20, $G$ does not contain any of them, while $F$ contains about half of them. In the data below, these are 100 of the 300 values, which gives
the largest difference $1/3$.

### Reproduction with Python and Axilentra

```python
import random

from axilentra.statistics import kolmogorov_smirnov_distance, levy_distance

generator = random.Random(5)

# Temperatures in °C, and the same values after rounding.
measured = [generator.gauss(20, 0.5) for _ in range(300)]
steps = [1, 0.1, 0.01]
rounded = {step: [round(value / step) * step for value in measured] for step in steps}

largest = [kolmogorov_smirnov_distance(measured, rounded[step]) for step in steps]
levy = [levy_distance(measured, rounded[step]) for step in steps]
for step, ks, distance in zip(steps, largest, levy, strict=True):
    print(f"step {step:<4}  KS {ks:.3f}, Lévy {distance:.4f}, limit {step / 2}")

for factor in (0.001, 1, 1000):
    distance = levy_distance([factor * t for t in measured], [factor * t for t in rounded[1]])
    print(f"step 1, values times {factor:<5}  Lévy {distance:.4f}")
```

### Results and example visualizations

The program prints:

```text
step 1     KS 0.333, Lévy 0.1867, limit 0.5
step 0.1   KS 0.053, Lévy 0.0267, limit 0.05
step 0.01  KS 0.013, Lévy 0.0046, limit 0.005
step 1, values times 0.001  Lévy 0.0005
step 1, values times 1      Lévy 0.1867
step 1, values times 1000   Lévy 0.3333
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/levy_distance_data.svg
:alt: Three plots of distribution functions of the measured and the rounded temperatures. With the step 1, the rounded function has three large jumps. With the step 0.1, it is a fine staircase along the measured one. With the step 0.01, both lines coincide.

Measured temperatures (blue) and rounded ones (orange, dashed).
```

**How to read the figure.** Compare the lines in the vertical and in the horizontal direction. With the step 1, the vertical gaps
at 20 °C are large, but the next point of the other line is never more than 0.5 °C away.

#### The distances

```{figure} assets/levy_distance_advanced.svg
:alt: Distances against the step of rounding, on logarithmic axes. The Lévy distance lies below the dashed line for half a step at all three steps. The Kolmogorov-Smirnov distance lies above it for the steps 0.1 and 0.01.

Both distances for the three steps, with the limit $r/2$ from the solution above.
```

**What this means for the decision.** With the step 0.1, the Lévy distance is 0.027. By the chosen comparison, this is
as serious as a shift by 0.027 °C, so this step is enough for most purposes. The Kolmogorov–Smirnov distance is
twice as large, although no value moved by more than 0.05 °C.

The last three lines show the danger. The same rounding to 1 °C gives almost 0 in one unit and the
Kolmogorov–Smirnov distance in another one.

**Before you use this with your own data:**

- Decide which shift is as serious as a share of 100%, divide the values by this shift, and state it with the result.
- Never compare Lévy distances of data in different units.
- The distance does not tell whether the shift or the share is the reason. Plot both functions.

## Tutorials

This tutorial compares the methods in practice, with a simple and an advanced notebook:

- [Choosing how to compare two samples](../../tutorials/tutorial-11-comparing-distributions.md):
  which distances react to rounding.

## References and Further Reading

Klesov and Steinebach define the distance and state that it is at most the largest difference. The source gives no
algorithm; the exact formula is derived above.

```{footbibliography}
```
