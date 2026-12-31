# Gauss–Hermite series

## Overview

The Gauss–Hermite series estimates a density from data. It describes the curve as a sum of a few
fixed waves, the *Hermite functions*. The first one is a bell curve, and each further one adds finer
detail. The data decide how much of each wave is used.

The input is a sample of real numbers, the points at which the density is needed, and the *degree*,
the number of the last wave. The result is the estimated density at these points. The whole curve is
described by the mean, the standard deviation, and one coefficient for each wave.

Unlike the [Edgeworth](edgeworth_expansion.md) and the [Gram–Charlier
expansion](gram_charlier_expansion.md), the series does not use cumulants. It can describe
distributions that are far from normal, for example with two peaks. In exchange, it gives no
estimate of its error, its integral is usually not exactly 1, and it can be negative.

You need the mean and the standard deviation; see [z-scores](../statistics/zscore.md).

In Axilentra, the method identifier is `probability.gauss_hermite_series` and the source catalog
entry is [E0373](../../IMPLEMENTATION_PROGRESS.md#e0373).

## Axilentra usage

```python
from axilentra.probability import gauss_hermite_series

density = gauss_hermite_series([4, 4, 6, 6], points=[5, 6], degree=2)
assert density.round(4).tolist() == [0.1711, 0.3113]
```

The full signature is `gauss_hermite_series(values, points, degree, *, backend=None)`. The data come
first, then the points, as in [kernel_density](../statistics/kernel_density.md). See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_N$ | Sample | Finite real numbers, shape $(N,)$, at least two different values | Required |
| `points` | $x$ | Points at which the density is computed | Finite real numbers, shape $(m,)$, in the unit of the data | Required |
| `degree` | $D$ | Largest degree of the Hermite functions | Integer, $D \ge 0$ | Required; the series has $D + 1$ terms. A higher degree shows more detail, and more noise |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $h(x)$ | Estimated density | `float64` array of shape $(m,)$; the inverse of the unit of the data | Not applicable |

## Mathematical formulation

Let $\bar{x}$ be the mean of the data and $\sigma$ their standard deviation with the divisor $N$.
Standardize the data and the points:

$$
z_i = \frac{x_i - \bar{x}}{\sigma} , \qquad z = \frac{x - \bar{x}}{\sigma} .
$$

The *Hermite functions* are

$$
\varphi_n(z) = \frac{H_n(z)\, e^{-z^2/2}}{\sqrt{2^n\, n!\, \sqrt{\pi}}} ,
$$ (gauss-hermite-functions)

with the Hermite polynomials $H_0 = 1$, $H_1 = 2z$, and $H_{n+1} = 2z H_n - 2n H_{n-1}$. For
example, $H_2 = 4z^2 - 2$. The series is

$$
c_n = \frac{1}{N} \sum_{i=1}^{N} \varphi_n(z_i) , \qquad
h(x) = \frac{1}{\sigma} \sum_{n=0}^{D} c_n\, \varphi_n(z) .
$$ (gauss-hermite-definition)

Each coefficient is the average of a Hermite function over the data. This is the estimator described
by Stephanou and Varughese, also with the standardized data and the division by $\sigma$
{footcite:p}`stephanou-2024`.

For a known density $p$ of the standardized quantity, the average becomes an integral,
$c_n = \int \varphi_n p\, dz$. Blinnikov and Moessner define the Gauss–Hermite expansion in this
way, with another normalization of the coefficients {footcite:p}`blinnikov-1998`.

**Two kinds of Hermite polynomials.** The $H_n$ here belong to the weight $e^{-z^2}$. The Edgeworth
and Gram–Charlier expansions use $He_n$, which belong to the weight $e^{-z^2/2}$. They are related
by $H_n(z) = 2^{n/2} He_n(\sqrt{2}\, z)$. Do not mix formulas from both groups. The
[polynomial chaos basis](polynomial_chaos_basis.md) uses the second kind, too.

## Theory and mathematical reasoning

### Why averages give the coefficients

The Hermite functions are *orthonormal*:

$$
\int_{-\infty}^{\infty} \varphi_n(z)\, \varphi_j(z)\, dz = \begin{cases} 1 & \text{for } n = j , \\ 0 & \text{otherwise.} \end{cases}
$$ (gauss-hermite-orthonormal)

They behave like perpendicular directions with the length 1. If $p = \sum_n c_n \varphi_n$, multiply
by $\varphi_j$ and integrate: all terms but one vanish, and $c_j = \int \varphi_j\, p\, dz$. This
integral is the average of $\varphi_j(z)$ over the distribution, and an average over a distribution
can be estimated by the average over a sample.

### The best sum of its length

Take any coefficients $a_0, \dots, a_D$. By {eq}`gauss-hermite-orthonormal`, the squared distance to
the density is

$$
\int \Bigl( \sum_{n=0}^{D} a_n \varphi_n - p \Bigr)^2 dz
= \int p^2\, dz - \sum_{n=0}^{D} c_n^2 + \sum_{n=0}^{D} (a_n - c_n)^2 .
$$

It is smallest for $a_n = c_n$. So no other sum of the same waves is closer to $p$ in this sense.
The equation also shows that each further exact coefficient reduces the distance by $c_n^2$.

### Why distant values matter less than in the Gram–Charlier expansion

The coefficients of the Gram–Charlier expansion are averages of polynomials, which grow without
limit. The Hermite functions contain the factor $e^{-z^2/2}$ and are bounded. Blinnikov and Moessner
state that the series therefore converges for a much wider class of densities, and give the
conditions in the equations (23) and (24) {footcite:p}`blinnikov-1998`.

This does **not** make the function robust. The influence of a single value on the *coefficients* is
limited, but the mean and the standard deviation come from the same data and are not robust. A very
distant value makes $\sigma$ large. All other values then move together near $z = 0$, where a few
waves cannot separate them. The advanced example shows the effect.

### Integral and moments

The integral of the series is usually not 1. The waves with an odd degree have the integral 0, but
those with an even degree do not:

$$
\int_{-\infty}^{\infty} \varphi_n(z)\, dz = \frac{\sqrt{2\pi}\; n!}{(n/2)!\, \sqrt{2^n\, n!\, \sqrt{\pi}}} \qquad \text{for even } n .
$$ (gauss-hermite-area)

For example, the values in the simple example below give the integral 0.858 for the degree 0 and 1.287
for the degree 2. The mean and the variance of the curve also differ from those of the data. The
relation between coefficients and moments, which the other two expansions have, is lost.

### Degree: detail against noise

Two errors work against each other. If the degree is too small, details are missing, however many
data there are. If it is too large, the additional coefficients contain mostly noise of the sample.
The right plot of the figure below shows both. More data allow a higher degree.

The method itself does not say where to stop: it has no estimate of its error
{footcite:p}`blinnikov-1998`. The advanced example uses data that were left out of the calculation
to choose the degree.

### Standardized data

Standardizing is not required by the theory, but the center and the width of the waves should match
the data. Stephanou and Varughese note that the coefficients are biased if the mean and the standard
deviation are estimated from the same data, and that the results in their studies were nevertheless
usually better {footcite:p}`stephanou-2024`.

If all data are multiplied by $a$ and shifted, the $z_i$ keep their values, or change their sign for
a negative $a$. The density is then divided by $|a|$, and its shape does not depend on the unit.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $N$ values, $m$ points, and the degree $D$ | $O((N + m)(D + 1))$ |
| Auxiliary memory | $O(N + m)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes, all values and points at once |

- **Calculation:** the function computes each wave from the two before it,
  $\varphi_n = \sqrt{2/n}\; z\, \varphi_{n-1} - \sqrt{(n-1)/n}\; \varphi_{n-2}$. It keeps the factor
  $e^{-z^2/2}$ separate, so high degrees do not lose the outer parts of the waves.
- **No estimate of the error:** neither the function nor the coefficients show how far the curve is
  from the true density.
- **Negative values:** they are possible for every degree above 0. The function does not replace
  them with 0.
- **Integral:** calculate it on a grid if you need probabilities. A value far from 1 is a warning,
  but a value near 1 does not prove that the curve is right.
- **Distant values:** a wrong entry far away spoils the result, also at all other points.
- **Few different values:** for rounded data or counts, a high degree draws narrow peaks at the
  values and negative dips between them. For nine zeros and a single 1, the degree 40 gives $8.7$ at
  0, and values down to $-1.9$ elsewhere.
- **Divisor:** the standard deviation has the divisor $N$, as in [zscore](../statistics/zscore.md)
  and [cumulant](../statistics/cumulant.md). [kernel_density](../statistics/kernel_density.md) uses
  $N - 1$.
- **Degenerate data:** if all values are equal, or if there is only one value, the function raises
  `ValueError`.
- **Missing values and infinities:** they raise `ValueError`, in the values and in the points.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Arguments in the wrong order.* The data come first, then the points. With the data 4, 4, 6, 6 and
  the points 5, 6 swapped, the function returns four numbers instead of two, without an error. The
  [Edgeworth](edgeworth_expansion.md) and the [Gram–Charlier expansion](gram_charlier_expansion.md)
  have another order: the points first, then the cumulants. To be safe, write the names:
  `values=..., points=...`.
- *Expecting the integral 1.* Dividing the curve by its integral is possible, but is not part of the
  method, and does not remove negative values.
- *A high degree to be safe.* It shows the noise of the sample.
- *Passing cumulants.* The first argument is the sample itself.
- *Comparing coefficients with other programs.* Other sources use other normalizations, and may use
  another center and width than the mean and the standard deviation.

## When, where, and why to use the method

Use the Gauss–Hermite series when:

- you have a sample with a smooth density that is not close to normal;
- you want to describe a curve by a few numbers. Blinnikov and Moessner name the lines in the
  spectra of galaxies as an application {footcite:p}`blinnikov-1998`;
- there are many values and many points. The time grows with $N + m$ and not with $N \cdot m$, as
  for kernel density estimation.

Avoid it, or take care, when:

- the density must not be negative, or must have the integral 1. Use [kernel density
  estimation](../statistics/kernel_density.md);
- you have cumulants and no data. Use the [Edgeworth expansion](edgeworth_expansion.md);
- the data contain wrong values far away. Remove them first, for example with the [median absolute
  deviation](../statistics/median_absolute_deviation.md);
- the density has jumps or a hard limit, such as 0 for waiting times. The smooth waves cannot follow
  it.

## Illustrations of the theory

```{figure} assets/gauss_hermite_series_definition.svg
:alt: Two plots. Left, the Hermite functions of the degrees 0 to 3: a bell curve, and waves with one, two and three crossings of the axis. Right, the mean error against the degree for samples of three sizes. For 100 values, it is lowest at the degree 4 and then grows. For 1000 values, it is lowest near 10. For 100 thousand values, it falls up to about 20 and then stays the same.

Left: the first four waves. Right: the mean largest error of the estimated density, multiplied by $\sigma$, for simulated samples of the sum of four
exponential waiting times.
```

On the left, a wave of the degree $n$ crosses the axis $n$ times, so higher degrees can describe
finer detail. On the right, the lowest point of each line is the best degree. It moves to the right
for larger samples. Each point is the mean of 50 samples, or 5 for the largest size.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/density_expansions.py).

