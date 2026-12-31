# Edgeworth expansion

## Overview

The sum of many independent quantities has nearly a normal distribution. Nearly is sometimes not
enough: with nine steps of random length, the normal distribution can underestimate the share of
very long totals several times. The Edgeworth expansion corrects the normal density. It needs only a
few numbers, the [cumulants](../statistics/cumulant.md) of the distribution.

The input is a list of cumulants, starting with the mean and the variance, and the points at which
the density is needed. The result is an approximation of the density at these points. The first
corrections describe the asymmetry and the weight of the tails.

You need the page on [cumulants](../statistics/cumulant.md). If you know moments instead, convert
them with [moment_cumulant_conversion](../statistics/moment_cumulant_conversion.md).

A truncated expansion can be negative, and it is suitable only for distributions close to the normal
distribution, that is, with small normalized cumulants. Far from it, more terms can make the result
worse.

In Axilentra, the method identifier is `probability.edgeworth_expansion` and the source catalog
entry is [E0371](../../IMPLEMENTATION_PROGRESS.md#e0371).

## Axilentra usage

```python
from axilentra.probability import edgeworth_expansion

density = edgeworth_expansion([4, 6], [4, 4, 8, 24])
assert density.round(4).tolist() == [0.1953, 0.0924]
```

The points come first, then the cumulants: the mean 4, the **variance** 4 (not the standard
deviation), and the cumulants of the orders 3 and 4. The full signature is
`edgeworth_expansion(points, cumulants, *, backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `points` | $x$ | Points at which the density is computed | Finite real numbers, shape $(m,)$, in the unit of the data | Required |
| `cumulants` | $\kappa_1, \dots, \kappa_K$ | Cumulants without gaps, starting with order 1 | $2 \le K \le 90$ finite real numbers with $\kappa_2 > 0$; order $n$ has the unit of the data to the power $n$ | Required; their number $K$ sets the number of corrections |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $f_K(x)$ | Approximate density | `float64` array of shape $(m,)$; the inverse of the unit of the data | Not applicable |

## Mathematical formulation

Let $\sigma = \sqrt{\kappa_2}$ be the standard deviation. Three quantities without units describe
the problem:

$$
z = \frac{x - \kappa_1}{\sigma} , \qquad
\lambda_n = \frac{\kappa_n}{\sigma^n} , \qquad
\varphi(z) = \frac{1}{\sqrt{2\pi}} e^{-z^2/2} .
$$ (edgeworth-notation)

They are the distance from the mean in standard deviations, the normalized cumulants, and the
standard normal density. $\lambda_3$ is the skewness and $\lambda_4$ the excess kurtosis.

The corrections consist of *Hermite polynomials* $He_n(z)$. They start with $He_0 = 1$ and
$He_1 = z$, and follow from $He_{n+1} = z\,He_n - n\,He_{n-1}$. The ones used most here are

$$
He_3 = z^3 - 3z, \qquad He_4 = z^4 - 6z^2 + 3, \qquad He_6 = z^6 - 15z^4 + 45z^2 - 15 .
$$

The Edgeworth expansion with $K$ cumulants is {footcite:p}`blinnikov-1998`

$$
f_K(x) = \frac{\varphi(z)}{\sigma} \left[ 1 + \sum_{s=1}^{K-2} \;
\sum_{k_1 + 2k_2 + \dots + s k_s = s} He_{s+2r}(z) \prod_{m=1}^{s} \frac{1}{k_m!}
\left( \frac{\lambda_{m+2}}{(m+2)!} \right)^{k_m} \right] .
$$ (edgeworth-definition)

Here, $r = k_1 + \dots + k_s$. This is equation (43) of the cited paper, written with $\lambda_n$.
The inner sum runs over all integers $k_1, \dots, k_s \ge 0$ with $k_1 + 2k_2 + \dots + s k_s = s$.
The formula looks heavy, but the first terms are short:

| $K$ | What the last cumulant adds to the bracket |
| --- | --- |
| 2 | Nothing: the result is the normal density |
| 3 | $\frac{\lambda_3}{6} He_3$ |
| 4 | $\frac{\lambda_4}{24} He_4 + \frac{\lambda_3^2}{72} He_6$ |
| 5 | $\frac{\lambda_5}{120} He_5 + \frac{\lambda_3 \lambda_4}{144} He_7 + \frac{\lambda_3^3}{1296} He_9$ |

## Theory and mathematical reasoning

### Origin of the corrections

The logarithm of the average of $e^{tz}$ is a power series whose coefficients are the cumulants. For
the standardized quantity $z$, the first cumulant is 0 and the second is 1:

$$
\operatorname{E}[e^{tz}] = e^{t^2/2} \cdot \exp\left( \frac{\lambda_3}{3!} t^3 + \frac{\lambda_4}{4!} t^4 + \cdots \right) .
$$ (edgeworth-generating)

The first factor alone belongs to the normal distribution. The second one contains everything else.
Expand it as a power series in $t$. Each power has a simple meaning, because of the equation

$$
\int_{-\infty}^{\infty} e^{tz}\, He_n(z)\, \varphi(z)\, dz = t^n e^{t^2/2} ,
$$ (edgeworth-translation)

which follows from $He_n \varphi = (-1)^n \varphi^{(n)}$ and $n$ integrations by parts. So the power
$t^n$ in the second factor becomes the correction $He_n(z)\,\varphi(z)$ of the density.

### Order of the terms

The powers can be sorted in different ways, and this choice makes the method. Consider the sum of
$q$ independent quantities with the same distribution. All cumulants grow like $q$, so $\sigma$
grows like $q^{1/2}$ and

$$
\lambda_n \propto \frac{q}{q^{n/2}} = q^{-(n-2)/2} .
$$

The skewness shrinks like $q^{-1/2}$, and both $\lambda_4$ and $\lambda_3^2$ shrink like $q^{-1}$.
The Edgeworth expansion collects the terms of the same size: the term $s$ in
{eq}`edgeworth-definition` contains everything that shrinks like $q^{-s/2}$. This is why $K = 4$
adds not only $\lambda_4$ but also $\lambda_3^2$.

The [Gram–Charlier expansion](gram_charlier_expansion.md) sorts the same terms by the degree of the
polynomial. Both agree for $K \le 3$ and differ from $K = 4$ on. In the literature, the
Gram–Charlier series is sometimes wrongly called the Edgeworth expansion
{footcite:p}`blinnikov-1998`. If you compare results with a paper or another program, check whether
the term $\lambda_3^2 He_6 / 72$ is there.

### Assumptions

The method needs three things:

- **A density.** The formula describes a smooth curve. The sum of the numbers on several dice has
  only whole values and no density, however many dice there are.
- **Cumulants up to the order $K$.** They do not exist for every distribution. If a density falls
  like $1/x^4$ for large $x$, the average of $|x|^3$ is infinite. A sample always gives finite
  numbers, but they do not settle down when the sample grows.
- **Independent parts,** if the cumulants of a sum are calculated by adding those of the parts.

### What the size of the last term shows

For sums of independent quantities, the expansion is *asymptotic*: for a fixed number of terms, the
error shrinks faster than the last term when $q$ grows. Blinnikov and Moessner report this result of
Petrov. They say that it holds under certain conditions, which most physically important cases
fulfill, and refer to his book for them {footcite:p}`blinnikov-1998`. The Encyclopedia of
Mathematics states it for independent quantities with the same distribution, under fairly general
conditions {footcite:p}`eom-edgeworth`. This page does not repeat the exact conditions. The result
says nothing about adding more and more terms for a fixed $q$. In that case, the terms first shrink
and can then grow again.

The table gives the largest error for the sum of $q$ waiting times, each exponentially distributed
with the mean 1. The errors are multiplied by $\sigma$, so they can be compared with 0.4, the peak
of the normal density. They are calculated with the functions in the script of the figures.

| $K$ | $q = 4$ | $q = 16$ | $q = 100$ |
| --- | --- | --- | --- |
| 2 (normal density) | 0.13 | 0.053 | 0.019 |
| 4 | 0.041 | 0.0030 | 0.00016 |
| 6 | 0.024 | 0.00055 | $4.2 \cdot 10^{-6}$ |
| 8 | 0.020 | 0.00016 | $1.9 \cdot 10^{-7}$ |
| 14 | 0.085 | $1.8 \cdot 10^{-5}$ | $9.2 \cdot 10^{-11}$ |
| 19 | 1.2 | $8.9 \cdot 10^{-6}$ | $5.6 \cdot 10^{-13}$ |

For $q = 4$, eight cumulants are the best choice, and 19 give a useless result. For $q = 100$, four
are already very accurate.

The last term shows the order of magnitude of the error, not a limit. For $q = 4$ and $K = 8$, the
error is almost twice as large as the last term.

### The integral and the cumulants of the result

The integral of $He_n \varphi$ is 0 for $n \ge 1$; this is {eq}`edgeworth-translation` for $t = 0$.
So the corrections move probability from one place to another, and the integral of $f_K$ is exactly 1.

The first $K$ cumulants of $f_K$ are exactly the given ones. By {eq}`edgeworth-translation`, the
powers up to $t^K$ determine the first $K$ moments, and with them the cumulants. The terms that are
left out have the power $t^{s+2r}$ with $s \ge K - 1$ and $r \ge 1$, so at least $t^{K+1}$. They do
not change the first $K$ cumulants.

### Negative values

Nothing in {eq}`edgeworth-definition` keeps the bracket positive. If its highest power is odd, for
example for $K = 3$ and $\lambda_3 \ne 0$, it is always negative far out on one side. The function
returns the negative values and does not replace them with 0, because this would change the integral
and the cumulants.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $K$ cumulants and $m$ points | $O(K^3 + mK)$ |
| Auxiliary memory | $O(K^2 + m)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes, all points at once |

- **Calculation:** the number of solutions in the inner sum of {eq}`edgeworth-definition` grows
  quickly. The function avoids the sum. With $P_0 = 1$, it uses
  $s P_s(t) = \sum_{m=1}^{s} m \frac{\lambda_{m+2}}{(m+2)!} t^{m+2} P_{s-m}(t)$, where $P_s$
  collects the powers of the term $s$. The equation follows from the derivative of the exponential
  function.
- **Rounding errors:** with many cumulants, large terms of opposite signs nearly cancel. The
  function estimates the resulting error from the cumulants. It raises `ValueError` if the estimate
  exceeds 0.0001 of the peak $1/(\sigma\sqrt{2\pi})$ of the normal density. For the sum of four
  waiting times, this happens from $K = 20$ on. Give fewer cumulants then.
- **What the estimate rests on:** it uses the inequality $|He_n(z)|\, e^{-z^2/4} \le \sqrt{n!}$,
  which follows from a formula of the Digital Library of Mathematical Functions
  {footcite:p}`dlmf-hermite-bound`, and a factor chosen by trials. It is an estimate, not a proof.
  The estimate covers only rounding, not the difference between the expansion and the true density.
- **At most 90 cumulants:** more raise `ValueError`. Such high orders have no practical use, and a
  long list is usually a sign that data were passed instead of cumulants.
- **Accuracy in the tails:** the errors above are absolute. Where the density is very small, the
  relative error can be large. The advanced example shows it.
- **Cumulants from data:** high orders are very uncertain. For normal data with a known mean and
  variance, the average of $He_n(z)$ over $N$ values has the standard deviation $\sqrt{n!/N}$. For
  $N = 1000$, this is 0.08 for $n = 3$ and 0.15 for $n = 4$, but 0.85 for $n = 6$ and 6.3 for
  $n = 8$. From data, 4 to 6 cumulants are usually enough.
- **Very small or large units:** $\kappa_n$ changes with the power $n$ of the unit, so it can become
  0 or infinite before the function sees it. Rescale the data. Or pass the cumulants
  $0, 1, \lambda_3, \lambda_4, \dots$ and the points $z$, and divide the result by $\sigma$.
- **Missing values and infinities:** they raise `ValueError`, in the points and in the cumulants.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Data and arguments in the wrong order.* The points come first and the cumulants second.
  `edgeworth_expansion([4, 4, 8, 24], [4, 6])` takes 4 and 6 for the mean and the variance and
  returns four densities, without an error. The [Gauss–Hermite series](gauss_hermite_series.md) has
  another order: the data first, then the points. To be safe, write the names:
  `points=..., cumulants=...`.
- *Raw data instead of cumulants.* The second argument is a short list of cumulants, not a sample.
- *Moments instead of cumulants.* The sum of four waiting times has the moments 4, 20, 120, 840 and
  the cumulants 4, 4, 8, 24. With the moments, the function returns 0.0792 at the point 4 instead of 0.1953,
  without an error.
- *The standard deviation in the second place.* It must be the variance. In the same example, the
  standard deviation 2 gives 0.0235.
- *Normalized cumulants together with the variance.* Pass either
  $\kappa_1, \kappa_2, \kappa_3, \dots$ or $0, 1, \lambda_3, \dots$, but do not mix them.
- *More terms to be safe.* Compare several values of $K$ instead.

## When, where, and why to use the method

Use the Edgeworth expansion when:

- the quantity is a sum or an average of many independent parts, and you know the cumulants of the
  parts. They add up, so you get the density of the total without simulation;
- a theory gives cumulants, and you want to see the distribution they describe;
- you want to know how far a nearly normal distribution is from the normal one.

Avoid it when:

- the distribution is far from normal, for example with several peaks or with a skewness around 1 or
  more. Use [kernel density estimation](../statistics/kernel_density.md) or the [Gauss–Hermite
  series](gauss_hermite_series.md) if you have data;
- the result must never be negative, for example inside a logarithm;
- you need probabilities of very rare events.

**How many cumulants?** Let $D_K$ be the largest difference between the results for $K - 1$ and $K$
cumulants. For $K = 4, 6, 8, \dots$, compare the larger one of $D_{K+1}$ and $D_{K+2}$ with the
larger one of $D_{K-1}$ and $D_K$. Stay at $K$ if it is not smaller. Look at pairs, because for a
symmetric distribution, all odd cumulants are 0 and every second difference vanishes. For four
waiting times, the rule selects $K = 8$, the best value in the table. This is a hint, not a
guarantee.

The rule judges the density as a whole. It does not judge probabilities of rare events, as the
advanced example shows. Sometimes it does not stop, because the differences shrink as far as you
have cumulants. Then use the largest $K$ that you could check, or a smaller one if its differences
are already small enough for your purpose. With cumulants from data, be careful beyond the order 6,
because higher ones are very uncertain. If the function raises `ValueError` because of too many cumulants, use only the results below that number.

## Illustrations of the theory

```{figure} assets/edgeworth_expansion_definition.svg
:alt: Two plots. Left, three corrections: the one of the skewness is highest at −0.7 and lowest at 0.7, the one of the excess kurtosis has a peak in the middle, and the one of the squared skewness has a dip in the middle. Right, the error against the number of cumulants on a logarithmic scale. For 4 waiting times it falls until 8 cumulants and then rises above 1. For 16 it falls all the time.

Left: the first three corrections, each for $\lambda_3 = 1$ or $\lambda_4 = 1$. Right: the largest error of the
density for sums of exponential waiting times, multiplied by $\sigma$.
```

On the left, look at the signs. A positive skewness moves the peak to the left of the mean and
raises the density again around $z = 2.3$, which is the longer tail. All corrections contain as much
area above the axis as below it. On the right, the lower curve falls with every cumulant. The upper
one turns around: more terms are not always better.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/density_expansions.py).

## Worked practical example

### Problem statement

A service desk handles four requests one after another. Each takes one minute on average, and the
times are exponentially distributed and independent. What is the density of the total time at 4 and
at 6 minutes?

This problem has an exact answer, so the approximation can be checked. The numbers are constructed
for this example.

### Mathematical setup

An exponential distribution with the mean 1 has the cumulants $\kappa_n = (n-1)!$. They add up, so
four requests have

$$
\kappa_1 = 4, \qquad \kappa_2 = 4, \qquad \kappa_3 = 4 \cdot 2 = 8, \qquad \kappa_4 = 4 \cdot 6 = 24 .
$$

With {eq}`edgeworth-notation`, $\sigma = 2$, $\lambda_3 = 8/2^3 = 1$, and
$\lambda_4 = 24/2^4 = \tfrac32$. The points 4 and 6 become $z = 0$ and $z = 1$. The exact density of
the total is $x^3 e^{-x}/6$.

### Step-by-step mathematical solution

The bracket for $K = 4$ is $1 + \frac{1}{6} He_3 + \frac{1}{16} He_4 + \frac{1}{72} He_6$.

**At 4 minutes,** $z = 0$: $He_3 = 0$, $He_4 = 3$, and $He_6 = -15$.

$$
1 + 0 + \frac{3}{16} - \frac{15}{72} = \frac{47}{48} , \qquad
f_4(4) = \frac{0.39894}{2} \cdot \frac{47}{48} = 0.1953 .
$$

**At 6 minutes,** $z = 1$: $He_3 = -2$, $He_4 = -2$, and $He_6 = 16$.

$$
1 - \frac{2}{6} - \frac{2}{16} + \frac{16}{72} = \frac{55}{72} , \qquad
f_4(6) = \frac{0.24197}{2} \cdot \frac{55}{72} = 0.0924 .
$$

| Minutes | Normal density | Edgeworth, $K = 4$ | Exact |
| --- | --- | --- | --- |
| 4 | 0.1995 | 0.1953 | 0.1954 |
| 6 | 0.1210 | 0.0924 | 0.0892 |

At 6 minutes, the normal density is 36% too high, and the expansion only 4%.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.probability import edgeworth_expansion

minutes = np.array([4, 6])
cumulants = [4, 4, 8, 24]
exact = minutes**3 * np.exp(-minutes) / 6

print("normal:   ", edgeworth_expansion(minutes, cumulants[:2]).round(4))
print("Edgeworth:", edgeworth_expansion(minutes, cumulants).round(4))
print("exact:    ", exact.round(4))

# Compare with the fractions above; allow a few roundings in double precision.
bell = np.exp([0, -1 / 2]) / math.sqrt(2 * math.pi)
by_hand = bell / 2 * [47 / 48, 55 / 72]
np.testing.assert_allclose(edgeworth_expansion(minutes, cumulants), by_hand, rtol=1e-13)
```

### Results and example visualizations

The program prints:

```text
normal:    [0.1995 0.121 ]
Edgeworth: [0.1953 0.0924]
exact:     [0.1954 0.0892]
```

The numbers agree with the solution above.

```{figure} assets/edgeworth_expansion_example.svg
:alt: Two plots. Left, bars of the four cumulants 4, 4, 8 and 24. Right, the density of the total time. The exact curve starts at 0 and peaks at 3 minutes. The normal curve peaks at 4 and extends to negative times. The Edgeworth curve follows the exact one on the right side, and is slightly negative around minus 1 minute.

The data, four cumulants, and the densities they give. The dots mark the two points of the example.
```

**How to read the figure.** The left plot shows everything that the method knows. On the right, the
closer a curve is to the thick gray exact one, the better. The normal density has its peak too far
to the right. The expansion moves it to the correct place. On the left edge, it is wrong: it wobbles
around 0 and falls slightly below it, although no request takes a negative time. Four requests are
few, so this is a case at the limit of the method.

## Advanced example: a promise that is almost always kept

### Problem statement

A workshop processes a batch in nine independent steps. Three have exponentially distributed times
with a mean of 5 minutes, and three with a mean of 3 minutes. Three transports take between 0 and 12
minutes, and every time in this range is equally likely. The workshop wants to promise a time and
asks: *what share of the batches takes longer than 75 minutes? And longer than 100?*

In the simple example, the points and the number of cumulants were given. Here, three things are
harder:

- the steps have different distributions, and there is no simple formula for the total;
- someone has to decide how many cumulants are enough, and here the cumulants of every order are
  known;
- the question is about rare events, where a small error of the density can still be a large error
  of the answer.

### Mathematical setup

The cumulants of the total are the sums of the cumulants of the steps:

- an exponential time with the mean $b$ has $\kappa_n = (n-1)!\, b^n$;
- a time between 0 and $w$, with all values equally likely, has the moments
  $\operatorname{E}[x^n] = w^n/(n+1)$. The function
  [moment_cumulant_conversion](../statistics/moment_cumulant_conversion.md) turns them into
  cumulants.

The share of batches later than $L$ is the integral of the density from $L$ on. Calculate it on a
fine grid with the trapezoidal rule, in which the first and the last value count half.

The number of cumulants $K$ follows from the rule for pairs given above.

### Step-by-step mathematical solution

*The first cumulants.* For $w = 12$, the moments are 6, 48, 432, and 4147.2, and the cumulants are
$6$, $48 - 6^2 = 12$, $0$, and $-172.8$. The nine steps together have

$$
\begin{aligned}
\kappa_1 &= 3 \cdot 5 + 3 \cdot 3 + 3 \cdot 6 = 42 , \\
\kappa_2 &= 3 \cdot 25 + 3 \cdot 9 + 3 \cdot 12 = 138 , \\
\kappa_3 &= 2\,(3 \cdot 125 + 3 \cdot 27) + 0 = 912 , \\
\kappa_4 &= 6\,(3 \cdot 625 + 3 \cdot 81) - 3 \cdot 172.8 = 12\,189.6 .
\end{aligned}
$$

So $\sigma = 11.75$ minutes, $\lambda_3 = 0.563$, and $\lambda_4 = 0.640$. This is a moderate
skewness.

*The late share by hand.* The integral of each term is known: from
$He_n \varphi = -(He_{n-1} \varphi)'$ follows
$\int_a^\infty He_n \varphi\, dz = He_{n-1}(a)\, \varphi(a)$. The limit of 75 minutes is
$a = 33/11.747 = 2.809$. There, $\varphi(a) = 0.00771$, and the normal share is 0.00248. With
$He_2(a) = 6.89$, $He_3(a) = 13.74$, and $He_5(a) = a^5 - 10a^3 + 15a = -4.6$:

$$
\begin{aligned}
& 0.00248 + 0.00771 \left( \frac{0.563}{6} \cdot 6.89 + \frac{0.640}{24} \cdot 13.74
- \frac{0.563^2}{72} \cdot 4.6 \right) \\
&= 0.00248 + 0.00765 = 0.0101 .
\end{aligned}
$$

The corrections are three times as large as the normal share itself. The program repeats this for up
to 14 cumulants.

*The rule for pairs.* The column "last change" of the output below contains $D_K$. The larger ones
of the pairs are:

| $K$ | 4 | 6 | 8 | 10 | 12 |
| --- | --- | --- | --- | --- | --- |
| Pair before: $D_{K-1}, D_K$ | 0.05162 | 0.00375 | 0.00142 | 0.00085 | 0.00069 |
| Next pair: $D_{K+1}, D_{K+2}$ | 0.00375 | 0.00142 | 0.00085 | 0.00069 | 0.00072 |

For $K = 12$, the next pair is not smaller than the pair before. The rule stops there.

*An independent check.* The sum of three exponential times with the same mean has a gamma density,
and the sum of three equally likely times has a density made of parabolas. The program combines
these known densities numerically and does not use cumulants for it.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.probability import edgeworth_expansion
from axilentra.statistics import moment_cumulant_conversion

orders = np.arange(1, 15)
factorials = np.array([float(math.factorial(n - 1)) for n in orders])
transport = moment_cumulant_conversion(12.0**orders / (orders + 1), "cumulants")
cumulants = 3 * factorials * 5.0**orders + 3 * factorials * 3.0**orders + 3 * transport
print("cumulants:", cumulants[:4].round(1).tolist())

# The exact density: combine the known densities of the three groups of steps.
step = 0.02
time = np.arange(0, 200, step)


def three_exponential(mean):
    return time**2 * np.exp(-time / mean) / (2 * mean**3)


share = time / 12
three_transports = np.where(
    share < 3,
    sum((-1) ** j * math.comb(3, j) * np.maximum(share - j, 0) ** 2 for j in range(4)) / 24,
    0,
)
exact = np.convolve(three_exponential(5), three_exponential(3))[: len(time)] * step
exact = np.convolve(exact, three_transports)[: len(time)] * step


def late(density, limit):
    # The small shift keeps the limit itself in the sum, in spite of rounding.
    return np.trapezoid(density[time >= limit - step / 2], dx=step)


deviation = math.sqrt(cumulants[1])
curves = {count: edgeworth_expansion(time, cumulants[:count]) for count in orders[1:]}
changes = {
    count: np.abs(curves[count] - curves[count - 1]).max() * deviation for count in orders[2:]
}
print("cumulants  last change   error   over 75 min   over 100 min")
for count, curve in curves.items():
    error = np.abs(curve - exact).max() * deviation
    print(
        f"{count:9} {changes.get(count, np.nan):12.5f} {error:7.4f} "
        f"{late(curve, 75):13.2%} {late(curve, 100):14.4%}"
    )
print(f"exact {late(exact, 75):38.2%} {late(exact, 100):14.4%}")

# The rule: stay at K if the next pair of changes is not smaller than the last one.
chosen = next(
    count
    for count in range(4, 13, 2)
    if max(changes[count + 1], changes[count + 2]) >= max(changes[count - 1], changes[count])
)
print("cumulants selected by the rule:", chosen)

# Compare with the calculation by hand, written with exact numbers.
a = (75 - cumulants[0]) / deviation
third, fourth = cumulants[2] / deviation**3, cumulants[3] / deviation**4
terms = third / 6 * (a**2 - 1) + fourth / 24 * (a**3 - 3 * a)
terms += third**2 / 72 * (a**5 - 10 * a**3 + 15 * a)
normal = math.erfc(a / math.sqrt(2)) / 2
by_hand = normal + math.exp(-(a**2) / 2) / math.sqrt(2 * math.pi) * terms
np.testing.assert_allclose(late(curves[4], 75), by_hand, rtol=1e-4)
```

### Results and example visualizations

The program prints:

```text
cumulants: [42.0, 138.0, 912.0, 12189.6]
cumulants  last change   error   over 75 min   over 100 min
        2          nan  0.0561         0.25%        0.0000%
        3      0.05162  0.0108         0.75%        0.0005%
        4      0.01014  0.0043         1.01%        0.0027%
        5      0.00375  0.0027         0.94%        0.0086%
        6      0.00233  0.0019         0.86%        0.0177%
        7      0.00142  0.0013         0.91%        0.0231%
        8      0.00113  0.0009         0.92%        0.0186%
        9      0.00085  0.0008         0.89%        0.0111%
       10      0.00075  0.0007         0.91%        0.0149%
       11      0.00069  0.0006         0.91%        0.0234%
       12      0.00064  0.0006         0.90%        0.0169%
       13      0.00069  0.0006         0.91%        0.0083%
       14      0.00072  0.0005         0.91%        0.0212%
exact                                  0.90%        0.0168%
cumulants selected by the rule: 12
```

The errors and changes are multiplied by $\sigma$; there is no change for the first line, which is
the normal density. The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/density_expansions.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/edgeworth_expansion_data.svg
:alt: Two plots. Left, the densities of the three kinds of steps: two exponential curves that start high at 0 and fall, and a flat line from 0 to 12 minutes. Right, bars of the normalized cumulants of the total for the orders 3 to 8, growing from 0.56 to 16.54.

Left: the three kinds of steps, each of which occurs three times. Right: the first normalized cumulants of the total.
```

**How to read the figure.** None of the nine steps looks like a normal distribution. The method sees
only the numbers on the right. They grow with the order, but the expansion divides them by
factorials, for example the one of order 8 by $8! = 40{,}320$.

#### The late batches

```{figure} assets/edgeworth_expansion_advanced.svg
:alt: Two plots. Left, the density of the total time. The exact curve and the expansions with 4 and 12 cumulants lie on top of each other, and the normal curve has its peak too far to the right. Right, the share of batches later than a limit between 60 and 110 minutes on a logarithmic scale. The normal curve falls much too fast. The expansion with 4 cumulants follows the exact one up to about 85 minutes and is far too low beyond. The one with 12 cumulants stays closer, but swings around it beyond 90 minutes.

Left: densities of the total. Right: share of the batches that take longer than the limit, on a logarithmic scale.
```

**How to read the figure.** On the left, both expansions cover the exact curve, and one could stop
here. The right plot shows the same curves as shares of late batches. Equal distances on the
vertical axis are equal ratios. There, the curves separate: the farther right the limit, the larger
the relative error.

**What this means for the workshop.**

- The normal density promises that 0.25% of the batches need more than 75 minutes. The correct share
  is 0.90%, more than three times as many.
- The rule selects 12 cumulants. The answer for 75 minutes is then 0.90%. From 9 to 14 cumulants, it
  stays between 0.89% and 0.91%, so the statement "about 0.9%" is justified. Four cumulants give 1.01%,
  which is already much better than the normal density.
- For 100 minutes, the selected 12 cumulants give 0.0169%, almost the exact value. This is luck: 11
  cumulants give 0.0234% and 13 give 0.0083%. The expansion does not answer this question reliably.
- The rule cannot show this. It looks at the largest change of the density, which is about 0.0007
  here, in the units of the table. The share for 100 minutes is itself only 0.00017. A change that
  is small for the whole curve can be large for the tail.

**Before you use this with your own data:**

- Check that the parts are independent. Otherwise their cumulants do not add up.
- Calculate the final answer, not only the density, for several numbers of cumulants. Report only
  the digits that no longer change. The rule for pairs does not replace this step.
- Look for negative values in the region that matters to you.
- Do not use the expansion for events so rare that the answers for different $K$ differ by a large
  factor. Simulate them.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Sums of waiting times](../../tutorials/tutorial-16-sums-of-waiting-times.md): the density of the
  total time of several requests, and the choice of the number of cumulants.

## References and Further Reading

Blinnikov and Moessner give the expansion for every order in equation (43), explain in which sense
it is asymptotic, and compare it with the other two expansions. The Encyclopedia of Mathematics
confirms this property for sums of quantities with the same distribution. The NIST Digital Library
supports the inequality (18.14.9) behind the estimate of the rounding error. The remaining steps are
derived on this page, and the errors in the tables are calculated.

```{footbibliography}
```
