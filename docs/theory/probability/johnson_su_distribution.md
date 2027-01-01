# Johnson SU distribution

## Overview

Many methods, such as control charts, assume normally distributed data. Often, the data are skewed and have
heavy tails instead. The Johnson SU distribution is made for this case: a simple formula turns its values
into normally distributed ones, and another one leads back.

So the distribution has two uses. It describes skewed data with heavy tails, and it gives a *score* for each
value: the number of standard deviations at which a normal value would be equally unusual.

The "U" in the name means *unbounded*: every number is possible. Johnson's system also contains families for
values with one or two limits. This function covers only the unbounded one.

```{warning}
A **positive** `skew` makes the **left** tail longer here. In all other distributions of Axilentra, a
positive `skew` makes the right tail longer. The sign follows the usual formula of this distribution, so
that parameters from papers and from SciPy can be used without a change.

The **order** of the arguments differs too. Here, `skew` comes first and `tail` second. In
`normal_inverse_gaussian_distribution` and `generalized_hyperbolic_distribution`, `tail` comes before
`skew`. Nothing warns you if both numbers are positive: the median of `johnson_su_distribution(1, 3)` is
−0.34, and that of `johnson_su_distribution(3, 1)` is −10.02. Give the names, as in
`johnson_su_distribution(skew=1, tail=3)`.
```

You need the normal distribution and its standard deviation. The page of [Student's
t-distribution](student_t_distribution.md) explains how to work with a distribution object and with the
three functions that evaluate it.

