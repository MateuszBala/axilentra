# Generalized error distribution

## Overview

Errors of a measurement or of a model are often assumed to be normally distributed. The assumption can fail
in two directions: extreme errors can be more common than expected, or less common. The generalized error
distribution covers both. One number, the `shape`, sets how quickly large errors become rare.

- With the shape 1, it is the *Laplace distribution*, with a sharp peak and heavier tails than normal.
- With a shape below 1, the peak is even sharper and the tails are even heavier.
- With the shape 2, it is the normal distribution.
- With a large shape, it is nearly the uniform distribution: all errors up to a limit are equally common,
  and larger ones hardly occur.

The distribution is symmetric. It is also called the *exponential power distribution* or the *generalized
normal distribution*. Far enough from the center, its tails are lighter than those of [Student's
t-distribution](student_t_distribution.md), whatever the shape. But for a small shape, this can be very far.

The largest trap is the notation. Several authors use the same symbols for different widths, and in one
common notation the shape even runs in the opposite direction. This page shows how to convert them.

You need the idea of a density and of a standard deviation. The page of [Student's
t-distribution](student_t_distribution.md) explains how to work with a distribution object and with the
three functions that evaluate it.

In Axilentra, the method identifier is `probability.generalized_error_distribution` and the source catalog
entry is [C0230](../../IMPLEMENTATION_PROGRESS.md#c0230).

## Axilentra usage

The function needs SciPy, which the `scipy` extra installs:

```bash
python -m pip install "axilentra[scipy]"
```

```python
from axilentra.probability import distribution_quantile, generalized_error_distribution

standard_normal = generalized_error_distribution(2, scale=2**0.5)
assert round(distribution_quantile(standard_normal, 0.975), 3) == 1.960
```

**The scale of the normal distribution is $\sqrt{2}$ here, not 1.** With `scale=1`, the same quantile
is 1.386, and nothing warns you.

The full signature is `generalized_error_distribution(shape, *, location=0, scale=1, backend=None)`. See the
[API reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0.

Pass the result to `distribution_density`, `distribution_cumulative`, or `distribution_quantile`. The page
of [Student's t-distribution](student_t_distribution.md) describes these functions, and how to calculate
small probabilities on the right side. To mirror this distribution, change the sign of `location`.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `shape` | $p$ | How quickly large errors become rare: a smaller shape means heavier tails | Above 0 and at most 20, no unit | Required |
| `location` | $\mu$ | Center: the mean, the median, and the peak | A finite number, unit of the data | 0 |
| `scale` | $\sigma$ | Width. Not the standard deviation | A finite number above 0, unit of the data | 1 |
| `backend` | Not applicable | Implementation that performs the calculation | `"scipy"` | `None`: `"scipy"` |
| Result | Not applicable | Distribution for the three functions | A `Distribution` with a name, parameters, and a backend | Not applicable |

A shape of 0 or less raises `ValueError`. A shape above 20 raises `UnsupportedCapabilityError`: the
distribution exists, but SciPy loses digits close to the center.

## Mathematical formulation

With $z = (x - \mu)/\sigma$, the density is

$$
f(x) = \frac{1}{2 \sigma \, \Gamma(1 + 1/p)} \, \exp\!\left( -|z|^p \right) .
$$ (ge-density)

$\Gamma$ is the gamma function, which extends the factorial: $\Gamma(n) = (n - 1)!$ for whole numbers
$n \ge 1$. The first factor only makes the area under the curve 1.

The variance and the {term}`excess kurtosis <kurtosis>` are

$$
\operatorname{Var}(X) = \sigma^2 \, \frac{\Gamma(3/p)}{\Gamma(1/p)} , \qquad
\text{excess kurtosis} = \frac{\Gamma(5/p) \, \Gamma(1/p)}{\Gamma(3/p)^2} - 3 .
$$ (ge-moments)

Nelson uses the distribution for the returns of shares {footcite:p}`nelson-1991`, and Chan, Choy, and Walker
compare it with other symmetric distributions {footcite:p}`chan-2020`. Both write it in another way, as
explained below.

## Theory and mathematical reasoning

### What the shape does

The logarithm of the density is a constant minus $|z|^p$. So the shape says how fast the "penalty" for a
large error grows:

- for $p = 1$, each further unit costs the same. The density becomes smaller by the same factor each time;
- for $p = 2$, further units cost more and more. This is the normal distribution;
- for a large $p$, the penalty is nearly 0 for $|z| < 1$ and enormous for $|z| > 1$. This gives a box from
  $\mu - \sigma$ to $\mu + \sigma$.

For $p < 2$, the tails are heavier than normal. But for every $p$, all powers of the values have a finite
average, because $e^{-|z|^p}$ decreases faster than any power of $|z|$ grows. This is the important
difference from Student's t-distribution.

So the t-distribution always has the heavier tails in the end. But "in the end" can be far away. The table
compares both for the standard deviation 1, with 5 degrees of freedom for the t-distribution:

| Shape | Excess kurtosis | Large values are more common than for the t-distribution up to |
| --- | --- | --- |
| 0.3 | 171 | 427 standard deviations |
| 0.5 | 22.2 | 31 standard deviations |
| 1 | 3 | 3.9 standard deviations |
| 1.5 | 0.76 | 2.2 standard deviations |

### Everything follows from the gamma distribution

Let $G = |Z|^p$ for a value $Z$ with the scale 1. For $z > 0$, substitute $g = z^p$, so $z = g^{1/p}$ and
$dz = \frac{1}{p} g^{1/p - 1} dg$. The density of $G$ is then proportional to

$$
g^{1/p - 1} \, e^{-g} .
$$ (ge-gamma)

This is the gamma distribution with the parameter $1/p$. Three results follow.

*The constant.* The area of $e^{-|z|^p}$ is
$\frac{2}{p} \int_0^\infty g^{1/p - 1} e^{-g} \, dg = \frac{2}{p} \Gamma(1/p) = 2 \, \Gamma(1 + 1/p)$.

*The averages of powers.* $E|Z|^k = E[G^{k/p}] = \Gamma\big( (k + 1)/p \big) / \Gamma(1/p)$. The numbers
$k = 2$ and $k = 4$ give {eq}`ge-moments`.

*The cumulative probability.* For $x > \mu$, a value above $x$ needs the right side, with the probability
$1/2$, and $G > z^p$:

$$
P(X > x) = \frac{1}{2} \, P(G > z^p) .
$$ (ge-cumulative)

It is also a recipe for random numbers: draw $G$ from the gamma distribution, take the root $G^{1/p}$, and
choose the sign at random.

### The scale is not the standard deviation

By {eq}`ge-moments`, a distribution with the standard deviation $s$ needs

$$
\sigma = s \, \sqrt{\frac{\Gamma(1/p)}{\Gamma(3/p)}} .
$$ (ge-scale)

In the table, all distributions have the standard deviation 1. The last two columns give the points below
which 1% and 0.1% of the values lie.

| Shape | Scale for the standard deviation 1 | Excess kurtosis | 1% | 0.1% |
| --- | --- | --- | --- | --- |
| 0.5 | 0.091 | 22.2 | −3.107 | −6.536 |
| 1 (Laplace) | 0.707 | 3 | −2.766 | −4.394 |
| 1.5 | 1.164 | 0.76 | −2.498 | −3.538 |
| 2 (normal) | 1.414 | 0 | −2.326 | −3.090 |
| 4 | 1.720 | −0.81 | −2.016 | −2.398 |
| 8 | 1.783 | −1.08 | −1.839 | −2.047 |

### The same distribution in other notations

All these notations describe the same curves. Always check two things: whether a factor $\frac{1}{2}$ stands
in the exponent, and whether a larger number means lighter or heavier tails.

| Source | Exponent | Shape here | Scale here |
| --- | --- | --- | --- |
| This function | $-\lvert (x - \mu)/\sigma \rvert^p$ | $p$ | $\sigma$ |
| Nelson, page 352 | $-\frac{1}{2} \lvert z/\lambda \rvert^\upsilon$ | $p = \upsilon$ | $\sigma = 2^{1/\upsilon} \lambda$ |
| Chan, Choy, and Walker, page 84 | $-\frac{1}{2} \lvert (y - \mu)/\sigma_C \rvert^{2/\beta}$ | $p = 2/\beta$ | $\sigma = 2^{\beta/2} \sigma_C$ |

Nelson chooses $\lambda$ so that the standard deviation is 1. Then the scale here is {eq}`ge-scale` with
$s = 1$.

In the notation of Chan, Choy, and Walker, $\beta = 1$ is the normal and $\beta = 2$ the Laplace
distribution. A larger $\beta$ means *heavier* tails. In this function, the shape 1 is the Laplace and the
shape 2 the normal distribution. So if you pass $\beta$ as `shape`, you exchange the two, and nothing warns
you.

*Why the scale changes.* Write $\frac{1}{2} |z/\lambda|^\upsilon = |z / (2^{1/\upsilon} \lambda)|^\upsilon$.
The factor $\frac{1}{2}$ moves into the scale.

### Estimating the scale for a known shape

If the shape $p$ is known and the location is 0, the best scale for the data $x_1, \dots, x_n$ has a simple
formula. "Best" means here that the data are as probable as possible, which is the principle of *maximum
likelihood*. The logarithm of the likelihood is

$$
\ell(\sigma) = -n \ln \sigma - \sum_{i=1}^{n} \frac{|x_i|^p}{\sigma^p} - n \ln\big( 2 \, \Gamma(1 + 1/p) \big) .
$$

Its derivative is 0 for

$$
\sigma = \left( \frac{p}{n} \sum_{i=1}^{n} |x_i|^p \right)^{1/p} .
$$ (ge-estimate)

For $p = 2$, this is $\sqrt{2}$ times the usual standard deviation around 0. The advanced example uses the
formula.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | Proportional to the number of points |
| Auxiliary memory | Proportional to the number of points |
| Input dimensions | Any for the points. One distribution per call |
| Processes arrays in bulk | Yes |

- **Symmetry:** $F(\mu - d) = 1 - F(\mu + d)$.
- **Another unit:** if you multiply the data by a positive number, multiply `location` and `scale` by it
  too. The shape stays.
- **Sums:** except for $p = 2$, the sum of two independent values does not have such a distribution.
- **Corner at the peak:** for $p \le 1$, the density has a sharp corner at the center. This can disturb
  programs that search for the best location by derivatives.
- **Very small shapes:** the tails become so long that quantiles exceed the largest number of `float64`. For
  the shape 0.005 and the probability 1%, the function raises `OverflowError`.
- **Parameters are not estimated:** the functions evaluate a distribution that you describe.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Using `scale=1` for the standard normal distribution.* The scale is $\sqrt{2}$.
- *Passing the standard deviation as `scale`.* Convert it with {eq}`ge-scale`.
- *Taking over parameters from another program without comparing the formulas.* Check one known value: with
  the shape 2 and the standard deviation 1, the 97.5% quantile must be 1.960.
- *Passing a shape for which larger means heavier*, such as $\beta$ above.
- *Expecting very heavy tails for a shape of 1 or more.* Even the Laplace distribution makes 10 standard
  deviations very rare. If the data contain such values, use [Student's
  t-distribution](student_t_distribution.md).

## When, where, and why to use the method

Use the distribution when:

- you want to test whether errors are normal, and the answer can be "heavier" or "lighter";
- the tails are only moderately heavier than normal;
- you know that large errors are practically excluded, for example by a check of the product. Then a shape
  above 2 can fit.

Avoid it, or take care, when:

- the two sides differ. See the [skewed t-distribution](skewed_student_t_distribution.md);
- single values are very far away, such as 10 standard deviations. A shape well below 1 allows them, but it
  also gives an extremely sharp peak;
- the peak is round but the tails are heavy. For $p < 2$, this distribution is always more pointed than the
  normal one. Student's t-distribution keeps a round peak.

## Illustrations of the theory

```{figure} assets/generalized_error_distribution_definition.svg
:alt: Two plots of distributions with the standard deviation 1. Left, the densities for the shapes 1, 2, and 8. The shape 1 has a sharp peak of 0.71 in the center, the shape 2 is the normal bell with 0.40, and the shape 8 is nearly a box from minus 1.8 to 1.8 with the height 0.30. Right, the probability of a value further from the center than x on a logarithmic axis. The shape 8 ends near 2.3. The shape 2 is a curve that bends down. The shape 1 is a straight line. Student's t-distribution with 4 degrees of freedom is a dashed line that bends upward and lies above the others for large x.

Distributions with the same standard deviation. Left: density for three shapes. Right: probability of a
value further from the center than $x$, with Student's t-distribution for comparison.
```

The right plot shows the difference between the kinds of tails. On a logarithmic axis, the shape 1 gives a
straight line, because each step has the same factor. Larger shapes bend down. The t-distribution bends
upward: its extreme values become rarer more and more slowly.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py).

## Worked practical example

### Problem statement

The position errors of a robot follow a Laplace distribution, that is, the shape 1, with the scale 2 mm. How
often is an error larger than 4 mm in either direction? How often larger than 12 mm? Which limit contains
95% of the errors? And what would a normal distribution with the same standard deviation say? The numbers
are constructed for this example.

### Mathematical setup

The parameters are $p = 1$, $\mu = 0$, and $\sigma = 2$. By {eq}`ge-moments`, the variance is
$4 \cdot \Gamma(3)/\Gamma(1) = 8$, so the standard deviation is $2 \sqrt{2} \approx 2.83$ mm.

### Step-by-step mathematical solution

For $p = 1$, the gamma distribution in {eq}`ge-gamma` is the exponential distribution, with
$P(G > g) = e^{-g}$. So the probability of an error beyond $\pm x$ is $e^{-x/2}$.

*4 mm:* $e^{-2} \approx 13.5\%$. The normal distribution gives $2 \Phi(-4/2.83) \approx 15.7\%$, where
$\Phi$ is its cumulative probability.

*12 mm:* $e^{-6} \approx 0.25\%$. The normal distribution gives $2 \Phi(-4.24) \approx 0.0022\%$, about 112
times less.

*95%:* $e^{-x/2} = 0.05$ gives $x = 2 \ln 20 \approx 5.99$ mm. The normal distribution gives
$1.960 \cdot 2.83 \approx 5.54$ mm.

### Reproduction with Python and Axilentra

```python
import math
from statistics import NormalDist

from axilentra.probability import (
    distribution_cumulative,
    distribution_quantile,
    generalized_error_distribution,
)

errors = generalized_error_distribution(1, scale=2)
normal = NormalDist(0, math.sqrt(8))
print("             Laplace    normal")
for limit in (4, 12):
    share = 2 * distribution_cumulative(errors, -limit)
    print(f"above {limit:2} mm {share:8.4%}  {2 * normal.cdf(-limit):8.4%}")
bound = distribution_quantile(errors, 0.975)
print(f"95% limit   {bound:5.2f} mm  {normal.inv_cdf(0.975):5.2f} mm")

# Compare with the solution above.
assert math.isclose(2 * distribution_cumulative(errors, -4), math.exp(-2), rel_tol=1e-12)
assert math.isclose(bound, 2 * math.log(20), rel_tol=1e-12)
```

The example needs the `scipy` extra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
             Laplace    normal
above  4 mm 13.5335%  15.7299%
above 12 mm  0.2479%   0.0022%
95% limit    5.99 mm   5.54 mm
```

The numbers agree with the solution above. For 95%, take the 97.5% quantile, because 2.5% lie on each side.

```{figure} assets/generalized_error_distribution_example.svg
:alt: Left, the density of the robot's error from minus 14 to 14 mm. The Laplace distribution has a sharp peak of 0.25 at 0. The normal distribution with the same standard deviation is round and lower. The areas beyond minus 4 and 4 mm are shaded and together contain 13.5 percent. Right, the probability of an error beyond a limit on a logarithmic axis. The Laplace distribution is a straight line and crosses the normal curve near 5 mm. At 12 mm, it gives 0.25 percent and the normal distribution 0.0022 percent.

Left: density, with the errors beyond 4 mm shaded. Right: probability of an error beyond a limit in either
direction.
```

**How to read the figure.** The Laplace distribution has more very small and more very large errors, and
fewer in between. On the right, its straight line loses the same factor for each millimeter.

## Advanced example: which shape do the errors have?

### Problem statement

A model predicts the consumption of electricity. There are 2,000 past errors, with a standard deviation
close to 1. An operator needs the limit that an error falls below in only 1 of 1,000 cases. *Is the normal
distribution good enough, and if not, which shape fits?*

In the simple example, the shape was known. Here, it must be found, and then given to a second program that
uses the notation of Chan, Choy, and Walker. The errors are simulated with the shape 1.3 and the standard
deviation 1, so we know the truth.

### Mathematical setup

For each shape $p$ from 0.8 to 2.4, take the best scale from {eq}`ge-estimate` and calculate the sum of the
logarithms of the densities of all errors. This *log-likelihood* says how well the shape fits. Larger is
better, and only differences matter.

A usual rule for one unknown parameter: all shapes whose log-likelihood is at most 1.92 below the largest
one agree with the data at the level 95%. The number 1.92 is half of 3.84, the 95% quantile of the
chi-squared distribution with one degree of freedom. The rule is an approximation for many data.

### Step-by-step mathematical solution

*Simulation.* By {eq}`ge-gamma`, draw $G$ from the gamma distribution with the parameter $1/1.3$ and take
$\pm G^{1/1.3}$. Divide by $\sqrt{\Gamma(3/1.3)/\Gamma(1/1.3)}$ to get the standard deviation 1.

*Result of the search.* The program finds the shape 1.3 with the scale 1.003. The shapes 1.2 and 1.4 are
within the limit of 1.92. The normal distribution, with the shape 2, is 43.1 below, so it does not fit.

*Other notation.* $\beta = 2 / 1.3 = 1.538$ and $\sigma_C = 2^{-1/1.3} \cdot 1.003 = 0.588$.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.probability import (
    distribution_density,
    distribution_quantile,
    generalized_error_distribution,
)

true_shape, size = 1.3, 2_000
true_scale = math.sqrt(math.gamma(1 / true_shape) / math.gamma(3 / true_shape))
generator = np.random.default_rng(3)
signs = generator.choice([-1, 1], size)
errors = signs * true_scale * generator.gamma(1 / true_shape, size=size) ** (1 / true_shape)


def fit(shape):
    scale = (shape * np.mean(np.abs(errors) ** shape)) ** (1 / shape)
    distribution = generalized_error_distribution(shape, scale=scale)
    return distribution, np.log(distribution_density(distribution, errors)).sum()


shapes = [round(0.8 + 0.1 * step, 1) for step in range(17)]
fits = {shape: fit(shape) for shape in shapes}
best = max(shapes, key=lambda shape: fits[shape][1])
differences = {shape: fits[shape][1] - fits[best][1] for shape in shapes}

print("shape  scale  log-likelihood  0.1% limit")
for shape in (1.0, 1.2, 1.3, 1.4, 2.0):
    distribution = fits[shape][0]
    limit = distribution_quantile(distribution, 0.001)
    scale = distribution.parameters["scale"]
    print(f"{shape:5}  {scale:.3f}  {differences[shape]:14.1f}  {limit:10.2f}")
truth = generalized_error_distribution(true_shape, scale=true_scale)
print(f"true limit: {distribution_quantile(truth, 0.001):.2f}")

other_scale = 2 ** (-1 / best) * fits[best][0].parameters["scale"]
print(f"other notation: beta {2 / best:.3f}, sigma {other_scale:.3f}")
```

### Results and example visualizations

The program prints:

```text
shape  scale  log-likelihood  0.1% limit
  1.0  0.741           -15.6       -4.61
  1.2  0.924            -1.4       -3.99
  1.3  1.003             0.0       -3.77
  1.4  1.074            -1.3       -3.60
  2.0  1.398           -43.1       -3.05
true limit: -3.81
other notation: beta 1.538, sigma 0.588
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/generalized_error_distribution_data.svg
:alt: Left, the 2,000 errors in their order, most between minus 2 and 2, and all between minus 4 and 4. Right, a histogram of the errors with two curves. The curve for the shape 1.3 follows the pointed top of the bars. The normal curve is too low in the center and too high near 1.5.

Left: the errors. Right: histogram with the fitted distribution and with the normal one.
```

**How to read the figure.** On the left, nothing unusual is visible. On the right, compare the center: the
bars are higher than the normal curve. A higher center with the same standard deviation is a sign of heavier
tails.

#### The fit for each shape

```{figure} assets/generalized_error_distribution_advanced.svg
:alt: Left, the log-likelihood minus its largest value for shapes from 0.8 to 2.4. The curve has its maximum at 1.3 and falls to minus 15.6 at 1.0 and to minus 43.1 at 2.0. Only 1.2, 1.3, and 1.4 are above the dashed line at minus 1.92. Right, the 0.1 percent limit for each shape. It rises from minus 5.7 at 0.8 to minus 2.9 at 2.4. A dashed line marks the true limit, minus 3.81.

Left: how well each shape fits. Right: the limit for 1 of 1,000 cases that follows from each shape.
```

**How to read the figure.** On the left, points above the dashed line agree with the data. On the right, the
same shapes give limits between $-3.99$ and $-3.60$. The normal distribution would promise $-3.05$.

**What this means for the operator.**

- The normal distribution does not fit. Its limit of $-3.05$ is too close to 0, so it would be exceeded more
  often than promised.
- The fitted limit, $-3.77$, is close to the true one, $-3.81$. But the data do not fix it exactly: between
  $-3.99$ and $-3.60$, everything is plausible. Report this range too.
- For the other program, the shape is $\beta = 1.538$. Passing 1.3 there would give another distribution.

**Before you use this with your own data:**

- Check that the errors have the mean 0. If not, estimate the location too.
- The rule with 1.92 assumes that the errors are independent. Errors of neighboring hours are often related,
  and then the range is too narrow.
- A limit for 1 of 1,000 cases rests on about two of the 2,000 errors. The shape of the whole distribution
  replaces the missing data. This helps only if the distribution fits in the tail too.
- Compare with [Student's t-distribution](student_t_distribution.md). Both can fit the center equally well
  and give very different limits for rare events.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Distributions with heavy tails](../../tutorials/tutorial-19-distributions-with-heavy-tails.md):
  the shape 2 as the normal distribution, and the shape 1 between the normal and the t-distribution.

## References and Further Reading

Nelson gives the density in the equations (2.4) and (2.5) on page 352. Chan, Choy, and Walker describe it in
the section 2.3.2 as the exponential power distribution.

```{footbibliography}
```