## Worked practical example

### Problem statement

Packing a parcel took 4, 4, 6, and 6 minutes. Is a packing time of 5 minutes, the average, as likely
as one of 6 minutes? Compare a series of the degree 0 with one of the degree 2. The data are
constructed for this example.

### Mathematical setup

The mean is $\bar{x} = 5$ and the standard deviation $\sigma = 1$, so the standardized values are
$-1, -1, 1, 1$. The points 5 and 6 become $z = 0$ and $z = 1$. By {eq}`gauss-hermite-functions`, the
first waves are

$$
\varphi_0(z) = \pi^{-1/4} e^{-z^2/2} , \qquad
\varphi_1(z) = \sqrt{2}\, z\, \varphi_0(z) , \qquad
\varphi_2(z) = \frac{2z^2 - 1}{\sqrt{2}}\, \varphi_0(z) .
$$

### Step-by-step mathematical solution

*Values of the waves.*

| $z$ | $\varphi_0$ | $\varphi_1$ | $\varphi_2$ |
| --- | --- | --- | --- |
| $-1$ | 0.45558 | $-0.64429$ | 0.32214 |
| 0 | 0.75113 | 0 | $-0.53113$ |
| 1 | 0.45558 | 0.64429 | 0.32214 |

*Coefficients.* They are the averages over the data $-1, -1, 1, 1$: $c_0 = 0.45558$, $c_1 = 0$
because of the symmetry, and $c_2 = 0.32214$.

