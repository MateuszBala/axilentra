# Empirical characteristic function

## Overview

The empirical characteristic function describes a sample by its waves: for each frequency, it tells how well the values
line up with a wave of this frequency. It contains the same information as the distribution, and it shows regular
patterns, such as a hidden rounding, that a histogram can miss.

The input is a sample of one or several variables, and the points (frequencies) at which the function is computed. The
result is one complex number per point.

You need the [arithmetic mean](arithmetic_mean.md) and complex numbers: $e^{i\varphi} = \cos\varphi + i \sin\varphi$ is an arrow
of the length 1 with the angle $\varphi$.

In Axilentra, the method identifier is `statistics.empirical_characteristic_function`. The source catalog
entry is [C0169](../../IMPLEMENTATION_PROGRESS.md#c0169).

## Axilentra usage

```python
import math

from axilentra.statistics import empirical_characteristic_function

result = empirical_characteristic_function([0, 1], [0.0, math.pi])
assert abs(result[0] - 1) < 1e-15  # Both arrows point to the right.
assert abs(result[1]) < 1e-15  # The arrows point in opposite directions.
```

The full signature is `empirical_characteristic_function(values, points, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_n$ | Sample | $n \ge 1$ observations of $d$ variables; shape $(n,)$ for $d = 1$ or $(n, d)$ | Required |
| `points` | $t$ | Arguments of the function | $k$ points; shape $(k,)$ or $(k, d)$, like `values`; inverse unit of the values | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $c_n(t)$ | Characteristic function of the sample | $k$ complex numbers with $\lvert c_n \rvert \le 1$ | — |

## Mathematical formulation

For observations $x_1, \dots, x_n$, the function is

$$
c_n(t) = \frac1n \sum_{j=1}^{n} e^{i \, t \cdot x_j}
$$ (ecf-definition)

{footcite:p}`feuerverger-1977`. For several variables, $t \cdot x$ is the sum of the products of the coordinates. Some
fields write $e^{-2\pi i f x}$ with a frequency $f$ instead. Use $t = -2\pi f$ for this convention.

## Theory and mathematical reasoning

### Arrows on a circle

Each observation is an arrow of the length 1 with the angle $t \cdot x_j$. The function is the mean of the arrows. If they
point in the same direction, its magnitude is 1. If they point in all directions, they cancel.

Three properties follow: $c_n(0) = 1$, $|c_n(t)| \le 1$ (the computed magnitude can exceed 1 by a rounding), and $c_n(-t)$ is the mirror image of $c_n(t)$ (its complex conjugate). Negative
points add nothing new.

### Shifts turn, but do not shrink

If a constant $a$ is subtracted from all values, each arrow turns by the same angle. The magnitude $|c_n(t)|$ does not
change.

### Patterns with a period

If all values are multiples of a step $r$, then for $t = 2\pi/r$ every angle is a multiple of $2\pi$, and all arrows
coincide: $|c_n(2\pi/r)| = 1$. For a smooth distribution, the magnitude is close to 0 for such large $t$.

### The noise of a sample

Let $c(t)$ be the characteristic function of the distribution, and let the observations be independent. The mean of $n$
arrows of the length 1 scatters by

$$
\operatorname{E} |c_n(t) - c(t)|^2 = \frac{1 - |c(t)|^2}{n} \le \frac1n .
$$ (ecf-noise)

This agrees with the covariance in the source. So magnitudes around $1/\sqrt{n}$ are noise. The
function approaches $c$ on every bounded range of $t$, but usually not for all $t$ at once
{footcite:p}`feuerverger-1977`.

## Properties, computational characteristics, and limitations

For $n$ observations, $k$ points, and $d$ variables:

| Property | Value |
| --- | --- |
| Time | $O(nkd)$ |
| Auxiliary memory | $O((n + k) d)$ |
| Input dimensions | 1 or 2 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** in `values`, all results are `NaN`. In a point, only its own result is.
- **Precision:** the product $t \cdot x$ is rounded, which changes the angle by up to about $10^{-16} \, |t x|$. For several
  variables, add the magnitudes of all products of coordinates, also if the products cancel. For an angle of
  $10^9$, about seven digits remain; beyond $10^{15}$, none. Subtract a constant from values that are far from 0, such as times in seconds since 1970.
- **Overflow:** if the product of finite numbers exceeds double precision, the function raises `OverflowError`. For several variables, this
  includes intermediate sums.
- **Speed:** each point uses all observations. There is no fast transform for equally spaced points.

## When, where, and why to use the method

Use the function when:

- you look for a hidden step or a period in measured values;
- you compare a sample with a model whose characteristic function is known, but not its density.

Avoid it, or take care, when:

- you want to see the shape of the distribution. A [density](kernel_density.md) is easier to read;
- the points are large. Without a pattern, only noise is left there.

## Illustrations of the theory

```{figure} assets/empirical_characteristic_function_definition.svg
:alt: Magnitude of the characteristic function against t from 0 to 8, for 30 and for 3000 normal values, with the smooth curve of the normal distribution. All fall from 1. The line for 30 values then stays between 0.15 and 0.4, and the line for 3000 values below 0.03.

Magnitude for samples of a normal distribution. The dashed lines show $1/\sqrt{n}$, the typical size of the noise. In one
sample, the noise can be twice as large.
```

The figures on this page are calculated from constructed values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/comparison_methods.py).

## Worked practical example

### Problem statement

Three machines start 0, 1, and 2 hours after midnight. How well do the starts line up with a period of 4 hours? The data are
constructed for this example.

### Mathematical setup

A period of 4 hours belongs to $t = 2\pi/4 = \pi/2$ per hour. Apply {eq}`ecf-definition` with $n = 3$.

### Step-by-step mathematical solution

The angles are $0$, $\pi/2$, and $\pi$. The arrows are $1$, $i$, and $-1$. The first and the last one cancel:

$$
c_3(\pi/2) = \frac{1 + i - 1}{3} = \frac{i}{3}, \qquad |c_3(\pi/2)| = \frac13 .
$$

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import empirical_characteristic_function

starts = [0, 1, 2]  # Hours after midnight.

(result,) = empirical_characteristic_function(starts, [math.pi / 2])
print(f"magnitude: {abs(result):.4f}, angle: {math.degrees(math.atan2(result.imag, result.real)):.0f}°")

assert abs(result - 1j / 3) < 1e-15
```

### Results and example visualizations

The program prints:

```text
magnitude: 0.3333, angle: 90°
```

```{figure} assets/empirical_characteristic_function_example.svg
:alt: Unit circle with three arrows to the right, to the top, and to the left. Their mean is a shorter arrow to the top with the length one third.

The three arrows (gray) and their mean (blue).
```

**How to read the figure.** The circle is a clock with a period of 4 hours. Each gray arrow is one start. The blue arrow is short, so the starts are
spread over the period. With only three values, a magnitude of $1/3$ is less than the noise
$1/\sqrt{3} \approx 0.58$.

## Advanced example: were the measurements rounded?

### Problem statement

A laboratory delivers 500 weights around 50 g with two decimals and claims that the scale has a resolution of 0.01 g. An auditor suspects that
the scale only shows steps of 0.5 g. For comparison, the same objects were weighed with a scale that is known to be exact.

The simple example had one point. Here, a whole range of points is searched, and the noise is taken into account. The
data are simulated. The "exact" weights have two decimals too, a step far below the searched range.

### Mathematical setup

A step $r$ belongs to $t = 2\pi/r$. Compute $|c_n|$ for $1/r$ from 0.02 to 4.4 per gram, that is, for steps down to about 0.23 g. Compare the
magnitudes with the noise from {eq}`ecf-noise`.

### Step-by-step mathematical solution

*What to expect.* The weights have a standard deviation of about 2 g. For a normal distribution, $|c(t)| = e^{-2 t^2}$ with this deviation. At
$r = 5$ g, $t = 1.26$ and $|c| = 0.04$. For smaller steps, it is practically 0, and only noise of about
$1/\sqrt{500} = 0.045$ is left.

*What rounding does.* Multiples of 0.5 g give the magnitude 1 at $r = 0.5$, and also at $0.25$, because each multiple of 0.5
is a multiple of 0.25. The magnitude alone shows only that all weights *differ* by multiples of 0.5 g: the values 50.25 and 50.75 give 1 too. For
multiples of 0.5 g themselves, all arrows point to the right, so the angle is 0.

### Reproduction with Python and Axilentra

```python
import math
import random

import numpy as np

from axilentra.statistics import empirical_characteristic_function

generator = random.Random(7)

# Weights in grams, and what a scale with steps of 0.5 g shows.
exact = [round(generator.gauss(50, 2), 2) for _ in range(500)]
suspicious = [round(2 * weight) / 2 for weight in exact]

inverse_steps = np.arange(0.02, 4.41, 0.01)
spectra = {
    name: abs(empirical_characteristic_function(sample, 2 * math.pi * inverse_steps))
    for name, sample in (("exact", exact), ("suspicious", suspicious))
}
noise = 1 / math.sqrt(500)
print(f"noise about {noise:.3f}")
for name, sample in (("exact", exact), ("suspicious", suspicious)):
    steps = [5, 1, 0.5, 0.4, 0.25]
    sizes = abs(empirical_characteristic_function(sample, [2 * math.pi / step for step in steps]))
    print(f"{name:10}", ", ".join(f"{s} g: {size:.3f}" for s, size in zip(steps, sizes, strict=True)))
(at_half,) = empirical_characteristic_function(suspicious, [2 * math.pi / 0.5])
print(f"suspicious, 0.5 g: angle {abs(math.degrees(np.angle(at_half))):.1f}°")
```

### Results and example visualizations

The program prints:

```text
noise about 0.045
exact      5 g: 0.112, 1 g: 0.053, 0.5 g: 0.024, 0.4 g: 0.008, 0.25 g: 0.021
suspicious 5 g: 0.116, 1 g: 0.076, 0.5 g: 1.000, 0.4 g: 0.032, 0.25 g: 1.000
suspicious, 0.5 g: angle 0.0°
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/empirical_characteristic_function_data.svg
:alt: Two histograms of weights with bins of 1 gram, from the exact and from the suspicious scale. Both have the same bell shape around 50 grams.

Both samples in bins of 1 g.
```

**How to read the figure.** The edges of these bins lie between the steps, so both histograms are the same. Finer bins would show the steps, but
only if their width and position fit. The
characteristic function does not need bins.

#### The magnitudes

```{figure} assets/empirical_characteristic_function_advanced.svg
:alt: Magnitude against the inverse step from 0 to 4.4 per gram. For the exact scale, the line stays below about 0.1 after a quick fall. For the suspicious scale, two sharp peaks with the height 1 stand at 2 and 4 per gram.

Magnitudes for both scales. The dashed line shows the noise $1/\sqrt{n}$.
```

**What this means for the audit.** The magnitude 1 is only possible if all arrows coincide, so all weights of the suspicious scale differ by multiples of
0.5 g. The angle is 0, so they are multiples of 0.5 g themselves. The claim of 0.01 g is wrong. The other values up to about 0.1 are noise, in both samples.

**Before you use this with your own data:**

- Search a fine grid. A peak has a width of about 1 divided by the range of the data, and a coarse grid can miss it.
- The largest of many noise values is above $1/\sqrt{n}$. Take only clear peaks seriously.
- A partly rounded sample has a lower peak: about the share of the rounded values.

## Tutorials

This tutorial compares the methods in practice, with a simple and an advanced notebook:

- [Choosing how to compare two samples](../../tutorials/tutorial-11-comparing-distributions.md):
  how to find rounded values before you compare samples, in the advanced
  notebook.

## References and Further Reading

Feuerverger and Mureika define the function and study its convergence and its noise.

```{footbibliography}
```
