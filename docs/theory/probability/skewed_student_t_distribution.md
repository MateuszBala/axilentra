# Skewed t-distribution

## Overview

[Student's t-distribution](student_t_distribution.md) has heavy tails, but both sides are equal. Many
quantities are not like that. Large losses of a share are more common than equally large gains, and a
delivery is more often far too late than far too early.

The skewed t-distribution has one more parameter, `skew`. It stretches one side of the distribution and
compresses the other one. A positive value makes the right tail longer, and a negative one the left tail.

This version was introduced by Hansen in 1994. It is convenient, because its location *is* the mean and its
scale *is* the standard deviation. In the other distributions of Axilentra, the scale means something else.

The page explains how the distribution is built, how to convert parameters from other programs, and how
large the mistake is if you ignore the difference between the sides.

You should know [Student's t-distribution](student_t_distribution.md). Its page also explains how to work
with a distribution object and with the three functions that evaluate it.

In Axilentra, the method identifier is `probability.skewed_student_t_distribution` and the source catalog
entry is [C0616](../../IMPLEMENTATION_PROGRESS.md#c0616).

## Axilentra usage

The function needs SciPy, which the `scipy` extra installs:

```bash
python -m pip install "axilentra[scipy]"
```

```python
from axilentra.probability import distribution_quantile, skewed_student_t_distribution

returns = skewed_student_t_distribution(5, -0.3)
assert round(distribution_quantile(returns, 0.01), 3) == -3.080
```

The full signature is
`skewed_student_t_distribution(degrees_of_freedom, skew, *, location=0, scale=1, backend=None)`. See the
[API reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0.

Pass the result to `distribution_density`, `distribution_cumulative`, or `distribution_quantile`. The page
of [Student's t-distribution](student_t_distribution.md) describes these functions.

**Small probabilities on the right side.** Use the mirrored distribution, with the opposite sign of `skew`
*and* of `location`. The value that is exceeded with the probability 1% is:

```python
mirrored = skewed_student_t_distribution(5, 0.3)
assert round(-distribution_quantile(mirrored, 0.01), 3) == 2.018
```

So a loss of 3.08 standard deviations is as probable as a gain of only 2.02.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `degrees_of_freedom` | $\eta$ | How heavy the tails are: fewer degrees mean heavier tails | A finite number above 2 | Required |
| `skew` | $\lambda$ | Which side is longer: positive for the right one | Above −1 and below 1, no unit | Required |
| `location` | $m$ | Mean | A finite number, unit of the data | 0 |
| `scale` | $s$ | Standard deviation | A finite number above 0, unit of the data | 1 |
| `backend` | Not applicable | Implementation that performs the calculation | `"scipy"` | `None`: `"scipy"` |
| Result | Not applicable | Distribution for the three functions | A `Distribution` with a name, parameters, and a backend | Not applicable |

A value outside its domain raises `ValueError`. Two or fewer degrees of freedom are not possible, because
the distribution would have no standard deviation, and `scale` would have no meaning.

## Mathematical formulation

Let $z = (x - m) / s$. The density is

$$
f(x) = \frac{b c}{s}
\begin{cases}
\left( 1 + \dfrac{1}{\eta - 2} \left( \dfrac{b z + a}{1 - \lambda} \right)^2 \right)^{-(\eta + 1)/2}
& z < -a/b , \\[3ex]
\left( 1 + \dfrac{1}{\eta - 2} \left( \dfrac{b z + a}{1 + \lambda} \right)^2 \right)^{-(\eta + 1)/2}
& z \ge -a/b ,
\end{cases}
$$ (sk-density)

with the constants

$$
c = \frac{\Gamma\!\left( \frac{\eta + 1}{2} \right)}
{\sqrt{\pi (\eta - 2)} \; \Gamma\!\left( \frac{\eta}{2} \right)} , \qquad
a = 4 \lambda c \, \frac{\eta - 2}{\eta - 1} , \qquad
b = \sqrt{1 + 3 \lambda^2 - a^2} .
$$ (sk-constants)

These are the equations (10) to (13) of Hansen {footcite:p}`hansen-1994`. The two lines differ only in the
sign of $\lambda$. For $\lambda = 0$, the constants are $a = 0$ and $b = 1$, and both lines are equal.

## Theory and mathematical reasoning

### Two halves with different widths

The formula looks complicated, but the idea is simple. Take Student's t-distribution with $\eta$ degrees of
freedom, scaled to the standard deviation 1. Cut it at its peak. Stretch the right half by the factor
$1 + \lambda$ and the left half by $1 - \lambda$. Keep the height of the peak, so that both halves still
meet.

Stretching a half by a factor multiplies its area by the same factor. Each half had the area $1/2$. Now the
left one has $(1 - \lambda)/2$ and the right one $(1 + \lambda)/2$. The sum is still 1, so nothing else has
to be corrected.

Let $T$ be a value from the symmetric distribution. Then a value $Y$ of the new one is

$$
Y =
\begin{cases}
(1 + \lambda) \, |T| & \text{with the probability } (1 + \lambda)/2 , \\
-(1 - \lambda) \, |T| & \text{with the probability } (1 - \lambda)/2 .
\end{cases}
$$ (sk-halves)

The peak of $Y$ is at 0. Its mean is not.

### Why the constants a and b are needed

Hansen wanted a distribution with the mean 0 and the standard deviation 1. So calculate both for $Y$ and
correct them. The mean is

$$
E[Y] = \frac{(1 + \lambda)^2 - (1 - \lambda)^2}{2} \, E|T| = 2 \lambda \, E|T| .
$$

For the t-distribution with the standard deviation 1, $E|T| = 2 c \, (\eta - 2)/(\eta - 1)$. This gives
$E[Y] = a$. The average of the square is

$$
E[Y^2] = \frac{(1 + \lambda)^3 + (1 - \lambda)^3}{2} \, E[T^2] = 1 + 3 \lambda^2 ,
$$

because $E[T^2] = 1$. So the variance is $1 + 3 \lambda^2 - a^2 = b^2$. The value

$$
Z = \frac{Y - a}{b}
$$ (sk-standard)

has the mean 0 and the standard deviation 1, and its density is {eq}`sk-density` for $m = 0$ and $s = 1$.
This explains the term $b z + a$: it goes back from $Z$ to $Y$.

### The peak, the median, and the mean are different points

The peak of $Z$ is at $-a/b$. For a positive skew, it lies *left* of the mean, because the long right tail
pulls the mean to the right. The probability of a value below the peak is always $(1 - \lambda)/2$.

| `skew` for 5 degrees of freedom | Peak | Probability below the mean | 1% point | Point exceeded by 1% | Skewness |
| --- | --- | --- | --- | --- | --- |
| −0.5 | 0.668 | 0.416 | −3.290 | 1.639 | −1.84 |
| −0.3 | 0.425 | 0.442 | −3.080 | 2.018 | −1.23 |
| −0.1 | 0.146 | 0.478 | −2.783 | 2.416 | −0.44 |
| 0 | 0 | 0.500 | −2.606 | 2.606 | 0 |
| 0.3 | −0.425 | 0.558 | −2.018 | 3.080 | 1.23 |

The parameter `skew` is not the [skewness](../statistics/skewness.md) of the data. Both have the same sign,
but the numbers differ, and the skewness also depends on the degrees of freedom. It exists only for
$\eta > 3$.

A negative skew makes values above the mean *more* common: for $-0.3$, 55.8% of the values are above it.
Many small gains and a few large losses belong together.

### The cumulative probability

Let $F_\eta$ be the cumulative probability of Student's t-distribution with the scale 1, and
$u = (b z + a) \sqrt{\eta / (\eta - 2)}$. The areas of the two halves give

$$
F(x) =
\begin{cases}
(1 - \lambda) \, F_\eta\!\left( \dfrac{u}{1 - \lambda} \right) & z < -a/b , \\[2ex]
1 - (1 + \lambda) \, F_\eta\!\left( \dfrac{-u}{1 + \lambda} \right) & z \ge -a/b .
\end{cases}
$$ (sk-cumulative)

So every result comes from Student's t-distribution. The factor $\sqrt{\eta / (\eta - 2)}$ appears because
$F_\eta$ belongs to the scale 1, and not to the standard deviation 1.

### The same distribution in other notations

Several authors use the same shape with other parameters. The degrees of freedom are the same in all of
them.

| Source | Parameter | Conversion |
| --- | --- | --- |
| Hansen, and this function | $\lambda$ from −1 to 1 | Not needed |
| Fernández and Steel | $\gamma > 0$, equal sides for 1 | $\lambda = \dfrac{\gamma^2 - 1}{\gamma^2 + 1}$ |
| Zhu and Galbraith | $\alpha$ from 0 to 1, the probability below the peak | $\lambda = 1 - 2 \alpha$ |

Zhu and Galbraith show that these distributions are the same {footcite:p}`zhu-2010`. Take care with the
location and the scale. In the other two notations, the location is the *peak*, and the scale belongs to the
underlying t-distribution. If you have the mean and the standard deviation of the data, use these for
`location` and `scale` and convert only $\lambda$ and the degrees of freedom. The advanced example does
this.

*Why the conversion holds.* Fernández and Steel stretch the right half by $\gamma$ and the left one by
$1/\gamma$. Only the ratio of the two widths changes the shape. It is $\gamma^2$ there and
$(1 + \lambda)/(1 - \lambda)$ here. Solve for $\lambda$.

### What the skew cannot do

Both tails decrease with the same power $|x|^{-(\eta + 1)}$. The skew changes only their factors. Far from
the center, the ratio of the two tail probabilities approaches a constant,
$\left( \frac{1 + \lambda}{1 - \lambda} \right)^{\eta + 1}$. If one tail of the data is heavy and the other
one is light, this distribution cannot describe both. Zhu and Galbraith propose a distribution with separate
degrees of freedom for each side for this case. Axilentra does not contain it.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | Proportional to the number of points |
| Auxiliary memory | Proportional to the number of points |
| Input dimensions | Any for the points. One distribution per call |
| Processes arrays in bulk | Yes |

- **Mirroring:** if $X$ has the parameters $m$ and $\lambda$, then $-X$ has $-m$ and $-\lambda$.
- **Equal sides:** for $\lambda = 0$, the result is Student's t-distribution with the scale
  $s \sqrt{(\eta - 2)/\eta}$.
- **Close to 2 degrees of freedom:** the standard deviation is then made almost only by very rare, extreme
  values. To keep it at 1, the center becomes very narrow and the peak very high. Such results are correct,
  but rarely useful.
- **The peak:** the density has no jump and no corner at the peak. Only its curvature jumps there.
- **Quantiles:** they are checked as for Student's t-distribution. For some extremely small probabilities,
  the function raises `ConvergenceError`. Very close to the peak, the quantile has the same small errors of up
  to about $4 \cdot 10^{-8}$ for 4 and 6 degrees of freedom.
- **Accuracy:** up to 30 degrees of freedom, the relative error of the cumulative probability was about
  $10^{-13}$ at most in our comparison with mpmath. For more degrees, SciPy is less accurate. For
  probabilities above $10^{-12}$, the relative error reached $2 \cdot 10^{-11}$ up to 1,000 degrees, and
  $10^{-9}$ up to 30,000. For extremely small probabilities, it reached $2 \cdot 10^{-10}$ and
  $3 \cdot 10^{-8}$.
- **Parameters are not estimated:** the functions evaluate a distribution that you describe.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Correcting the scale.* Here, `scale` is already the standard deviation. The factor
  $\sqrt{(\eta - 2)/\eta}$ of Student's t-distribution would be wrong.
- *Passing the location of another notation.* There, it is often the peak and not the mean.
- *Passing the skewness of the data as `skew`.* A skewness below −1 or above 1 raises an error, but others
  give a wrong distribution without a warning.
- *Passing $\gamma$ or $\alpha$ as `skew`.* The value $\alpha = 0.5$ means equal sides, but `skew=0.5` means
  a clearly longer right tail.
- *Copying the sign from the [Johnson SU distribution](johnson_su_distribution.md).* There, a positive
  `skew` makes the *left* tail longer.
- *Mirroring only one parameter.* Change the signs of `skew` and `location` together.

## When, where, and why to use the method

Use the distribution when:

- the data have heavy tails, and one side is longer;
- you need limits for both sides, such as for buyers and for sellers of a share;
- you want to give the mean and the standard deviation directly, for example because a model predicts them.

Avoid it, or take care, when:

- both sides are equal. [Student's t-distribution](student_t_distribution.md) needs one parameter less;
- there are few data. A few extreme values on one side can look like a skew. Compare with the skew 0;
- one tail is heavy and the other one light, as explained above;
- the standard deviation does not exist, that is, for two or fewer degrees of freedom.

## Illustrations of the theory

```{figure} assets/skewed_student_t_distribution_definition.svg
:alt: Left, three densities for 5 degrees of freedom, the mean 0, and the standard deviation 1. For the skew minus 0.5, the peak is at 0.67 and the left tail is long. For 0, the curve is symmetric. For 0.5, it is the mirror image of the first one. Right, the construction for the skew 0.5: the symmetric distribution as a dashed line, and the new curve with a compressed left half with the area 0.25 and a stretched right half with the area 0.75. Both have the same peak at 0.

Left: three values of the skew with the same mean and standard deviation. Right: how the two halves are
stretched, before the mean and the standard deviation are corrected.
```

On the left, the peak moves in the direction *opposite* to the long tail. This keeps the mean at 0. On the
right, the areas of the two halves are $(1 - \lambda)/2$ and $(1 + \lambda)/2$.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py).

## Worked practical example

### Problem statement

Deliveries take 60 minutes on average, and the variance is 200, so the standard deviation is
$10 \sqrt{2} \approx 14.1$ minutes. Long delays are much more common than very early arrivals: the skew is
$3/4$, and there are 4 degrees of freedom. Which duration is the most typical one? What share of the
deliveries is faster than that? And what share takes more than 69 minutes? The numbers are constructed for
this example.

### Mathematical setup

The parameters are $\eta = 4$, $\lambda = 3/4$, $m = 60$, and $s = 10 \sqrt{2}$. The most typical duration
is the peak of the density.

### Step-by-step mathematical solution

*Constants.* With $\Gamma(5/2) = \frac{3}{4} \sqrt{\pi}$ and $\Gamma(2) = 1$, {eq}`sk-constants` gives

$$
c = \frac{3 \sqrt{\pi} / 4}{\sqrt{2 \pi}} = \frac{3 \sqrt{2}}{8} , \qquad
a = 4 \cdot \frac{3}{4} \cdot \frac{3 \sqrt{2}}{8} \cdot \frac{2}{3} = \frac{3 \sqrt{2}}{4} , \qquad
b = \sqrt{1 + \frac{27}{16} - \frac{9}{8}} = \frac{5}{4} .
$$

*Peak.* It is at $z = -a/b = -\frac{3 \sqrt{2}}{5}$, that is, at
$60 - 10 \sqrt{2} \cdot \frac{3 \sqrt{2}}{5} = 48$ minutes. This is 12 minutes less than the mean.

*Faster than the peak.* The share is $(1 - \lambda)/2 = 1/8 = 12.5\%$.

*More than 69 minutes.* Here $z = 9 / (10 \sqrt{2}) = \frac{9 \sqrt{2}}{20}$, so

$$
b z + a = \frac{9 \sqrt{2}}{16} + \frac{12 \sqrt{2}}{16} = \frac{21 \sqrt{2}}{16} , \qquad
\frac{u}{1 + \lambda} = \frac{21 \sqrt{2}}{16} \cdot \sqrt{2} \cdot \frac{4}{7} = \frac{3}{2} .
$$

The page of [Student's t-distribution](student_t_distribution.md) calculates $F_4(-3/2) = 13/125$ by hand.
By {eq}`sk-cumulative`, the share above 69 minutes is

$$
1 - F(69) = (1 + \lambda) \, F_4(-3/2) = \frac{7}{4} \cdot \frac{13}{125} = \frac{91}{500} = 18.2\% .
$$

### Reproduction with Python and Axilentra

```python
from axilentra.probability import (
    distribution_cumulative,
    skewed_student_t_distribution,
    student_t_distribution,
)

spread = 200**0.5
duration = skewed_student_t_distribution(4, 0.75, location=60, scale=spread)
mirrored = skewed_student_t_distribution(4, -0.75, location=-60, scale=spread)
symmetric = student_t_distribution(4, location=-60, scale=spread * (2 / 4) ** 0.5)
print(f"below 48 minutes: {distribution_cumulative(duration, 48):.1%}")
print("above        skewed  equal sides")
for limit in (69, 120):
    share = distribution_cumulative(mirrored, -limit)
    print(f"{limit:3} minutes {share:7.2%}  {distribution_cumulative(symmetric, -limit):11.2%}")

# Compare with the solution above.
assert abs(distribution_cumulative(duration, 48) - 1 / 8) < 1e-12
assert abs(distribution_cumulative(mirrored, -69) - 91 / 500) < 1e-12
```

The example needs the `scipy` extra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
below 48 minutes: 12.5%
above        skewed  equal sides
 69 minutes  18.20%       20.95%
120 minutes   0.59%        0.19%
```

The numbers agree with the solution above.

```{figure} assets/skewed_student_t_distribution_example.svg
:alt: Left, the density of the duration from 0 to 140 minutes. It rises steeply from about 30 minutes to the peak at 48 and decreases slowly. The area left of the peak, 12.5 percent, and the area above 69 minutes, 18.2 percent, are shaded. A dashed line marks the mean at 60. Right, the probability of a longer duration on a logarithmic axis from 60 to 200 minutes. The skewed distribution is below the symmetric one up to about 73 minutes and three times as high at 120 minutes.

Left: density of the duration with the peak at 48 and the mean at 60 minutes. Right: probability of a longer
duration.
```

**How to read the figure.** On the left, the peak and the mean are clearly apart. On the right, the
comparison is a t-distribution with equal sides, the same mean, and the same standard deviation. It gives
*more* deliveries above 69 minutes, but three times fewer above 120.

## Advanced example: limits for buyers and sellers

### Problem statement

Another program has described the daily returns of a share with the distribution of Fernández and Steel. It
reports 5 degrees of freedom and $\gamma = 0.734$. The mean return is 0.04%, and the standard deviation
is 1.2%.

Someone who owns the share loses if the price falls. Someone who has *sold* it without owning it, and must
buy it back later, loses if the price rises. *Which loss does each of them exceed on 1% of the days?*

Two traps are combined here: the parameter of the other program has to be converted, and the two sides need
different limits.

### Mathematical setup

By the table above, $\lambda = (\gamma^2 - 1)/(\gamma^2 + 1)$. The mean and the standard deviation go
directly to `location` and `scale`. The limit of the owner is the 1% quantile. The limit of the seller is
minus the 1% quantile of the mirrored distribution.

To check the conversion, the days are simulated in the notation of Fernández and Steel, without the function
of this page. A value is $\gamma |T|$ with the probability $\gamma^2 / (1 + \gamma^2)$ and $-|T| / \gamma$
otherwise. Then the values are shifted and scaled to the known mean and standard deviation.

### Step-by-step mathematical solution

*Conversion.* $\gamma^2 = 0.539$, so $\lambda = -0.461 / 1.539 = -0.300$. The left tail is longer.

*Limits.* In standard deviations, the table above gives $-3.080$ and $2.018$. So the owner has the limit
$0.04\% - 3.080 \cdot 1.2\% = -3.66\%$, and the seller $0.04\% + 2.018 \cdot 1.2\% = 2.46\%$.

*Equal sides.* A t-distribution with equal sides gives $\pm 2.606$ standard deviations, that is, $-3.09\%$
and $3.17\%$. This is too small for the owner and too large for the seller.

### Reproduction with Python and Axilentra

```python
from statistics import NormalDist

import numpy as np

from axilentra.probability import distribution_quantile, skewed_student_t_distribution

degrees, gamma = 5, 0.734
mean, deviation = 0.04, 1.2  # percent
skew = (gamma**2 - 1) / (gamma**2 + 1)


def find_limits(skew):
    returns = skewed_student_t_distribution(degrees, skew, location=mean, scale=deviation)
    mirrored = skewed_student_t_distribution(degrees, -skew, location=-mean, scale=deviation)
    return distribution_quantile(returns, 0.01), -distribution_quantile(mirrored, 0.01)


normal = NormalDist(mean, deviation)
limits = {
    "normal": (normal.inv_cdf(0.01), normal.inv_cdf(0.99)),
    "equal sides": find_limits(0),
    "skewed": find_limits(skew),
}

# Simulate days in the notation of Fernandez and Steel.
generator = np.random.default_rng(8)
size = 1_000_000
distance = np.abs(generator.standard_t(degrees, size))
right = generator.random(size) < gamma**2 / (1 + gamma**2)
days = np.where(right, gamma * distance, -distance / gamma)
days = mean + deviation * (days - days.mean()) / days.std()

print(f"skew: {skew:.3f}")
print("             limits in percent  days beyond the limit")
print("              owner   seller      owner   seller")
for name, (low, high) in limits.items():
    shares = f"{np.mean(days < low):9.2%} {np.mean(days > high):8.2%}"
    print(f"{name:12} {low:6.2f} {high:8.2f}  {shares}")
```

### Results and example visualizations

The program prints:

```text
skew: -0.300
             limits in percent  days beyond the limit
              owner   seller      owner   seller
normal        -2.75     2.83      2.37%    0.51%
equal sides   -3.09     3.17      1.72%    0.30%
skewed        -3.66     2.46      1.01%    1.00%
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/skewed_student_t_distribution_data.svg
:alt: Histogram of the simulated daily returns from minus 10 to 8 percent with a logarithmic axis for the density, with three curves. The bars reach further to the left than to the right. The skewed t-distribution follows them on both sides. The t-distribution with equal sides is too low on the left and too high on the right. The normal distribution falls far too steeply on both sides.

Density of 1,000,000 simulated daily returns and three distributions with the same mean and standard
deviation.
```

**How to read the figure.** The bars were simulated in the notation of the other program. The line of the
skewed distribution follows them on both sides, so the conversion is right. The line with equal sides is a
compromise: too low on the left, and too high on the right.

#### The limits of both sides

```{figure} assets/skewed_student_t_distribution_advanced.svg
:alt: Two groups of bars with the share of days beyond the limit, for the owner and for the seller. For the owner, the normal distribution gives 2.4 percent, equal sides 1.7 percent, and the skewed distribution 1.0 percent. For the seller, the shares are 0.5, 0.3, and 1.0 percent. A dashed line marks the goal of 1 percent.

Share of days beyond the limit. The dashed line at 1% is the goal.
```

**How to read the figure.** A bar above the line means that losses beyond the limit are more common than
promised. Only the skewed distribution reaches the goal for both sides.

**What this means for the two people.**

- The owner needs a limit of 3.66%. With equal sides, the promised 1% becomes 1.7%.
- The seller needs a limit of only 2.46%. With equal sides, the limit is 29% too high, and too much money is
  kept in reserve.
- The mistakes of a symmetric distribution have opposite directions. If you check only the average of both
  sides, 1.0%, everything looks right.

**Before you use this with your own data:**

- Look up which notation the other program uses. Ask what its location and scale mean.
- Check the sign with a drawing or with two quantiles. The side with the longer tail must have the larger
  limit.
- The skew and the degrees of freedom are estimates. Repeat the calculation with other plausible values.
- One day is not one month. The sum of several days has another shape, which is closer to the normal
  distribution.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Distributions with heavy tails](../../tutorials/tutorial-19-distributions-with-heavy-tails.md):
  limits for data with a longer left side, and a comparison with six other distributions.

## References and Further Reading

Hansen introduces the density on page 710 and proves its mean and variance in the appendix. Zhu and
Galbraith compare it with other notations around their equation (4) and extend it to different tails. This
page uses the manuscript of their paper from 2009.

```{footbibliography}
```
