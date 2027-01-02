# Student's t-distribution

## Overview

Many measured quantities look normally distributed in the middle, but extreme values are much more common
than the normal distribution says. Returns of shares and errors of cheap sensors are examples. Such
distributions have *heavy tails*: the probability of a value far from the center decreases slowly.

Student's t-distribution is the simplest one with this property. It is symmetric, and one additional number,
the *degrees of freedom*, sets how heavy the tails are. For few degrees of freedom, extreme values are
common. For many, the distribution is practically the normal one.

You give the parameters and get a distribution. Three functions then answer the usual questions: how dense
the values are at a point, how probable a value up to a point is, and which value is exceeded with a given
probability.

Two mistakes are common, and this page explains both. The scale is *not* the standard deviation. And small
probabilities on the right side lose their digits if you calculate them as 1 minus the rest.

You need the idea of a probability and of a standard deviation. The page explains everything else. This page
also describes the three functions in detail, because they work in the same way for all distributions.

In Axilentra, the method identifier is `probability.student_t_distribution` and the source catalog entry is
[C0648](../../IMPLEMENTATION_PROGRESS.md#c0648).

## Axilentra usage

The function needs SciPy, which the `scipy` extra installs:

```bash
python -m pip install "axilentra[scipy]"
```

```python
from axilentra.probability import (
    distribution_cumulative,
    distribution_density,
    distribution_quantile,
    student_t_distribution,
)

distribution = student_t_distribution(4)
assert round(distribution_density(distribution, 0), 3) == 0.375
assert round(distribution_cumulative(distribution, 1.5), 3) == 0.896
assert round(distribution_quantile(distribution, 0.95), 3) == 2.132
```

The full signature is `student_t_distribution(degrees_of_freedom, *, location=0, scale=1, backend=None)`.
See the [API reference](../../api/probability.md) for accepted types and errors. The function is available
from version 0.5.0.

### A distribution is an object

`student_t_distribution` calculates nothing yet. It checks the parameters and returns a `Distribution`: a
small object that stores the name, the parameters, and the backend.

```python
print(distribution)
print(distribution.parameters)
```

```text
student_t_distribution(degrees_of_freedom=4.0, location=0.0, scale=1.0, backend='scipy')
{'degrees_of_freedom': 4.0, 'location': 0.0, 'scale': 1.0}
```

You cannot change such an object. Create a new one for other parameters. Two objects are equal if their
name, parameters, and backend are equal, so `student_t_distribution(4) == student_t_distribution(4.0)` is
true. The backend is chosen when you create the distribution, and all later calls use it.

The other functions that create a distribution work in the same way: the [skewed
t-distribution](skewed_student_t_distribution.md), the [generalized error
distribution](generalized_error_distribution.md), the [Johnson SU distribution](johnson_su_distribution.md),
the [generalized hyperbolic distribution](generalized_hyperbolic_distribution.md), the [normal inverse Gaussian
distribution](normal_inverse_gaussian_distribution.md), and the [stable distribution](stable_distribution.md).

### Three questions to a distribution

| Function | Question | Result |
| --- | --- | --- |
| `distribution_density` | How dense are the values around this point? | At least 0, also above 1. Not a probability |
| `distribution_cumulative` | How probable is a value of at most this point? | A probability from 0 to 1 |
| `distribution_quantile` | Up to which point does this share of the values reach? | A point |

Each function takes the distribution first, and then the points or the probabilities. The quantile answers
the reverse question of the cumulative probability.

- **Shape:** for a single number, the result is a `float`. For a list or an array, it is an array of the
  same shape.
- **Missing values:** `NaN` gives `NaN` at the same position.
- **Infinite points:** the density is 0, and the cumulative probability is 0 or 1.
- **The probabilities 0 and 1:** the quantiles are the ends of the distribution, here $-\infty$ and
  $\infty$. A probability below 0 or above 1 raises `ValueError`.
- **Results that cannot be calculated:** the functions raise `OverflowError` or `ConvergenceError`, and do
  not return a number that is known to be wrong.

The probability of an interval is a difference: $P(a < X \le b) = F(b) - F(a)$, where $F$ is the cumulative
probability.

### Small probabilities on the right side

How probable is a value above 10,000? The obvious calculation is 1 minus the cumulative probability. But the
cumulative probability is so close to 1 that `float64` has almost no digits left for the difference:

```python
upper_tail = 1 - distribution_cumulative(distribution, 10_000)
mirrored = student_t_distribution(4)
better = distribution_cumulative(mirrored, -10_000)
print(f"1 minus the rest: {upper_tail:.3e}")
print(f"mirrored:         {better:.3e}")
```

```text
1 minus the rest: 3.331e-16
mirrored:         3.000e-16
```

The first number is 11% too large. For larger points, it becomes 0. The second one is right. It uses the
*mirrored* distribution, that is, the distribution of $-X$. A value of $X$ above $x$ is a value of $-X$
below $-x$, so

$$
P(X > x) = F_{\text{mirrored}}(-x) .
$$ (st-mirror)

To mirror a distribution, change the sign of `location` and, if there is one, of `skew`. Keep everything
else. Here the location is 0, so the mirrored distribution is the same one. With the location 3, it is not:

```python
shifted = student_t_distribution(4, location=3, scale=2)
mirrored = student_t_distribution(4, location=-3, scale=2)
assert abs(distribution_cumulative(mirrored, -5) - (1 - distribution_cumulative(shifted, 5))) < 1e-12
```

The same works for quantiles. The point that is exceeded with the tiny probability $q$ is minus the
$q$-quantile of the mirrored distribution. You cannot ask for the probability $1 - q$ directly, because
`1 - 1e-17` is stored as exactly 1:

```python
print(distribution_quantile(distribution, 1 - 1e-17))
print(f"{-distribution_quantile(distribution, 1e-17):.0f}")
```

```text
inf
23403
```

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `degrees_of_freedom` | $\nu$ | How heavy the tails are: fewer degrees mean heavier tails | A finite number of at least 0.1, not necessarily an integer | Required |
| `location` | $\mu$ | Center, which is also the median | A finite number, unit of the data | 0 |
| `scale` | $\sigma$ | Width. Not the standard deviation | A finite number above 0, unit of the data | 1 |
| `backend` | Not applicable | Implementation that performs the calculation | `"scipy"` | `None`: `"scipy"` |
| `points` | $x$ | Points at which to evaluate the distribution | A number or an array of any shape, unit of the data | Required |
| `probabilities` | $p$ | Shares of the values below the wanted points | A number or an array of any shape, from 0 to 1 | Required |
| Result of `distribution_density` | $f(x)$ | Density | `float` or an array as `points`, 1 divided by the unit of the data | Not applicable |
| Result of `distribution_cumulative` | $F(x)$ | Cumulative probability | `float` or an array as `points`, from 0 to 1 | Not applicable |
| Result of `distribution_quantile` | $Q(p)$ | Quantile | `float` or an array as `probabilities`, unit of the data | Not applicable |

Parameters without a meaning, such as `degrees_of_freedom=0` or `scale=0`, raise `ValueError`. For positive
degrees of freedom below 0.1, the distribution exists, but many of its quantiles exceed the range of double
precision. The function raises `UnsupportedCapabilityError` then.

## Mathematical formulation

With $z = (x - \mu) / \sigma$, the density is

$$
f(x) = \frac{\Gamma\!\left(\frac{\nu + 1}{2}\right)}
{\sigma \sqrt{\nu \pi} \; \Gamma\!\left(\frac{\nu}{2}\right)}
\left( 1 + \frac{z^2}{\nu} \right)^{-(\nu + 1)/2} .
$$ (st-density)

$\Gamma$ is the gamma function, which extends the factorial: $\Gamma(n) = (n - 1)!$ for whole numbers
$n \ge 1$. The first factor does not depend on $x$. It only makes the area under the curve 1. The second
factor contains the shape. Li and Nadarajah give this density for $\mu = 0$ and $\sigma = 1$ on their first
pages {footcite:p}`li-2020`, and Chan, Choy, and Walker with a location and a scale in the section 2.3.1
{footcite:p}`chan-2020`.

The cumulative probability is the area to the left of a point, and the quantile is its inverse:

$$
F(x) = \int_{-\infty}^{x} f(t) \, dt , \qquad F(Q(p)) = p .
$$ (st-cumulative)

The variance and the {term}`excess kurtosis <kurtosis>` are

$$
\operatorname{Var}(X) = \sigma^2 \, \frac{\nu}{\nu - 2} \quad (\nu > 2) , \qquad
\text{excess kurtosis} = \frac{6}{\nu - 4} \quad (\nu > 4) .
$$ (st-moments)

## Theory and mathematical reasoning

### Where the heavy tails come from

Take a normal distribution whose spread is not constant: on some days, the values vary little, and on others
a lot. Draw the spread at random for each value. Then most values come from quiet days and are close to the
center, and a few come from wild days and are far away. Compared with a normal distribution of the same
standard deviation, there are more values in the center *and* more extreme ones.

Student's t-distribution is such a mixture. If $Z$ is standard normal and $W$ has the chi-squared
distribution with $\nu$ degrees of freedom, independent of $Z$, then

$$
T = \frac{Z}{\sqrt{W / \nu}}
$$ (st-mixture)

has the density {eq}`st-density` with $\mu = 0$ and $\sigma = 1$. For a whole number $\nu$, $W$ is the sum
of the squares of $\nu$ standard normal numbers. The average of many squares is close to 1, so for large
$\nu$ the denominator hardly varies, and $T$ is nearly normal. For small $\nu$, the denominator is sometimes
close to 0, and $T$ is very large.

*Why the density follows.* For a given $W = w$, $T$ is normal with the variance $\nu / w$, and its density
is proportional to $\sqrt{w} \, e^{-w t^2 / (2 \nu)}$. The density of $W$ is proportional to
$w^{\nu/2 - 1} e^{-w/2}$. Multiply both and integrate over all $w$:

$$
\int_0^\infty w^{(\nu + 1)/2 - 1} \, e^{-\frac{w}{2} (1 + t^2/\nu)} \, dw
\; \propto \; \left( 1 + \frac{t^2}{\nu} \right)^{-(\nu + 1)/2} ,
$$ (st-integral)

because the substitution $u = \frac{w}{2} (1 + t^2 / \nu)$ moves the whole dependence on $t$ out of the
integral.

This also explains the name. William Gosset, who signed his papers as "Student", divided the deviation of a
mean by an *estimated* standard deviation. The estimate varies by chance, like the denominator above. For
$n$ normal values, the result has $\nu = n - 1$ degrees of freedom. If you only need a heavy-tailed
distribution for data, forget this origin: $\nu$ is then just a shape parameter and does not have to be a
whole number.

### How heavy the tails are

Far from the center, the 1 in {eq}`st-density` does not matter, and the density decreases like
$|x|^{-(\nu + 1)}$. Integrating gives the probability of a value beyond $x$, which decreases like
$|x|^{-\nu}$. So twice the distance makes an extreme value only about $2^\nu$ times rarer. For $\nu = 4$,
this is a factor of about 16 far from the center. For the normal distribution, the step from 5 to 10
standard deviations makes it about $4 \cdot 10^{16}$ times rarer.

A high power of such values has no finite average. The mean exists only for $\nu > 1$, the variance only for
$\nu > 2$, and the kurtosis only for $\nu > 4$. For $\nu = 4$, you can calculate the kurtosis of any sample,
but it does not settle down as the sample grows. The [quantile](../statistics/quantile.md) always exists.

### The scale is not the standard deviation

By {eq}`st-moments`, the standard deviation is $\sigma \sqrt{\nu / (\nu - 2)}$. It is always larger than the
scale. For $\nu = 4$, it is 41% larger. To get a distribution with the standard deviation $s$, use

$$
\sigma = s \sqrt{\frac{\nu - 2}{\nu}} .
$$ (st-scale)

The table shows the point below which 1% and 0.1% of the values lie. In the last two columns, all
distributions have the standard deviation 1.

| Degrees of freedom | 1%, scale 1 | Scale for the standard deviation 1 | 1% | 0.1% |
| --- | --- | --- | --- | --- |
| 3 | −4.541 | 0.577 | −2.622 | −5.897 |
| 4 | −3.747 | 0.707 | −2.649 | −5.072 |
| 5 | −3.365 | 0.775 | −2.606 | −4.565 |
| 10 | −2.764 | 0.894 | −2.472 | −3.706 |
| 30 | −2.457 | 0.966 | −2.374 | −3.270 |
| Normal | −2.326 | 1 | −2.326 | −3.090 |

If you pass the standard deviation as the scale for $\nu = 4$, the limit for 1% is −3.747 instead of −2.649.
This is a mistake of 41%, and nothing warns you.

The last two columns also show that "heavy tails" does not mean "larger everywhere". For the same standard
deviation, 3 and 4 degrees of freedom hardly differ at 1%, but at 0.1% they do. The difference from the
normal distribution becomes large only for rare events.

### Special cases

- $\nu = 1$ is the Cauchy distribution with the density $\frac{1}{\pi (1 + x^2)}$. It has no mean.
- $\nu = 2$ has the simple formula $F(x) = \frac{1}{2} + \frac{x}{2 \sqrt{2 + x^2}}$.
- For $\nu \to \infty$, the distribution becomes normal, because
  $(1 + z^2/\nu)^{-(\nu + 1)/2} \to e^{-z^2/2}$.
- $\nu = 4$ has a simple formula too, which the simple example uses:

$$
F(x) = \frac{1}{2} + \frac{x \, (6 + x^2)}{2 \, (4 + x^2)^{3/2}} .
$$ (st-four)

To check it, take the derivative of the second term. It is
$12 \, (4 + x^2)^{-5/2} = \frac{3}{8} (1 + x^2/4)^{-5/2}$, the density {eq}`st-density` for $\nu = 4$,
$\mu = 0$, and $\sigma = 1$.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | Proportional to the number of points |
| Auxiliary memory | Proportional to the number of points |
| Input dimensions | Any for `points` and `probabilities`. One distribution per call |
| Processes arrays in bulk | Yes |

- **Symmetry:** $F(\mu - d) = 1 - F(\mu + d)$. The median is $\mu$, and so is the mean for $\nu > 1$.
- **Another unit:** if you multiply the data by a positive number, multiply `location` and `scale` by it
  too. The degrees of freedom stay.
- **Sums:** the sum of two independent values with this distribution does not have such a distribution. For
  sums, see the [normal inverse Gaussian distribution](normal_inverse_gaussian_distribution.md).
- **Accuracy of quantiles:** for some very small probabilities, SciPy returns wrong quantiles without a
  warning. The function therefore calculates the probability of each quantile again and compares. If they do
  not agree, it raises `ConvergenceError`. This happens for $\nu = 3$ and the probability $10^{-164}$, for
  example, but not for $10^{-160}$. Close to the median, the quantile has fewer correct digits: the
  comparison allows a relative error of the probability of one millionth there, and of one billionth
  elsewhere.
- **Very close to the center:** SciPy has small errors for some degrees of freedom. For 1 degree, the
  cumulative probability was wrong by up to $3 \cdot 10^{-9}$, and for 4 and 6 degrees, the quantile by up
  to $4 \cdot 10^{-8}$ scales. This matters only if you calculate the difference of two nearly equal results.
- **Parameters are not estimated:** the functions evaluate a distribution that you describe. They do not fit
  it to data.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Passing the standard deviation as `scale`.* Convert it with {eq}`st-scale` first.
- *Calculating a small upper tail as 1 minus the cumulative probability.* Use the mirrored distribution.
- *Reading the density as a probability.* The density of a single point says only how dense the values are
  there. With a small scale, it is above 1.
- *Passing a percentage.* Probabilities are numbers from 0 to 1. The 1% quantile is
  `distribution_quantile(distribution, 0.01)`. The number 1 means 100%, and the result is infinite. The
  number 0.5, meant as "0.5%", gives the median. Only numbers above 1, such as 5, raise an error.
- *Choosing the degrees of freedom from the number of values.* The rule $\nu = n - 1$ is for the mean of a
  normal sample, not for the tails of data.
- *Choosing between fitted distributions by eye.* If you fitted several distributions to the same data,
  compare them with [Akaike weights](akaike_weights.md). They take into account that a distribution with
  more parameters always fits better.
- *Trusting estimated tails too much.* The degrees of freedom depend mostly on a few extreme values. Repeat
  the calculation with several values of $\nu$.

## When, where, and why to use the method

Use the distribution when:

- the data are symmetric and have more extreme values than the normal distribution;
- you calculate limits for rare events, such as a loss that is exceeded on 1 of 100 days;
- you want a first model with heavy tails and only one additional parameter.

Avoid it, or take care, when:

- the two sides differ. Use the [skewed t-distribution](skewed_student_t_distribution.md);
- the tails are lighter than normal or only a little heavier. The [generalized error
  distribution](generalized_error_distribution.md) covers both sides of the normal distribution;
- you need the distribution of sums, such as monthly returns from daily ones;
- the values are limited, such as shares between 0 and 1. The t-distribution gives a positive probability to
  every interval.

## Illustrations of the theory

```{figure} assets/student_t_distribution_definition.svg
:alt: Two plots of distributions with the standard deviation 1. Left, the densities for 3, 5, and 30 degrees of freedom and for the normal distribution. The curve for 3 degrees is the highest in the center. The curve for 30 degrees nearly covers the normal one. Right, the probability of a value further from the center than x, on a logarithmic axis from 0 to 8. Near 2, all curves are close together. At 6, the normal curve is near ten to the power of minus 9, but the curves for 3 and 5 degrees are above 0.0005.

Four distributions with the same standard deviation. Left: density. Right: probability of a value further
from the center than $x$.
```

On the left, the differences look small. The heavy tails are hidden, because all curves are close to 0
there. The logarithmic axis on the right shows them. Each curve crosses the normal one near 2 standard
deviations. Closer to the center, the normal distribution gives the larger probability.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py).

