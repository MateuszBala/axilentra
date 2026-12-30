# Conversion between moments and cumulants

## Overview

Moments and [cumulants](cumulant.md) describe the same distribution in two ways. Moments are
averages of powers and are easy to measure. Cumulants add up for independent quantities and are easy
to calculate with. This method translates a list of one into a list of the other.

Use it if you do not have the data, but only their moments: from a report, a formula, or a
theory. The input is the list for the orders $1, 2, \dots, n$, and the result is a list of
the same length. You need the page on [cumulants](cumulant.md).

In Axilentra, the method identifier is `statistics.moment_cumulant_conversion` and the source
catalog entry is [E0365](../../IMPLEMENTATION_PROGRESS.md#e0365).

## Axilentra usage

```python
from axilentra.statistics import moment_cumulant_conversion

assert moment_cumulant_conversion([0, 1, 0, 3], "cumulants").tolist() == [0, 1, 0, 0]
assert moment_cumulant_conversion([0, 1, 0, 0], "moments").tolist() == [0, 1, 0, 3]
```

These are the moments and the cumulants of a standard normal distribution. The full signature is
`moment_cumulant_conversion(values, target, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is
available from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $m'_1, \dots, m'_n$ or $\kappa_1, \dots, \kappa_n$ | Moments or cumulants without gaps, starting with order 1 | $n \ge 1$ finite real numbers; order $k$ has the unit of the data to the power $k$ | Required |
| `target` | Not applicable | What to compute | `"cumulants"` or `"moments"` | Required; `values` are the other kind |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $\kappa_1, \dots, \kappa_n$ or $m'_1, \dots, m'_n$ | The other description | Array with $n$ numbers | Not applicable |

## Mathematical formulation

Let $\operatorname{E}$ be the average over the distribution. The moments are
$m'_n = \operatorname{E}[x^n]$, with $m'_0 = 1$. The cumulants $\kappa_n$ are defined by

$$
\sum_{n=0}^{\infty} m'_n \frac{t^n}{n!} = \exp\left( \sum_{n=1}^{\infty} \kappa_n \frac{t^n}{n!} \right) .
$$ (conversion-definition)

Comparing the powers of $t$ gives one equation for each order:

$$
m'_n = \sum_{k=1}^{n} \binom{n-1}{k-1} \kappa_k\, m'_{n-k} .
$$ (conversion-moments)

This computes the moments from the cumulants. The term with $k = n$ is $\kappa_n$, so the same equation
also gives the cumulants from the moments:

$$
\kappa_n = m'_n - \sum_{k=1}^{n-1} \binom{n-1}{k-1} \kappa_k\, m'_{n-k} .
$$ (conversion-cumulants)

Axilentra uses both equations, from order 1 upwards. The result of an order depends only on
the orders up to it.

## Theory and mathematical reasoning

### Origin of the recursion

Call the left side of {eq}`conversion-definition` $M(t)$ and the exponent $K(t)$, so $M = e^K$. The
derivative is $M' = K' M$. On the left, the coefficient of $t^{n-1}/(n-1)!$ is $m'_n$. On the right,
the product of two such series has the coefficient
$\sum_k \binom{n-1}{k-1} \kappa_k m'_{n-k}$. This is {eq}`conversion-moments`.

The first orders, written out, are {footcite:p}`eom-cumulant`

$$
\begin{aligned}
m'_1 &= \kappa_1 , & \kappa_1 &= m'_1 , \\
m'_2 &= \kappa_2 + \kappa_1^2 , & \kappa_2 &= m'_2 - m_1'^2 , \\
m'_3 &= \kappa_3 + 3\kappa_1\kappa_2 + \kappa_1^3 , & \kappa_3 &= m'_3 - 3 m'_1 m'_2 + 2 m_1'^3 .
\end{aligned}
$$

### Bell polynomials

The *complete Bell polynomials* $Y_n$ are defined by the same exponential
{footcite:p}`mathworld-bell`:

$$
\exp\left( \sum_{j=1}^{\infty} x_j \frac{t^j}{j!} \right) = \sum_{n=0}^{\infty} Y_n(x_1, \dots, x_n) \frac{t^n}{n!} .
$$

Comparing with {eq}`conversion-definition` shows that the moments are the Bell polynomials of the
cumulants:

$$
m'_n = Y_n(\kappa_1, \dots, \kappa_n) .
$$ (conversion-bell)

The recursion of the Bell polynomials, $Y_{n+1} = \sum_{j=0}^{n} \binom{n}{j} x_{j+1} Y_{n-j}$, is
{eq}`conversion-moments` with other names for the indices.

The coefficients count something. $Y_n$ has one term for each way to divide $n$ objects into groups, and
a group of the size $j$ contributes the factor $x_j$. Three objects can stay together ($x_3$), be divided
into a pair and a single one in three ways ($3 x_1 x_2$), or all be separate ($x_1^3$). This gives
$Y_3 = x_3 + 3 x_1 x_2 + x_1^3$, the formula for $m'_3$ above.

The reverse direction uses the logarithm instead of the exponential. In
$\log(1 + u) = u - u^2/2 + u^3/3 - \cdots$, a product of $k$ factors gets the coefficient
$(-1)^{k-1}/k$. So a division into $k$ groups counts $(-1)^{k-1} (k-1)!$ times:

$$
\kappa_n = \sum_{\text{divisions into groups}} (-1)^{k-1} (k-1)! \prod_{\text{groups}} m'_{\text{size}} .
$$ (conversion-partitions)

The number of divisions grows very quickly: 5 for $n = 3$, 4140 for $n = 8$. The recursion needs only
about $n^2$ steps. The tests of Axilentra use the sum over all divisions as an independent
check.

### Central moments

The central moments are the moments of $x - m'_1$. Shifting a quantity changes only its first cumulant.
To convert central moments, pass them with 0 in the first place. The result then has $\kappa_1 = 0$, and all
other cumulants are those of the original quantity.

### Not every list belongs to a distribution

The formulas accept any numbers. For example, the moments $1, 0$ give the variance
$0 - 1^2 = -1$, which no distribution has. The function does not check this.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ orders | $O(n^2)$ |
| Auxiliary memory | $O(n)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | No: each order needs the results of the lower ones |

- **Loss of digits:** if the mean is large compared with the standard deviation, the moments are huge and
  nearly cancel in {eq}`conversion-cumulants`. Rounding errors of the moments then dominate the
  result. Use central moments, or moments around a value near the mean. The advanced
  example shows the effect.
- **Order 0:** the moment $m'_0 = 1$ must not be part of the list. The function cannot notice this
  mistake: the moments 2, 8, 48 give the skewness 2, but 1, 2, 8, 48 give 4.
- **Central moments:** start the list with the first central moment, which is 0. Without it, the
  variance is taken for the mean, and all results are wrong without an error.
- **Missing values and infinities:** the function raises `ValueError`. If higher moments of a
  distribution do not exist, pass only the lower ones.
- **Overflow:** the function raises `OverflowError` if a result or an intermediate result exceeds
  about $1.8 \cdot 10^{308}$.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

## When, where, and why to use the method

Use the conversion when:

- you know only the moments, and need the variance, the skewness, or the moments of a sum;
- a theory gives cumulants, and you want to compare them with measured moments;
- you combine independent quantities: convert to cumulants, add them, and convert back.

Avoid it when:

- you have the data. Use [cumulant](cumulant.md), [skewness](skewness.md), or
  [kurtosis](kurtosis.md), which avoid the loss of digits;
- the moments are rounded and the mean is large;
- the quantities depend on one another. Their cumulants do not add up.

To get the skewness or the excess kurtosis from the cumulants, divide by a power of the variance:
$\lambda_3 = \kappa_3 / \kappa_2^{3/2}$ and $\lambda_4 = \kappa_4 / \kappa_2^2$. For example, the moments
2, 8, 48 give the cumulants 2, 4, 16, and the skewness $16 / 4^{3/2} = 2$.

## Illustrations of the theory

```{figure} assets/moment_cumulant_conversion_definition.svg
:alt: The five ways to divide three points into groups: all three together, three ways with a pair and a single point, and all separate. Below each is its contribution to the third moment.

The five ways to divide three objects into groups. The sum of the products below them is the third
moment, $m'_3 = \kappa_3 + 3\kappa_1\kappa_2 + \kappa_1^3$.
```

The figures of this section and of the simple example are drawn by a
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/shape_methods.py).

## Worked practical example

### Problem statement

A report about the number of calls per minute states the averages of the first four powers: 2, 6, 22, and
94\. The original data are not available. A Poisson distribution, which describes independent
random events, has the property that all its cumulants equal its mean. Do the numbers fit? The
numbers are constructed for this example.

### Mathematical setup

The input is $m' = (2, 6, 22, 94)$. If the distribution is a Poisson distribution, then
{eq}`conversion-cumulants` gives $\kappa_1 = \kappa_2 = \kappa_3 = \kappa_4 = 2$.

### Step-by-step mathematical solution

Work upwards from order 1:

$$
\begin{aligned}
\kappa_1 &= 2 , \\
\kappa_2 &= 6 - \kappa_1 m'_1 = 6 - 4 = 2 , \\
\kappa_3 &= 22 - (\kappa_1 m'_2 + 2 \kappa_2 m'_1) = 22 - (12 + 8) = 2 , \\
\kappa_4 &= 94 - (\kappa_1 m'_3 + 3 \kappa_2 m'_2 + 3 \kappa_3 m'_1) = 94 - (44 + 36 + 12) = 2 .
\end{aligned}
$$

All four cumulants are 2. The report fits a Poisson distribution, as far as four numbers can
show it.

### Reproduction with Python and Axilentra

```python
from axilentra.statistics import moment_cumulant_conversion

moments = [2, 6, 22, 94]
cumulants = moment_cumulant_conversion(moments, "cumulants")
print("cumulants:", cumulants.tolist())
print("moments:  ", moment_cumulant_conversion(cumulants, "moments").tolist())

assert cumulants.tolist() == [2, 2, 2, 2]
```

### Results and example visualizations

The program prints:

```text
cumulants: [2.0, 2.0, 2.0, 2.0]
moments:   [2.0, 6.0, 22.0, 94.0]
```

The numbers agree with the solution above, and the way back gives the original moments.

```{figure} assets/moment_cumulant_conversion_example.svg
:alt: Two bar charts. Left, the moments of orders 1 to 4: 2, 6, 22 and 94. Right, the cumulants: all 2.

The data, four moments, and the result, four cumulants.
```

**How to read the figure.** Both plots describe the same distribution. The moments on the left grow
quickly, and it is hard to see anything in them. The equal bars on the right are the mark of a
Poisson distribution.

## Advanced example: two reports with a large offset

### Problem statement

An electronic device heats up while it runs. One report describes the room temperature in kelvin, and
another one the additional heating of the device. Both contain only the first four moments, with
six significant digits. What are the variance and the third and fourth cumulants of the temperature of the
device, which is the sum of both?

The data are simulated, so the answer can be checked. The difficulty is that six digits
seem precise but are not enough here.

### Mathematical setup

If both quantities are independent, their cumulants add up: convert both reports to
cumulants and add them. The room temperature is about 293 K with a standard deviation of only
0.5 K.

### Step-by-step mathematical solution

The simulated distributions are shifted gamma distributions. A gamma distribution with the shape
$a$ and the scale $b$ has $\kappa_n = a\, b^n (n-1)!$. For the room, $a = 4$ and $b = 0.25$ after the
factor 0.5, and for the heating, $a = 2$ and $b = 0.4$:

| Order | 2 | 3 | 4 |
| --- | --- | --- | --- |
| Room | 0.25 | 0.125 | 0.094 |
| Heating | 0.32 | 0.256 | 0.307 |
| Sum | 0.57 | 0.381 | 0.401 |

Now consider the rounding. The second moment of the room is about $293^2 = 85{,}849$ plus the variance 0.25.
With six digits, it is known only up to 0.05. The mean, $293.011$, is known up to $0.0005$, which
changes its square by $0.3$. So the variance from this report has an error of up to about 0.35 and is
useless. For the third and fourth order, the terms are of the size
$293^3 \approx 2.5 \cdot 10^7$ and $293^4 \approx 7 \cdot 10^9$, and the errors are still worse.

The remedy is to report the moments of $x - 293$. They are small, so six digits are plenty. Only the
mean must be shifted back at the end.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import moment_cumulant_conversion

generator = np.random.default_rng(12)
room = 293 + 0.5 * (generator.gamma(4, 0.5, 4000) - 2)  # temperature in kelvin
heating = generator.gamma(2, 0.4, 4000)  # rise in the device, in kelvin

# The two reports contain only these numbers.
powers = np.arange(1, 5)
report_room = [float(np.mean(room**n)) for n in powers]
report_heating = [float(np.mean(heating**n)) for n in powers]
print("room:   ", " ".join(f"{m:.6g}" for m in report_room))
print("heating:", " ".join(f"{m:.6g}" for m in report_heating))

# Reports round. Compare raw moments with moments around 293 K, six digits each.
shifted = [float(np.mean((room - 293) ** n)) for n in powers]


def add(first, second):
    parts = [
        moment_cumulant_conversion([float(f"{m:.6g}") for m in p], "cumulants")
        for p in (first, second)
    ]
    return parts[0] + parts[1]


def show(name, cumulants):
    print(f"{name:22}", " ".join(f"{value:10.4g}" for value in cumulants))


from_raw = add(report_room, report_heating)
from_shifted = add(shifted, report_heating)
from_shifted[0] += 293  # Shifting back changes only the mean.
total = room + heating
center = total.mean()
direct = moment_cumulant_conversion(
    [0.0, *(np.mean((total - center) ** n) for n in powers[1:])], "cumulants"
)
direct[0] = center
print("cumulants of the total      mean   variance      third     fourth")
show("from raw moments", from_raw)
show("from moments around 293", from_shifted)
show("from the added data", direct)
```

### Results and example visualizations

The program prints:

```text
room:    293.011 85855.9 2.51569e+07 7.37132e+09
heating: 0.801443 0.953039 1.49504 2.88602
cumulants of the total      mean   variance      third     fourth
from raw moments            293.8     0.7646     -88.86  3.299e+04
from moments around 293      293.8     0.5712     0.3622     0.3256
from the added data         293.8     0.5785     0.3835     0.4276
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/moment_cumulant_conversion_data.svg
:alt: Two histograms. Left, the room temperature between 292 and 296 kelvin with a tail to the right. Right, the heating between 0 and 4 kelvin with a longer tail to the right.

The 4000 simulated values behind each report. The reports contain only four numbers each.
```

**How to read the figure.** Look at the horizontal axes. The room temperature varies by a few kelvin, but
all its values are close to 293. The moments therefore consist almost entirely of powers of 293.

#### The cumulants of the total

```{figure} assets/moment_cumulant_conversion_advanced.svg
:alt: The absolute error of the cumulants of orders 2, 3 and 4 on a logarithmic scale. From raw moments, the errors are 0.2, 89 and 33 thousand. From moments around 293, they are below 0.1.

Difference from the cumulants of the simulated distributions. The vertical axis is logarithmic.
```

**How to read the figure.** The lower a bar, the better. With the raw moments, the error grows by several
powers of ten with each order. With the moments around 293, it stays below 0.1 for every order.

**What this means for the device.**

- From the raw moments, the third cumulant is $-89$ and the fourth $33{,}000$. They are
  pure rounding errors, although the function calculated correctly.
- From the moments around 293, the cumulants agree with the exact ones up to the random scatter of 4000
  values.
- The last line uses the added values directly. It differs slightly, because the two simulated
  samples are not perfectly uncorrelated. The reports do not contain this information.

**Before you use this with your own data:**

- Compare the mean with the standard deviation. If the ratio is $r$, order $n$ loses about
  $n \log_{10} r$ digits.
- Ask for central moments, or for moments around a round number near the mean.
- Check whether a negative variance or an excess kurtosis below $-2$ comes out. Both are
  impossible and show that the digits are not sufficient.
- Make sure that the quantities are independent before you add cumulants. A device that heats
  the room is not independent of it.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Measuring the shape of data](../../tutorials/tutorial-10-measuring-shape.md): the skewness of a
  sum from moments in a report.

## References and Further Reading

The Encyclopedia of Mathematics gives the formulas for the first orders in both directions. MathWorld
defines the complete Bell polynomials and states their recursion and their relation to the
moments. The remaining steps are derived on this page.

```{footbibliography}
```