*Degree 0.* Only the first wave is used, a bell curve:

$$
h(5) = 0.45558 \cdot 0.75113 = 0.3422 , \qquad h(6) = 0.45558^2 = 0.2076 .
$$

*Degree 2.* Add the third wave:

$$
h(5) = 0.3422 - 0.32214 \cdot 0.53113 = 0.1711 , \qquad h(6) = 0.2076 + 0.32214^2 = 0.3113 .
$$

*Integral.* By {eq}`gauss-hermite-area`, the areas of the waves are 1.8828, 0, and 1.3313. The
degree 0 gives $0.45558 \cdot 1.8828 = 0.858$, and the degree 2 gives
$0.858 + 0.32214 \cdot 1.3313 = 1.287$.

With the degree 0, the average time looks most likely, although nobody needed 5 minutes. With the
degree 2, the density at 6 minutes is almost twice that at 5. The integral of 1.287 shows that the
heights should not be read as exact probabilities. Four values are few, and the curve is only a
rough picture.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.probability import gauss_hermite_series

minutes = [4, 4, 6, 6]
grid = np.linspace(-5, 15, 2001)  # steps of 0.01 minutes
for degree in (0, 2):
    density = gauss_hermite_series(minutes, [5, 6], degree)
    area = gauss_hermite_series(minutes, grid, degree).sum() * 0.01
    print(f"degree {degree}: at 5 and 6 minutes {density.round(4)}, integral {area:.3f}")