## Worked practical example

### Problem statement

The errors of a distance sensor follow Student's t-distribution with 4 degrees of freedom and the scale 2
mm. How often is an error larger than 3 mm in either direction? How often is it larger than 12 mm? And what
would a normal distribution with the same standard deviation say? The numbers are constructed for this
example.

### Mathematical setup

The parameters are $\nu = 4$, $\mu = 0$, and $\sigma = 2$. By symmetry, the probability of an error beyond
$\pm x$ is $2 F(-x)$. By {eq}`st-moments`, the standard deviation is
$2 \sqrt{4/2} = 2 \sqrt{2} \approx 2.83$ mm.

### Step-by-step mathematical solution

*3 mm.* The standardized point is $z = -3/2$, so $4 + z^2 = 25/4$ and $(25/4)^{3/2} = 125/8$. The formula
{eq}`st-four` gives

$$
F(-3) = \frac{1}{2} - \frac{\frac{3}{2} \left( 6 + \frac{9}{4} \right)}{2 \cdot \frac{125}{8}}
= \frac{1}{2} - \frac{99/8}{125/4} = \frac{1}{2} - \frac{99}{250} = \frac{13}{125} = 0.104 .
$$

So 20.8% of the errors are larger than 3 mm. The normal distribution gives $2 \Phi(-3 / 2.83) = 28.9\%$,
where $\Phi$ is its cumulative probability.

