# Energy distance

## Overview

The energy distance measures how different two distributions are. It compares the
distances between observations of different samples with the distances inside each
sample. It is 0 only if both distributions are equal, so it reacts to differences in
the mean, in the spread, and in the shape.

The input is two samples of one or several variables. They can have different sizes.
The result is one number, at least 0.

You need the [arithmetic mean](arithmetic_mean.md) and the Euclidean distance.

In Axilentra, the method identifier is `statistics.energy_distance`. The source
catalog entries are [C0173](../../IMPLEMENTATION_PROGRESS.md#c0173) for one variable
and its alias [C0174](../../IMPLEMENTATION_PROGRESS.md#c0174) for several.

## Axilentra usage

```python
from axilentra.statistics import energy_distance

assert energy_distance([0, 0], [2, 2, 2]) == 2.0
```

The full signature is `energy_distance(x, y, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function
is available from version 0.3.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_1, \dots, x_n$ | First sample | $n \ge 1$ observations of $d$ variables; shape $(n,)$ for $d = 1$ or $(n, d)$ | Required |
| `y` | $y_1, \dots, y_m$ | Second sample | $m \ge 1$ observations of the same variables; shape $(m,)$ or $(m, d)$, like `x` | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $D$ | Energy distance | $D \ge 0$; square root of the units of the data | — |

## Mathematical formulation

Let $|\cdot|$ be the Euclidean distance. The energy distance is the root of

$$
D^2 = \frac{2}{nm} \sum_{i=1}^{n} \sum_{j=1}^{m} |x_i - y_j|
- \frac{1}{n^2} \sum_{i=1}^{n} \sum_{j=1}^{n} |x_i - x_j|
- \frac{1}{m^2} \sum_{i=1}^{m} \sum_{j=1}^{m} |y_i - y_j| .
$$ (energy-definition)

In words: twice the average distance between the samples, minus the average distance
within each sample. For distributions, expected values replace the averages.

The names differ between sources. SciPy returns $D$ {footcite:p}`scipy-energy`, as
Axilentra does. Rizzo and Székely call $D^2$ the energy distance
{footcite:p}`rizzo-2010`. Only $D$ satisfies the triangle inequality.

## Theory and mathematical reasoning

### One variable: area between distribution functions

Let $F(t)$ and $G(t)$ be the shares of the values of the two samples that are at most
$t$. The distance between two numbers is the length of the interval between them. This
length is the integral of the function that is 1 if $t$ lies between them:

$$
|x - y| = \int \Big( [x \le t < y] + [y \le t < x] \Big)\, dt .
$$

The average over all pairs is $\int \big( F(1 - G) + G(1 - F) \big)\, dt$. The same
formula with $F$ twice, or $G$ twice, gives the averages within the samples. Together:

$$
D^2 = \int 2\big(F + G - 2FG\big) - 2F(1 - F) - 2G(1 - G) \; dt
= 2 \int \big( F(t) - G(t) \big)^2 dt .
$$ (energy-integral)

This shows that $D^2$ is never negative, and that it is 0 only if $F = G$. For samples,
$F$ and $G$ are step functions, so the integral is a finite sum over the sorted values.
Axilentra uses this form for one variable: it is fast, and nothing cancels.

### Several variables

There is no simple integral over distribution functions for several variables that does
not change when the axes are rotated. The main property remains: $D^2 \ge 0$, and $D = 0$
only for equal distributions, if the average distances are finite
{footcite:p}`rizzo-2010`. Axilentra evaluates {eq}`energy-definition` directly, in blocks
of pairs.

### Units

If all values are multiplied by $c$, then $D$ is multiplied by $\sqrt{|c|}$. Shifting or
rotating both samples in the same way does not change $D$. Different factors for
different variables do change it. The variables are not scaled automatically.

### How large is large?

Even two samples from the same distribution have $D > 0$. For a test, compare $D$ with
its values after the observations are assigned to the two samples at random, many
times. If only few random assignments give a value as large as the original one, the
distributions differ. Axilentra has no function for this test; the
[tutorial](https://github.com/MateuszBala/axilentra/tree/main/tutorials/notebooks/notebooks)
on distances shows it.

## Properties, computational characteristics, and limitations

Let $N = n + m$ be the number of all observations.

| Property | Value |
| --- | --- |
| Time for one variable | $O(N \log N)$ |
| Time for $d > 1$ variables | $O(N^2 d)$ |
| Auxiliary memory | $O(N d)$ |
| Input dimensions | 1 or 2 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** the result is `NaN`.
- **Symmetry:** exchanging the samples does not change the result, up to rounding.
- **Precision:** for one variable, the relative error is a few roundings. For several
  variables, the error of $D^2$ is a few roundings of the distances. If the
  distributions are equal but the order of the observations differs, $D$ can thus be
  about $10^{-8}$ instead of 0, relative to the root of the distances.
- **Many variables:** distances between random points become similar if there are many
  variables. Differences between distributions are then harder to see.
- **Weights:** weights of observations are not supported.
- **Execution:** the calculation runs on the CPU and needs all data in memory. There is
  no streaming interface.

## When, where, and why to use the method

Use the energy distance when:

- any difference between two distributions matters, not only one of their means;
- you compare samples of several variables at once;
- you do not want to choose a bandwidth or bins, as for a
  [density](kernel_density.md) or a histogram.

Avoid it, or take care, when:

- you want to know *how* the distributions differ. Compare
  [quantiles](quantile.md) or [cumulants](cumulant.md);
- the variables have different units. Scale them first, for example with
  [z-scores](zscore.md) computed for both samples together;
- there are several variables and more than about 100,000 observations. The number of
  pairs then makes the calculation slow.

## Illustrations of the theory

```{figure} assets/energy_distance_definition.svg
:alt: Four plots. Top left, the densities of two normal distributions with the standard deviation 1 and the means 0 and 2. Top right, the densities of two normal distributions with the mean 0 and the standard deviations 1 and 3. Bottom left, the energy distance against the mean of the second distribution from 0 to 3, rising from 0 to about 1.9; the pair above is marked at 1.39. Bottom right, the energy distance against its standard deviation from 1 to 4, rising from 0 to about 1; the pair above is marked at 0.73.

Top: a normal distribution with the mean 0 and the standard deviation 1 (gray), the same
distribution after a shift (left), and one with a larger spread (right). Bottom: the energy
distance from the gray distribution for every shift and every spread; the points mark the
pairs shown above, and the dashed lines lead to their values on the axes. A comparison of the means shows nothing on the right side.
```

The figures on this page are calculated from constructed values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/distance_methods.py).

## Worked practical example

### Problem statement

Patients waited 4 and 6 minutes at desk A, 1 and 9 minutes at desk B, and 6 and 8
minutes at desk C. The means of A and B are equal, and C is A plus two minutes. Which
desk differs more from A? The data are constructed for this example.

### Mathematical setup

There is one variable. Equation {eq}`energy-integral` applies, with $F$ for desk A and
$G$ for the other desk.

### Step-by-step mathematical solution

**A and B.** Between 1 and 4 minutes, $F = 0$ and $G = 1/2$. Between 4 and 6, both are
$1/2$. Between 6 and 9, $F = 1$ and $G = 1/2$. So

$$
D^2 = 2 \left( 3 \cdot \tfrac14 + 2 \cdot 0 + 3 \cdot \tfrac14 \right) = 3, \qquad
D = \sqrt{3} \approx 1.732 .
$$

Equation {eq}`energy-definition` gives the same: the average distances are
$(3 + 5 + 5 + 3)/4 = 4$ between the desks, $4/4 = 1$ within A, and $16/4 = 4$ within B, and
$2 \cdot 4 - 1 - 4 = 3$.

**A and C.** Between 4 and 6, $F = 1/2$ and $G = 0$. Between 6 and 8, $F = 1$ and
$G = 1/2$. So

$$
D^2 = 2 \left( 2 \cdot \tfrac14 + 2 \cdot \tfrac14 \right) = 2, \qquad
D = \sqrt{2} \approx 1.414 .
$$

Desk B differs more from A, although its mean is the same. Two patients per desk are of
course too few for a real decision.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import energy_distance

desk_a, desk_b, desk_c = [4, 6], [1, 9], [6, 8]

spread = energy_distance(desk_a, desk_b)
shift = energy_distance(desk_a, desk_c)
print(f"A and B: {spread:.3f}, A and C: {shift:.3f}")

# Compare with the solution above; allow a few roundings in double precision.
assert math.isclose(spread, math.sqrt(3), rel_tol=1e-14)
assert math.isclose(shift, math.sqrt(2), rel_tol=1e-14)
```

The example needs only Axilentra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
A and B: 1.732, A and C: 1.414
```

The numbers agree with the solution above.

```{figure} assets/energy_distance_example.svg
:alt: Two plots of step functions with the area between them shaded. Left, desks A and B: the functions differ by one half from 1 to 4 and from 6 to 9 minutes. Right, desks A and C: they differ by one half from 4 to 8 minutes.

Distribution functions of the waiting times. At each time, a line shows the share of
patients who waited at most that long. The gray areas show where the desks differ.
```

The gray areas lie between the two distribution functions. At a time $t$, their height is
$|F(t) - G(t)|$: the difference between the shares of patients who waited at most $t$
minutes. For example, after 3 minutes, half of the patients of desk B were served, but none
of desk A. The height is $1/2$. Where there is no gray area, as between 4 and 6 minutes on
the left, the shares are equal.

The width of an area shows for how long the difference lasts. For the energy distance, the
height is squared, multiplied by the width, and doubled, as in {eq}`energy-integral`:

| Desks | Height | Total width | $D^2$ |
| --- | --- | --- | --- |
| A and B | $1/2$ | $3 + 3 = 6$ minutes | $2 \cdot \tfrac14 \cdot 6 = 3$ |
| A and C | $1/2$ | $2 + 2 = 4$ minutes | $2 \cdot \tfrac14 \cdot 4 = 2$ |

Desk B differs from A for a longer range of times, so its energy distance is larger. In this
example, $D^2$ equals the size of the gray area, but only because every height is $1/2$. In
general, the square gives large differences more weight than small ones.

## References and Further Reading

The article by Rizzo and Székely supports the definition for several variables and the
statement that it is 0 only for equal distributions. The SciPy documentation supports
the form for one variable and the statement on the triangle inequality.

```{footbibliography}
```