# Compare with the solution above, written with exact numbers.
by_hand = [1 / (2 * math.sqrt(math.pi * math.e)), 3 / (2 * math.e * math.sqrt(math.pi))]
np.testing.assert_allclose(density, by_hand, rtol=1e-13)
```

### Results and example visualizations

The program prints:

```text
degree 0: at 5 and 6 minutes [0.3422 0.2076], integral 0.858
degree 2: at 5 and 6 minutes [0.1711 0.3113], integral 1.287
```

The numbers agree with the solution above.

```{figure} assets/gauss_hermite_series_example.svg
:alt: Density of the packing time from 1 to 9 minutes. The series of the degree 0 is one bell with its peak at 5 minutes. The series of the degree 2 has two peaks near 3.8 and 6.2 minutes and a dip at 5. Two marks on the axis at 4 and two at 6 show the data.

Both series. The marks on the axis show the four parcels, and the dots the calculated points.
```

**How to read the figure.** The marks on the axis are the data, two parcels at each time. The dashed
curve uses one wave and has to put its peak in the middle. The solid curve can bend twice more and
shows two groups. The peaks do not lie exactly at 4 and 6 minutes, because two waves are not enough
for this.

## Advanced example: how many waves for two groups?

### Problem statement

A geyser was watched for 400 eruptions. The time until the next eruption is short after a small
eruption and long after a big one. The park wants to show visitors the density of the waiting time. *How
many groups are there, where are they, and which degree describes them without inventing details?*

In the simple example, the degree was given. Here, it must be chosen, and the method gives no hint
about the error. There is also a second trap: one entry of the list was typed without the decimal
point, 800 instead of 80.0 minutes.

The data are simulated, so the answer is known: 35% of the times have the mean 55 minutes, the
others 80, both with a standard deviation of 6 minutes.

### Mathematical setup

The squared distance between the series $h$ and the unknown density $p$ is

$$
\int (h - p)^2 dx = \int h^2 dx - 2 \int h\, p\, dx + \int p^2 dx .
$$

The last term does not depend on the degree. The second one contains the average of $h$ over the
distribution, which can be estimated from data that were *not* used for $h$. So the score

$$
S(D) = \int h^2 dx - 2 \cdot \text{average of } h \text{ at the left-out values}
$$ (gauss-hermite-score)

is an estimate of the squared distance, up to a constant. The lower, the better. Split the data into
five parts, leave out each part once, and average the five scores.

### Step-by-step mathematical solution

*A small instance.* Take the four parcels of the simple example, leave out one 4 and one 6, and
calculate the series from the other two values. The mean and the standard deviation do not change,
so the coefficients are the same as before. By {eq}`gauss-hermite-orthonormal`, the integral of
$h^2$ is the sum of the squared coefficients, divided by $\sigma = 1$:

$$
\begin{aligned}
S(0) &= 0.2076 - 2 \cdot 0.2076 = -0.2076 , \\
S(2) &= 0.3113 - 2 \cdot 0.3113 = -0.3113 .
\end{aligned}
$$

The degree 2 has the lower score and is preferred. In this instance, the left-out values equal the
used ones, so more waves always win. With real data, they differ, and the noise in the coefficients
raises the score of high degrees.

*The wrong entry.* With 399 times around 71 minutes and one of 800, the mean changes by only 1.8
minutes. The standard deviation, however, grows from about 13 to
$\sqrt{13^2 + 729^2/400} \approx 39$. The distance between the groups is then only $25/39 = 0.6$
instead of 1.9 standard deviations. Few waves cannot resolve this.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import gauss_hermite_series

generator = np.random.default_rng(3)
short = generator.random(400) < 0.35
minutes = np.where(short, generator.normal(55, 6, 400), generator.normal(80, 6, 400))

step = 0.1
grid = np.arange(0, 150, step)
part = np.arange(400) % 5


def score(used, left_out, degree):
    """Estimate the squared distance to the true density, up to a constant."""
    integral = (gauss_hermite_series(used, grid, degree) ** 2).sum() * step
    return integral - 2 * gauss_hermite_series(used, left_out, degree).mean()


# The small instance: compare with the calculation by hand.
small = [score([4, 6], [4, 6], degree) for degree in (0, 2)]
print("small instance:", np.round(small, 4).tolist())
np.testing.assert_allclose(small, [-0.2076, -0.3113], atol=1e-4)


def bell(center):
    return np.exp(-(((grid - center) / 6) ** 2) / 2) / (6 * np.sqrt(2 * np.pi))


exact = 0.35 * bell(55) + 0.65 * bell(80)
degrees = range(41)
scores = [
    np.mean([score(minutes[part != n], minutes[part == n], degree) for n in range(5)])
    for degree in degrees
]
best = int(np.argmin(scores))
print("degree with the lowest score:", best)

print("degree  largest error  integral  smallest value  at 67 minutes")
curves = {degree: gauss_hermite_series(minutes, grid, degree) for degree in (2, 4, best, 40)}
for degree, curve in curves.items():
    print(
        f"{degree:6}  {np.abs(curve - exact).max():13.4f}  {curve.sum() * step:8.3f}  "
        f"{curve.min():14.4f}  {curve[670]:13.4f}"
    )
print(f"exact{exact[670]:49.4f}")

wrong = minutes.copy()
wrong[np.argmin(np.abs(minutes - 80))] = 800  # one entry without its decimal point
spoiled = gauss_hermite_series(wrong, grid, best)
print(f"standard deviation {minutes.std():.1f}, with the wrong entry {wrong.std():.1f}")
print(f"largest error with the wrong entry {np.abs(spoiled - exact).max():.4f}")
```