*12 mm.* Now $z = -6$, $4 + z^2 = 40$, and

$$
F(-12) = \frac{1}{2} - \frac{6 \cdot 42}{2 \cdot 40^{3/2}} \approx 0.00194 .
$$

So about 0.39% of the errors are larger than 12 mm. The normal distribution gives
$2 \Phi(-4.24) \approx 0.0022\%$, which is 176 times less.

### Reproduction with Python and Axilentra

```python
from statistics import NormalDist

from axilentra.probability import distribution_cumulative, student_t_distribution

errors = student_t_distribution(4, scale=2)
normal = NormalDist(0, 2 * 2**0.5)
print("limit  t-distribution  normal")
for limit in (3, 12):
    share = 2 * distribution_cumulative(errors, -limit)
    print(f"{limit:2} mm  {share:14.4%}  {2 * normal.cdf(-limit):8.4%}")

# Compare with the solution above.
assert abs(distribution_cumulative(errors, -3) - 13 / 125) < 1e-12
```

The example needs the `scipy` extra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
limit  t-distribution  normal
 3 mm        20.8000%  28.8844%
12 mm         0.3883%   0.0022%
```

The numbers agree with the solution above.

```{figure} assets/student_t_distribution_example.svg
:alt: Left, the density of the sensor error from minus 14 to 14 mm. The t-distribution is higher in the center than the normal distribution with the same standard deviation. The areas beyond minus 3 and 3 mm are shaded and together contain 20.8 percent. Right, the probability of an error larger than a limit, on a logarithmic axis. The two curves cross near 5.5 mm. At 12 mm, the t-distribution gives 0.39 percent and the normal distribution 0.0022 percent.

