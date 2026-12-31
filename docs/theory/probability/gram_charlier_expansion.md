# Gram–Charlier expansion

## Overview

The Gram–Charlier expansion turns a few numbers about a distribution into a curve. You know the
mean, the variance, the skewness, and the kurtosis, for example from a report, and want to draw the
density. The expansion starts with the normal density, which needs the mean and the variance, and
adds one correction for each further number.

The input is a list of [cumulants](../statistics/cumulant.md), starting with the mean and the
variance, and the points at which the density is needed. The result is an approximation of the
density at these points. This page describes the expansion of *type A*, which is the usual one.

You need the page on [cumulants](../statistics/cumulant.md). If you know moments instead, convert
them with [moment_cumulant_conversion](../statistics/moment_cumulant_conversion.md).

A truncated expansion can be negative, and it is suitable only for distributions close to the normal
distribution, that is, with small normalized cumulants. Far from it, more terms can make the result
worse.

In Axilentra, the method identifier is `probability.gram_charlier_expansion` and the source catalog
entry is [E0372](../../IMPLEMENTATION_PROGRESS.md#e0372).

## Axilentra usage

```python
from axilentra.probability import gram_charlier_expansion

density = gram_charlier_expansion([4, 6], [4, 4, 8, 24])
assert density.round(4).tolist() == [0.2369, 0.0655]
```

The points come first, then the cumulants: the mean 4, the **variance** 4 (not the standard
deviation), and the cumulants of the orders 3 and 4. The full signature is
`gram_charlier_expansion(points, cumulants, *, backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `points` | $x$ | Points at which the density is computed | Finite real numbers, shape $(m,)$, in the unit of the data | Required |
| `cumulants` | $\kappa_1, \dots, \kappa_K$ | Cumulants without gaps, starting with order 1 | $2 \le K \le 90$ finite real numbers with $\kappa_2 > 0$; order $n$ has the unit of the data to the power $n$ | Required; their number $K$ is the highest degree of the polynomials |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $g_K(x)$ | Approximate density | `float64` array of shape $(m,)$; the inverse of the unit of the data | Not applicable |

## Mathematical formulation

Let $\sigma = \sqrt{\kappa_2}$ be the standard deviation. Three quantities without units describe
the problem:

$$
z = \frac{x - \kappa_1}{\sigma} , \qquad
\lambda_n = \frac{\kappa_n}{\sigma^n} , \qquad
\varphi(z) = \frac{1}{\sqrt{2\pi}} e^{-z^2/2} .
$$ (gram-charlier-notation)

They are the distance from the mean in standard deviations, the normalized cumulants, and the
standard normal density. $\lambda_3$ is the skewness and $\lambda_4$ the excess kurtosis.

The corrections consist of *Hermite polynomials* $He_n(z)$, with $He_0 = 1$, $He_1 = z$, and
$He_{n+1} = z\,He_n - n\,He_{n-1}$. The first ones needed here are

$$
He_2 = z^2 - 1, \qquad He_3 = z^3 - 3z, \qquad He_4 = z^4 - 6z^2 + 3 .
$$

The Gram–Charlier expansion with $K$ cumulants is {footcite:p}`blinnikov-1998`

$$
g_K(x) = \frac{\varphi(z)}{\sigma} \sum_{n=0}^{K} b_n He_n(z) , \qquad
b_n = \frac{1}{n!} \operatorname{E}[He_n(z)] .
$$ (gram-charlier-definition)

Each coefficient $b_n$ is an average of a polynomial over the distribution. It follows from the
cumulants: $b_0 = 1$, $b_1 = b_2 = 0$, and

| $n$ | $n!\, b_n$ |
| --- | --- |
| 3, 4, 5 | $\lambda_3$, $\lambda_4$, $\lambda_5$ |
| 6 | $\lambda_6 + 10 \lambda_3^2$ |
| 7 | $\lambda_7 + 35 \lambda_3 \lambda_4$ |
| 8 | $\lambda_8 + 56 \lambda_3 \lambda_5 + 35 \lambda_4^2$ |

For four cumulants, the expansion is short:

$$
g_4(x) = \frac{\varphi(z)}{\sigma} \left[ 1 + \frac{\lambda_3}{6} He_3(z) + \frac{\lambda_4}{24} He_4(z) \right] .
$$ (gram-charlier-four)

## Theory and mathematical reasoning

### A sum of independent directions

The Hermite polynomials are *orthogonal* with respect to the normal density:

$$
\int_{-\infty}^{\infty} He_n(z)\, He_j(z)\, \varphi(z)\, dz = \begin{cases} n! & \text{for } n = j , \\ 0 & \text{otherwise.} \end{cases}
$$ (gram-charlier-orthogonal)

This works like perpendicular directions in space: the share of each direction can be found
separately. Suppose that a density has the form $p(z) = \varphi(z) \sum_n b_n He_n(z)$. Multiply by
$He_j$ and integrate. All terms but one vanish, and $\operatorname{E}[He_j(z)] = j!\, b_j$ remains.
This is the formula for $b_n$ in {eq}`gram-charlier-definition`.

### From cumulants to coefficients

The Hermite polynomials have the generating function $e^{tz - t^2/2} = \sum_n He_n(z)\, t^n / n!$.
Take the average over the distribution. The logarithm of the average of $e^{tz}$ has the cumulants
as coefficients, and the variance 1 cancels with $-t^2/2$:

$$
\sum_{n=0}^{\infty} b_n t^n = \exp\left( \sum_{j=3}^{\infty} \frac{\lambda_j}{j!} t^j \right) .
$$ (gram-charlier-generating)

The derivative with respect to $t$ gives a short recursion, which the function uses:

$$
b_0 = 1 , \qquad n\, b_n = \sum_{j=3}^{n} j\, \frac{\lambda_j}{j!}\, b_{n-j} .
$$ (gram-charlier-recursion)

### The integral and the cumulants of the result

By {eq}`gram-charlier-orthogonal` with $He_0 = 1$, every correction has the integral 0. So the
integral of $g_K$ is exactly 1. The averages of $He_1, \dots, He_K$ over $g_K$ are those of the
original distribution, so the first $K$ moments and cumulants of $g_K$ are exactly the given ones.
Many different curves have this property, and it does not make $g_K$ accurate.

### Difference from the Edgeworth expansion

The [Edgeworth expansion](edgeworth_expansion.md) uses the same corrections in another order. It
sorts them by their size for sums of independent quantities, and the Gram–Charlier expansion sorts
them by the degree of the polynomial. Both agree for $K \le 3$. For $K = 4$, the Edgeworth expansion
also contains $\frac{\lambda_3^2}{72} He_6$, which is as important as the term with $\lambda_4$ in
such sums. The Gram–Charlier expansion gets this term only at $K = 6$.

The names are sometimes confused. Blinnikov and Moessner point to a paper in which the Gram–Charlier
series is wrongly called the Edgeworth expansion {footcite:p}`blinnikov-1998`. If you compare
results with another source, check whether the term $\lambda_3^2 He_6 / 72$ is there.

The table shows the consequence for the sum of $q$ waiting times, each exponentially distributed
with the mean 1. It gives the largest error of the Gram–Charlier density, multiplied by $\sigma$.
For comparison, the peak of the normal density is 0.4.

| $K$ | $q = 4$ | $q = 16$ | $q = 100$ |
| --- | --- | --- | --- |
| 2 (normal density) | 0.13 | 0.053 | 0.019 |
| 3 | 0.060 | 0.0090 | 0.0011 |
| 4 | 0.083 | 0.021 | 0.0033 |
| 6 | 0.086 | 0.0089 | 0.00052 |
| 8 | 0.32 | 0.019 | 0.00081 |
| 19 | 1000 | 0.38 | 0.000069 |

The fourth cumulant makes the result worse than three cumulants, for all three values of $q$. For
these sums, the Edgeworth expansion is the better choice. This is not a general rule: for the sum of
four quantities that are equally likely in an interval, the Gram–Charlier expansion becomes more
accurate if enough terms are used. The second figure below shows both cases.

### Assumptions

The method needs two things:

- **A density.** The formula describes a smooth curve. The sum of the numbers on several dice has
  only whole values and no density, however many dice there are.
- **Cumulants up to the order $K$.** They do not exist for every distribution. If a density falls
  like $1/x^4$ for large $x$, the average of $|x|^3$ is infinite. A sample always gives finite
  numbers, but they do not settle down when the sample grows.

Independent parts are not required. The parts matter only if you calculate the cumulants of a sum by
adding those of the parts.

### More terms do not always help

The series {eq}`gram-charlier-definition` with infinitely many terms converges only if the density
falls faster than $e^{-z^2/4}$ for large $|z|$ {footcite:p}`blinnikov-1998`. Every distribution with
an exponential tail violates this condition, and also many other distributions from practice. The
partial sums can then grow without limit, as in the column for $q = 4$.

### When the curve is a density

A density must not be negative. For $K = 4$, the bracket of {eq}`gram-charlier-four` must be at
least 0 for all $z$. Write $s$ for the skewness and $k$ for the excess kurtosis. On the border of
the allowed region, the bracket just touches 0, so it and its derivative are 0 at the same $z$.
These are two linear equations for $s$ and $k$. Their solution is {footcite:p}`jondeau-1999`

$$
s(z) = \frac{-24\, He_3(z)}{d(z)} , \qquad k(z) = \frac{72\, He_2(z)}{d(z)} , \qquad
d(z) = z^6 - 3z^4 + 9z^2 + 9 .
$$ (gram-charlier-border)

The values $|z| \ge \sqrt{3}$ give the border. Some points of the region:

| Skewness $\lvert s \rvert$ | Allowed excess kurtosis $k$ |
| --- | --- |
| 0 | 0 to 4 |
| 0.2 | 0.13 to 3.98 |
| 0.5 | 0.51 to 3.85 |
| 0.8 | 1.13 to 3.52 |
| 1.0 | 1.87 to 2.98 |

The limits follow from {eq}`gram-charlier-border` and are rounded to two digits. The largest
possible skewness is $\sqrt{6}/\sqrt{3 + \sqrt{6}} = 1.049$, for $k = \sqrt{6} = 2.449$. The excess
kurtosis is never negative in this region: a distribution with light tails, $k < 0$, always gives a
curve with negative values. The region holds only for four cumulants and only for this expansion.
That of the Edgeworth expansion has another shape.

A curve inside the region is a density. It does not have to be close to the right one.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $K$ cumulants and $m$ points | $O(K^2 + mK)$ |
| Auxiliary memory | $O(K + m)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes, all points at once |

- **Negative values:** if the highest degree with a coefficient other than 0 is odd, the result is
  always negative far out on one side. If it is even with a negative coefficient, it is negative on
  both sides. The function returns these values and does not replace them with 0, because this would
  change the integral and the cumulants.
- **Rounding errors:** with many cumulants, large terms of opposite signs nearly cancel. The
  function estimates the resulting error from the cumulants. It raises `ValueError` if the estimate
  exceeds 0.0001 of the peak $1/(\sigma\sqrt{2\pi})$ of the normal density. Give fewer cumulants
  then.
- **What the estimate rests on:** it uses the inequality $|He_n(z)|\, e^{-z^2/4} \le \sqrt{n!}$,
  which follows from a formula of the Digital Library of Mathematical Functions
  {footcite:p}`dlmf-hermite-bound`, and a factor chosen by trials. It is an estimate, not a proof.
  The estimate covers only rounding, not the difference between the expansion and the true density.
- **At most 90 cumulants:** more raise `ValueError`. Such high orders have no practical use, and a
  long list is usually a sign that data were passed instead of cumulants.
- **Cumulants from data:** high orders are very uncertain. For normal data with a known mean and
  variance, the average of $He_n(z)$ over $N$ values has the standard deviation $\sqrt{n!/N}$. For
  $N = 1000$, this is 0.08 for $n = 3$ and 0.15 for $n = 4$, but 0.85 for $n = 6$ and 6.3 for
  $n = 8$. From data, 4 to 6 cumulants are usually enough.
- **Outliers:** a value enters the cumulant of order $n$ with the power $n$. A single wrong value
  can determine the whole curve.
- **Very small or large units:** $\kappa_n$ changes with the power $n$ of the unit, so it can become
  0 or infinite before the function sees it. Rescale the data. Or pass the cumulants
  $0, 1, \lambda_3, \lambda_4, \dots$ and the points $z$, and divide the result by $\sigma$.
- **Missing values and infinities:** they raise `ValueError`, in the points and in the cumulants.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Data and arguments in the wrong order.* The points come first and the cumulants second.
  `gram_charlier_expansion([4, 4, 8, 24], [4, 6])` takes 4 and 6 for the mean and the variance and
  returns four densities, without an error. The [Gauss–Hermite series](gauss_hermite_series.md) has
  another order: the data first, then the points. To be safe, write the names:
  `points=..., cumulants=...`.
- *Raw data instead of cumulants.* The second argument is a short list of cumulants, not a sample.
- *Moments instead of cumulants.* For the moments 4, 20, 120, 840 of the example above, the correct
  cumulants are 4, 4, 8, 24. With the moments, the function returns 0.1126 at the point 4 instead of 0.2369,
  without an error.
- *The standard deviation in the second place.* It must be the variance.
- *Normalized cumulants together with the variance.* Pass either
  $\kappa_1, \kappa_2, \kappa_3, \dots$ or $0, 1, \lambda_3, \dots$, but do not mix them. Reports
  usually contain $\lambda_3$ and $\lambda_4$.
- *The kurtosis of the normal distribution.* Some programs report 3 for it. The expansion needs the
  excess kurtosis, which is 0.

## When, where, and why to use the method

Use the Gram–Charlier expansion when:

- you know only the skewness and the excess kurtosis, and both lie in the allowed region above;
- you want the skewness and the kurtosis to appear directly as parameters of a density. Jondeau and
  Rockinger name this as a reason for its use in finance {footcite:p}`jondeau-1999`;
- you have to reproduce results that were calculated with it.

Avoid it when:

- the quantity is a sum of independent parts. The [Edgeworth expansion](edgeworth_expansion.md) is
  usually more accurate for the same cumulants;
- you have the data. [Kernel density estimation](../statistics/kernel_density.md) is never negative,
  and the [Gauss–Hermite series](gauss_hermite_series.md) is less sensitive to the tails;
- the distribution has several peaks, light tails, or a skewness above 1;
- the result must never be negative, for example inside a logarithm.

**How many cumulants?** Usually four. Check the region, or calculate the curve on a fine grid and
look for negative values. Do not add cumulants to repair a bad curve: the advanced example shows
what happens.

## Illustrations of the theory

```{figure} assets/gram_charlier_expansion_definition.svg
:alt: A region in the plane of the skewness, from minus 1.3 to 1.3, and the excess kurtosis, from minus 1 to 5. It has the shape of an egg that stands on its tip at the origin, reaches up to 4, and is widest, 1.05 to both sides, at 2.45. A dashed parabola for sums of waiting times passes below the region and does not enter it.

The skewness and the excess kurtosis for which the expansion with four cumulants is never negative. The dashed line shows
the sums of any number of exponential waiting times.
```

Every distribution is a point in this plane, and the normal distribution is the point 0, 0. It lies
at the tip of the region, not in its center: distributions very close to the normal one can be
outside. The dashed line, $k = 1.5\, s^2$, always stays below the region. So the expansion with four
cumulants has negative values for every sum of exponential waiting times, although they become tiny
for many parts.

```{figure} assets/gram_charlier_expansion_terms.svg
:alt: Two plots of the error against the number of cumulants on logarithmic scales. Left, for 16 waiting times, the Edgeworth error falls steadily to 0.00001. After the first step, the Gram–Charlier error stays between 0.009 and 0.022 up to 10 cumulants and then rises to 0.6. Right, for four equally likely quantities, both fall at first. The Edgeworth error stays near 0.001. The Gram–Charlier error goes up and down around it and falls clearly below it at 26 cumulants.

The largest error of both expansions, multiplied by $\sigma$. Left: the sum of 16 exponential waiting times. Right: the sum of four
quantities that are equally likely between 0 and 1.
```

The lower a curve, the better. On the left, the Edgeworth expansion wins clearly. On the right, the
density is 0 outside an interval, so it meets the condition above. The Gram–Charlier error goes up
and down for a long time, and it is clearly the smaller one only at 26 cumulants, the last point of
the plot. Such high orders can be known only from theory, not from data.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/density_expansions.py).

## Worked practical example

### Problem statement

A report says that the time for a repair has the mean 4 hours, the variance 4, the skewness 1, and
the excess kurtosis 1.5. The measured times are not available. What density follows for 4 and 6
hours, and what for the impossible time of $-2$ hours?

The numbers are constructed. They are those of the sum of four independent, exponentially
distributed times with the mean 1, so the exact density $x^3 e^{-x}/6$ is known.

### Mathematical setup

Reports contain normalized cumulants. The function needs $\kappa_n = \lambda_n \sigma^n$ with
$\sigma = 2$:

$$
\kappa = (4,\; 4,\; 1 \cdot 2^3,\; 1.5 \cdot 2^4) = (4, 4, 8, 24) .
$$

The points 4, 6, and $-2$ become $z = 0$, $1$, and $-3$.

### Step-by-step mathematical solution

The bracket of {eq}`gram-charlier-four` is $1 + \frac{1}{6} He_3 + \frac{1}{16} He_4$.

| Hours | $z$ | $He_3$ | $He_4$ | Bracket | $\varphi(z)/2$ | Result | Exact |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | 0 | 0 | 3 | $1 + \frac{3}{16} = \frac{19}{16}$ | 0.19947 | 0.2369 | 0.1954 |
| 6 | 1 | $-2$ | $-2$ | $1 - \frac{1}{3} - \frac{1}{8} = \frac{13}{24}$ | 0.12099 | 0.0655 | 0.0892 |
| $-2$ | $-3$ | $-18$ | 30 | $1 - 3 + \frac{15}{8} = -\frac{1}{8}$ | 0.00222 | $-0.0003$ | 0 |

The result is off by about a quarter at 4 and 6 hours, and it is negative at $-2$ hours. The table
of the allowed region predicts this: for the skewness 1, the excess kurtosis must be at least 1.87,
and here it is 1.5. The normal density is closer at 4 hours, 0.1995, and farther away at 6 hours, 0.1210.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.probability import gram_charlier_expansion

mean, variance, skewness, excess_kurtosis = 4, 4, 1, 1.5
cumulants = [mean, variance, skewness * variance**1.5, excess_kurtosis * variance**2]
hours = np.array([4, 6, -2])
density = gram_charlier_expansion(hours, cumulants)
print("cumulants:     ", cumulants)
print("Gram-Charlier: ", density.round(4))
print("exact:         ", np.where(hours > 0, hours**3 * np.exp(-hours) / 6, 0).round(4))

# Compare with the fractions above; allow a few roundings in double precision.
bell = np.exp([0, -1 / 2, -9 / 2]) / math.sqrt(2 * math.pi)
np.testing.assert_allclose(density, bell / 2 * [19 / 16, 13 / 24, -1 / 8], rtol=1e-12)
```

### Results and example visualizations

The program prints:

```text
cumulants:      [4, 4, 8.0, 24.0]
Gram-Charlier:  [ 0.2369  0.0655 -0.0003]
exact:          [0.1954 0.0892 0.    ]
```

The numbers agree with the solution above.

```{figure} assets/gram_charlier_expansion_example.svg
:alt: Two plots. Left, bars of the four cumulants 4, 4, 8 and 24. Right, the densities of the repair time. The exact curve rises from 0 to a peak at 3 hours. The Gram–Charlier curve has a higher peak near 3.5 hours, falls faster, and has a shoulder near 8 hours.

The data, four cumulants, and the density that follows from them. The dots mark the three points of the example.
```

**How to read the figure.** The left plot shows everything that the method knows. On the right,
compare the dashed curve with the thick gray exact one. Its peak is too high and it has a shoulder
near 8 hours that the true density does not have. The negative values are too small to see. The
mean, the variance, the skewness, and the kurtosis of both curves are still the same. Four numbers
do not determine a curve.

## Advanced example: can this curve be trusted?

### Problem statement

Four filling lines put coffee into bags. For each line, the deviation of 3000 bags from the target
weight was measured in grams. The quality report keeps only the cumulants. A bag jams the machine if
it is more than 2.5 standard deviations heavier than the average. *Which share of the bags does this
concern on each line, according to the report?*

The simple example had one set of numbers. Here, the same formula is used for four distributions,
and it works only for some. The reader has to find out for which, without the measured values. An
obvious remedy, more cumulants, has to be judged as well.

The data are simulated, so the answers can be checked: line 1 combines normal and exponential
deviations, line 2 is strongly skewed, line 3 is equally likely in a range, and line 4 is normal but
has a larger scatter for one bag in ten.

### Mathematical setup

The share beyond the limit $a = 2.5$ is the integral of the density. For the Hermite polynomials,
the integral is known. From $He_n \varphi = -(He_{n-1} \varphi)'$ follows

$$
\int_a^\infty He_n(z)\, \varphi(z)\, dz = He_{n-1}(a)\, \varphi(a) .
$$

With $s$ for the skewness, $k$ for the excess kurtosis, and the normal share
$Q(a) = \int_a^\infty \varphi\, dz$, four cumulants give

$$
\text{share} = Q(a) + \varphi(a) \left[ \frac{s}{6} He_2(a) + \frac{k}{24} He_3(a) \right] .
$$ (gram-charlier-share)

### Step-by-step mathematical solution

For $a = 2.5$: $Q = 0.00621$, $\varphi = 0.01753$, $He_2 = 5.25$, and $He_3 = 8.125$. So

$$
\text{share} = 0.00621 + 0.01534\, s + 0.00593\, k .
$$

Insert the skewness and the excess kurtosis of each line, rounded to two digits, and look up the
region {eq}`gram-charlier-border`:

| Line | $s$ | $k$ | Share | Inside the region? |
| --- | --- | --- | --- | --- |
| 1 | 0.46 | 0.78 | 1.8% | Yes |
| 2 | 1.48 | 3.15 | 4.8% | No: the skewness is above 1.05 |
| 3 | 0.01 | $-1.20$ | $-0.1\%$ | No: the excess kurtosis is negative |
| 4 | 0.07 | 4.90 | 3.6% | No: the excess kurtosis is above 4 |

Line 3 gets a negative share, which is impossible. For the lines 2 and 4, the number looks
reasonable, but the curve behind it is not a density. Only the result of line 1 passes the check.

To measure how bad a curve is, integrate its negative part. This *negative area* is 0 for a density.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import gram_charlier_expansion
from axilentra.statistics import cumulant, kurtosis, skewness

generator = np.random.default_rng(6)
bags = 3000
lines = {
    "line 1": generator.normal(0, 2, bags) + generator.exponential(1.5, bags) - 1.5,
    "line 2": generator.gamma(2, 1.77, bags) - 3.54,
    "line 3": generator.uniform(-4.33, 4.33, bags),
    "line 4": np.where(
        generator.random(bags) < 0.9,
        generator.normal(0, 1.6, bags),
        generator.normal(0, 5, bags),
    ),
}

step = 0.01
z = np.arange(-8, 8, step) + step / 2
print("        skewness  kurtosis  cumulants    share  negative area  measured")
curves = {}
for name, grams in lines.items():
    cumulants = [cumulant(grams, order) for order in range(1, 7)]
    center, deviation = cumulants[0], cumulants[1] ** 0.5
    measured = np.mean(grams > center + 2.5 * deviation)
    for count in (2, 4, 6):
        # Multiplied by the standard deviation, the density refers to z.
        curve = deviation * gram_charlier_expansion(center + z * deviation, cumulants[:count])
        curves[name, count] = curve
        share = curve[z > 2.5].sum() * step
        negative = -curve[curve < 0].sum() * step
        print(
            f"{name}  {skewness(grams):8.2f}  {kurtosis(grams):8.2f}  {count:9}  "
            f"{share:7.2%}  {abs(negative):13.2%}  {measured:8.2%}"
        )
    # Compare four cumulants with the calculation by hand, Q + phi (s He2 / 6 + k He3 / 24).
    by_hand = 0.0062097 + 0.0175283 * (skewness(grams) * 5.25 / 6 + kurtosis(grams) * 8.125 / 24)
    np.testing.assert_allclose(curves[name, 4][z > 2.5].sum() * step, by_hand, atol=1e-5)
```

### Results and example visualizations

The program prints:

```text
        skewness  kurtosis  cumulants    share  negative area  measured
line 1      0.46      0.78          2    0.62%          0.00%     1.53%
line 1      0.46      0.78          4    1.79%          0.00%     1.53%
line 1      0.46      0.78          6    1.59%          0.12%     1.53%
line 2      1.48      3.15          2    0.62%          0.00%     2.63%
line 2      1.48      3.15          4    4.76%          0.69%     2.63%
line 2      1.48      3.15          6    3.06%          9.27%     2.63%
line 3      0.01     -1.20          2    0.62%          0.00%     0.00%
line 3      0.01     -1.20          4   -0.08%          0.57%     0.00%
line 3      0.01     -1.20          6   -0.44%          0.95%     0.00%
line 4      0.07      4.90          2    0.62%          0.00%     1.60%
line 4      0.07      4.90          4    3.65%          1.73%     1.60%
line 4      0.07      4.90          6   -0.26%         17.27%     1.60%
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/density_expansions.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/gram_charlier_expansion_data.svg
:alt: Four histograms of the deviations in standard deviations. Line 1 looks like a bell with a slightly longer right tail. Line 2 starts abruptly at minus 1.4 and has a long right tail. Line 3 is flat between minus 1.7 and 1.7. Line 4 has a narrow high peak and a few values far away on both sides.

The deviations of 3000 bags per line, in standard deviations from the mean of the line. The dashed lines mark the limit 2.5.
```

**How to read the figure.** The bars right of the dashed line are the bags that jam the machine.
Only line 1 resembles a normal distribution. The report does not contain these plots, only a few
numbers per line.

#### The curves from the cumulants

```{figure} assets/gram_charlier_expansion_advanced.svg
:alt: Four plots with the histogram of each line in the background and the curves from 4 and 6 cumulants. For line 1, both curves follow the histogram. For the lines 2 and 4, the curve from 6 cumulants has two high peaks with a deep dip between them, where the histogram has its only peak, and falls below 0 on both sides. For line 3, both curves are rounder than the flat histogram and fall slightly below 0.

The curves from four and six cumulants. The bars show the measured data. Filled areas mark negative values of the curve from six cumulants.
```

**How to read the figure.** A useful curve follows the tops of the bars and does not go below 0. The
curve from four cumulants does this for line 1 only. For every line, the curve from six cumulants
has more negative area than that from four, and for the lines 2 and 4, it has a dip where the data
have their peak.

**What this means for the filling lines.**

- *Line 1:* four cumulants give 1.8% instead of the measured 1.5%. The normal density gives 0.6%, so
  the correction helps. The curve is a density.
- *Line 2:* with six cumulants, the share of 3.1% comes close to the measured 2.6%. This is a
  coincidence: the curve has two peaks that do not exist, and a negative area of 9%.
- *Line 3:* the share is negative with four and with six cumulants. In reality, no bag is so heavy.
- *Line 4:* four cumulants give more than twice the measured share. Six give a negative share and a
  negative area of 17%. A few bags with large deviations determine the high cumulants.

The report allows an answer for line 1 only. For the other lines, the measured values are needed.
With 3000 bags, the measured shares are themselves uncertain by about 0.2 to 0.3 percentage points.

**Before you use this with your own data:**

- Check the region {eq}`gram-charlier-border`, or calculate the negative area. Reject the curve if
  it matters for your question.
- A negative area of 0 is necessary, but it does not prove that the curve is right. If you have
  data, compare it with a histogram.
- Do not add cumulants to repair a curve that fails the check.
- Keep the histogram or some quantiles in a report, and not only the cumulants.
- If the data are available, count or use [kernel density
  estimation](../statistics/kernel_density.md).

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Sums of waiting times](../../tutorials/tutorial-16-sums-of-waiting-times.md): a comparison with
  the Edgeworth expansion for the total time of several requests.

## References and Further Reading

Blinnikov and Moessner give the definition, the condition for convergence, and the warning about the
name. Jondeau and Rockinger derive the border of the region without negative values. Their paper
gives $\sqrt{6}$ as 2.4508; the correct value is 2.4495. The NIST Digital Library supports the
inequality (18.14.9) behind the estimate of the rounding error. The remaining steps are derived on
this page, and the errors in the tables are calculated.

```{footbibliography}
```