### Results and example visualizations

The program prints:

```text
small instance: [-0.2076, -0.3113]
degree with the lowest score: 10
degree  largest error  integral  smallest value  at 67 minutes
     2         0.0152     1.081          0.0000         0.0213
     4         0.0093     0.950         -0.0069         0.0139
    10         0.0033     1.004         -0.0009         0.0072
    40         0.0061     1.000         -0.0013         0.0040
exact                                           0.0073
standard deviation 13.0, with the wrong entry 38.6
largest error with the wrong entry 0.0183
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/density_expansions.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/gauss_hermite_series_data.svg
:alt: Histogram of the 400 waiting times in intervals of 3 minutes. One group lies around 55 minutes, and a larger one around 80 minutes, with few values near 67.

The 400 waiting times, without the wrong entry. The marks below the axis show the single times.
```

**How to read the figure.** The height of a bar shows how many waiting times lie in its interval.
There are two groups, the right one larger. The heights also jump irregularly between neighboring
bars. This is chance, and a good curve should not follow it.

#### The choice of the degree

```{figure} assets/gauss_hermite_series_advanced.svg
:alt: Two plots. Left, the score against the degrees 0 to 40. It falls steeply up to the degree 6, is lowest at 10, and rises slowly beyond. Right, the densities. The exact one has peaks at 55 and 80 minutes. The degree 10 follows it closely. The degree 4 is too low at the peaks, too high between them, and negative beyond 100 minutes. The degree 40 adds small bends.

Left: the score of each degree. Right: series of several degrees and the exact density.
```

