# Cumulants

## Overview

Cumulants are numbers that describe the shape of a distribution. The first one is
the mean and the second one the variance. The third measures asymmetry, and the
fourth how heavy the tails are compared with a normal distribution. Their special
property is that they add up: the cumulants of a sum of independent quantities are
the sums of their cumulants. For a normal distribution, all cumulants from the third on
are 0, so they measure, order by order, how far a distribution is from a normal one.

The input is a collection of real numbers and the *order* of the cumulant. The
result is one number.

You need the [arithmetic mean](arithmetic_mean.md) and powers. The derivation also
uses power series.

In Axilentra, the method identifier is `statistics.cumulant` and the source catalog
entry is [C0313](../../IMPLEMENTATION_PROGRESS.md#c0313).

## Axilentra usage

```python
from axilentra.statistics import cumulant

assert cumulant([0, 0, 0, 4], 2) == 3.0
assert cumulant([0, 0, 0, 4], 3) == 6.0
```

The full signature is `cumulant(values, order, *, axis=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function
is available from version 0.3.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_N$ | The data | $N \ge 1$ real numbers in the same units; any shape from one dimension | Required |
| `order` | $n$ | Order of the cumulant | Integer, $n \ge 1$ | Required |
| `axis` | Not applicable | Array axis along which the index $i$ runs | An existing axis; negative numbers count from the last | `None`: all values form one sample |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $\kappa_n$ | Cumulant | Units of the data to the power $n$; a number, or an array without `axis` | — |

## Mathematical formulation

Let $\operatorname{E}$ denote the average over the $N$ values, $m'_n = \operatorname{E}[x^n]$ the
moments, and $m_n = \operatorname{E}[(x - \bar{x})^n]$ the central moments. The
cumulants are the coefficients in the series of the logarithm

$$
\log \operatorname{E}\!\left[e^{t x}\right] = \sum_{n=1}^{\infty} \kappa_n \frac{t^n}{n!} .
$$ (cumulant-definition)

The Encyclopedia of Mathematics uses $e^{i t x}$ instead, which gives the same
numbers and also works for distributions without all moments
{footcite:p}`eom-cumulant`. For a finite set of values, both series exist.

The first cumulants are

$$
\kappa_1 = \bar{x}, \qquad \kappa_2 = m_2, \qquad \kappa_3 = m_3, \qquad
\kappa_4 = m_4 - 3 m_2^2 .
$$ (cumulant-first)

## Theory and mathematical reasoning

### Cumulants as Taylor coefficients

The *moment-generating function* $M(t) = \operatorname{E}[e^{tx}] = \sum_n m'_n t^n / n!$ holds
all moments in one function. Its logarithm $K(t) = \log M(t)$ is the
*cumulant-generating function*. If $M$ is finite in a neighborhood of 0, both have a
Taylor series there, because $M(0) = 1$. This always holds for a finite set of values. The
first terms of {eq}`cumulant-definition` are

$$
K(t) = \kappa_1 t + \frac{\kappa_2}{2!} t^2 + \frac{\kappa_3}{3!} t^3
+ \frac{\kappa_4}{4!} t^4 + \frac{\kappa_5}{5!} t^5 + \cdots
$$ (cumulant-taylor)

There is no constant term, because $K(0) = \log 1 = 0$. The coefficients are the derivatives
at 0, $\kappa_n = K^{(n)}(0)$. The first two show how the mean and the variance arise:

$$
K'(0) = \frac{M'(0)}{M(0)} = m'_1 = \bar{x}, \qquad
K''(0) = \frac{M''(0)}{M(0)} - \left(\frac{M'(0)}{M(0)}\right)^2 = m'_2 - \bar{x}^2 = m_2 .
$$

Some distributions with heavy tails have no finite $M(t)$ for $t \ne 0$. The definition with
$e^{itx}$ then still gives the cumulants whose moments exist.

### Calculation from moments

The derivative of $K = \log M$ gives $M' = K' M$. Comparing the coefficients of
$t^{n-1}/(n-1)!$ on both sides gives

$$
m'_n = \sum_{k=1}^{n} \binom{n-1}{k-1} \kappa_k\, m'_{n-k} .
$$

Shifting all values by a constant $c$ multiplies $M$ by $e^{ct}$ and adds $c\,t$ to
$K$. Only $\kappa_1$ changes. For $n \ge 2$, the central moments can thus replace
the moments. Then $\kappa_1$ becomes 0 and $m_1 = 0$, so

$$
\kappa_n = m_n - \sum_{k=2}^{n-2} \binom{n-1}{k-1} \kappa_k\, m_{n-k} \qquad (n \ge 2).
$$ (cumulant-recursion)

Axilentra uses this recursion.

### Additivity

Let $x$ and $y$ be independent. Then
$\operatorname{E}[e^{t(x+y)}] = \operatorname{E}[e^{tx}]\operatorname{E}[e^{ty}]$. The
logarithm turns the product into a sum, so

$$
\kappa_n(x + y) = \kappa_n(x) + \kappa_n(y) .
$$ (cumulant-additivity)

Moments of order 4 and higher do not have this property.

### Scaling

Multiplying the values by $b$ multiplies $\kappa_n$ by $b^n$. The *normalized*
cumulants

$$
\lambda_n = \frac{\kappa_n}{\kappa_2^{n/2}}
$$ (cumulant-normalized)

have no units and do not depend on the scale. The best known are the [skewness](skewness.md)
$\lambda_3$ and the [excess kurtosis](kurtosis.md) $\lambda_4$; Axilentra also provides the
[orders 5 to 8](higher_normalized_cumulants.md). The sum of $q$ independent
quantities with the same distribution has, by {eq}`cumulant-additivity`,

$$
\lambda_n^{(q)} = \frac{q\,\kappa_n}{(q\,\kappa_2)^{n/2}} = \lambda_n\, q^{1 - n/2} .
$$ (cumulant-sum)

### Corrections to the normal distribution

Let $x$ be normal with the mean $\mu$ and the variance $\sigma^2$, so $x = \mu + \sigma z$ with
a standard normal $z$. From $\operatorname{E}[e^{sz}] = e^{s^2/2}$ follows

$$
K(t) = \mu t + \frac{\sigma^2}{2}\, t^2 , \qquad\text{so}\qquad \kappa_n = 0 \quad\text{for } n \ge 3 .
$$ (cumulant-normal)

For any other distribution, compare the standardized quantity
$z = (x - \kappa_1)/\sqrt{\kappa_2}$ with the normal one:

$$
\log \operatorname{E}[e^{sz}] = \underbrace{\frac{s^2}{2}}_{\text{normal}}
+ \underbrace{\frac{\lambda_3}{3!} s^3 + \frac{\lambda_4}{4!} s^4 + \frac{\lambda_5}{5!} s^5 + \cdots}_{\text{corrections}}
$$ (cumulant-corrections)

The higher cumulants are thus a **hierarchy of corrections to the normal
distribution**. This view works for every order. There is no need to find a separate
geometric meaning for each cumulant, which is hard from order 5 on.

The word hierarchy has a precise meaning for sums. By {eq}`cumulant-sum`, $\lambda_3$ shrinks
like $q^{-1/2}$, $\lambda_4$ like $q^{-1}$, and $\lambda_5$ like $q^{-3/2}$: the higher the order,
the sooner its correction vanishes. Sorting the density by powers of $q^{-1/2}$ gives the
*Edgeworth series* {footcite:p}`eom-edgeworth,blinnikov-1998`. It begins with

$$
f(z) \approx \varphi(z) \left[ 1 + \frac{\lambda_3}{6} He_3(z)
+ \left( \frac{\lambda_4}{24} He_4(z) + \frac{\lambda_3^2}{72} He_6(z) \right) \right] ,
$$ (cumulant-edgeworth)

where $\varphi$ is the standard normal density, the $\lambda_n$ are those of the sum, and

$$
He_3 = z^3 - 3z, \qquad He_4 = z^4 - 6z^2 + 3, \qquad He_6 = z^6 - 15z^4 + 45z^2 - 15 .
$$

The second correction contains $\lambda_4$ and also $\lambda_3^2$, because both are of the
order $q^{-1}$.

### Related expansions

Two other expansions also correct the normal density with Hermite polynomials.

The *Gram–Charlier series* has the same terms as the Edgeworth series but sorts them by the
degree of the polynomials {footcite:p}`eom-gram-charlier`. It converges only if the density falls
faster than $e^{-z^2/4}$ for large $|z|$, which excludes, for example, all distributions with
exponential tails {footcite:p}`blinnikov-1998`.

The *Gauss–Hermite series* uses the other common form of the polynomials,
$H_n(z) = 2^{n/2} He_n(\sqrt{2}\,z)$:

$$
f(z) = \varphi(z) \sum_{n=0}^{\infty} a_n H_n(z), \qquad
a_n = \frac{\sqrt{\pi}}{2^{n-1}\, n!} \int_{-\infty}^{\infty} \varphi(z)\, f(z)\, H_n(z)\, dz .
$$ (cumulant-gauss-hermite)

The factor $\varphi(z)$ in the integral suppresses the tails. The series therefore converges for many
more densities. In exchange, the coefficients $a_n$ are no longer simple combinations of
moments or cumulants, so `cumulant` does not provide them.
The series is used, for example, to describe the spectral lines of galaxies {footcite:p}`blinnikov-1998`.

| Expansion | Coefficients | Order of the terms | Behavior |
| --- | --- | --- | --- |
| Edgeworth | Cumulants | Powers of $q^{-1/2}$ | Can diverge, but the last term hints at the size of the error |
| Gram–Charlier | Cumulants or moments | Degree of the polynomial | Often diverges |
| Gauss–Hermite | Integrals with the weight $\varphi$ | Degree of the polynomial | Converges for many densities, but gives no estimate of the error |

Blinnikov and Moessner compare the three expansions and recommend the Edgeworth series to
estimate how far a distribution is from a normal one {footcite:p}`blinnikov-1998`.

Axilentra calculates all three: see the pages on the
[Edgeworth expansion](../probability/edgeworth_expansion.md), the
[Gram–Charlier expansion](../probability/gram_charlier_expansion.md), and the
[Gauss–Hermite series](../probability/gauss_hermite_series.md).

### Limits of the interpretation

The hierarchy of corrections has limits:

- It is useful near the normal distribution. For strongly different distributions,
  later terms need not be smaller than earlier ones.
- An approximation with a few terms is not always a density: it can be negative.
- The corrections cannot stop at some order above 2. By a theorem of Marcinkiewicz, if
  $K$ is a polynomial, its degree is at most 2 {footcite:p}`chevyrev-2026`. A distribution that is not
  normal therefore has infinitely many cumulants other than 0, if all of them exist.
- Zero skewness and zero excess kurtosis do not prove that a distribution is normal.
- A finite sample from a normal distribution has higher cumulants close to 0, not equal
  to 0.

### Uses in other fields

The view of cumulants as corrections is used in many fields. In statistical physics and quantum field theory,
cumulants appear as *connected correlation functions* {footcite:p}`tong-sft`. Normalized
cumulants up to order 6 help to locate phase transitions {footcite:p}`ladrem-2015`. In
cosmology, the Edgeworth series describes how the distribution of matter departs from a
normal one {footcite:p}`juszkiewicz-1995`. In signal processing, the cumulant of order 4
measures how far a signal is from a normal one {footcite:p}`hyvarinen-2000`.

### Values or population

The result describes the given values. As an estimate for the population from which
they were drawn, it is *biased*: on average, order 2 is too small by the factor
$(N-1)/N$. The *k-statistics* correct this bias, but have simple formulas only for low
orders; SciPy provides them up to order 4 {footcite:p}`scipy-kstat`. The difference
is small for large $N$.

### Rounding

The deviations are divided by the largest of them before the powers are taken. The
result is multiplied by the same number $n$ times. This avoids powers that are too
large or too small. A cumulant of high order is a small difference of large terms, so
its *relative* error can be large. The absolute error stays small compared with
$n!\,\max_i |x_i - \bar{x}|^n$.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $N$ values | $O(N n + n^2)$ |
| Auxiliary memory | $O(N)$, for the deviations and their powers |
| Input dimensions | Any number from 1 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** one `NaN` makes the result of its sample `NaN`.
  For orders from 2, an infinity does the same.
- **Constant values:** all cumulants from order 2 are 0.
- **Overflow:** if a cumulant or an intermediate sum of finite values exceeds about
  $1.8 \cdot 10^{308}$, the function raises `OverflowError`.
- **Extreme values:** high orders are dominated by a few extreme values and vary
  strongly between samples. Orders above 4 need a lot of data.
- **Execution:** the calculation runs on the CPU and needs all data in memory. There
  is no streaming interface.

## When, where, and why to use the method

Use cumulants when:

- you add independent quantities and need the spread or the asymmetry of the sum;
- you want to measure how far data are from a normal distribution;
- a model is described by its cumulants.

Avoid them, or take care, when:

- the sample is small or contains errors. Compare with
  [quantiles](quantile.md), which resist extreme values;
- the quantities depend on each other. Equation {eq}`cumulant-additivity` then fails;
- you need the usual estimate of a variance with the divisor $N - 1$. Use the
  [covariance matrix](covariance_matrix.md).

## Illustrations of the theory

```{figure} assets/cumulant_definition.svg
:alt: Bars of three distributions with mean 0 and variance 1. The symmetric two-point one has third cumulant 0 and fourth minus 2. The one with a long right tail has third cumulant 1.15 and fourth minus 0.67. The one with rare large values on both sides has third cumulant 0 and fourth 1.

Three distributions with the same mean and variance. The third cumulant shows the
asymmetry, and the fourth the rare large values.
```

```{figure} assets/cumulant_corrections.svg
:alt: Density of a standardized sum of eight exponential quantities, and three approximations. The normal density is too low at the peak and has its peak too far right. With the first correction the curve follows the exact density except for small errors, and with the second correction it almost covers it.

Equation {eq}`cumulant-edgeworth` for the sum of $q = 8$ independent quantities with an
exponential distribution. By {eq}`cumulant-sum`, $\lambda_3 = 2/\sqrt{8} \approx 0.71$ and
$\lambda_4 = 6/8 = 0.75$. The largest error falls
from 0.080 (normal) to 0.022 and 0.010. Near $z = -2.7$, both corrected curves are slightly
negative.
```

The figures on this page are calculated from constructed distributions, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/distribution_methods.py).

## Worked practical example

### Problem statement

A machine failed 0, 0, 0, and 4 times in four typical weeks. A factory has five such
machines that fail independently of one another. What are the mean, the variance,
and the skewness of the total number of failures per week? The data are constructed
for this example.

### Mathematical setup

The four values describe the distribution of one machine. The cumulants of the total
of $q = 5$ machines are five times those of one, by {eq}`cumulant-additivity`.

### Step-by-step mathematical solution

The mean is $\kappa_1 = 1$. The deviations are $-1, -1, -1, 3$, so

$$
\kappa_2 = \frac{1 + 1 + 1 + 9}{4} = 3, \qquad
\kappa_3 = \frac{-1 - 1 - 1 + 27}{4} = 6 .
$$

The total has the mean 5, the variance 15, and the third cumulant 30. Its skewness is
$30 / 15^{3/2} \approx 0.516$. The skewness of one machine is
$6 / 3^{3/2} \approx 1.155$, larger by the factor $\sqrt 5$.

The factory should expect 5 failures per week with a standard deviation of
$\sqrt{15} \approx 3.9$. Weeks far above the mean are more likely than weeks equally
far below, but the asymmetry is weaker than for one machine.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import cumulant

failures = [0, 0, 0, 4]
machines = 5

mean, variance, third = (machines * cumulant(failures, order) for order in (1, 2, 3))
skewness = third / variance**1.5
print(f"mean {mean:.1f}, variance {variance:.1f}, skewness {skewness:.3f}")

# Compare with the solution above; allow a few roundings in double precision.
assert math.isclose(mean, 5, rel_tol=1e-14)
assert math.isclose(variance, 15, rel_tol=1e-14)
assert math.isclose(skewness, 30 / 15**1.5, rel_tol=1e-14)
```

The example needs only Axilentra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
mean 5.0, variance 15.0, skewness 0.516
```

The numbers agree with the solution above.

```{figure} assets/cumulant_example.svg
:alt: Two bar charts of probabilities. Left, one machine: 0 failures with probability 0.75 and 4 with 0.25. Right, the total of five machines: 0, 4, 8, 12, 16 and 20 failures, most likely 4, with a tail to the right.

Distribution for one machine and for the total of five. The total is less asymmetric.
```

**How to read the figure.** The height of a bar is the probability of a number of failures per week. The left
plot shows the data: three of four weeks without a failure, and one with four. The right plot follows
from it for five machines. Its bars rise quickly and fall slowly, so it still has a longer tail to the
right, but it is closer to a symmetric shape than the left one.

## Advanced example: a reserve for 40 insurance claims

### Problem statement

A small insurer expects 40 claims next year. From earlier years, it knows the amounts of 2000
claims, in thousand euros. Which amount will the total exceed in only 1% of years?

The claims are simulated from a gamma distribution with a mean of 2, so the exact cumulants are
known. Most claims are small, and a few are very large.

The simple example computed the cumulants of a total. This one turns them into a decision, and
has to judge how reliable they are.

### Mathematical setup

By {eq}`cumulant-additivity`, the cumulants of the total of $q = 40$ independent claims are
$K_n = 40\,\kappa_n$. If the total were normal, 99% of the years would lie below
$K_1 + z \sqrt{K_2}$ with $z = 2.326$.

The first correction of the Edgeworth series, described above, adds the skewness
$\gamma = K_3 / K_2^{3/2}$ to the distribution function:
$F(x) \approx \Phi(x) - \frac{\gamma}{6}(x^2 - 1)\varphi(x)$. Setting $x = z + \delta$ and
requiring $F(x) = \Phi(z)$ gives, for small $\delta$,
$\delta \varphi(z) = \frac{\gamma}{6}(z^2-1)\varphi(z)$. So the corrected limit is

$$
K_1 + \left( z + \frac{z^2 - 1}{6}\, \gamma \right) \sqrt{K_2} .
$$ (cumulant-limit)

### Step-by-step mathematical solution

A gamma distribution with the shape $\tfrac12$ and the scale 4 has the cumulants
$\kappa_n = \tfrac12 \cdot 4^n\, (n-1)!$:

| Order $n$ | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| One claim, $\kappa_n$ | 2 | 8 | 64 | 768 |
| 40 claims, $K_n$ | 80 | 320 | 2560 | 30,720 |

The skewness of one claim is $64 / 8^{3/2} = 2.83$, and that of the total
$2.83 / \sqrt{40} = 0.447$. The standard deviation of the total is $\sqrt{320} = 17.9$.

- Normal approximation: $80 + 2.326 \cdot 17.9 = 121.6$.
- With the skewness: $(2.326^2 - 1)/6 \cdot 0.447 = 0.329$, so
  $80 + (2.326 + 0.329) \cdot 17.9 = 127.5$.

These are the exact values for the distribution. The insurer does not know them and uses the
cumulants of its 2000 claims, so its numbers differ somewhat.

### Reproduction with Python and Axilentra

```python
import math
import random

import numpy as np

from axilentra.statistics import cumulant, mean, quantile

generator = random.Random(14)
claims = np.array([generator.gammavariate(0.5, 4) for _ in range(2000)])
number = 40

average, variance, third, fourth = (number * cumulant(claims, n) for n in (1, 2, 3, 4))
skewness = third / variance**1.5
print(f"one claim: skewness {cumulant(claims, 3) / cumulant(claims, 2) ** 1.5:.2f}")
print(f"total:     skewness {skewness:.2f}")

z = 2.326  # 99% of a normal distribution lie below this value.
deviation = math.sqrt(variance)
normal = average + z * deviation
corrected = average + (z + (z**2 - 1) / 6 * skewness) * deviation
print(f"99% limit, normal approximation: {normal:.0f}")
print(f"99% limit, with the skewness:    {corrected:.0f}")

# Check: draw 40 claims 20,000 times.
totals = (
    np.array(generator.choices(claims.tolist(), k=number * 20_000)).reshape(-1, number).sum(axis=1)
)
print(f"99% limit, simulation:           {quantile(totals, 0.99):.0f}")
for name, limit in [("normal", normal), ("corrected", corrected)]:
    print(f"years above the {name} limit: {np.mean(totals > limit):.1%}")

# How reliable are the cumulants? Compare ten parts of the data.
parts = claims.reshape(10, 200)
for order, exact in [(2, 8), (3, 64), (4, 768)]:
    estimates = cumulant(parts, order, axis=1)
    print(
        f"order {order}: exact {exact}, parts of 200 claims {estimates.min():.0f} to {estimates.max():.0f}"
    )
```

### Results and example visualizations

The program prints:

```text
one claim: skewness 3.36
total:     skewness 0.53
99% limit, normal approximation: 128
99% limit, with the skewness:    135
99% limit, simulation:           135
years above the normal limit: 2.0%
years above the corrected limit: 0.9%
order 2: exact 8, parts of 200 claims 6 to 13
order 3: exact 64, parts of 200 claims 26 to 210
order 4: exact 768, parts of 200 claims 115 to 5446
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/cumulant_data.svg
:alt: Histogram of the 2000 claims with a logarithmic vertical axis. Most claims are below 2 thousand euros. The number falls steadily, and beyond 20 there are only single claims, up to 34.

Amounts of the 2000 known claims. The vertical axis is logarithmic, so that rare large claims
remain visible.
```

**How to read the figure.** The height of a bar shows how many claims had this amount, and each
step on the axis means ten times as many. Most claims are in the first bars. The few on the
right determine the higher cumulants, because their deviations enter with the third and the
fourth power.

#### The limits

```{figure} assets/cumulant_advanced.svg
:alt: Two plots. Left, histogram of 20,000 simulated totals with a longer tail to the right, the normal density as a line, and two vertical lines at the normal limit 128 and the corrected limit 135. Right, estimates of the cumulants of orders 2, 3, and 4 from ten parts of the data, divided by the exact value. Order 2 lies between 0.7 and 1.6, order 4 between 0.15 and 7.

Left: simulated totals of 40 claims and both limits. Right: cumulants from ten parts of 200
claims, relative to the exact ones.
```

**How to read the figure.** On the left, compare the bars with the curve of the normal
distribution. At the right end, the bars are higher: very expensive years are more frequent than
the curve claims. The second line, with the skewness, lies further to the right. On the right,
each point is an estimate from 200 claims, and 1 means exact. The points spread more for each
higher order.

**What this means for the insurer.**

- The normal approximation gives 128 thousand euros, but 2.0% of the simulated years exceed it,
  twice as many as intended. The corrected limit of 135 is exceeded in 0.9%, and it agrees with
  the simulation.
- The correction needed only one more number, the third cumulant.
- The simulation draws from the same 2000 claims. It confirms the formula, not the data. The
  exact limit is lower, about 127, because these 2000 claims happen to contain more large ones
  than expected.
- A fourth cumulant would not help here: from 200 claims, its estimates lie between 115 and 5446
  instead of 768.

**Before you use this with your own data:**

- Check whether the parts are independent. After a storm, many claims come together, and the
  cumulants of a total are then not the sums.
- Estimate the cumulants from parts of your data, as in the figure. If they differ strongly, do
  not use that order.
- Do not use the approximation for very rare events. For a limit of 0.01%, neither formula is
  reliable.
- The number of claims also varies in reality, which increases the risk.
- One unusually large claim in the data can dominate the third cumulant. Compute it with and
  without this claim.

## Tutorials

These tutorials use the method in practice, each with a simple and an advanced notebook:

- [Describing a distribution](../../tutorials/tutorial-05-shape-of-a-distribution.md): the mean,
  variance, and asymmetry of a total.
- [Sums of waiting times](../../tutorials/tutorial-16-sums-of-waiting-times.md): the density
  of a total, and how many measured cumulants to use.

## References and Further Reading

The Encyclopedia of Mathematics supports the definition, the additivity, and the
formulas for low orders. Its articles on the Edgeworth and Gram–Charlier series and
the article by Blinnikov and Moessner support the corrections to the normal distribution. The
latter is also the source for the Gauss–Hermite series and the comparison. The introduction of the
article by Chevyrev and others states the theorem of Marcinkiewicz. The lecture notes and the articles
by Ladrem, Juszkiewicz, and others are examples of applications, and so is the
tutorial by Hyvärinen and Oja. The SciPy documentation supports the statement on
k-statistics.

```{footbibliography}
```