Left: density, with the errors beyond 3 mm shaded. Right: probability of an error beyond a limit in either
direction.
```

**How to read the figure.** For the moderate limit of 3 mm, the normal distribution says "more often" than
the t-distribution. For the far limit of 12 mm, it says "almost never", although one of 258 errors is that
large. A check of moderate errors alone would not reveal the problem.

## Advanced example: a loss limit for one day

### Problem statement

A bank wants to know which loss a fund exceeds only on 5%, 1%, and 0.1% of the days. It has 5,000 past daily
returns and calculates their standard deviation. *Which limits are right for the future?*

The simple example started from a given scale. Here, only the standard deviation is known, and the trap is
the conversion. We compare three ways: the normal distribution, the t-distribution with the standard
deviation passed as `scale`, and the t-distribution with the corrected scale.

The returns are simulated, so we know the truth. They have 4 degrees of freedom and a true standard
deviation of 2%. We treat the 4 degrees as known.

### Mathematical setup

If $s$ is the standard deviation of the past returns, the limits for the probability $p$ are

$$
s \, \Phi^{-1}(p) , \qquad s \, t_4(p) , \qquad s \sqrt{\tfrac{2}{4}} \; t_4(p) ,
$$ (st-limits)

where $t_4(p)$ is the quantile of the t-distribution with the location 0 and the scale 1. The mean is taken
as 0. A limit is good if the share of future days below it is close to $p$.

### Step-by-step mathematical solution

*The factor.* The second limit is $\sqrt{2} \approx 1.41$ times the third one for *every* probability. So
passing the wrong scale always gives losses that are 41% too large.

*The normal distribution.* For 5%, $\Phi^{-1}(0.05) = -1.645$ and $\sqrt{2/4} \; t_4(0.05) = -1.507$. The
normal limit is further from 0, so it is too careful. For 0.1%, the numbers are $-3.090$ and $-5.072$, and
the normal limit is far too small. Between them, near 2.5%, the two distributions agree.

*Check with the future.* The program simulates 1,000,000 further days with the same distribution and counts.

### Reproduction with Python and Axilentra

```python
from statistics import NormalDist

