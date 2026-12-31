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
  about $10^{-8}$ instead of 0, relative to the root of the distances. In the same way, a very small
  difference next to very large distances can give 0.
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

- you have one variable. The energy distance is then the [Cramér distance](cramer_distance.md) times
  $\sqrt{2}$, so the two are not separate evidence;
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

## Advanced example: a change that no single variable shows

### Problem statement

A coating process is described by the temperature (°C), the pressure (bar), and the thickness of
the layer (µm). The control system was updated between two weeks with 150 parts each. Did the
process change? Separate comparisons of each variable show nothing.

The data are simulated. In the first week, the pressure rises with the temperature; in the
second week, it falls. The distribution of each single variable is the same in both weeks.

The simple example had one variable and two patients per desk. Here, there are three variables
with different units, and the question whether a distance is more than chance.

### Mathematical setup

Equation {eq}`energy-definition` also applies to rows with several variables, with the Euclidean
distance. The distance adds the squares of all differences, so the variables need comparable
scales. Standardize them with the mean and the standard deviation of *both weeks together*.
Separate scaling would hide a difference between the weeks.

*Is the distance more than chance?* If the process did not change, the assignment of the parts
to the weeks means nothing. Mix all 300 parts, divide them at random into two groups of 150, and
compute the distance. Repeat this 199 times. The share of results, including the observed one,
that are at least as large as the observed distance tells how unusual it is.

### Step-by-step mathematical solution

*A small instance.* Two weeks have two parts each, with two standardized variables:

$$
\text{week 1: } (-1, -1),\ (1, 1), \qquad \text{week 2: } (-1, 1),\ (1, -1) .
$$

Each variable takes the values −1 and 1 in both weeks, so the energy distance of each single
variable is 0. For the rows, all four distances between the weeks are 2, and the distance within
each week is $2\sqrt{2}$ for two of four pairs, on average $\sqrt{2}$. So

$$
D^2 = 2 \cdot 2 - \sqrt{2} - \sqrt{2} = 1.17, \qquad D = 1.08 .
$$

The distance of the rows sees the relation between the variables.

*Why the scales matter.* Without scaling, the squared distance of two parts is on average
$2 \cdot 5^2 = 50$ from the temperature, $2 \cdot 0.2^2 = 0.08$ from the pressure, and
$2 \cdot 1^2 = 2$ from the thickness. The pressure contributes 0.2% and practically disappears.

### Reproduction with Python and Axilentra

```python
import random

import numpy as np

from axilentra.statistics import energy_distance, zscore

generator = random.Random(18)


def produce(count, relation):
    rows = []
    for _ in range(count):
        a, b, c = (generator.gauss(0, 1) for _ in range(3))
        rows.append([200 + 5 * a, 3 + 0.2 * (relation * a + (1 - relation**2) ** 0.5 * b), 50 + c])
    return np.array(rows)


# Temperature (°C), pressure (bar), and thickness (µm) of two weeks of production.
first, second = produce(150, 0.8), produce(150, -0.6)
scaled = zscore(np.concatenate([first, second]), axis=0)


def test(table, repeats=199):
    """Compare the distance of the halves with random divisions of the same rows."""
    observed = energy_distance(table[:150], table[150:])
    rows, by_chance = list(range(300)), []
    for _ in range(repeats):
        generator.shuffle(rows)
        by_chance.append(energy_distance(table[rows[:150]], table[rows[150:]]))
    share = (1 + sum(value >= observed for value in by_chance)) / (repeats + 1)
    return observed, by_chance, share


names = ["temperature", "pressure", "thickness"]
results = {name: test(scaled[:, j]) for j, name in enumerate(names)}
results["all three"] = test(scaled)
results["without scaling"] = test(np.concatenate([first, second]))
for name, (observed, by_chance, share) in results.items():
    print(f"{name:16} D = {observed:.3f}, by chance {np.mean(by_chance):.3f}, share {share:.3f}")
```

### Results and example visualizations

The program prints:

```text
temperature      D = 0.072, by chance 0.115, share 0.905
pressure         D = 0.117, by chance 0.120, share 0.415
thickness        D = 0.092, by chance 0.114, share 0.740
all three        D = 0.318, by chance 0.167, share 0.005
without scaling  D = 0.198, by chance 0.269, share 0.745
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/energy_distance_data.svg
:alt: Two rows of plots. Top, histograms of temperature, pressure, and thickness for both weeks, which cover each other almost completely. Bottom, pressure against temperature: in week 1 the points form a rising cloud, in week 2 a falling one.

All 300 parts. Top: each variable by itself. Bottom: pressure and temperature together.
```

**How to read the figure.** In the upper row, the outlines of both weeks have the same position
and width: no variable changed. In the lower row, each point is one part. The cloud rises in
week 1 and falls in week 2. With three variables, such a plot can still be found by trying all
pairs; with 30 variables, there are 435 pairs.

#### The tests

```{figure} assets/energy_distance_advanced.svg
:alt: Five rows, one per comparison. Gray points show the distances of 199 random divisions, and a marker the observed distance. For temperature, pressure, and thickness alone, the marker lies among the gray points. For all three scaled variables, it lies far to the right, at 0.32. Without scaling, it lies among the gray points again.

Observed distances and those of 199 random divisions of the same parts.
```

**How to read the figure.** The gray points show which distances occur by chance. They are not
close to 0, so the size of a distance alone says nothing. A diamond to the right of all gray
points means a difference that chance does not explain. Compare each diamond only with the
points of its own row.

**What this means for the process.** The process changed: no random division reaches the
observed distance of the three scaled variables, and the share 0.005 is the smallest possible
one for 199 divisions. The separate tests are not wrong. No single variable changed; the
relation between them did. Without scaling, the same method misses the change, because the
temperature dominates the distances.

**Before you use this with your own data:**

- Scale variables with different units, with the same numbers for both samples.
- Never judge a distance without a comparison. For small samples, it is large even without a
  difference.
- The test says *that* the samples differ, not *how*. Plot pairs of variables afterwards.
- Random divisions assume independent rows. If neighboring parts are similar, divide whole
  blocks of parts instead.
- Many unimportant variables hide a change in a few of them. Choose the variables before you
  look at the result.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Comparing samples with distances](../../tutorials/tutorial-06-distances-between-observations.md):
  the comparison of two samples, with a permutation test.

## References and Further Reading

The article by Rizzo and Székely supports the definition for several variables and the
statement that it is 0 only for equal distributions. The SciPy documentation supports
the form for one variable and the statement on the triangle inequality.

```{footbibliography}
```