In Axilentra, the method identifier is `probability.johnson_su_distribution` and the source catalog entry is
[C0295](../../IMPLEMENTATION_PROGRESS.md#c0295).

## Axilentra usage

The function needs SciPy, which the `scipy` extra installs:

```bash
python -m pip install "axilentra[scipy]"
```

```python
from axilentra.probability import distribution_quantile, johnson_su_distribution

distribution = johnson_su_distribution(-1, 2)
lower, median, upper = distribution_quantile(distribution, [0.01, 0.5, 0.99])
assert (round(lower, 2), round(median, 2), round(upper, 2)) == (-0.71, 0.52, 2.54)
```

The negative `skew` gives a longer right tail: the upper point is 2.02 away from the median, and the lower
one only 1.23.

The full signature is `johnson_su_distribution(skew, tail, *, location=0, scale=1, backend=None)`. See the
[API reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0.

Pass the result to `distribution_density`, `distribution_cumulative`, or `distribution_quantile`. The page
of [Student's t-distribution](student_t_distribution.md) describes these functions, and how to calculate
small probabilities on the right side. To mirror this distribution, change the signs of `skew` and
`location`.

**From values to scores.** Axilentra has no function for the transformation, because it is one line. The
score of a value $x$ is

```python
import numpy as np

skew, tail, location, scale = -1, 2, 0, 1
values = np.array([-0.713, 0.522, 2.543])
scores = skew + tail * np.arcsinh((values - location) / scale)
print(scores.round(2))
```

```text
[-2.33  0.    2.33]
```

These are the 1%, 50%, and 99% points of the standard normal distribution.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `skew` | $\gamma$ | Which side is longer: positive for the **left** one | A finite number, no unit | Required |
| `tail` | $\delta$ | How light the tails are: a *smaller* number means heavier tails | A finite number above 0, no unit | Required |
| `location` | $\xi$ | Shift. The median and the mean only for `skew=0` | A finite number, unit of the data | 0 |
| `scale` | $\lambda$ | Width. Not the standard deviation | A finite number above 0, unit of the data | 1 |
| `backend` | Not applicable | Implementation that performs the calculation | `"scipy"` | `None`: `"scipy"` |
| Result | Not applicable | Distribution for the three functions | A `Distribution` with a name, parameters, and a backend | Not applicable |

## Mathematical formulation

A value $X$ has the Johnson SU distribution if

$$
Z = \gamma + \delta \, \operatorname{arsinh}\!\left( \frac{X - \xi}{\lambda} \right)
$$ (js-score)

is standard normal. Here $\operatorname{arsinh}(y) = \ln\big( y + \sqrt{y^2 + 1} \big)$ is the inverse of
$\sinh(y) = (e^y - e^{-y})/2$. With $y = (x - \xi)/\lambda$ and
$z = \gamma + \delta \operatorname{arsinh}(y)$, the cumulative probability, the density, and the quantile
are

$$
F(x) = \Phi(z) , \qquad
f(x) = \frac{\delta}{\lambda \sqrt{1 + y^2}} \, \varphi(z) , \qquad
Q(p) = \xi + \lambda \sinh\!\left( \frac{\Phi^{-1}(p) - \gamma}{\delta} \right) ,
$$ (js-functions)

where $\varphi$, $\Phi$, and $\Phi^{-1}$ are the density, the cumulative probability, and the quantile of
the standard normal distribution. Choi, Liu, and Seo give the transformation in the equation (7), together
with the two other families of Johnson {footcite:p}`choi-2019`.

With $w = e^{1/\delta^2}$, the mean and the variance are

$$
E[X] = \xi - \lambda \sqrt{w} \, \sinh\!\left( \frac{\gamma}{\delta} \right) , \qquad
\operatorname{Var}(X) = \frac{\lambda^2}{2} \, (w - 1)
\left( w \cosh\!\left( \frac{2 \gamma}{\delta} \right) + 1 \right) .
$$ (js-moments)

## Theory and mathematical reasoning

### Why the transformation makes heavy tails

Go backward: take a standard normal $Z$ and calculate $X = \sinh(Z / \delta)$. Close to 0,
$\sinh(y) \approx y$, so nothing much happens. Far from 0, $\sinh(y) \approx \frac{1}{2} e^{y}$ grows
exponentially. So the center keeps its form, and the extreme values are pulled far outward.

A small $\delta$ makes $Z/\delta$ large, so more of the values reach the exponential part. This is why a
*smaller* `tail` means *heavier* tails.

For a large $x$, the probability of a larger value is about $\Phi(-\delta \ln(2x))$ for $\gamma = 0$. This
decreases faster than any power of $x$, unlike for [Student's t-distribution](student_t_distribution.md). So
the mean, the variance, and all other averages of powers exist for all parameters. But the kurtosis can
become very large. In the table, all distributions are symmetric, and the last two columns are divided by
the standard deviation.

| `tail`, for `skew=0` | Standard deviation for the scale 1 | Excess kurtosis | 1% | 0.1% |
| --- | --- | --- | --- | --- |
| 1 | 1.787 | 33.19 | −2.837 | −6.137 |
| 1.5 | 0.846 | 3.89 | −2.661 | −4.561 |
| 2 | 0.570 | 1.51 | −2.535 | −3.929 |
| 3 | 0.353 | 0.53 | −2.425 | −3.465 |
| 5 | 0.204 | 0.17 | −2.363 | −3.225 |

The normal distribution has −2.326 and −3.090. For `skew=0`, the excess kurtosis is
$\frac{1}{2} (w^4 + 2 w^2 + 3) - 3$.

### Why a positive skew makes the left tail longer

By {eq}`js-functions`, $X$ is $\sinh$ of a normal value with the mean $-\gamma / \delta$. For a positive
$\gamma$, most of these values are negative. There, the exponential growth pulls them further to the left.
The median is

$$
\xi - \lambda \sinh(\gamma / \delta) ,
$$ (js-median)

so it is also below `location` then. A quick check before you use foreign parameters: `skew=1` must give a
median *below* the location.

### The density

The probability of a value up to $x$ is $\Phi(z)$, because $z$ grows with $x$. The density is the
derivative. The chain rule gives $\varphi(z) \cdot \frac{dz}{dx}$, and the derivative of
$\operatorname{arsinh}(y)$ is $1/\sqrt{1 + y^2}$. This gives the density in {eq}`js-functions`.

### The mean and the variance

For a standard normal $Z$, the average of $e^{k Z}$ is $e^{k^2/2}$. Write $\sinh$ as two exponentials:

$$
E\left[ \sinh\!\left( \frac{Z - \gamma}{\delta} \right) \right]
= \frac{1}{2} \left( e^{-\gamma/\delta} - e^{\gamma/\delta} \right) e^{1/(2 \delta^2)}
= - \sqrt{w} \, \sinh\!\left( \frac{\gamma}{\delta} \right) .
$$

For the variance, use $\sinh^2(y) = \frac{1}{2} (\cosh(2y) - 1)$ in the same way. This gives
$E[\sinh^2] = \frac{1}{2} \big( w^2 \cosh(2\gamma/\delta) - 1 \big)$. Subtract the square of the mean,
$w \sinh^2(\gamma/\delta) = \frac{w}{2} (\cosh(2\gamma/\delta) - 1)$. The result is {eq}`js-moments`.

So neither `location` nor `scale` is what the names suggest. For `skew=0.7` and `tail=1.5`, with the
location 0 and the scale 1, the mean is −0.604 and the variance 0.920.

### What a score means

The score {eq}`js-score` answers: "How unusual is this value, on the scale of a normal distribution?" The
score 3 has the same probability of being exceeded, 0.135%, for every skew. The ordinary standardized value,
that is, the deviation from the mean divided by the standard deviation, has no such meaning for skewed data.
The advanced example shows how large the difference is.

The scores are exactly normal only if the parameters are right. If you estimated them from the same data,
the scores look a little more normal than they are.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | Proportional to the number of points |
| Auxiliary memory | Proportional to the number of points |
| Input dimensions | Any for the points. One distribution per call |
| Processes arrays in bulk | Yes |

- **Simple formulas:** the density, the cumulative probability, and the quantile need only functions of the
  normal distribution. No integration is necessary.
- **Mirroring:** if $X$ has the parameters $\gamma$ and $\xi$, then $-X$ has $-\gamma$ and $-\xi$.
- **Another unit:** if you multiply the data by a positive number, multiply `location` and `scale` by it
  too. The other parameters stay.
- **Nearly normal:** for `skew=0`, a large `tail`, and `scale` equal to `tail` times $s$, the distribution
  is nearly normal with the standard deviation $s$.
- **Lightest tails:** the tails are always heavier than normal.
- **Sums:** the sum of two independent values does not have such a distribution.
- **Parameters are not estimated:** the functions evaluate a distribution that you describe.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Using the wrong sign of `skew`.* This is the most frequent one. Nothing warns you, and the two sides are
  exchanged.
- *Exchanging `skew` and `tail`.* See the warning at the top of this page.
- *Expecting heavier tails for a larger `tail`.* It is the opposite.
- *Passing the mean and the standard deviation as `location` and `scale`.* They differ by {eq}`js-moments`.
- *Using the distribution for values with a hard limit*, such as waiting times. It gives negative values a
  positive probability. Check whether this probability is small enough.
- *Confusing it with the Johnson SB distribution*, which describes values between two limits.

## When, where, and why to use the method

Use the distribution when:

- the data are skewed, have heavy tails, and the next step needs normally distributed values;
- you want limits for a control chart that have the same meaning on both sides;
- you need simple formulas, for example for fast simulations: draw normal numbers and transform them.

Avoid it, or take care, when:

- the values have a natural limit, such as shares or concentrations close to 0;
- the tails are lighter than normal. See the [generalized error
  distribution](generalized_error_distribution.md);
- you want parameters with a direct meaning. In the [skewed
  t-distribution](skewed_student_t_distribution.md), they are the mean and the standard deviation;
- the data have two peaks. A transformation with this formula cannot repair that.

## Illustrations of the theory

```{figure} assets/johnson_su_distribution_definition.svg
:alt: Left, three densities with the tail 1.5. For the skew minus 1, the peak is right of 0 and the long tail is on the right. For 0, the curve is symmetric. For plus 1, it is the mirror image of the first, with the long tail on the left. Right, the transformation: the value on the vertical axis against the normal score from minus 3 to 3, for the tails 1, 2, and 5. The curve for the tail 5 is nearly a straight line, and the curve for the tail 1 bends steeply to about 10 at the score 3.

Left: the effect of the sign of `skew`. Right: how a normal score becomes a value, for `skew=0` and the
scale 1.
```

On the left, remember the direction: plus means a long *left* tail. On the right, the steep ends of the
curve for the tail 1 pull extreme values outward.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py).

## Worked practical example

### Problem statement

The delay of a signal, in milliseconds after a planned time, follows a Johnson SU distribution with the skew
$-\ln 2$, the tail 1, the location 10, and the scale 4. What is the median? How often is the delay at most
10 ms, and how often is it more than 17.5 ms? The numbers are constructed for this example.

### Mathematical setup

The parameters are $\gamma = -\ln 2 \approx -0.693$, $\delta = 1$, $\xi = 10$, and $\lambda = 4$. Because of
the negative $\gamma$, the right tail is longer.

### Step-by-step mathematical solution

*Median.* By {eq}`js-median`, with
$\sinh(\ln 2) = \frac{1}{2} \left( 2 - \frac{1}{2} \right) = \frac{3}{4}$, it is
$10 + 4 \cdot \frac{3}{4} = 13$ ms.

*At most 10 ms.* The score is $z = -\ln 2 + \operatorname{arsinh}(0) = -0.693$, so the probability is
$\Phi(-0.693) \approx 24.4\%$.

*More than 17.5 ms.* Here $y = 7.5 / 4 = 15/8$ and $\sqrt{1 + y^2} = 17/8$, so
$\operatorname{arsinh}(15/8) = \ln(32/8) = 2 \ln 2$. The score is $z = -\ln 2 + 2 \ln 2 = 0.693$. The
probability of a larger value is $1 - \Phi(0.693) = \Phi(-0.693)$, again $24.4\%$.

The two points are equally unusual, but not equally far from the median: 3 ms below and 4.5 ms above.

### Reproduction with Python and Axilentra

```python
import math
from statistics import NormalDist

from axilentra.probability import (
    distribution_cumulative,
    distribution_quantile,
    johnson_su_distribution,
)

delay = johnson_su_distribution(-math.log(2), 1, location=10, scale=4)
mirrored = johnson_su_distribution(math.log(2), 1, location=-10, scale=4)
median = distribution_quantile(delay, 0.5)
early = distribution_cumulative(delay, 10)
late = distribution_cumulative(mirrored, -17.5)
print(f"median: {median:.1f} ms")
print(f"at most 10 ms: {early:.1%}, more than 17.5 ms: {late:.1%}")

wrong_sign = johnson_su_distribution(math.log(2), 1, location=10, scale=4)
print(f"median with the wrong sign: {distribution_quantile(wrong_sign, 0.5):.1f} ms")

# Compare with the solution above.
assert math.isclose(median, 13, rel_tol=1e-12)
assert math.isclose(early, NormalDist().cdf(-math.log(2)), rel_tol=1e-12)
assert math.isclose(late, early, rel_tol=1e-12)
```

The example needs the `scipy` extra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
median: 13.0 ms
at most 10 ms: 24.4%, more than 17.5 ms: 24.4%
median with the wrong sign: 7.0 ms
```

The numbers agree with the solution above. With the wrong sign, the median lies on the other side of 10 ms.

```{figure} assets/johnson_su_distribution_example.svg
:alt: Left, the density of the delay from minus 15 to 45 ms. The peak is near 11.5 ms, and the right tail is long. The areas below 10 ms and above 17.5 ms are shaded, each with 24.4 percent. A dashed line marks the median at 13 ms. A dotted curve shows the wrong sign, with the long tail on the left. Right, the normal density of the scores with the same areas shaded, below minus 0.69 and above 0.69. They are symmetric.

Left: density of the delay, and the density with the wrong sign. Right: the same areas for the scores.
```

**How to read the figure.** The shaded areas are equal on both sides, in both plots. On the left, the right
one is spread over a longer range. On the right, the transformation has made both sides alike.

## Advanced example: a control chart for skewed data

### Problem statement

A furnace is usually hotter than its set temperature. A control chart shall raise an alarm if the difference
is unusual. The usual rule takes the mean plus and minus 3 standard deviations. For normal data, this gives
135 false alarms per 100,000 measurements on each side. *How many are there for skewed data, and what is a
better rule?*

From long experience, the differences in kelvins follow a Johnson SU distribution with the skew −1, the
tail 1.5, the location 10, and the scale 4. The numbers are constructed for this example.

### Mathematical setup

The rule compares the standardized value $(x - \text{mean}) / \text{deviation}$ with $\pm 3$. The better
rule compares the score {eq}`js-score` with $\pm 3$. In kelvins, the limits of the better rule are the
quantiles for the probabilities $\Phi(-3)$ and $\Phi(3)$.

### Step-by-step mathematical solution

*Limits of the usual rule.* Here $w = e^{1/2.25} = 1.5596$ and $\gamma/\delta = -2/3$. By {eq}`js-moments`,
the mean is $10 + 4 \cdot 1.2488 \cdot 0.7172 = 13.58$, and the standard deviation is
$4 \sqrt{\tfrac{1}{2} \cdot 0.5596 \cdot (1.5596 \cdot 2.0286 + 1)} = 4.32$. So the limits are 0.63
and 26.54.

*Limits of the better rule.* By {eq}`js-functions`,

$$
10 + 4 \sinh\!\left( \frac{-3 + 1}{1.5} \right) = 2.94 , \qquad
10 + 4 \sinh\!\left( \frac{3 + 1}{1.5} \right) = 38.64 .
$$

The upper limit is much higher, and the lower one a little higher. Both follow from the long right tail.

### Reproduction with Python and Axilentra

```python
import math
from statistics import NormalDist

import numpy as np

from axilentra.probability import distribution_quantile, johnson_su_distribution

skew, tail, location, scale = -1, 1.5, 10, 4
heat = johnson_su_distribution(skew, tail, location=location, scale=scale)
w = math.exp(1 / tail**2)
mean = location - scale * math.sqrt(w) * math.sinh(skew / tail)
variance = scale**2 / 2 * (w - 1) * (w * math.cosh(2 * skew / tail) + 1)
deviation = math.sqrt(variance)

normal = NormalDist()
limits = {
    "usual rule": (mean - 3 * deviation, mean + 3 * deviation),
    "score rule": tuple(distribution_quantile(heat, [normal.cdf(-3), normal.cdf(3)])),
}

# Simulate measurements: choose random probabilities and take their quantiles.
generator = np.random.default_rng(6)
values = distribution_quantile(heat, generator.random(1_000_000))
scores = skew + tail * np.arcsinh((values - location) / scale)
print(f"scores: mean {scores.mean():.3f}, standard deviation {scores.std():.3f}")

print("              limits         false alarms per 100,000")
print("              lower  upper   lower  upper")
for name, (low, high) in limits.items():
    alarms = [100_000 * np.mean(values < low), 100_000 * np.mean(values > high)]
    print(f"{name:12} {low:6.2f} {high:6.2f}   {alarms[0]:5.0f}  {alarms[1]:5.0f}")
```

### Results and example visualizations

The program prints:

```text
scores: mean -0.000, standard deviation 1.000
              limits         false alarms per 100,000
              lower  upper   lower  upper
usual rule     0.63  26.54      38   1444
score rule     2.94  38.64     142    130
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/johnson_su_distribution_data.svg
:alt: Left, a histogram of the simulated differences from minus 5 to 50 kelvins. The right tail is long. The solid lines mark the limits of the usual rule at 0.6 and 26.5, the dashed lines the limits of the score rule at 2.9 and 38.6. Right, a histogram of the scores with the curve of the standard normal distribution, which follows the bars from minus 4 to 4.

Left: the simulated differences and the limits of both rules. Right: the scores and the normal density.
```

**How to read the figure.** On the left, the upper limit of the usual rule still lies inside the tail. On
the right, the scores have the shape that the rule of 3 standard deviations expects.

#### False alarms

```{figure} assets/johnson_su_distribution_advanced.svg
:alt: Two groups of bars with the number of false alarms per 100,000 measurements on a logarithmic axis. Usual rule: 38 below the lower limit and 1,444 above the upper one. Score rule: 142 and 130. A dashed line marks the expected number, 135.

False alarms per 100,000 measurements for both rules. The dashed line marks the 135 that the rule promises.
```

**How to read the figure.** The axis is logarithmic. The usual rule gives too many alarms above and too few
below. The bars of the score rule are at the line.

**What this means for the furnace.**

- The usual rule gives about eleven times as many false alarms above the upper limit as promised. People
  soon ignore such a chart.
- Below the lower limit, the usual rule gives too few alarms. This looks good, but a furnace that is too
  cold is noticed later.
- The score rule keeps its promise on both sides. You can plot the scores with the limits $-3$ and $3$, or
  the values with the limits 2.94 and 38.64. Both are the same rule.

**Before you use this with your own data:**

- The parameters are known here. If you estimate them, use many measurements from a period without problems.
- Limits for rare events depend on the tail. Compare the number of alarms with the promise on data that you
  did not use for the estimate.
- Draw a histogram of the scores. If it is not normal, the distribution does not fit.
- Skewed data can also be a mixture of two states, such as a furnace with an open and a closed door. Then
  treat the states separately.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Distributions with heavy tails](../../tutorials/tutorial-19-distributions-with-heavy-tails.md): a
  score that says how unusual a day was, and the opposite sign of `skew`, in the advanced notebook.

## References and Further Reading

Choi, Liu, and Seo describe the family of Johnson in the section 2.3 and give the density and the cumulative
probability in the equation (16), with other parameters. They also explain why the distribution appears in a
model of prices whose variability changes.

```{footbibliography}
```