import numpy as np

from axilentra.probability import distribution_quantile, student_t_distribution

generator = np.random.default_rng(11)
true_scale = 0.02 * np.sqrt(2 / 4)
past = true_scale * generator.standard_t(4, 5_000)
future = true_scale * generator.standard_t(4, 1_000_000)
deviation = past.std()

probabilities = np.array([0.05, 0.01, 0.001])
wrong = student_t_distribution(4, scale=deviation)
right = student_t_distribution(4, scale=deviation * np.sqrt(2 / 4))
limits = {
    "normal": np.array([NormalDist(0, deviation).inv_cdf(p) for p in probabilities]),
    "t, wrong scale": distribution_quantile(wrong, probabilities),
    "t, right scale": distribution_quantile(right, probabilities),
}
shares = {name: np.mean(future[:, None] < row, axis=0) for name, row in limits.items()}

print(f"standard deviation of the past: {deviation:.2%}")
print("                limit for            share of future days below")
print("                5%     1%     0.1%      5%     1%     0.1%")
for name, row in limits.items():
    line = f"{name:14}" + "".join(f" {limit:6.1%}" for limit in row)
    print(line + "  " + "".join(f" {share:6.2%}" for share in shares[name]))
```

### Results and example visualizations

The program prints:

```text
standard deviation of the past: 1.97%
                limit for            share of future days below
                5%     1%     0.1%      5%     1%     0.1%
