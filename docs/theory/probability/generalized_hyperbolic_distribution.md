# Generalized hyperbolic distribution

## Overview

Some data have more extreme values than the normal distribution allows, but fewer than [Student's
t-distribution](student_t_distribution.md) predicts, and often one side is longer. The generalized
hyperbolic distribution is made for them. It is a large family: one number, the `order`, selects a member.
The hyperbolic distribution and the [normal inverse Gaussian
distribution](normal_inverse_gaussian_distribution.md) belong to it, and Student's t-distribution is a limit
of it.

With five parameters, the distribution fits many shapes. This is also its weakness: very different
parameters can give nearly the same curve. The advanced example shows that even 2,000 values hardly say
anything about the order. So choose the order for a reason, and do not expect the data to find it.

Another trap is the notation. Most papers use two parameters that depend on the unit of the data. This
function uses two without a unit. The page shows the conversion.

You need the idea of a density and of a standard deviation. The page of [Student's
t-distribution](student_t_distribution.md) explains how to work with a distribution object and with the
three functions that evaluate it.

In Axilentra, the method identifier is `probability.generalized_hyperbolic_distribution` and the source
catalog entry is [C0234](../../IMPLEMENTATION_PROGRESS.md#c0234).

## Axilentra usage

The function needs SciPy, which the `scipy` extra installs:

```bash
python -m pip install "axilentra[scipy]"
```

```python
from axilentra.probability import distribution_density, generalized_hyperbolic_distribution

distribution = generalized_hyperbolic_distribution(order=1, tail=5, skew=3)
assert round(distribution_density(distribution, 0.75), 6) == 0.586875
```

The full signature is
`generalized_hyperbolic_distribution(order, tail, skew, *, location=0, scale=1, backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0.

Pass the result to `distribution_density`, `distribution_cumulative`, or `distribution_quantile`. The page
of [Student's t-distribution](student_t_distribution.md) describes these functions, and how to calculate
small probabilities on the right side. To mirror this distribution, change the signs of `skew` and
`location`.

**Parameters from a paper.** Most sources give $\alpha$, $\beta$, $\delta$, and $\mu$. Multiply the first
two by $\delta$:

```python
alpha, beta, delta, mu = 1.25, 0.75, 4, 2
converted = generalized_hyperbolic_distribution(
    1, tail=alpha * delta, skew=beta * delta, location=mu, scale=delta
)
assert converted == generalized_hyperbolic_distribution(1, 5, 3, location=2, scale=4)
```

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `order` | $\lambda$ | Selects the member of the family | From −10 to 10, not necessarily an integer | Required |
| `tail` | $a = \alpha \delta$ | How light the tails are: a *smaller* number means heavier tails | From 0.01 to 10,000, no unit | Required |
| `skew` | $b = \beta \delta$ | Which side is longer: positive for the right one | At most 99% of `tail` in size, no unit | Required |
| `location` | $\mu$ | Shift. The mean only for `skew=0` | A finite number, unit of the data | 0 |
| `scale` | $\delta$ | Width. Not the standard deviation | A finite number above 0, unit of the data | 1 |
| `backend` | Not applicable | Implementation that performs the calculation | `"scipy"` | `None`: `"scipy"` |
| Result | Not applicable | Distribution for the three functions | A `Distribution` with a name, parameters, and a backend | Not applicable |

A `tail` of 0 or less raises `ValueError`, and so does a `skew` of the size of `tail` or larger. For other
values outside the table, the distribution exists, but the results of SciPy were not checked there. The
function raises `UnsupportedCapabilityError` then. This also happens if the standard deviation for the scale
1 is above 5,000.

## Mathematical formulation

For $\mu = 0$ and $\delta = 1$, let $g = \sqrt{a^2 - b^2}$ and $r = \sqrt{1 + x^2}$. The density is

$$
f(x) = \frac{g^\lambda}{\sqrt{2 \pi} \; a^{\lambda - 1/2} \, K_\lambda(g)} \;
r^{\lambda - 1/2} \, K_{\lambda - 1/2}(a r) \, e^{b x} .
$$ (gh-density)

$K_\lambda$ is the *modified Bessel function of the second kind*, a special function that computers know
like the sine. Here you need only three facts: $K_\lambda(g)$ is positive and decreases with $g$,
$K_{-\lambda} = K_\lambda$, and

$$
K_{1/2}(g) = \sqrt{\frac{\pi}{2 g}} \; e^{-g} .
$$ (gh-half)

For another location and scale, replace $x$ by $(x - \mu)/\delta$ and divide the density by $\delta$.

Scott, Würtz, Dong, and Tran give the density in their equation (1) with $\alpha$, $\beta$, and $\delta$.
They call the parameters $a = \alpha \delta$ and $b = \beta \delta$ the fourth parameterization
{footcite:p}`scott-2011`.

With $R_k = K_{\lambda + k}(g) / K_\lambda(g)$, the mean and the variance are

$$
E[X] = \mu + \delta \, \frac{b}{g} \, R_1 , \qquad
\operatorname{Var}(X) = \delta^2 \left( \frac{R_1}{g} + \frac{b^2}{g^2} \left( R_2 - R_1^2 \right) \right) .
$$ (gh-moments)

## Theory and mathematical reasoning

### A normal distribution with a random variance

As for Student's t-distribution, the heavy tails come from a spread that is not constant. Draw a variance
$W$ at random, and then a normal value with this variance. For the skew, let the mean depend on the variance
too:

$$
X = \mu + \beta W + \sqrt{W} \, Z ,
$$ (gh-mixture)

where $Z$ is standard normal and independent of $W$. For $\beta > 0$, a wild day with a large $W$ also moves
the center to the right. This gives the longer right tail.

The variance $W$ has the *generalized inverse Gaussian distribution*. Its density is proportional to

$$
w^{\lambda - 1} \exp\!\left( -\frac{1}{2} \left( \frac{\delta^2}{w} + (\alpha^2 - \beta^2) \, w \right) \right) ,
\qquad w > 0 .
$$ (gh-variance)

The two terms in the exponent make both very small and very large variances improbable. The factor
$w^{\lambda - 1}$ moves the weight between them. This is the role of the order. Scott and others give this
construction in the equations (5) and (9).

*The mean and the variance.* For $\delta = 1$, the average of $W^k$ is $R_k / g^k$. So
$E[X] = b \, E[W] = b R_1 / g$. The variance has two parts: the average variance $E[W] = R_1 / g$, and the
variance of the moving center, $b^2 \operatorname{Var}(W) = b^2 (R_2 - R_1^2)/g^2$. This gives
{eq}`gh-moments`.

*The kurtosis without skew.* For $b = 0$, $E[X^2] = E[W]$ and $E[X^4] = 3 \, E[W^2]$, because the average of
$Z^4$ is 3. So

$$
\text{excess kurtosis} = 3 \, \frac{R_2}{R_1^2} - 3
= 3 \, \frac{K_{\lambda + 2}(a) \, K_\lambda(a)}{K_{\lambda + 1}(a)^2} - 3 .
$$ (gh-kurtosis)

### How heavy the tails are

For a large argument, $K_{\lambda - 1/2}(a r)$ decreases like $e^{-a r} / \sqrt{r}$. Together with the other
factors, the density far from the center is proportional to

$$
|x|^{\lambda - 1} \, e^{-(a - b) |x|} \quad \text{on the right,} \qquad
|x|^{\lambda - 1} \, e^{-(a + b) |x|} \quad \text{on the left,}
$$ (gh-tails)

for the scale 1. This is an exponential decrease: slower than for the normal distribution, but faster than
any power. So such tails lie between those of the normal and of Student's t-distribution, and all averages
of powers exist. They are often called *semi-heavy*. The two sides have different speeds, unlike in the
[skewed t-distribution](skewed_student_t_distribution.md).

### Members of the family

| Order | Other parameters | Distribution |
| --- | --- | --- |
| 1 | Any | Hyperbolic distribution. The logarithm of its density is a hyperbola |
| −0.5 | Any | [Normal inverse Gaussian distribution](normal_inverse_gaussian_distribution.md) |
| $-\nu/2$ | `skew=0`, `scale` $= \sqrt{\nu}$, `tail` close to 0 | Nearly Student's t-distribution with $\nu$ degrees of freedom |
| Any | `tail` very large, `skew=0`, `scale` $= s \sqrt{\text{tail}}$ | Nearly the normal distribution with the standard deviation $s$ |

For the t-distribution, `tail` cannot be 0 here, because at least 0.01 is needed. With 5 degrees of freedom
and `tail=0.01`, the cumulative probabilities at −1, −3, and −10 differ from the exact ones by about one
millionth or less. If you want the t-distribution, use its own function.

*The hyperbolic distribution.* For $\lambda = 1$, {eq}`gh-half` removes the Bessel function that depends on
$x$:

$$
f(x) = \frac{g}{2 a K_1(g)} \, \exp\!\left( -a \sqrt{1 + x^2} + b x \right) .
$$ (gh-hyperbolic)

Its peak is where the derivative of the exponent is 0, that is, $a x / \sqrt{1 + x^2} = b$. The solution is

$$
x = \frac{b}{g} .
$$ (gh-peak)

### Why different parameters give nearly the same curve

Both the order and the `tail` control how heavy the tails are. If you change the order, you can often repair
the shape by another `tail` and another `scale`. The table shows three symmetric members with the standard
deviation 1 and the same excess kurtosis 1. The last columns are points below which a share of the values
lies.

| Order | `tail` | `scale` | 1% | 0.1% | 0.0001% |
| --- | --- | --- | --- | --- | --- |
| −3 | 2.597 | 2.367 | −2.489 | −3.719 | −7.823 |
| −0.5 | 3 | 1.732 | −2.504 | −3.714 | −7.354 |
| 1 | 2.597 | 1.267 | −2.512 | −3.706 | −7.160 |

Up to 1 of 1,000, the limits differ by at most 1%. Only for 1 of 1,000,000, the difference reaches 9%. So
the order is hardly visible in ordinary samples.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | Proportional to the number of points, but with a large factor for the cumulative probability and the quantile |
| Auxiliary memory | Proportional to the number of points |
| Input dimensions | Any for the points. One distribution per call |
| Processes arrays in bulk | Only the density |

- **Slow cumulative probabilities:** there is no simple formula. SciPy integrates the density for each point
  separately. [On our computer](../../guide/performance.md#times-on-the-theory-pages), 20,000
  cumulative probabilities took 0.8 seconds, and 1,000 quantiles 0.5 seconds. For a long list of random
  numbers, use {eq}`gh-mixture` instead of quantiles.
- **Threads:** cumulative probabilities and quantiles in several threads run one after the other.
- **Rare refusals:** for a few ordinary parameters, SciPy cannot integrate the density, and the function raises
  `UnsupportedCapabilityError`. This happened for 2 of about 180,000 random parameters. A tiny change of a
  parameter, such as 0.0001%, usually helps.
- **Mirroring:** if $X$ has the parameters $b$ and $\mu$, then $-X$ has $-b$ and $-\mu$.
- **Another unit:** if you multiply the data by a positive number, multiply `location` and `scale` by it
  too. `tail` and `skew` stay. This is the reason for using $\alpha \delta$ and $\beta \delta$.
- **Sums:** the sum of two independent values is in general not in the family. The [normal inverse Gaussian
  distribution](normal_inverse_gaussian_distribution.md) is the exception.
- **Checked range:** inside the limits, the results were compared with calculations in high precision. If
  SciPy loses a part of the probability, the function raises `UnsupportedCapabilityError` or
  `ConvergenceError`.
- **Accuracy:** SciPy integrates the density for each cumulative probability. In our comparison with
  calculations in high precision, this probability was wrong by up to $3 \cdot 10^{-9}$. The density was
  correct to about 11 digits.
- **Parameters are not estimated:** the functions evaluate a distribution that you describe.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Passing $\alpha$ and $\beta$ of a paper as `tail` and `skew`.* Multiply them by $\delta$. For
  $\delta = 1$, there is no difference, so a test with the scale 1 does not find this mistake.
- *Expecting heavier tails for a larger `tail`.* It is the opposite.
- *Reading `scale` as the standard deviation, or `location` as the mean.* Use {eq}`gh-moments`.
- *Interpreting an estimated order.* Another order often fits equally well.
- *Comparing parameters of two fits one by one.* Compare the curves or the quantiles.

## When, where, and why to use the method

Use the distribution when:

- you must reproduce results that were calculated with it;
- you need a certain member, such as the hyperbolic distribution;
- the tails are semi-heavy, and you have a reason for the order.

Avoid it, or take care, when:

- you look for a first model of data. The [normal inverse Gaussian
  distribution](normal_inverse_gaussian_distribution.md) has one parameter less and is easier to understand;
- the tails decrease like a power, so that very extreme values occur. Use [Student's
  t-distribution](student_t_distribution.md) or its [skewed version](skewed_student_t_distribution.md);
- you need millions of cumulative probabilities.

## Illustrations of the theory

```{figure} assets/generalized_hyperbolic_distribution_definition.svg
:alt: Left, three densities of the order 1 with the tail 5. For the skew minus 3, the long tail is on the left, for 0, the curve is symmetric, and for 3, the long tail is on the right with the peak at 0.75. Right, logarithm of the density for distributions with the standard deviation 1. The normal distribution is a parabola that falls below ten to the power of minus 8 at 6. The hyperbolic distribution with the excess kurtosis 1 becomes a straight line on both sides. Student's t-distribution with 10 degrees of freedom, which has the same kurtosis, bends outward and is the highest at 8.

Left: the effect of `skew`. Right: densities on a logarithmic axis for the same standard deviation. The
hyperbolic and the t-distribution also have the same kurtosis.
```

The straight lines on the right are the exponential tails of {eq}`gh-tails`. The normal distribution falls
much faster, and the t-distribution bends outward. In the center, all three are close together.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py).

## Worked practical example

### Problem statement

A paper describes the weekly change of a price, in euros, by a hyperbolic distribution with $\alpha = 1.25$,
$\beta = 0.75$, $\delta = 4$, and $\mu = 2$. Which change is the most typical one? How dense are the values
there? And what is the average change? The numbers are constructed for this example.

### Mathematical setup

The order is $\lambda = 1$. The parameters of the function are $a = 1.25 \cdot 4 = 5$,
$b = 0.75 \cdot 4 = 3$, the location 2, and the scale 4. Then $g = \sqrt{25 - 9} = 4$.

### Step-by-step mathematical solution

*Peak.* By {eq}`gh-peak`, it is at the standardized point $b/g = 3/4$, that is, at
$2 + 4 \cdot \frac{3}{4} = 5$ euros.

*Density at the peak.* There, $\sqrt{1 + x^2} = 5/4$, and the exponent is
$-5 \cdot \frac{5}{4} + 3 \cdot \frac{3}{4} = -4$. By {eq}`gh-hyperbolic`, with the value
$K_1(4) = 0.0124835$ from a table,

$$
f = \frac{1}{4} \cdot \frac{4}{2 \cdot 5 \cdot K_1(4)} \, e^{-4}
= \frac{1}{4} \cdot 0.5869 = 0.1467 \text{ per euro} .
$$

The factor $1/4$ comes from the scale.

*Mean.* With $K_2(4) = 0.0174014$, $R_1 = K_2(4)/K_1(4) = 1.39395$, and {eq}`gh-moments` gives

$$
E[X] = 2 + 4 \cdot \frac{3}{4} \cdot 1.39395 = 6.18 \text{ euros} .
$$

The mean is larger than the peak, because the right tail is longer. Neither of them is the location, 2.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np
from scipy.special import kv

from axilentra.probability import distribution_density, generalized_hyperbolic_distribution

alpha, beta, delta, mu = 1.25, 0.75, 4, 2
change = generalized_hyperbolic_distribution(
    1, alpha * delta, beta * delta, location=mu, scale=delta
)

# Read the peak and the mean from the density on a fine grid.
step = 0.01
grid = np.arange(-40, 80, step)
density = distribution_density(change, grid)
peak = grid[density.argmax()]
mean = step * np.sum(grid * density)
print(f"peak: {peak:.2f} euros with the density {distribution_density(change, 5):.4f}")
print(f"mean: {mean:.2f} euros")

# Compare with the solution above.
assert math.isclose(
    distribution_density(change, 5), math.exp(-4) / (10 * kv(1, 4)), rel_tol=1e-12
)
assert math.isclose(mean, 2 + 3 * kv(2, 4) / kv(1, 4), rel_tol=1e-9)
```

The example needs the `scipy` extra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
peak: 5.00 euros with the density 0.1467
mean: 6.18 euros
```

The numbers agree with the solution above.

```{figure} assets/generalized_hyperbolic_distribution_example.svg
:alt: Left, the density of the price change from minus 6 to 20 euros with the peak at 5 euros and a longer right tail. Dashed lines mark the location at 2, the peak at 5, and the mean at 6.2 euros. Right, the correct density next to the result of passing alpha and beta without multiplying them by delta. The wrong curve is much lower and wider.

Left: the location, the peak, and the mean are three different points. Right: what happens if $\alpha$ and
$\beta$ are passed without a conversion.
```

**How to read the figure.** On the left, the location lies far from the center of the data. This is normal
for a skewed member. On the right, the wrong curve is a valid distribution too, so nothing warns you.

## Advanced example: can the data find the order?

### Problem statement

An analyst has 2,000 daily values, which is about eight years, and wants to choose the order of the
distribution by the data. *How often does the data choose the right order? And how much does a wrong order
matter?*

To know the truth, we simulate the values with the order −0.5. Then we compare three candidates with the
orders −3, −0.5, and 1. This is repeated for 200 samples.

### Mathematical setup

All candidates have no skew, the variance 1, and the excess kurtosis 1. For each order, {eq}`gh-kurtosis`
gives the `tail`, and the variance $\delta^2 R_1 / a = 1$ gives the `scale`.

The kurtosis decreases if `tail` grows, for a fixed order. So halving an interval again and again finds the
right value.

The *log-likelihood* of a candidate is the sum of the logarithms of the densities of all values. The
candidate with the largest one fits best.

### Step-by-step mathematical solution

*The order −0.5.* With {eq}`gh-half` and $K_{3/2}(a) = K_{1/2}(a) (1 + 1/a)$, {eq}`gh-kurtosis` becomes
$3/a$. So the excess kurtosis 1 needs $a = 3$. Here, $R_1 = K_{1/2}(3)/K_{-1/2}(3) = 1$, so
$\delta = \sqrt{3} = 1.732$.

*The orders −3 and 1.* Both need the same `tail`. The formula contains $K_{-1}, K_{-3}, K_{-2}$ for the
order −3 and $K_3, K_1, K_2$ for the order 1, and $K_{-\lambda} = K_\lambda$. The program finds 2.597.

*Simulation.* For the order −0.5, the variance in {eq}`gh-mixture` has the inverse Gaussian distribution
with the mean $\delta^2 / a = 1$ and the shape $\delta^2 = 3$. NumPy calls it `wald`.

### Reproduction with Python and Axilentra

```python
import numpy as np
from scipy.special import kve

from axilentra.probability import (
    distribution_density,
    distribution_quantile,
    generalized_hyperbolic_distribution,
)


def excess_kurtosis(order, tail):
    middle = kve(order + 1, tail)
    return 3 * kve(order + 2, tail) * kve(order, tail) / middle**2 - 3


def find_member(order, kurtosis):
    low, high = 0.01, 1000
    for _ in range(60):
        tail = (low * high) ** 0.5
        if excess_kurtosis(order, tail) > kurtosis:
            low = tail
        else:
            high = tail
    scale = (tail * kve(order, tail) / kve(order + 1, tail)) ** 0.5
    return generalized_hyperbolic_distribution(order, tail, 0, scale=scale)


members = {order: find_member(order, 1) for order in (-3, -0.5, 1)}

generator = np.random.default_rng(4)
samples, size = 200, 2_000
variances = generator.wald(1, 3, (samples, size))
values = np.sqrt(variances) * generator.standard_normal((samples, size))
fits = {
    order: np.log(distribution_density(member, values)).sum(axis=1)
    for order, member in members.items()
}
winners = np.array(list(fits))[np.argmax(list(fits.values()), axis=0)]

print("order  tail  scale   1% limit  one in a million   chosen")
for order, member in members.items():
    low, rare = distribution_quantile(member, [0.01, 1e-6])
    tail, scale = member.parameters["tail"], member.parameters["scale"]
    chosen = np.mean(winners == order)
    print(f"{order:5} {tail:5.2f}  {scale:5.2f}  {low:9.2f}  {rare:16.2f}  {chosen:7.1%}")
advantage = np.abs(fits[-0.5] - fits[1])
print(f"typical difference of the log-likelihoods: {np.median(advantage):.2f}")
```

### Results and example visualizations

The program prints:

```text
order  tail  scale   1% limit  one in a million   chosen
   -3  2.60   2.37      -2.49             -7.82    39.0%
 -0.5  3.00   1.73      -2.50             -7.35    16.0%
    1  2.60   1.27      -2.51             -7.16    45.0%
typical difference of the log-likelihoods: 0.22
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/generalized_hyperbolic_distribution_data.svg
:alt: Left, a histogram of the first sample of 2,000 values with a logarithmic axis and the curves of the three members, which lie on top of each other up to about 4 standard deviations. Right, the three densities alone on a logarithmic axis up to 10. They separate slowly beyond 5, where the density is below 0.0001.

Left: one sample and the three candidates. Right: the candidates further from the center.
```

**How to read the figure.** On the left, you can hardly see three lines. They separate only where the sample
has hardly any values.

#### Which order do the data choose?

```{figure} assets/generalized_hyperbolic_distribution_advanced.svg
:alt: Left, three bars with the share of samples in which each order has the largest log-likelihood: 39 percent for minus 3, 16 percent for the true order minus 0.5, and 45 percent for 1. A dashed line marks one third. Right, a histogram of the difference of the log-likelihoods between the true order and the order 1 for the 200 samples. All values lie between minus 0.8 and 1, far inside the dashed lines at minus 1.92 and 1.92.

Left: share of the 200 samples in which each order fits best. Right: difference of the log-likelihoods
between the true order, −0.5, and the order 1.
```

**How to read the figure.** On the left, a useful choice would give the true order the highest bar. It has
the lowest one. On the right, the dashed lines show the difference that is usually needed to exclude a value
of a parameter at the level 95%. No sample comes near it.

**What this means for the analyst.**

- The data do not find the order. The true one is chosen in only 16% of the samples, less than the 33% of
  blind guessing. It lies between the two others, and small random deviations usually point to one of the
  ends.
- The differences of the log-likelihoods are below 1 in every sample. Eight years of daily values do not
  separate the candidates.
- For the 1% limit, the choice does not matter: −2.49 to −2.51. For one case in a million, the limits reach
  from −7.16 to −7.82, and the data cannot say which one is right.

**Before you use this with your own data:**

- Fix the order before you look at the data, for example −0.5 because sums stay in the family, or 1 because
  an earlier study used it.
- Report quantiles and not only parameters. The parameters of two good fits can look completely different.
- For limits beyond the range of the data, calculate several orders and report the range.
- Here, the variance and the kurtosis were given. If they are estimated too, the order is even harder to
  find.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Distributions with heavy tails](../../tutorials/tutorial-19-distributions-with-heavy-tails.md): a
  comparison with other distributions near the center and far in the tail, in the advanced notebook.

## References and Further Reading

Scott, Würtz, Dong, and Tran define the family on pages 460 to 462 and give its moments. Take care with
their equation (11) for the averages of the random variance: the exponent of $\chi/\psi$ is printed as
$(\lambda + k)/2$ and must be $k/2$. The equations (16) and (17) contain the same mistake. Their formulas
for the mean and the variance, (24) and (25), are right.

```{footbibliography}
```
