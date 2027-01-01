# Normal inverse Gaussian distribution

## Overview

You know the distribution of daily returns. What is the distribution of monthly ones? For most distributions
with heavy tails, there is no simple answer, because a sum of such values has another shape. The normal
inverse Gaussian distribution is an exception: the sum of independent values is again in the family, and its
parameters follow from a simple addition.

It describes data with moderately heavy tails and a skew. It has four parameters, and its mean, variance,
and kurtosis have short formulas. This makes it a good first choice within the [generalized hyperbolic
family](generalized_hyperbolic_distribution.md), of which it is the member with the order −0.5.

The name comes from its construction: a *normal* distribution whose variance is random and has the *inverse
Gaussian* distribution.

Two traps are explained below: parameters from papers must be multiplied by the scale, and for a sum of $n$
days, *all* parameters change, not only the width.

You need the idea of a mean and of a variance. The page of [Student's
t-distribution](student_t_distribution.md) explains how to work with a distribution object and with the
three functions that evaluate it.

In Axilentra, the method identifier is `probability.normal_inverse_gaussian_distribution` and the source
catalog entry is [C0431](../../IMPLEMENTATION_PROGRESS.md#c0431).

## Axilentra usage

The function needs SciPy, which the `scipy` extra installs:

```bash
python -m pip install "axilentra[scipy]"
```

```python
from axilentra.probability import distribution_cumulative, normal_inverse_gaussian_distribution

distribution = normal_inverse_gaussian_distribution(tail=5, skew=3)
assert round(distribution_cumulative(distribution, 0.75), 6) == 0.555697
```

The point 0.75 is the mean of this distribution. More than half of the values are below it, because the
right tail is longer.

The full signature is
`normal_inverse_gaussian_distribution(tail, skew, *, location=0, scale=1, backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0.

Pass the result to `distribution_density`, `distribution_cumulative`, or `distribution_quantile`. The page
of [Student's t-distribution](student_t_distribution.md) describes these functions, and how to calculate
small probabilities on the right side. To mirror this distribution, change the signs of `skew` and
`location`.

**Parameters from a paper.** Most sources give $\alpha$, $\beta$, $\delta$, and $\mu$. Multiply the first
two by $\delta$:

```python
alpha, beta, delta, mu = 50, -5, 0.01, 0.001
daily = normal_inverse_gaussian_distribution(
    tail=alpha * delta, skew=beta * delta, location=mu, scale=delta
)
print(daily)
```

```text
normal_inverse_gaussian_distribution(tail=0.5, skew=-0.05, location=0.001, scale=0.01, backend='scipy')
```

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `tail` | $a = \alpha \delta$ | How light the tails are: a *smaller* number means heavier tails | From 0.01 to 10,000, no unit | Required |
| `skew` | $b = \beta \delta$ | Which side is longer: positive for the right one | At most 99% of `tail` in size, no unit | Required |
| `location` | $\mu$ | Shift. The mean only for `skew=0` | A finite number, unit of the data | 0 |
| `scale` | $\delta$ | Width. Not the standard deviation | A finite number above 0, unit of the data | 1 |
| `backend` | Not applicable | Implementation that performs the calculation | `"scipy"` | `None`: `"scipy"` |
| Result | Not applicable | Distribution for the three functions | A `Distribution` with a name, parameters, and a backend | Not applicable |

A `tail` of 0 or less raises `ValueError`, and so does a `skew` of the size of `tail` or larger. For other
values outside the table, the distribution exists, but the results of SciPy were not checked there. The
function raises `UnsupportedCapabilityError` then.

## Mathematical formulation

For $\mu = 0$ and $\delta = 1$, let $g = \sqrt{a^2 - b^2}$ and $r = \sqrt{1 + x^2}$. The density is

$$
f(x) = \frac{a \, K_1(a r)}{\pi \, r} \; e^{g + b x} .
$$ (ni-density)

$K_1$ is a *modified Bessel function of the second kind*, a special function that computers know like the
sine. It is positive and decreases. For another location and scale, replace $x$ by $(x - \mu)/\delta$ and
divide the density by $\delta$.

The mean, the variance, the [skewness](../statistics/skewness.md), and the
{term}`excess kurtosis <kurtosis>` are

$$
E[X] = \mu + \delta \, \frac{b}{g} , \qquad
\operatorname{Var}(X) = \delta^2 \, \frac{a^2}{g^3} , \qquad
\text{skewness} = \frac{3 b}{a \sqrt{g}} , \qquad
\text{excess kurtosis} = \frac{3}{g} \left( 1 + \frac{4 b^2}{a^2} \right) .
$$ (ni-moments)

Scott, Würtz, Dong, and Tran give the density in the equation (28) and the mean and the variance in (34) and
(35), with $\alpha$, $\beta$, and $\delta$ {footcite:p}`scott-2011`. Navas-Palencia collects the properties
and shows how to calculate the cumulative probability {footcite:p}`navas-palencia-2025`.

## Theory and mathematical reasoning

### A normal distribution with a random variance

Draw a variance $W$ at random, and then a normal value whose variance *and* mean depend on it:

$$
X = \mu + \beta W + \sqrt{W} \, Z ,
$$ (ni-mixture)

where $Z$ is standard normal and independent of $W$. Days with a large $W$ produce the extreme values. For
$\beta < 0$, these days also have a lower mean. This describes the experience that wild days on a market are
more often bad ones.

$W$ has the inverse Gaussian distribution with the mean $\delta / \gamma$ and the shape $\delta^2$, where
$\gamma = \sqrt{\alpha^2 - \beta^2}$. This is the distribution of the time that a randomly moving point with
a constant drift needs to reach a certain distance for the first time. The distance grows with $\delta$.

### Why sums stay in the family

The explanation with the random motion already contains the reason. To cover the distance
$\delta_1 + \delta_2$, the point first covers $\delta_1$ and then $\delta_2$. The two times are independent,
and the total time is their sum. So inverse Gaussian times with the same $\gamma$ add up to an inverse
Gaussian time, and their distances add up. The normal parts add up too.

For a formal proof, use the *moment generating function* $M(t) = E[e^{t X}]$. For independent values, the
functions of the sum multiply. For the inverse Gaussian distribution,
$E[e^{s W}] = e^{\delta (\gamma - \sqrt{\gamma^2 - 2 s})}$. For a given $W$, $X$ is normal, so its function
is $e^{\mu t + (\beta t + t^2/2) W}$. Put $s = \beta t + t^2/2$. Because
$\gamma^2 - 2 \beta t - t^2 = \alpha^2 - (\beta + t)^2$,

$$
M(t) = \exp\!\left( \mu t + \delta \left( \gamma - \sqrt{\alpha^2 - (\beta + t)^2} \right) \right) .
$$ (ni-generating)

The parameters $\mu$ and $\delta$ appear only as factors in the exponent. If two values have the same
$\alpha$ and $\beta$, multiplying their functions adds $\mu$ and $\delta$. The result has the same form
again.

So the sum of $n$ independent values with the same distribution has the parameters $\alpha$, $\beta$,
$n \delta$, and $n \mu$. In the arguments of the function, this means

$$
\text{tail} \to n a , \qquad \text{skew} \to n b , \qquad
\text{location} \to n \mu , \qquad \text{scale} \to n \delta .
$$ (ni-sum)

*All four* are multiplied by $n$. This looks strange: the width of a sum should grow only like $\sqrt{n}$.
It does. The standard deviation is $\delta \, a / g^{3/2}$. Here $\delta$ and $a$ grow like $n$, and
$g^{3/2}$ grows like $n^{3/2}$. The quotient grows like $\sqrt{n}$.

By {eq}`ni-moments`, the excess kurtosis of the sum is $1/n$ of the original one, and the skewness
$1/\sqrt{n}$. So sums come closer to the normal distribution, and this distribution says exactly how fast.

### Where the formulas for the mean and the variance come from

The logarithm of {eq}`ni-generating` is
$K(t) = \mu t + \delta \gamma - \delta \sqrt{\alpha^2 - (\beta + t)^2}$. Its first derivative at 0 is the
mean, and its second one the variance:

$$
K'(0) = \mu + \frac{\delta \beta}{\gamma} , \qquad
K''(0) = \frac{\delta \alpha^2}{\gamma^3} .
$$

With $a = \alpha \delta$, $b = \beta \delta$, and $g = \gamma \delta$, this is {eq}`ni-moments`. The third
and fourth derivatives give the skewness and the kurtosis in the same way.

### How heavy the tails are

Far from the center, for the scale 1, the density decreases like $|x|^{-3/2} e^{-(a - b)|x|}$ on the right
and like $|x|^{-3/2} e^{-(a + b)|x|}$ on the left. This is slower than for the normal distribution and
faster than for [Student's t-distribution](student_t_distribution.md). The mean, the variance, and all
averages of higher powers exist.

Two limits show the range of the family. For a `tail` close to 0 and no skew, the distribution approaches
the Cauchy distribution, which has no mean. For a very large `tail` with the scale $s \sqrt{\text{tail}}$
and no skew, it approaches the normal distribution with the standard deviation $s$.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | Proportional to the number of points, but with a large factor for the cumulative probability and the quantile |
| Auxiliary memory | Proportional to the number of points |
| Input dimensions | Any for the points. One distribution per call |
| Processes arrays in bulk | Only the density |

- **Slow cumulative probabilities:** SciPy integrates the density for each point separately. [On our
  computer](../../guide/performance.md#times-on-the-theory-pages), 20,000 cumulative probabilities took
  0.8 seconds, and 1,000 quantiles 0.5 seconds. For a long list of random numbers, use {eq}`ni-mixture`
  instead of quantiles. The function `wald` of NumPy draws $W$.
- **Threads:** cumulative probabilities and quantiles in several threads run one after the other.
- **Rare refusals:** for a few ordinary parameters, SciPy cannot integrate the density, and the function raises
  `UnsupportedCapabilityError`. This happened for 2 of about 180,000 random parameters. A tiny change of a
  parameter, such as 0.0001%, usually helps.
- **Mirroring:** if $X$ has the parameters $b$ and $\mu$, then $-X$ has $-b$ and $-\mu$.
- **Another unit:** if you multiply the data by a positive number, multiply `location` and `scale` by it
  too. `tail` and `skew` stay.
- **Sums:** they stay in the family only for *independent* values with the same $\alpha$ and $\beta$.
  Different $\alpha$ or $\beta$ give another distribution.
- **Same results as the larger family:** the results equal those of the [generalized hyperbolic
  distribution](generalized_hyperbolic_distribution.md) with the order −0.5, and the limits of the
  parameters are the same.
- **Accuracy:** SciPy integrates the density for each cumulative probability. In our comparison with
  calculations in high precision, this probability was wrong by up to $3 \cdot 10^{-9}$. The density was
  correct to about 11 digits.
- **Parameters are not estimated:** the functions evaluate a distribution that you describe.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Passing $\alpha$ and $\beta$ of a paper as `tail` and `skew`.* For $\alpha = 50$ and $\delta = 0.01$,
  `tail` is 0.5 and not 50. With 50, the tails are nearly normal, and the distribution is much too narrow.
- *Changing only `location` and `scale` for a sum.* All four parameters are multiplied by the number of
  values.
- *Multiplying the daily limit by $\sqrt{n}$.* This is right for the standard deviation, but not for limits
  of a distribution with heavy tails.
- *Expecting heavier tails for a larger `tail`.* It is the opposite.
- *Reading `scale` as the standard deviation, or `location` as the mean.* Use {eq}`ni-moments`.

## When, where, and why to use the method

Use the distribution when:

- you add up independent values, such as daily returns to monthly ones;
- the data have semi-heavy tails and a skew;
- you want to calculate parameters from the mean, the variance, the skewness, and the kurtosis by simple
  formulas.

Avoid it, or take care, when:

- the values are not independent. Wild days often come in groups, and then the sum has heavier tails than
  {eq}`ni-sum` says;
- extreme values are so common that the tails decrease like a power. Use [Student's
  t-distribution](student_t_distribution.md);
- the tails are lighter than normal. The excess kurtosis is always positive here;
- the skew is strong but the tails are light. By {eq}`ni-moments`, the excess kurtosis is always larger than
  $\frac{5}{3}$ times the square of the skewness.

## Illustrations of the theory

```{figure} assets/normal_inverse_gaussian_distribution_definition.svg
:alt: Left, three densities with the skew 0 and the standard deviation 1 for the tails 0.5, 3, and 100. The smaller the tail, the higher and narrower the peak. The curve for 100 looks like the normal distribution. Right, sums of 1, 5, and 21 values with the tail 0.5 and the skew minus 0.25, each divided by its standard deviation and centered. The curve for one value has a very high peak right of 0. The curve for 21 values is nearly the dashed normal curve, but still a little shifted to the right.

Left: the effect of `tail` for the same standard deviation. Right: sums of 1, 5, and 21 independent values,
standardized.
```

The right plot shows {eq}`ni-sum`. All three curves belong to the same family. With more values, the shape
approaches the normal one, but a part of the skew remains.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py).

## Worked practical example

### Problem statement

A paper describes the weekly result of a shop, in thousands, by a normal inverse Gaussian distribution with
$\alpha = 1.25$, $\beta = 0.75$, $\delta = 4$, and $\mu = -3$. What are the mean and the standard deviation
of one week? And which distribution has the result of two independent weeks? The numbers are constructed for
this example.

### Mathematical setup

The arguments are $a = 1.25 \cdot 4 = 5$, $b = 0.75 \cdot 4 = 3$, the location −3, and the scale 4. Then
$g = \sqrt{25 - 9} = 4$.

### Step-by-step mathematical solution

*One week.* By {eq}`ni-moments`,

$$
E[X] = -3 + 4 \cdot \frac{3}{4} = 0 , \qquad
\operatorname{Var}(X) = 16 \cdot \frac{25}{64} = 6.25 , \qquad
\text{excess kurtosis} = \frac{3}{4} \left( 1 + \frac{36}{25} \right) = 1.83 .
$$

So the shop earns nothing on average, and the standard deviation is 2.5 thousand. The location −3 looks like
a loss, but it is not the mean. The scale 4 is not the standard deviation.

*Two weeks.* By {eq}`ni-sum`, all four arguments double: $a = 10$, $b = 6$, the location −6, and the
scale 8. Now $g = 8$, so the mean is $-6 + 8 \cdot \frac{6}{8} = 0$ and the variance is
$64 \cdot \frac{100}{512} = 12.5$. This is twice the variance of one week, as it must be for independent
weeks. The excess kurtosis is $1.83/2 = 0.915$.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.probability import (
    distribution_cumulative,
    distribution_quantile,
    normal_inverse_gaussian_distribution,
)

alpha, beta, delta, mu = 1.25, 0.75, 4, -3


def sum_of_weeks(weeks):
    return normal_inverse_gaussian_distribution(
        tail=weeks * alpha * delta,
        skew=weeks * beta * delta,
        location=weeks * mu,
        scale=weeks * delta,
    )


print("weeks  mean  deviation  P(loss)    1%    99%")
for weeks in (1, 2):
    result = sum_of_weeks(weeks)
    a, b, location, scale = (
        result.parameters[name] for name in ("tail", "skew", "location", "scale")
    )
    g = math.sqrt(a**2 - b**2)
    mean, variance = location + scale * b / g, scale**2 * a**2 / g**3
    low, high = distribution_quantile(result, [0.01, 0.99])
    loss = distribution_cumulative(result, 0)
    print(f"{weeks:5} {mean:5.1f} {math.sqrt(variance):10.2f} {loss:8.1%} {low:5.1f} {high:6.1f}")
    # Compare with the solution above.
    assert math.isclose(mean, 0, abs_tol=1e-12)
    assert math.isclose(variance, 6.25 * weeks, rel_tol=1e-12)
```

The example needs the `scipy` extra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
weeks  mean  deviation  P(loss)    1%    99%
    1   0.0       2.50    55.6%  -4.6    7.5
    2   0.0       3.54    54.1%  -6.9   10.0
```

The means and the standard deviations agree with the solution above. A loss is more probable than a gain,
although the mean is 0, because the rare good weeks are better than the rare bad ones are bad.

```{figure} assets/normal_inverse_gaussian_distribution_example.svg
:alt: Left, the density of the weekly result from minus 9 to 14 thousand. The peak is near minus 1, and the right tail is longer. The area below 0, 55.6 percent, is shaded. Dashed lines mark the location at minus 3 and the mean at 0. Right, the densities for one and for two weeks. The second one is lower, wider, and more symmetric, and both have the mean 0.

Left: the result of one week with the probability of a loss. Right: one week and the sum of two weeks.
```

**How to read the figure.** On the left, the location −3 is far from the peak and from the mean. On the
right, the sum is wider, but not twice as wide.

## Advanced example: from daily to monthly limits

### Problem statement

The daily returns of a fund follow a normal inverse Gaussian distribution. A paper gives $\alpha = 50$,
$\beta = -5$, $\delta = 0.01$, and $\mu = 0.001$. *Which loss is exceeded in only 1% and 0.1% of the months
with 21 trading days?*

The simple example added two values. Here, we compare the exact sum with two shortcuts that are common in
practice: a normal distribution for the month, and the daily limit multiplied by $\sqrt{21}$. The parameters
are constructed for this example, and the days are independent.

### Mathematical setup

By {eq}`ni-sum`, the month has $a = 21 \cdot 50 \cdot 0.01 = 10.5$, $b = -1.05$, the location $0.021$, and
the scale $0.21$.

The normal distribution gets the mean and the variance of the month. For the second shortcut, take the
difference between the daily limit and the daily mean, multiply it by $\sqrt{21}$, and add the mean of the
month.

### Step-by-step mathematical solution

*One day.* $\gamma = \sqrt{2500 - 25} = 49.75$. The mean is $0.001 - 0.01 \cdot 5 / 49.75 = -0.000005$,
which is practically zero. The standard deviation is $\sqrt{0.01 \cdot 2500 / 49.75^3} = 1.42\%$. With
$g = \gamma \delta = 0.4975$, the excess kurtosis is $3 \cdot 1.04 / 0.4975 = 6.27$. So the daily tails are
clearly heavy.

*The month.* The standard deviation is $1.42\% \cdot \sqrt{21} = 6.53\%$, and the excess kurtosis is only
$6.27 / 21 = 0.30$. So the shape of the month is much closer to normal than that of the day. The normal
distribution is therefore a small mistake, and the daily limit multiplied by $\sqrt{21}$, which keeps the
daily shape, is a large one.

*Check.* The program simulates 200,000 months from single days with {eq}`ni-mixture`, without the function
of this page.

### Reproduction with Python and Axilentra

```python
from statistics import NormalDist

import numpy as np

from axilentra.probability import distribution_quantile, normal_inverse_gaussian_distribution

alpha, beta, delta, mu = 50, -5, 0.01, 0.001
gamma = np.sqrt(alpha**2 - beta**2)
mean = mu + delta * beta / gamma
deviation = np.sqrt(delta * alpha**2 / gamma**3)
days = 21


def sum_of_days(count):
    return normal_inverse_gaussian_distribution(
        tail=count * alpha * delta,
        skew=count * beta * delta,
        location=count * mu,
        scale=count * delta,
    )


day, month = sum_of_days(1), sum_of_days(days)
probabilities = np.array([0.01, 0.001])
normal = NormalDist(days * mean, np.sqrt(days) * deviation)
daily = distribution_quantile(day, probabilities)
limits = {
    "exact sum": distribution_quantile(month, probabilities),
    "normal": np.array([normal.inv_cdf(p) for p in probabilities]),
    "root of 21": days * mean + np.sqrt(days) * (daily - mean),
}

# Simulate single days, each with its own random variance, and add them up.
generator = np.random.default_rng(12)
variances = generator.wald(delta / gamma, delta**2, (200_000, days))
noise = generator.standard_normal(variances.shape)
months = (mu + beta * variances + np.sqrt(variances) * noise).sum(axis=1)
shares = {name: np.mean(months[:, None] < row, axis=0) for name, row in limits.items()}

print(f"standard deviation: {deviation:.2%} per day, {np.sqrt(days) * deviation:.2%} per month")
print("            limit for        share of months below")
print("               1%     0.1%      1%     0.1%")
for name, row in limits.items():
    line = f"{name:10}" + "".join(f" {limit:7.1%}" for limit in row)
    print(line + "".join(f" {share:7.2%}" for share in shares[name]))
```

### Results and example visualizations

The program prints:

```text
standard deviation: 1.42% per day, 6.53% per month
            limit for        share of months below
               1%     0.1%      1%     0.1%
exact sum   -16.0%  -22.4%   1.02%   0.11%
normal      -15.2%  -20.2%   1.34%   0.24%
root of 21  -19.8%  -35.9%   0.27%   0.00%
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/normal_inverse_gaussian_distribution_data.svg
:alt: Two histograms with logarithmic axes. Left, simulated daily returns from minus 13 to 13 percent with a sharp peak. The curve of the daily distribution follows the bars, and the normal curve falls much faster. Right, simulated monthly returns from minus 38 to 36 percent. The curve of the calculated sum follows the bars, and the normal curve is close to it but too low in the tails, mostly in the left one.

Left: single days. Right: sums of 21 days. In both plots, the dashed line is the normal distribution with
the same mean and standard deviation.
```

**How to read the figure.** On the left, the distance between the normal curve and the bars is large. On the
right, it is small, but still visible, mostly on the side of the losses. The solid line on the right was not
fitted. It follows from the daily parameters.

#### The monthly limits

```{figure} assets/normal_inverse_gaussian_distribution_advanced.svg
:alt: Bars in two groups, for the wanted shares 1 and 0.1 percent. The height is the share of simulated months below the limit, divided by the wanted share. The exact sum gives 1.02 and 1.09, the normal distribution 1.34 and 2.35, and the daily limit multiplied by the root of 21 gives 0.27 and almost 0. A dashed line marks the goal, 1.

Share of simulated months below each limit, divided by the wanted share.
```

**How to read the figure.** Bars above the line mean that large losses happen more often than promised. Bars
below it mean that the limit is too careful. Only the exact sum is close to the line for both probabilities.

**What this means for the fund.**

- The exact limits are −16.0% and −22.4%. They need only the daily parameters.
- The normal distribution is a little too optimistic at 1% and clearly at 0.1%, where the limit is exceeded
  about 2.4 times as often as promised.
- The daily limit multiplied by $\sqrt{21}$ is far too careful. For 0.1%, it gives −35.9% instead of −22.4%.

**Before you use this with your own data:**

- Check whether the days are independent. In real markets, wild days follow each other, and a month can then
  have much heavier tails than calculated here.
- Monthly returns are the sum of daily ones only for *logarithmic* returns. For ordinary returns, the sum is
  an approximation.
- Multiply all four parameters. If you change only one of them, nothing warns you. Compare the standard
  deviation with $\sqrt{n}$ times the daily one as a check.
- Estimate the parameters from daily data. A few dozen months say almost nothing about a limit for 0.1%.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Distributions with heavy tails](../../tutorials/tutorial-19-distributions-with-heavy-tails.md):
  the limit for a month from the distribution of a day, in the advanced notebook.

## References and Further Reading

Scott, Würtz, Dong, and Tran define the distribution in the section 6.1 as a member of the generalized
hyperbolic family. Take care with their equation (37) for the fourth moment: the term $\beta^2$ in the
brackets must be $4 \beta^2$. Also with this correction, it gives the fourth {term}`cumulant`, and not the
average of $(X - E[X])^4$. Navas-Palencia describes the construction of the distribution and the integrals
for the cumulative probability in the section 2.

```{footbibliography}
```
