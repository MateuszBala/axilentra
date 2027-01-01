# Stable distribution

## Overview

If you add up many independent random values, the sum is usually close to a normal distribution. This rule
has a condition: the values must have a finite variance. If single values can be so extreme that one of them
dominates the whole sum, the condition fails, and the sum can approach a *stable distribution* instead.
Claims after natural disasters are an example.

The name describes the main property. If you add independent values with the same stable distribution, the
sum has the same form again, only wider and shifted. The normal distribution has this property too. It is
one member of the family, and the only one with a finite variance.

One number, the `stability`, sets how heavy the tails are. A second one, `skew`, says which tail is heavier.

There are three traps, and this page explains all of them:

- The location has two different definitions, called S0 and S1. Mixing them up can move the whole
  distribution.
- There is no simple formula for the probabilities, so a program must calculate integrals. You can choose
  between two programs, and one of them returns wrong numbers in some cases. The section "Which
  backend to choose" compares them.
- The standard deviation of a sample says nothing here, although you can always calculate it.

You need the idea of a probability and of a sum of random values. The page of [Student's
t-distribution](student_t_distribution.md) explains how to work with a distribution object and with the
three functions that evaluate it.

In Axilentra, the method identifier is `probability.stable_distribution`. It covers the source catalog
entries [C0014](../../IMPLEMENTATION_PROGRESS.md#c0014) and [C0581](../../IMPLEMENTATION_PROGRESS.md#c0581).
"Alpha-stable distribution" and "Lévy stable distribution" are two names for the same family.

## Axilentra usage

```python
from axilentra.probability import distribution_cumulative, stable_distribution

distribution = stable_distribution(stability=1.5, skew=1)
assert round(distribution_cumulative(distribution, 0), 6) == 0.666667
```

The full signature is
`stable_distribution(stability, skew, *, location=0, scale=1, parameterization="S1", backend=None)`. See the
[API reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0. With the default backend, it is part of every installation. The backend `"scipy"` needs an
extra, as explained below.

Pass the result to `distribution_density`, `distribution_cumulative`, or `distribution_quantile`. The page
of [Student's t-distribution](student_t_distribution.md) describes these functions, and how to calculate
small probabilities on the right side. To mirror this distribution, change the signs of `skew` and
`location`.

### Two forms of the location: S0 and S1

The same curve can be described in two ways. The parameters `stability`, `skew`, and `scale` mean the same
in both. Only the location is counted from another point:

- **S1**, the default, is common in the literature. For a stability above 1, the location is the *mean*.
- **S0** counts from a point that stays near the peak. The curve then changes only a little if the stability
  changes a little.

For `skew=0` and for the stability 2, both forms are equal. Otherwise, the same numbers give different
distributions:

```python
for form in ("S0", "S1"):
    example = stable_distribution(1.1, 0.5, parameterization=form)
    print(f"{form}: probability up to 0 is {distribution_cumulative(example, 0):.3f}")
```

```text
S0: probability up to 0 is 0.442
S1: probability up to 0 is 0.866
```

Why are there two forms? Look at the median for `skew=0.5` when the stability passes 1:

| Stability | 0.99 | 0.999 | 1 | 1.001 | 1.01 |
| --- | --- | --- | --- | --- | --- |
| Median in the form S1 | 32.05 | 318.53 | 0.2235 | −318.09 | −31.61 |
| Median in the form S0 | 0.2250 | 0.2236 | 0.2235 | 0.2233 | 0.2220 |

In S1, the curve moves further and further to the right as the stability approaches 1 from below, without
any limit. Just above 1, it comes back from far on the left. At exactly 1, it is where S0 puts it. The
distance between the two locations contains $\tan(\pi \cdot \text{stability} / 2)$, which grows without
limit on both sides of 1.

Above 1, there is also a simple explanation. The right tail is so heavy there that the mean lies far away
from nearly all values. S1 puts the mean at the location, so nearly all values must be far to the left. This
is correct, but useless in practice.

**What to do:**

- Use S1 if the stability is clearly above 1 and you want to work with the mean, or if you add up values.
- Use S0 if the stability is close to 1, say between 0.9 and 1.1, and the skew is not 0.
- If you take parameters from a paper or from a program, find out which form it uses. SciPy uses S1 unless
  you change a setting.

To convert the location for a stability other than 1, use $\text{location}_{S0} = \text{location}_{S1} +
\text{skew} \cdot \text{scale} \cdot \tan(\pi \cdot \text{stability} / 2)$. The formula for the stability 1
is in the theory section.

### Which backend to choose

A *backend* is the program that does the calculation. For most methods of Axilentra, you never need to think
about it. For this distribution, there are two, and you have a choice:

- `"numpy"` is an algorithm that was written for Axilentra. It is the default and is always installed.
- `"scipy"` passes the calculation to SciPy, a large and widely used library for scientific calculations.
  Install it with `python -m pip install "axilentra[scipy]"`.

**The short answer:** keep the default. Choose `"scipy"` only if you want to compare your results with those
of another program that uses SciPy.

**How to choose.** Leave the argument out, or give the name. The distribution remembers the choice:

```python
own = stable_distribution(1.5, 0)  # the same as backend="numpy"
other = stable_distribution(1.5, 0, backend="scipy")
print(f"numpy: {distribution_cumulative(own, 1):.6f}")
print(f"scipy: {distribution_cumulative(other, 1):.6f}")
```

```text
numpy: 0.756342
scipy: 0.756342
```

Here, both agree. This is the usual case.

**Why our own algorithm is the default.** Normally, we prefer an established library to our own code. The
other six distributions with heavy tails use SciPy for this reason. Here, we decided differently for one
reason: SciPy returns wrong numbers for some ordinary questions, *without a warning*. We checked this with
SciPy 1.18.1 and its default settings. The settings are discussed further below. The next example shows two
such questions, and you do not have to trust either program. Each question has an answer that needs neither
of them.

*Question 1: how probable is a value up to 0.003?* The distribution is symmetric, so the probability up to 0
is exactly 0.5. For such a small step, add the step times the density at 0. This density has the simple
formula $\Gamma(1 + 1/1.5)/\pi$, where $\Gamma$ is the gamma function.

*Question 2: how probable is a value below −400?* Draw two million random values and count. The recipe of
Chambers, Mallows, and Stuck needs only sine, cosine, and random numbers. Borak, Härdle, and Weron print it
as the equation (1.6) {footcite:p}`borak-2005`.

```python
import math

import numpy as np
from scipy import stats

from axilentra.errors import ConvergenceError

print("Question 1: probability up to 0.003")
print(f"  by hand:         {0.5 + 0.003 * math.gamma(1 + 1 / 1.5) / math.pi:.6f}")
print(f"  backend 'numpy': {distribution_cumulative(own, 0.003):.6f}")
print(f"  backend 'scipy': {distribution_cumulative(other, 0.003):.6f}")

generator = np.random.default_rng(1)
size = 2_000_000
v = np.pi * (generator.random(size) - 0.5)
w = generator.exponential(size=size)
values = np.sin(1.5 * v) / np.cos(v) ** (1 / 1.5) * (np.cos(0.5 * v) / w) ** (-0.5 / 1.5)

print("Question 2: expected number of values below -400 among two million")
print(f"  counted:         {np.sum(values < -400)}")
print(f"  backend 'numpy': {size * distribution_cumulative(own, -400):.1f}")
print(f"  SciPy itself:    {size * stats.levy_stable.cdf(-400, 1.5, 0):.1f}")
try:
    distribution_cumulative(other, -400)
except ConvergenceError as error:
    print(f"  backend 'scipy': {str(error).split(';')[0]}")
```

```text
Question 1: probability up to 0.003
  by hand:         0.500862
  backend 'numpy': 0.500862
  backend 'scipy': 0.500000
Question 2: expected number of values below -400 among two million
  counted:         50
  backend 'numpy': 49.9
  SciPy itself:    0.0
  backend 'scipy': SciPy lost the probability of the tail at the point -400
```

In question 1, SciPy is wrong by 0.0009. This is small, but there is no warning. In question 2, a count of
50 is itself uncertain by about 7, but it clearly excludes 0. This error is more dangerous. SciPy says that
a value below −400 is impossible. If the values are losses, the rarest and largest losses disappear from the
calculation, and these are often the reason for using this distribution.

**What the backend `"scipy"` adds to SciPy.** It returns the numbers of SciPy and does not correct them. But
if it can recognize that a number is certainly wrong, it raises `ConvergenceError` instead of returning it.
In question 2, it notices that the density beyond −400 is too large for the probability 0. The full message
also advises you to use the default backend. In question 1, it notices nothing. Close to the stability 1, it
refuses to create the distribution at all, for the reason below.

The table compares single results. The reference was calculated with the library mpmath and at least 20
digits, directly from the definition {eq}`sd-inversion` below. Wrong numbers are bold. All rows use the
default form S1. A row with a quantile asks for the point below which the given share of the values lies.
The backend `"numpy"` agrees with the reference in every row, to all printed digits.

| Stability, skew | Question | Reference | SciPy itself | Backend `"scipy"` |
| --- | --- | --- | --- | --- |
| 1.5, 0 | Probability up to 1 | 0.756342 | 0.756342 | 0.756342 |
| 1.5, 0 | Probability up to −10 | 0.00663981 | 0.00663981 | 0.00663981 |
| 1.5, 0 | Probability up to 0.003 | 0.500862 | **0.500000** | **0.500000** |
| 0.95, 0.5 | Probability up to 0.1 | 0.0263755 | **0.0259951** | **0.0259951** |
| 0.95, 0.8 | Probability up to 1 | 0.00718089 | **0.00654103** | **0.00654103** |
| 1.01, 0.05 | Density at −0.0085 | 0.0301145 | **0.0109491** | **0.0109491** |
| 1, 0.5 | Density at 200 | 0.0000121 | **0.0000044** | **0.0000044** |
| 1.003, 0.5 | Probability up to −105 | 0.679707 | **0.679360** | Refused |
| 1.5, 0 | Probability up to −400 | 0.0000249389 | **0** | Error |
| 1, 0.5 | Probability up to −82 | 0.00191124 | **0** | Error |
| 1.5, 0 | Quantile for 0.0001 | −158.545 | −158.545 | −158.545 |
| 1.5, 0 | Quantile for 0.00001 | −735.546 | **−318.365** | Error |
| 1.5, 0 | Quantile for 0.4999 | −0.000348 | **−0.006552** | Error |

**Where SciPy is right and where it is not.** The *center* in this table is the point that S1 calls the
location. For `skew=0`, it is also the center of S0. The distances are for the scale 1.

| Where | SciPy itself | Backend `"scipy"` |
| --- | --- | --- |
| Reliable range, see below | Right | Right |
| Very close to the center: less than 0.001 to 0.007, depending on the stability | Wrong by up to 0.002 | Wrong, **no warning** |
| Stability 0.5 to 1.15 with a skew | Partly wrong, up to 0.002 | Wrong, **no warning** |
| Stability less than 0.007 from 1 | Another distribution | Refused |
| Far tail | Drops to 0 | Error |
| Quantile in the far tail or at the center | Often wrong | Usually an error |
| Density at the center or in the far tail | Can be clearly wrong | Wrong, **no warning** |

The details, from our measurements:

- *Reliable range:* a stability from 1.15 to 1.95 with any skew, or from 0.5 to 1.95 without a skew, but not
  less than 0.007 from 1. The point is at least 0.01 away from the center and not in the far tail. We drew
  the stability and the skew evenly from this range. Half of the points were quantiles for probabilities
  from 1% to 99%, and the other half had distances from 0.01 to 3 from the center, with small distances as
  often as large ones. At 8,914 such points, SciPy and our algorithm never differed by more than $10^{-14}$.
- *Stability 0.5 to 1.15 with a skew:* the errors occur on one side of the center. For a positive skew, this
  is the right side below the stability 1, and the left side above it. The range grows the closer the
  stability is to 1. For the skew 0.8, it reaches 0.4 from the center for the stability 0.9, 1.8 for 0.95,
  10 for 0.98, and 43 for 0.9925. A stability below about 0.7 is affected only if the skew is almost 1 or −1.
  Few values lie on this side, so a test with random values hardly ever shows the problem. But if you ask
  about this side, the error can be more than half of the probability.
- *Stability less than 0.007 from 1*, but not equal to 1: below a difference of 0.005, SciPy calculates with
  the stability 1 instead. The quantiles for 1% and 99% are then wrong by up to about 2%. Between 0.005 and
  0.007, it does not do this, but many numbers are wrong. The backend raises `UnsupportedCapabilityError`.
- *Far tail:* for `skew=0`, SciPy returns 0 from a distance of about 170 for the stability 1.9, and of about
  320 for 1.1 and 1.5. The backend raises `ConvergenceError`. It does not notice a lost probability below
  about $10^{-9}$.
- *Density:* the backend never checks it. If you need densities, this alone is a reason to keep the default.

**How much do the checks find?** We drew 800 distributions with a stability from 0.5 to 1.95 and any skew,
but not less than 0.007 from the stability 1. For each one, we asked for the cumulative probability at three
points: a random value between the quantiles for 1% and 99%, a point 0.001 to 3 away from the center, and a
point in the left tail with a probability from $10^{-8}$ to 0.01.

| Point | Right | Error reported | Wrong, no warning |
| --- | --- | --- | --- |
| Random value | 798 | 0 | 2 |
| Near the center | 609 | 0 | 191 |
| Left tail | 337 | 445 | 18 |

The backend never refused a right number in this test. So an error message is reliable, but a missing one
proves nothing. Quantiles are checked better. We asked for the quantiles of the same 2,400 probabilities.
The backend returned only 10 wrong ones without a warning, all in the far tail.

**One refused value stops the whole call.** This happens in two situations:

- *Small probabilities.* All quantiles below a certain probability are refused, if this tail is heavy. For
  the stability 1.5 without a skew, this starts at about 0.00003. For 1.2 with the skew 0.5, it starts at
  0.0004, and for 1 with the skew 0.5 already at 0.002.
- *Quantiles very close to the center.* We asked for 1,200 quantiles of six distributions, with
  probabilities from 0.25% to 99.75%. The backend refused 7 of them, all less than 0.006 from the center.
  The others were right.

An error in one element of an array gives no result for the whole array. So if you ask for hundreds of
quantiles in one call, expect an error. Ask for single values, or use the default.

**Why does SciPy make these mistakes?** Three reasons, and the first two are described in its documentation
{footcite:p}`scipy-levy-stable`:

- *A point near the center is moved to the center.* The formulas are difficult to calculate there, so SciPy
  uses the center itself. All points in this small range get the same probability.
- *A stability near 1 is replaced by 1*, for a similar reason.
- *A narrow range is missed.* SciPy calculates an integral over a limited range of angles. In difficult
  cases, the function to integrate is practically constant, except in a very narrow part of this range. The
  integration looks at some points and does not notice this part. Far in the tail, the result is then 0.
  Near the center, with a skew, it is exactly the probability at the center. In the row for 0.95 and 0.5
  above, SciPy returns 0.0259951 for 0.1, and this is the probability up to 0. Borak and others already warn
  of this problem on page 8.

**Can SciPy be corrected by its settings?** Only partly, and with new errors. Two settings control the first
two reasons: `piecewise_x_tol_near_zeta` and `piecewise_alpha_tol_near_one`. Both are 0.005. We set them to
0 and asked for 300 cumulative probabilities in each situation, and for 200 in the far tail:

| Situation | Wrong by default | Wrong with both settings 0 |
| --- | --- | --- |
| Very close to the center, any stability from 0.5 to 1.95 | 300 of 300 | 71 of 300 |
| Stability 0.0005 to 0.005 from 1 | 300 of 300 | 280 of 300 |
| Skewed, stability 0.75 to 0.99 | 73 of 300 | 73 of 300 |
| Far tail | 200 of 200 | 200 of 200 |

- *Near the center*, the first setting helps, and the remaining errors were at most 0.0004. But the density
  then became wrong by up to 0.2 at 4 of the 300 points. Before, its largest error was 0.003.
- *Near the stability 1*, the second setting makes things worse. SciPy returned no number for 270 points,
  and for 10 others a number that was wrong by up to 0.8.
- *The missed narrow range* has no setting.

If you change these settings of `scipy.stats.levy_stable`, they are valid for your whole program. The
backend `"scipy"` always uses the defaults.

**What our solution costs.** To be fair, it has disadvantages too:

- It is almost 800 lines of difficult code, with comments, that Axilentra must maintain. SciPy has many more
  users who can find mistakes. To compensate for this, the tests compare our results with exact formulas,
  with values from mpmath, and with SciPy in the range where SciPy is right. At 91 random points with a
  stability from 0.6 to 2, the largest difference from mpmath was $2 \cdot 10^{-16}$.
- It accepts only a stability of at least 0.1. The backend `"scipy"` has the same limit here.
- It is not fast in absolute terms. 100,000 points took between 4 and 5 seconds [on our
  computer](../../guide/performance.md#times-on-the-theory-pages), and 1,000 quantiles 0.3 seconds. A
  simple distribution needs a small fraction of this.

It is not slower than SciPy, though. On the same computer, with the stability 1.5 and the skew 0.5:

| Task | Backend `"numpy"` | Backend `"scipy"` |
| --- | --- | --- |
| 2,000 densities | 0.08 s | 0.63 s |
| 2,000 cumulative probabilities | 0.08 s | 0.17 s |
| 200 quantiles | 0.06 s | 0.58 s |

The times depend on the computer. Look at the ratios.

**When to choose `"scipy"` anyway:**

- You must reproduce numbers that were calculated with `scipy.stats.levy_stable`.
- You want a second, independent calculation as a check. Stay in the reliable range above: a stability from
  1.15 to 1.95, or no skew, at least 0.01 from the center, and not in the far tail.
- You use a later version of SciPy that has corrected the problems. Run the example above: as long as
  `"scipy"` fails there, it has not happened.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `stability` | $\alpha$ | How heavy the tails are: a smaller number means heavier tails | From 0.1 to 2, no unit | Required |
| `skew` | $\beta$ | Which tail is heavier: positive for the right one | From −1 to 1, no unit. No effect for the stability 2 | Required |
| `location` | $\mu$, or $\mu_0$ in S0 | Shift. The mean in S1 for $\alpha > 1$ | A finite number, unit of the data | 0 |
| `scale` | $\sigma$ | Width. Never the standard deviation | A finite number above 0, unit of the data | 1 |
| `parameterization` | Not applicable | Meaning of the location | `"S1"` or `"S0"` | `"S1"` |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` or `"scipy"` | `None`: `"numpy"` |
| Result | Not applicable | Distribution for the three functions | A `Distribution` with a name, parameters, and a backend | Not applicable |

A stability of 0 or less, or above 2, raises `ValueError`, and so does a skew outside −1 to 1. For a
positive stability below 0.1, the distribution exists, but rounding errors become too large. The function
raises `UnsupportedCapabilityError` then. The backend `"scipy"` raises the same error for a stability that
differs from 1 by less than 0.007, except for 1 itself.


## Mathematical formulation

The density has a simple formula only in three cases. So the distribution is defined by its *characteristic
function* $\psi(t) = E[e^{i t X}]$, the average of $e^{i t X} = \cos(t X) + i \sin(t X)$, where $i$ is the
imaginary unit. It contains the same information as the density. In the form S1, for $t > 0$,

$$
\ln \psi(t) = i \mu t -
\begin{cases}
\sigma^\alpha t^\alpha \left( 1 - i \beta \tan \frac{\pi \alpha}{2} \right) & \alpha \ne 1 , \\[1ex]
\sigma t \left( 1 + i \beta \, \frac{2}{\pi} \ln t \right) & \alpha = 1 .
\end{cases}
$$ (sd-characteristic)

For $-t$, take the complex conjugate. This is the equation (1.2) of Borak, Härdle, and Weron
{footcite:p}`borak-2005`. Their equation (1.3) gives the form S0. The two locations are related by

$$
\mu_0 = \mu +
\begin{cases}
\beta \sigma \tan \frac{\pi \alpha}{2} & \alpha \ne 1 , \\[1ex]
\beta \sigma \, \frac{2}{\pi} \ln \sigma & \alpha = 1 .
\end{cases}
$$ (sd-locations)

The density and the cumulative probability follow from the characteristic function by integrals:

$$
f(x) = \frac{1}{\pi} \operatorname{Re} \int_0^\infty e^{-i t x} \, \psi(t) \, dt , \qquad
F(x) = \frac{1}{2} - \frac{1}{\pi} \operatorname{Im} \int_0^\infty e^{-i t x} \, \psi(t) \, \frac{dt}{t} .
$$ (sd-inversion)

## Theory and mathematical reasoning

### Why sums keep their form

For independent values, the characteristic function of the sum is the product of the single ones. So the
logarithms add up. For $n$ values with the same distribution, {eq}`sd-characteristic` is simply multiplied
by $n$. For $\alpha \ne 1$, $n \sigma^\alpha = \left( n^{1/\alpha} \sigma \right)^\alpha$. So in the form
S1, the sum has

$$
\alpha \to \alpha , \qquad \beta \to \beta , \qquad
\sigma \to n^{1/\alpha} \, \sigma , \qquad \mu \to n \mu .
$$ (sd-sum)

The same rule holds for $\alpha = 1$. In the form S0, the location follows a more complicated rule. Convert
it to S1 first.

For the *average* of $n$ values, divide by $n$. The scale becomes $n^{1/\alpha - 1} \sigma$:

- For $\alpha = 2$, this is $\sigma / \sqrt{n}$, the well-known rule. Four times the data halve the
  uncertainty.
- For $\alpha = 1.5$, it is $\sigma / n^{1/3}$. You need 8 times the data.
- For $\alpha = 1.2$, you need 64 times the data.
- For $\alpha = 1$, the average varies as much as a single value. More data do not help at all.

### Why it is the limit of sums

The *generalized central limit theorem* says: if suitably shifted and scaled sums of independent values with
the same distribution approach any limit that is not a single point, this limit is a stable distribution
{footcite:p}`borak-2005`. With a finite variance, it is the normal one.

For heavy tails, look at how the probability of large values decreases. If $P(X > x)$ is about $c \,
x^{-\alpha}$ with $\alpha < 2$, and the left tail is not heavier, the variance does not exist, and the sums
approach a stable distribution with this $\alpha$. The advanced example calculates with this rule. For
$\alpha > 2$, the variance exists, and the sums become normal. So [Student's
t-distribution](student_t_distribution.md) with 4 degrees of freedom has heavy tails, but its sums do not
approach a stable distribution with $\alpha = 4$. Such a distribution does not exist.

### How heavy the tails are

For $\alpha < 2$ and $\beta > -1$, the right tail decreases like a power. For the location 0 and large $x$,

$$
P(X > x) \approx C_\alpha \, (1 + \beta) \, \sigma^\alpha \, x^{-\alpha} , \qquad
C_\alpha = \frac{1}{\pi} \, \Gamma(\alpha) \sin \frac{\pi \alpha}{2} .
$$ (sd-tail)

For the left tail, replace $1 + \beta$ by $1 - \beta$. An average of a power $|X|^p$ is finite only for $p <
\alpha$. So the variance never exists for $\alpha < 2$, and the mean does not exist for $\alpha \le 1$.

The standard deviation of a *sample* is always a number. But it describes only the largest values that
happened to occur. It has no true value to approach, so it jumps with each new extreme value.

For $\beta = 1$, the left tail is not heavy. It decreases faster than any power. For $\alpha < 1$ and $\beta
= 1$, there are no values at all below the location of the form S1.

### The probability at the location

At one point, the integral in {eq}`sd-inversion` has a simple solution. Take S1 with the location 0 and the
scale 1, $x = 0$, and $T = \beta \tan(\pi \alpha / 2)$. Then $\psi(t) = e^{-t^\alpha (1 - i T)}$ for $\alpha
\ne 1$. Substitute $u = t^\alpha$, so $dt/t = du/(\alpha u)$:

$$
F(0) = \frac{1}{2} - \frac{1}{\pi \alpha} \int_0^\infty e^{-u} \, \frac{\sin(T u)}{u} \, du
= \frac{1}{2} - \frac{\arctan T}{\pi \alpha} .
$$ (sd-center)

The same substitution gives the density at this point for $\beta = 0$: $f(0) = \Gamma(1 + 1/\alpha)/\pi$.
The example for the backends uses it.

### Special cases

- $\alpha = 2$: the normal distribution with the standard deviation $\sqrt{2} \, \sigma$. So also here, the
  scale is not the standard deviation.
- $\alpha = 1$, $\beta = 0$: the Cauchy distribution, which is
  [Student's t-distribution](student_t_distribution.md) with 1 degree of freedom.
- $\alpha = 0.5$, $\beta = 1$: the Lévy distribution. In S1, its density for $x > 0$ is
  $e^{-1/(2x)} / \sqrt{2 \pi x^3}$.

### How the default backend calculates

The integrals {eq}`sd-inversion` are difficult, because for a large $x$ the factor $e^{-i t x}$ changes its
sign very often. Large positive and negative parts cancel, and the digits are lost.

The variable $t$ does not have to stay on the real axis. In the complex plane, you can turn the path of
integration without changing the result, as long as the function fades out in between. On a well-chosen
path, $e^{-i t x}$ no longer oscillates but decreases. Then a simple sum of a few hundred terms gives nearly
all digits. Ament and O'Neil use the same turn for their equation (2.27) {footcite:p}`ament-2018`.

For each point, the algorithm compares 27 directions and takes the one with the fewest oscillations. For
very light tails, as for $\beta = 1$ on the left, it uses another path through the point where the function
is smallest on the imaginary axis. All calculations use the form S0, because it changes smoothly at $\alpha
= 1$. So no stability has to be replaced by 1.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | Proportional to the number of points. A quantile takes about ten times as long as a probability |
| Auxiliary memory | Limited, because the calculation works in blocks of 1,024 points, plus the result |
| Input dimensions | Any for the points. One distribution per call |
| Processes arrays in bulk | Yes with `"numpy"`, no with `"scipy"` |

- **Mirroring:** if $X$ has the parameters $\beta$ and $\mu$, then $-X$ has $-\beta$ and $-\mu$. This holds
  in both forms.
- **Another unit:** if you multiply the data by a positive number, multiply `location` and `scale` by it
  too. There is one exception: the form S1 with the stability 1 and a skew needs an additional shift. Use S0
  there.
- **Close to the stability 1 in S1:** the location is far from the values, so digits are lost when both are
  combined. S0 does not have this problem.
- **Extreme quantiles:** for a small stability, they can exceed the largest number of `float64`. The
  function raises `OverflowError` then.
- **Quantiles at the end of a distribution:** for a stability below 1 and the skew 1 or −1, the values have a
  limit on one side. For a stability close to 0.1, some quantiles are so close to this limit that the distance
  has only a few correct digits. They raise `ConvergenceError`. For the stability 0.1, this starts at a
  probability of about $10^{-5}$, for 0.12 at $10^{-7}$, for 0.14 at $10^{-12}$, and for 0.16 at $10^{-17}$.
  Above 0.17, it concerns only probabilities below about $10^{-22}$, and from 0.3 on, we found no such case.
  The same can happen if the skew is almost 1 or −1.
- **Equality:** two distributions with different backends or different forms are not equal, even if they
  describe the same curve.
- **Parameters are not estimated:** the functions evaluate a distribution that you describe.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Mixing up S0 and S1.* Nothing warns you. Compare one median with the source of your parameters.
- *Calculating a standard deviation from the data, or using it as the scale.* It does not exist for a
  stability below 2.
- *Using $\sqrt{n}$ for sums.* The scale of a sum grows like $n^{1/\alpha}$.
- *Passing the standard deviation as the scale for the stability 2.* The scale is the standard deviation
  divided by $\sqrt{2}$.
- *Reading the location as the mean* in S0, or for a stability of at most 1.
- *Taking `skew` for the skewness of the data.* The [skewness](../statistics/skewness.md) does not exist
  here for a stability below 2.
- *Calculating a small upper tail as 1 minus the cumulative probability.* Use the mirrored distribution.
- *Believing every number because there was no error*, with the backend `"scipy"`.

## When, where, and why to use the method

Use the distribution when:

- you add up many independent values whose tails are so heavy that the variance does not exist;
- the data show the typical sign: a power law in the tail with a slope between −2 and 0, or a standard
  deviation that single values decide;
- a model prescribes it, for example in physics.

Avoid it, or take care, when:

- the variance exists. Heavy tails alone are not a reason. Consider [Student's
  t-distribution](student_t_distribution.md), or the [normal inverse Gaussian
  distribution](normal_inverse_gaussian_distribution.md), whose sums also stay in the family;
- the values have an upper limit, such as an insured sum. Then the variance exists, and sums of very many
  values become normal;
- the values are not independent;
- you need millions of points. Calculate a table and interpolate.

## Illustrations of the theory

```{figure} assets/stable_distribution_definition.svg
:alt: Left, densities without a skew for the stabilities 2, 1.5, and 1 with the scale 1. All have a round peak near 0.3. Right, the probability of a value further from the center than x, with both axes logarithmic. The curve for the stability 2 falls almost vertically after x equals 4. The curves for 1.5 and 1 become straight lines. The line for 1 is the less steep one and is still above 0.001 at 500.

Left: density for three stabilities. Right: probability of a value further from the center than $x$, with
two logarithmic axes.
```

On the left, the three curves look similar. The right plot shows the difference. A straight line with two
logarithmic axes is a power law, and its slope is $-\alpha$. The normal distribution leaves the plot at
once.

```{figure} assets/stable_distribution_backends.svg
:alt: Two plots for the stability 1.5 without a skew. Left, the cumulative probability close to the center, from minus 0.02 to 0.02. The default backend gives a straight line. SciPy follows it outside of plus and minus 0.0066 and is constant at 0.5 inside, with a jump at each end. Right, the probability of a value below minus x from 10 to 10,000 with logarithmic axes. The default backend gives a straight line. The curve of SciPy lies on it and ends at about 320, where SciPy returns 0.

Where the backends differ. Left: close to the center. Right: far in the left tail. SciPy is shown as it is,
without the checks of Axilentra.
```

On the left, SciPy gives one value for a whole range of points. On the right, its curve ends, because the
number 0 has no place on a logarithmic axis.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py).

## Worked practical example

### Problem statement

The yearly cost of storm damage in a region, in millions, follows a stable distribution with the stability
1.5 and the skew 1. The mean is 10 and the scale is 2. In what share of the years is the cost below the
mean? And how many years do you have to average to make the scale half as large? The numbers are constructed
for this example.

### Mathematical setup

The parameters are $\alpha = 3/2$, $\beta = 1$, $\mu = 10$, and $\sigma = 2$, in the form S1. Because
$\alpha > 1$, the location is the mean.

### Step-by-step mathematical solution

*Below the mean.* The mean is the location, so use {eq}`sd-center`. With $T = \tan(3 \pi / 4) = -1$ and
$\arctan(-1) = -\pi/4$,

$$
F(10) = \frac{1}{2} + \frac{\pi/4}{\pi \cdot 3/2} = \frac{1}{2} + \frac{1}{6} = \frac{2}{3} .
$$

In two of three years, the cost is below the mean. One of three is more expensive,
and sometimes much more.

*Averages.* By {eq}`sd-sum`, the average of $n$ years has the scale $2 \, n^{2/3 - 1} = 2 \, n^{-1/3}$. It
is 1 for $n^{1/3} = 2$, that is, for $n = 8$ years. With a finite variance, 4 years would be enough.

The average has the same $\alpha$, $\beta$, and mean. So the share below the mean is still $2/3$. Averaging
makes the distribution narrower, but not more symmetric.

### Reproduction with Python and Axilentra

```python
from axilentra.probability import (
    distribution_cumulative,
    distribution_quantile,
    stable_distribution,
)

print("years  scale  below the mean  exceeded in 1 of 100 cases")
for years in (1, 4, 8):
    scale = 2 * years ** (1 / 1.5 - 1)
    average = stable_distribution(1.5, 1, location=10, scale=scale)
    mirrored = stable_distribution(1.5, -1, location=-10, scale=scale)
    below = distribution_cumulative(average, 10)
    limit = -distribution_quantile(mirrored, 0.01)
    print(f"{years:5}  {scale:5.2f}  {below:14.4f}  {limit:26.1f}")

    # Compare with the solution above.
    assert abs(below - 2 / 3) < 1e-12
assert abs(scale - 1) < 1e-12
```

### Results and example visualizations

The program prints:

```text
years  scale  below the mean  exceeded in 1 of 100 cases
    1   2.00          0.6667                        33.3
    4   1.26          0.6667                        24.7
    8   1.00          0.6667                        21.7
```

The numbers agree with the solution above. The limit is the cost that is exceeded in only 1 of 100 cases.

```{figure} assets/stable_distribution_example.svg
:alt: Left, the density of the cost of one year from 0 to 30 million. The peak is near 7.7, left of the dashed line at the mean of 10. The area below the mean, two thirds, is shaded, and the right tail is long. Right, the scale of an average against the number of years from 1 to 32. The curve for the stability 1.5 falls from 2 to 1 at 8 years. The dashed curve for a finite variance reaches 1 at 4 years.

Left: the cost of one year with the share below the mean. Right: how the scale of an average decreases.
```

**How to read the figure.** On the left, the mean lies clearly to the right of the peak, because rare
expensive years pull it there. On the right, compare the two marked points: 8 years and 4 years.

## Advanced example: the reserve of an insurance company

### Problem statement

An insurance company pays 1,000 claims each year. Claims are at least 1, in thousands, and large ones are
common: the probability of a claim above $x$ is $x^{-1.5}$. The company knows 10,000 past claims. *How much
money must it hold so that it is not enough in only 1 of 100 years, or 1 of 1,000 years?*

In the simple example, the stable distribution was given. Here, it is not: the claims have another
distribution, and only their *sum* is nearly stable. The trap is that the usual way, with the mean and the
standard deviation of the past claims, looks completely normal. The claims are simulated.

### Mathematical setup

The distribution $P(X > x) = x^{-3/2}$ for $x \ge 1$ is called a *Pareto distribution*. Its mean is 3, and
its variance does not exist. The total of $n = 1000$ claims is compared with

- a normal distribution with the mean $n \bar{x}$ and the standard deviation $s \sqrt{n}$, where $\bar{x}$
  and $s$ come from the past claims;
- a stable distribution with $\alpha = 1.5$. There are no very small claims, so only the right tail is
  heavy, and $\beta = 1$.

### Step-by-step mathematical solution

*Scale for one claim.* The tail of the stable distribution must agree with the tail of the claims. By
{eq}`sd-tail` with $\beta = 1$, $2 C_\alpha \sigma^\alpha = 1$. With $\Gamma(3/2) = \sqrt{\pi}/2$ and
$\sin(3 \pi / 4) = \sqrt{2}/2$,

$$
C_{3/2} = \frac{1}{\pi} \cdot \frac{\sqrt{\pi}}{2} \cdot \frac{\sqrt{2}}{2} = \frac{1}{2 \sqrt{2 \pi}} , \qquad
\sigma = \left( \frac{1}{2 C_{3/2}} \right)^{2/3} = (2 \pi)^{1/3} \approx 1.845 .
$$

*Total.* By {eq}`sd-sum`, the scale is $1.845 \cdot 1000^{2/3} = 184.5$, and the mean is $3 \cdot 1000 =
3000$.

*Check.* The program simulates 50,000 years with 1,000 claims each and counts how often each reserve is too
small.

### Reproduction with Python and Axilentra

```python
import math
from statistics import NormalDist

import numpy as np

from axilentra.probability import distribution_quantile, stable_distribution

stability, claims_per_year = 1.5, 1_000
generator = np.random.default_rng(21)


def draw_claims(shape):
    return generator.random(shape) ** (-1 / stability)


past = draw_claims(10_000)
normal = NormalDist(claims_per_year * past.mean(), math.sqrt(claims_per_year) * past.std())

scale = (2 * math.pi) ** (1 / 3) * claims_per_year ** (1 / stability)
total = stable_distribution(stability, 1, location=3 * claims_per_year, scale=scale)
mirrored = stable_distribution(stability, -1, location=-3 * claims_per_year, scale=scale)

# 50 blocks of 1,000 years, because all claims together need much memory.
years = np.concatenate([draw_claims((1_000, claims_per_year)).sum(axis=1) for _ in range(50)])

print(f"past claims: mean {past.mean():.2f}, standard deviation {past.std():.2f}")
print("wanted share   normal: reserve  too small   stable: reserve  too small")
probabilities = np.array([0.1, 0.01, 0.001])
reserves = {
    "normal": np.array([normal.inv_cdf(1 - p) for p in probabilities]),
    "stable": -distribution_quantile(mirrored, probabilities),
}
shares = {name: np.mean(years[:, None] > row, axis=0) for name, row in reserves.items()}
for number, p in enumerate(probabilities):
    print(
        f"{p:12.1%} {reserves['normal'][number]:17.0f} {shares['normal'][number]:10.2%}"
        f" {reserves['stable'][number]:17.0f} {shares['stable'][number]:10.2%}"
    )

# Five other companies have the same risk, and each knows 10,000 claims too.
others = draw_claims((5, 10_000))
print("standard deviations of other companies:", *(f"{row.std():.1f}" for row in others))
```

### Results and example visualizations

The program prints:

```text
past claims: mean 2.94, standard deviation 8.31
wanted share   normal: reserve  too small   stable: reserve  too small
       10.0%              3273     12.98%              3396      9.25%
        1.0%              3548      6.34%              5151      0.94%
        0.1%              3749      4.31%             13000      0.10%
standard deviations of other companies: 12.9 56.0 8.9 8.2 8.9
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/distributions.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/stable_distribution_data.svg
:alt: Left, the 10,000 past claims in their order. Nearly all are below 10 and look like a flat line at the bottom. A few reach 150 to 314 thousand. Right, the standard deviation against the number of claims used, for this company and for five others with the same risk. The curve of this company falls slowly and ends near 8. Four others end between 8 and 13. One curve jumps to about 100 near claim 500 and again from 33 to 75 near claim 5,500, and ends at 56.

Left: the past claims in their order. Right: the standard deviation of the claims up to each one, for this
company and for five others with the same risk.
```

**How to read the figure.** On the left, nearly all claims are too small to be seen next to a few large
ones. On the right, the orange curve is the trap: it seems to settle near 8. The company could believe that
it has found the true standard deviation. The gray curves show that this is luck. All six companies have the
same risk, but one of them has a standard deviation of 56, mainly
because of a single claim of about 5,000. The
number that the normal distribution needs does not exist.

#### The reserves

```{figure} assets/stable_distribution_advanced.svg
:alt: Left, a histogram of the totals of 50,000 simulated years from 2,200 to 5,000 thousand. The stable curve follows it, with a peak near 2,800 and a long right tail. The normal curve has its peak near 2,940, further right than the bars, and ends near 3,800. Right, the probability that a reserve is too small, with logarithmic axes. The simulated curve and the stable curve lie on each other and become a straight line. The normal curve falls almost vertically and leaves the plot before 4,000.

Left: simulated totals of one year. Right: probability that the total exceeds a reserve, with two
logarithmic axes.
```

**How to read the figure.** On the left, the normal curve looks acceptable. Its peak is a little too far to
the right, but the region is correct. The missing long tail is easy to overlook. On the right, this tail is
the whole difference: from about 3,500 on, the dashed line falls to almost nothing, and the simulated totals
do not.

**What this means for the company.**

- With the normal distribution, a reserve of 3,749 should be enough in 999 of 1,000 years. In the
  simulation, it was too small in 4.31% of the years. This is 43 times the promised share, or about 1 of 23
  years.
- With the stable distribution, the reserve for 999 of 1,000 years is 13,000. It was too small in 0.10% of
  the years.
- For the share 10%, the stable distribution is a little too careful: 9.25% instead of 10%. A sum of 1,000
  claims is close to the limit, but not there yet.
- Collecting more claims does not repair the normal distribution, because it has the wrong shape.
- The high reserve also carries a message for the business: a limit for each claim, or insurance with
  another company, would help more than a better formula.

**Before you use this with your own data:**

- Check the power law: draw the share of claims above $x$ with two logarithmic axes. The points must follow
  a straight line for large $x$, and its slope must be less steep than −2.
- The stability is not known in practice, and the result depends strongly on it. Calculate with several
  values.
- The agreement with the stable distribution grows with the number of claims, but very slowly if the
  stability is close to 2. For 1,000 claims with the stability 1.9, the calculated limit for 5% is 2,436. In
  a simulation of 100,000 years, only 2.1% of the totals were above it, and the right limit was 2,317. For
  the stability 1.95, it was 1.0%. For 1.5, it was 4.9%. Compare with a simulation, as here.
- This recipe needs a stability above 1. For a stability of 1 or below, the mean does not exist, so you must
  not use $n$ times the mean of your data as the location. Such a mean is only a random number that depends
  on the largest claim. Below 1, use the location 0 in the form S1. For exactly 1, the location needs
  another formula.
- If each claim has an upper limit, simulate the total with this limit. The reserve can then be much
  smaller.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Distributions with heavy tails](../../tutorials/tutorial-19-distributions-with-heavy-tails.md): the
  sum of 1000 insurance claims without a finite variance, in the advanced notebook.

## References and Further Reading

Borak, Härdle, and Weron give an introduction with both forms, simulation, and estimation. Take care with
their equation (1.1): in the second line, for the left tail, $1 + \beta$ is a misprint for $1 - \beta$.
Ament and O'Neil describe another fast method of calculation. Royuela-del-Val, Simmross-Wattenberg, and
Alberola-López present a library for R, C, and MATLAB {footcite:p}`royuela-2017`. In the text after their
equation (1), the standard deviation for the stability 2 is printed as $\sigma / \sqrt{2}$. The right value
is $\sqrt{2} \, \sigma$, as in the first of these papers.

```{footbibliography}
```