**How to read the figure.** On the left, look for the lowest point. The score falls steeply at
first, and rises slowly after the degree 10. On the right, compare each curve with the thick gray
one, the exact density.

**What this means for the geyser.**

- There are two groups, near 55 and 80 minutes, and few waiting times near 67. The curve of the
  degree 10 shows both and is close to the exact density. Its integral is 1.004, and it falls only
  slightly below 0.
- The degree 4 also shows two groups, but it fills the gap between them and falls clearly below 0
  beyond 100 minutes.
- The degree 40 has the integral 1.000 and still a larger error than the degree 10: the bends at 60
  and 75 minutes come from chance. A good integral does not prove a good curve.
- The score is almost flat from about 8 on, so the choice is not sharp. For eight simulated samples,
  with the seeds 0 to 7, the degree with the lowest score was between 7 and 26, and the largest
  error between 0.002 and 0.013.
- One wrong entry in 400 makes the largest error more than five times as large. This is worse than
  the degree 2 without the wrong entry.

**Before you use this with your own data:**

- Look at a histogram first, and remove wrong entries. Compare the standard deviation with the
  median absolute deviation: a large difference points to distant values.
- Choose the degree with left-out data, and prefer a small degree if the scores are almost equal.
- Calculate the integral and the smallest value on a grid that covers the whole curve.
- Do not take the height of a small bump as evidence for another group. Try neighboring degrees and
  see whether it stays.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Sums of waiting times](../../tutorials/tutorial-16-sums-of-waiting-times.md): the density of
  measured times, compared with the expansions from cumulants.

## References and Further Reading

Blinnikov and Moessner define the expansion in the equations (21) and (22), state when it converges,
and point out that it has no measure of its own accuracy. Stephanou and Varughese give the estimator
from data and the remarks about standardizing. The remaining steps are derived on this page.

```{footbibliography}
```