normal          -3.2%  -4.6%  -6.1%    4.18%  1.58%  0.63%
t, wrong scale  -4.2%  -7.4% -14.1%    2.05%  0.32%  0.03%
t, right scale  -3.0%  -5.2% -10.0%    5.18%  1.05%  0.11%
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/student_t_distribution_data.svg
:alt: Left, 5,000 simulated daily returns in the order of the days. Most are between minus 4 and 4 percent, and single days reach far beyond that. Right, a histogram of the same returns with a logarithmic axis for the number of days, with two curves. The curve of the normal distribution falls below the bars beyond about 6 percent. The curve of the t-distribution with the corrected scale follows them.

Left: the past returns. Right: the same returns as a histogram with a logarithmic axis.
```

**How to read the figure.** On the left, look at the single days far from the others. On the right, the
normal curve goes down so steeply that it predicts practically no day beyond 8%, but there are several. With
an ordinary axis, these days would be invisible.

#### The three limits

```{figure} assets/student_t_distribution_advanced.svg
:alt: Bars in three groups for the probabilities 5, 1, and 0.1 percent. The height is the share of future days below the limit, divided by the wanted share. The normal distribution gives 0.84, 1.58, and 6.26. The t-distribution with the wrong scale gives 0.41, 0.32, and 0.31. The t-distribution with the right scale gives values between 1.04 and 1.14, close to the dashed line at 1.

Share of future days below each limit, divided by the wanted share. The dashed line at 1 is the goal.
```

**How to read the figure.** Bars above the line mean that large losses happen more often than promised. Bars
below it mean that the limit is too careful.

**What this means for the bank.**

- The normal distribution promises that the 0.1% limit is exceeded once in 1,000 days. In fact, this happens
  about six times as often. At 5%, the same distribution is a little too careful. So a check at 5% alone
  would not find the problem.
- The wrong scale gives limits that are 41% too large. The bank would keep too much money in reserve.
- The right scale comes close to the goal. The remaining difference comes mostly from the estimated standard
  deviation, 1.97% instead of 2%.

**Before you use this with your own data:**

- Check whether the standard deviation is a good summary at all. For $\nu \le 4$, it varies a lot from
  sample to sample.
- The degrees of freedom are not known in practice. Estimate them, and compare the limits for several
  values.
- Look at both tails separately. If they differ, use the [skewed
  t-distribution](skewed_student_t_distribution.md).
- Real returns have quiet and wild periods. A limit from all past days is too small in a wild period.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Distributions with heavy tails](../../tutorials/tutorial-19-distributions-with-heavy-tails.md):
  how rare a very large loss is, compared with the normal distribution, and why the scale must be
  converted.

## References and Further Reading

Li and Nadarajah give an overview of the t-distribution and its many extensions. Chan, Choy, and Walker
compare it with other symmetric distributions. Take care with their section 2.3.1: the printed kurtosis,
$3 + \nu / (\nu - 4)$, has a misprint. The numerator must be 6, as Li and Nadarajah write.

```{footbibliography}
```
