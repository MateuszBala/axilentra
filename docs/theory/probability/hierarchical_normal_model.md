# Hierarchical normal model

## Overview

Several schools test the same course, several hospitals test the same drug, or several laboratories
measure the same quantity. Each group gives an estimate and says how accurate it is. What is the true
effect in each group?

There are two simple answers, and both are bad:

- **Believe each group alone.** Then a small group with much luck looks like the best one.
- **Take one common average for all.** Then real differences between the groups disappear.

The hierarchical normal model is between them. It assumes that the true effects are *similar but not
equal*. It learns from the data how similar they are, and then moves each estimate towards the common
mean: a little if the estimate is accurate, and a lot if it is not. This is called *shrinkage*.

The input is one estimate and one standard error for each group. The result contains draws of three
quantities: the common mean, the spread between the groups, and the true effect of each group. A *draw*
is one plausible value. Thousands of them show the whole uncertainty, and you answer questions by
counting. The page on [no-U-turn sampling](no_u_turn_sampling.md) explains this idea from the beginning.
If the topic is new to you, read the guide [Hierarchical models, step by
step](../guides/hierarchical_models.md) first.

"Hierarchical" means that there are two levels: the groups vary around a common mean, and the
measurements of each group vary around its true effect. Other names are *random-effects model*, used in
the summary of medical studies, and *partial pooling*.

In Axilentra, the method identifier is `probability.hierarchical_normal_model` and the source catalog
entry is [C0263](../../IMPLEMENTATION_PROGRESS.md#c0263).

## Axilentra usage

The function needs PyMC, which the `pymc` extra installs. This extra does not work with NumPy 2.6 yet, see the
[installation guide](../../guide/installation.md#requirements).

```bash
python -m pip install "axilentra[pymc]"
```

```python
from axilentra.probability import hierarchical_normal_model

# Eight schools tested a course. How many points did it add to the result of an exam?
estimates = [28, 8, -3, 7, -1, 1, 18, 12]
standard_errors = [15, 10, 16, 11, 9, 11, 10, 18]
result = hierarchical_normal_model(estimates, standard_errors, 4000)
for school in (0, 1, 2):
    print(f"{estimates[school]} -> {result.effects[:, school].mean():.1f}")
print(f"common mean: {result.mean.mean():.1f}")
print(f"first school above 28: {(result.effects[:, 0] > 28).mean():.2f}")
```

```text
28 -> 10.2
8 -> 7.8
-3 -> 6.6
common mean: 7.8
first school above 28: 0.02
```

In words: the first school reported 28 points, but 10 is a better guess for its true effect. Its standard
error is 15, so much of the 28 is probably luck. The chance that the true effect is above 28 is only 2%.

The full signature is
`hierarchical_normal_model(estimates, standard_errors, draws, *, spread_scale=None, seed=0, backend=None)`.
See the [API reference](../../api/probability.md) for accepted types and errors. The function is
available from version 0.5.0.

**Give the standard error, not the standard deviation.** If an estimate is the mean of $n$ values with
the standard deviation $d$, its standard error is $d / \sqrt{n}$.

**The same row belongs together.** `result.mean[i]`, `result.spread[i]`, and `result.effects[i]` form one
plausible description of the world. To compare two groups, subtract their columns row by row:
`(result.effects[:, 0] > result.effects[:, 1]).mean()` is the chance that the first one is better.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `estimates` | $y_1, \dots, y_J$ | Estimate of each of the $J$ groups | At least 2 finite numbers | Required |
| `standard_errors` | $s_1, \dots, s_J$ | Standard error of each estimate | Positive, units of `estimates`. The largest is at most $10^{100}$ times the smallest | Required |
| `draws` | $n$ | Number of rows of the result | Integer, at least 1 | Required |
| `spread_scale` | $A$ | Expected difference between groups, before the data | Positive, units of `estimates` | `None`: from the data, see {eq}`hierarchical-scale` |
| `seed` | Not applicable | Start of the random numbers | Integer, 0 or larger | 0 |
| `backend` | Not applicable | Implementation that performs the calculation | `"pymc"` | `None`: the same |
| `result.mean` | $\mu$ | Draws of the mean of all possible groups | Shape $(n,)$ | Not applicable |
| `result.spread` | $\tau$ | Draws of the standard deviation between the true effects | Shape $(n,)$ | Not applicable |
| `result.effects` | $\theta_j$ | Draws of the true effect of each group | Shape $(n, J)$ | Not applicable |
| `result.spread_scale` | $A$ | The scale that was used | Units of `estimates` | Not applicable |
| `result.effective_size` | $n_\text{eff}$ | Number of independent draws that would be as accurate as all draws of the sampler | Larger is better | Not applicable |

**`effective_size` belongs to all draws of the sampler, not to your rows.** The sampler always makes at
least 8000 draws, and the function returns $n$ of them. With `draws=100`, `effective_size` can be 2500,
but an average of these 100 rows is only as accurate as about 100 independent draws. So for the error of
an average, divide the standard deviation by the square root of the smaller number: `effective_size` or
`draws`.

## Mathematical formulation

The model has three levels {footcite:p}`gelman-2013`:

$$
y_j \sim N(\theta_j, s_j^2), \qquad \theta_j \sim N(\mu, \tau^2), \qquad \tau \sim \text{half-Cauchy}(A) .
$$ (hierarchical-model)

Read it from left to right. The estimate of a group varies around its true effect $\theta_j$, with the
known standard error. The true effects vary around the mean $\mu$, with the spread $\tau$. And before the
data, the spread is probably not much larger than $A$. All values of $\mu$ are equally plausible before
the data.

If the mean and the spread were known, the answer would be a formula. It is equation (5.17) of Gelman and
his coauthors (p. 116), written with a weight $B_j$:

$$
\theta_j \sim N\bigl( (1 - B_j) \, y_j + B_j \, \mu, \; B_j \, \tau^2 \bigr), \qquad B_j = \frac{s_j^2}{s_j^2 + \tau^2} .
$$ (hierarchical-effect)

$B_j$ is the weight of the common mean. An inaccurate estimate has a large $s_j$, so its $B_j$ is close
to 1, and it moves almost completely to the mean.

If only the spread were known, the mean would follow from equation (5.20), p. 117. The estimates are
averaged with the inverses of their total variances:

$$
\mu \sim N(\hat\mu, V), \qquad \frac{1}{V} = \sum_j \frac{1}{s_j^2 + \tau^2}, \qquad \hat\mu = V \sum_j \frac{y_j}{s_j^2 + \tau^2} .
$$ (hierarchical-mean)

Finally, the density of the spread itself is equation (5.21), p. 117, with the prior density $p(\tau)$:

$$
p(\tau \mid y) \propto p(\tau) \, V^{1/2} \prod_j (s_j^2 + \tau^2)^{-1/2} \exp\left( -\frac{(y_j - \hat\mu)^2}{2 (s_j^2 + \tau^2)} \right) .
$$ (hierarchical-spread)

The sign $\propto$ means "equal up to a constant factor".

### The expected spread, if you do not give it

If `spread_scale` is `None`, the function calculates

$$
A = \sqrt{\operatorname{median}(s)^2 + T}, \qquad T = \max\left( 0, \; \frac{Q - (J - 1)}{\sum w_j - \sum w_j^2 / \sum w_j} \right),
$$ (hierarchical-scale)

with the weights $w_j = 1 / s_j^2$ and the number $Q = \sum w_j (y_j - \bar y)^2$. Here, $\bar y$ is the
average of the estimates with these weights. $Q$ says how much the groups differ compared with their
errors. If there are no real differences, it is about $J - 1$, and then $T$ is 0.

$T$ is a well-known estimate of the variance between groups, by DerSimonian and Laird
{footcite:p}`dersimonian-1986` (p. 183). Yang and coauthors repeat it in modern notation
{footcite:p}`yang-2025`. **The rest of the rule is our own choice** and does not come from a publication:
we add the squared median standard error, so that $A$ is never 0, and we take the median, so that one
very inaccurate group has little influence.

## Theory and mathematical reasoning

### Where the weight comes from

Look at one group with a known mean and spread. There are two sources of information about its true
effect. The other groups say: about $\mu$, with the variance $\tau^2$. The estimate says: about $y_j$,
with the variance $s_j^2$. The best combination of two such statements weights each one with its inverse
variance. The [simple example of the no-U-turn page](no_u_turn_sampling.md#worked-practical-example)
calculates it step by step. The weight of $\mu$ is then

$$
\frac{1 / \tau^2}{1 / \tau^2 + 1 / s_j^2} = \frac{s_j^2}{s_j^2 + \tau^2} = B_j .
$$

The two simple answers from the beginning are the limits. With $\tau = 0$, all $B_j$ are 1, and every
group gets the common mean. With a huge $\tau$, all $B_j$ are 0, and every group keeps its estimate. So
everything depends on the spread, and the spread is learned from the data.

### Why the whole distribution of the spread is needed

With few groups, the data say little about the spread. In the example of the schools, its interval of 95%
goes from 0.2 to 15 points. A method that takes one best value of $\tau$ and then uses
{eq}`hierarchical-effect` ignores this. Its intervals are too narrow. Here, each draw has its own spread,
so this uncertainty is part of the result.

### How the draws are made

1. PyMC draws pairs of the mean and the spread with [no-U-turn sampling](no_u_turn_sampling.md). It
   always makes at least 8000 draws in 4 chains, even if you ask for fewer.
2. For each pair, the function draws the effects from {eq}`hierarchical-effect`. This needs no sampler,
   because the formula is exact.

The effects do not have to go through the sampler, and this helps. They are the reason for the "funnel"
that makes such models [hard to sample](no_u_turn_sampling.md#nuts-rewrite).

A smaller funnel remains: if the spread is large, the mean is also less certain. So PyMC does not draw
$\mu$ itself, but the mean *in units of its own width*:

$$
\mu = u \, \sqrt{s_\text{min}^2 + \tau^2} ,
$$

where $s_\text{min}$ is the smallest standard error, and the zero point is the most accurate estimate.
The width of $u$ always stays between $1 / \sqrt{J}$ and 1. This follows from {eq}`hierarchical-mean`:
none of the $J$ terms is larger than $1 / (s_\text{min}^2 + \tau^2)$, and one is equal to it. The model
is the same. Only the sampler has an easier way. In the density, this change needs the additional factor
$\sqrt{s_\text{min}^2 + \tau^2}$; without it, small spreads would be too frequent.

### Why a half-Cauchy distribution for the spread

The half-Cauchy distribution with the scale $A$ has half of its probability below $A$. It has no peak
away from 0, and it falls slowly above $A$. So it says "the spread is probably not much larger than $A$",
but it gives way if the data clearly show a larger one. Gelman recommends it if there are few groups, or if
very large spreads should be unlikely. For about five groups or more, he starts with a flat prior (pages 527
and 528) {footcite:p}`gelman-2006`. This function uses the half-Cauchy distribution for any number of groups.
Röver and coauthors list it among the usual choices {footcite:p}`rover-2021`.

How much does $A$ matter? Here are the eight schools with different scales. The function chooses 11:

| `spread_scale` | Median of the spread | Common mean | Effect of the first school |
| --- | --- | --- | --- |
| 2 | 1.5 | 7.7 | 8.5 |
| 5.5 | 2.9 | 7.8 | 9.4 |
| **11** | **3.9** | **7.9** | **10.2** |
| 22 | 4.7 | 7.9 | 10.9 |
| 44 | 5.1 | 7.9 | 11.2 |

The common mean hardly changes. The spread changes, but its interval is much wider than these
differences. With many groups, $A$ hardly matters at all. With two or three, it does. If you know from
other sources how much such groups differ, give a slightly larger number as `spread_scale`.

### The function checks its own draws

The usual checks of a sampler compare the chains with each other: R-hat above 1.01, an effective size
below 400, or a divergent draw give a `ConvergenceWarning`, and R-hat above 1.1 a `ConvergenceError`.
They can miss a part of the distribution that no chain has visited.

For the spread, we can do better. Equation {eq}`hierarchical-spread` depends on one number only, so its
probabilities can be calculated almost exactly. The function compares them with the draws. At each draw
$t$, let $p$ be the share of draws below $t$, and $q$ the exact probability. It calculates

$$
K = n_\text{eff} \cdot \max_t \left[ p \log \frac{p}{q} + (1 - p) \log \frac{1 - p}{1 - q} \right] .
$$ (hierarchical-check)

The bracket is 0 if $p = q$, and grows if they differ. The maximum of this expression is the statistic of
Berk and Jones, as Jager and Wellner describe it {footcite:p}`jager-2007`. We multiply it by the
effective size, because dependent draws contain less information. The limit 10 is our choice:

- $K > 10$ gives a `ConvergenceWarning`.
- If the largest difference between $p$ and $q$ is also above 0.1, the function raises
  `ConvergenceError`.

Why not simply use the largest difference? If 3% of the distribution are missing, it is only 0.03, and
this also happens by chance. But if 60 of 2000 draws should be in a place and none is there, this is not
chance: $K = 2000 \cdot (-\log 0.97) = 61$.

This check covers only the spread. For the mean, only the usual checks exist.

(hierarchical-units)=
### A mistake in the units

A frequent reason for this warning is a `spread_scale` in the wrong units, for example kilograms
for data in milligrams. Then $A$ is much too small, and two explanations compete: "the groups are equal,
as the scale says" and "the scale is wrong, as the data say". The distribution of the spread has two
separate peaks, and the sampler finds only one.

An example: two groups with the estimates 0 and 9, the errors 1, and `spread_scale=3e-6`. The function
warns:

> the draws of the spread do not fit its distribution: 0.00% of them are below 1.07, but the exact
> probability is 3.06%. spread_scale is 3e-06, and the data suggest about 6.36. Check that it has the
> units of estimates, or leave it out

Only 3% are missing, but this changes the interval of 95% completely: it is from 0.00 to 26.7 for the
exact distribution, and starts at about 2.0 for the draws. So do not ignore this warning.

**Often, there is no warning.** If the data do not clearly contradict the scale, the function cannot
notice the mistake. With `spread_scale=0.011` instead of 11, all eight schools get almost the same effect,
about 7.7. The interval of 95% for the first one is from about 0 to 16, and not from −2 to 27. So
compare `result.spread_scale` with the differences between your estimates.

## Properties, computational characteristics, and limitations

- **Units do not matter.** If you multiply the estimates, the errors, and `spread_scale` by the same
  number, the result is multiplied too. The function works internally in units of the data.
- **Time and memory.** The time is $O(S J + n J)$ for $S$ steps of the sampler, and the memory
  $O(S + n J)$. The sampler needs a few seconds.
- **The same seed gives the same draws** on the same computer with the same versions of the packages.
  Elsewhere, they can differ slightly.
- **No missing values.** `NaN` raises `ValueError`. Leave the group out.

### Few groups

With few groups, be careful with the intervals. We simulated 500 or 1000 data sets for each row, and
counted how often the interval of 95% for the mean contained the true value:

| Groups | Standard errors | True spread | Interval contains the true mean |
| --- | --- | --- | --- |
| 2 | 1, 1 | 1 | 99% |
| 2 | 0.1, 0.1 | 1 | **85%** |
| 3 | 0.1, 0.1, 1 | 1 | **85%** |
| 3 | 1, 1, 1 | 1 | 97% |
| 3 | 1, 1, 1 | 2 | 93% |
| 10 | all 1 | 1 | 96% |

- **Two groups are allowed, but they say little.** If the groups differ much more than their errors, the
  interval is too sure. The tail of the distribution is also so heavy that the standard deviations of
  `mean` and `spread` do not exist: each run gives another number. Use medians and intervals.
- **Three groups, one of them at least about 10 times less accurate,** behave like two groups, because
  the third says almost nothing.
- **If only one group is accurate,** the data determine neither the mean nor the spread. Then the result
  depends on `spread_scale`, so give one that you can explain.

### Frequent mistakes

1. **Giving standard deviations of single values instead of standard errors.** The groups then look too
   inaccurate, and all effects move to the mean.
2. **Choosing the group with the largest estimate.** It is often just the least accurate one. Compare the
   effects.
3. **Reading the spread of three groups as well known.** Look at its interval.
4. **Mixing up the mean and the next group.** `mean` is the average of all possible groups. A new group
   differs from it by the spread. The advanced example shows the difference.
5. **Using the model for a group that is really different.** The model assumes normal effects. If five
   groups have the estimates 9, 10, 10, 11, and 12 with the error 1, and a sixth has 18 with the error 4,
   its effect becomes 11.0. This is right if the 18 is luck, and wrong if this group is special.
6. **Exchanging the arguments or mixing units.** If all numbers are positive, the function cannot notice
   it. Compare the effects with the estimates: apart from small differences, the average of each effect
   lies between the estimate of its group and the average of `mean`.

## When, where, and why to use the method

Use it if

- you have one estimate and its standard error for each group,
- the groups are comparable, and before the data you could not say which one is better,
- you want the effect of each group, the common mean, or a forecast for a new group.

Typical fields are the summary of several studies, comparisons of schools, hospitals, or machines, and
measurements of one quantity in several laboratories.

Other methods can be better:

- If all groups measure exactly the same quantity, and only the errors differ, [inverse error
  weighting](inverse_error_weighting.md) is enough. This is the limit with the spread 0.
- If you have the raw data of each group, or if the effect depends on other variables, write the model
  with PyMC and use [no-U-turn sampling](no_u_turn_sampling.md).
- If each source gives only an interval, look at [interval intersection](interval_intersection.md).

## Illustrations of the theory

The [script for the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/bayesian_methods.py)
calculates all of them, also those of the examples below.

```{figure} assets/hierarchical_normal_model_spread.svg
:alt: Above, eight lines show how the expected effect of each school changes with the spread. At the spread 0 all start at 7.7, and for large spreads they fan out towards the estimates. Below, the density of the spread, highest near 0 and falling until about 20.

Top: the expected effect of each school for every possible spread. On the left, all schools are equal. On
the right, they slowly approach their own estimates. Bottom: how plausible each spread is. The result is
the average of the upper lines with these weights.
```

```{figure} assets/hierarchical_normal_model_units.svg
:alt: Density of the logarithm of the spread with two separate peaks, a small one at about 0.000003 and a large one at about 5. The histogram of the draws covers only the large one.

The mistake in the units: two groups with the estimates 0 and 9, and a scale of $3 \cdot 10^{-6}$. The
exact density (line) has a small second peak on the left, which is hard to see and contains 3% of the
probability. The draws (bars) never reach it. The function compares both and warns.
```

## Worked practical example

### Problem statement

Three workshops try a new tool and measure how many minutes it saves for each job:

| Workshop | 1 | 2 | 3 |
| --- | --- | --- | --- |
| Estimate in minutes | 10 | 20 | 30 |
| Standard error in minutes | 5 | 5 | 10 |

How much does the tool really save in each workshop? The third one reports the most, but it has measured
least accurately.

### Mathematical setup

There are $J = 3$ groups with $y = (10, 20, 30)$ and $s = (5, 5, 10)$. First, we need the expected spread
$A$. Then, we look at one plausible pair of the mean and the spread, $\mu = 18$ and $\tau = 5$, to see
how the estimates move. The function repeats this for thousands of pairs.

### Step-by-step mathematical solution

**The expected spread.** The weights are $w = (0.04, 0.04, 0.01)$ with the sum 0.09. The weighted average
is $\bar y = (0.4 + 0.8 + 0.3) / 0.09 = 16.67$. Then

$$
Q = 0.04 \cdot 6.67^2 + 0.04 \cdot 3.33^2 + 0.01 \cdot 13.33^2 = 1.78 + 0.44 + 1.78 = 4 .
$$

Without real differences, we would expect about $J - 1 = 2$. The sum of the squared weights is 0.0033, so

$$
T = \frac{4 - 2}{0.09 - 0.0033 / 0.09} = \frac{2}{0.0533} = 37.5, \qquad A = \sqrt{5^2 + 37.5} = 7.91 .
$$

**The effects for one pair.** With $\mu = 18$ and $\tau = 5$, the weights of the mean are

$$
B_1 = B_2 = \frac{25}{25 + 25} = 0.5, \qquad B_3 = \frac{100}{100 + 25} = 0.8 .
$$

So the expected effects are

$$
\begin{aligned}
0.5 \cdot 10 + 0.5 \cdot 18 &= 14, \\
0.5 \cdot 20 + 0.5 \cdot 18 &= 19, \\
0.2 \cdot 30 + 0.8 \cdot 18 &= 20.4 .
\end{aligned}
$$

The third estimate loses almost 10 minutes, because it is the least accurate one.

**All pairs.** The average over all plausible means and spreads is an integral over one number, with
{eq}`hierarchical-mean` and {eq}`hierarchical-spread`. We calculated it numerically, without PyMC. The
expected effects are 13.5, 18.7, and 21.3, and the median of the spread is 5.6.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import hierarchical_normal_model

estimates = np.array([10, 20, 30])
standard_errors = np.array([5, 5, 10])

# One plausible pair of the mean and the spread, by hand.
weights = standard_errors**2 / (standard_errors**2 + 5**2)
print("effects for one pair:", (1 - weights) * estimates + weights * 18)

result = hierarchical_normal_model(estimates, standard_errors, 8000)
effects = result.effects.mean(axis=0)
print(f"expected spread: {result.spread_scale:.2f}")
print("effects:", *(f"{effect:.1f}" for effect in effects))
print(f"median of the spread: {np.median(result.spread):.1f}")
print(f"third better than second: {(result.effects[:, 2] > result.effects[:, 1]).mean():.2f}")

# Compare with the solution above.
assert np.allclose(effects, [13.52, 18.66, 21.27], atol=0.7)
```

```text
effects for one pair: [14.  19.  20.4]
expected spread: 7.91
effects: 13.5 18.7 21.2
median of the spread: 5.4
third better than second: 0.61
```

### Results and example visualizations

```{figure} assets/hierarchical_normal_model_simple.svg
:alt: Three rows, one for each workshop. Each row has a gray point with a line for the estimate and its error, and a blue point with a line for the effect. All blue points are closer to the common mean at about 17.5, and the third moves most.

The data of this example (gray: estimates with intervals of 95%) and the result (blue: effects with
intervals of 95%). The dashed line is the median of the common mean.
```

The tool saves about 14, 19, and 21 minutes. The third workshop still has the largest value, but it is no
longer 10 minutes ahead of the second. The chance that it is really better than the second is only about
60%. The blue intervals are also shorter than the gray ones: each workshop has learned from the others.

## Advanced example: will the drug help in the next hospital?

### Problem statement

Beta-blockers are drugs that should reduce the number of deaths after a heart attack. There were 22
trials. In each one, some patients got the drug and others did not. The numbers of deaths are in table 5.4
of Gelman and coauthors {footcite:p}`gelman-2013`, who took them from a review by Yusuf and others from 1985.

Two questions are interesting. Does the drug help on average? And would it help in the *next* hospital?

Three things make this harder than the simple example. The data are counts, so we first need an estimate
and a standard error for each trial. The effect is on a logarithmic scale. And the two questions have
different answers, although they sound almost the same.

### Mathematical setup

In the trial $j$, $d_0$ of $n_0$ patients died without the drug, and $d_1$ of $n_1$ with it. The *odds*
of dying are $d / (n - d)$. The estimate is the logarithm of the ratio of the odds, equation (5.23) on p.
125:

$$
y = \log \frac{d_1}{n_1 - d_1} - \log \frac{d_0}{n_0 - d_0}, \qquad s^2 = \frac{1}{d_1} + \frac{1}{n_1 - d_1} + \frac{1}{d_0} + \frac{1}{n_0 - d_0} .
$$

The second formula is (5.24). A negative $y$ means fewer deaths with the drug. We use the logarithm
because a normal distribution fits it much better than the ratio itself. This works only if no count is 0.

The next hospital has its own true effect. It comes from the same distribution as the others:

$$
\theta_\text{new} \sim N(\mu, \tau^2) .
$$

### Step-by-step mathematical solution

**One trial.** In trial 10, 188 of 1921 patients died without the drug, and 138 of 1916 with it:

$$
\begin{aligned}
y_{10} &= \log \tfrac{138}{1778} - \log \tfrac{188}{1733} = -2.556 + 2.221 = -0.335, \\
s_{10} &= \sqrt{\tfrac{1}{138} + \tfrac{1}{1778} + \tfrac{1}{188} + \tfrac{1}{1733}} = 0.117 .
\end{aligned}
$$

In trial 14, 45 of 883 died without the drug and 57 of 858 with it. This gives $y_{14} = +0.282$ and
$s_{14} = 0.205$: here, the drug seems to do harm.

**How much do they move?** Take the plausible values $\mu = -0.25$ and $\tau = 0.1$:

$$
B_{10} = \frac{0.117^2}{0.117^2 + 0.1^2} = 0.58, \qquad B_{14} = \frac{0.205^2}{0.205^2 + 0.1^2} = 0.81 .
$$

Trial 10 moves from −0.335 to $0.42 \cdot (-0.335) + 0.58 \cdot (-0.25) = -0.29$. Trial 14 moves from 0.282
to $0.19 \cdot 0.282 + 0.81 \cdot (-0.25) = -0.15$. Its sign changes. One bad result among 22 is not
surprising, even if the drug helps everywhere.

**The next hospital.** The variance of a new effect is the uncertainty of the mean plus the spread. With
the standard deviation 0.06 for the mean and the spread 0.12, this is about
$\sqrt{0.06^2 + 0.12^2} = 0.13$. So the forecast is about twice as uncertain as the mean. To get it, we
draw one new effect for each row of the result.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import hierarchical_normal_model

# For each trial: deaths and patients without the drug, deaths and patients with the drug.
trials = np.array([
    [3, 39, 3, 38], [14, 116, 7, 114], [11, 93, 5, 69], [127, 1520, 102, 1533],
    [27, 365, 28, 355], [6, 52, 4, 59], [152, 939, 98, 945], [48, 471, 60, 632],
    [37, 282, 25, 278], [188, 1921, 138, 1916], [52, 583, 64, 873], [47, 266, 45, 263],
    [16, 293, 9, 291], [45, 883, 57, 858], [31, 147, 25, 154], [38, 213, 33, 207],
    [12, 122, 28, 251], [6, 154, 8, 151], [3, 134, 6, 174], [40, 218, 32, 209],
    [43, 364, 27, 391], [39, 674, 22, 680],
])
deaths_without, all_without, deaths_with, all_with = trials.T
odds_without = deaths_without / (all_without - deaths_without)
odds_with = deaths_with / (all_with - deaths_with)
estimates = np.log(odds_with / odds_without)
standard_errors = np.sqrt(
    1 / deaths_with + 1 / (all_with - deaths_with)
    + 1 / deaths_without + 1 / (all_without - deaths_without)
)

result = hierarchical_normal_model(estimates, standard_errors, 8000)
print(f"mean {result.mean.mean():.2f}, median of the spread {np.median(result.spread):.2f}")
for trial in (10, 14):
    print(f"trial {trial}: {estimates[trial - 1]:.2f} ->", end=" ")
    print(f"{result.effects[:, trial - 1].mean():.2f}")

# One new hospital for each plausible pair of the mean and the spread.
noise = np.random.default_rng(1).normal(size=8000)
new = result.mean + result.spread * noise
for name, effect in (("on average", result.mean), ("next hospital", new)):
    low, median, high = np.exp(np.quantile(effect, [0.025, 0.5, 0.975]))
    print(f"{name}: odds times {median:.2f}, from {low:.2f} to {high:.2f}")
    print(f"  chance to help: {(effect < 0).mean():.2f}")

# Compare with the numerical integral of equations (5.20) and (5.21).
assert abs(result.mean.mean() + 0.249) < 0.01 and abs(result.spread.mean() - 0.117) < 0.02
```

```text
mean -0.25, median of the spread 0.11
trial 10: -0.33 -> -0.29
trial 14: 0.28 -> -0.12
on average: odds times 0.78, from 0.69 to 0.88
  chance to help: 1.00
next hospital: odds times 0.78, from 0.57 to 1.07
  chance to help: 0.95
```

### Results and example visualizations

#### The data

```{figure} assets/hierarchical_normal_model_trials_data.svg
:alt: Twenty-two rows with a point and an interval for each trial, sorted by the standard error. The accurate trials at the bottom lie between minus 0.5 and 0. The inaccurate ones at the top have wide intervals from minus 2 to 2.

The estimates of the 22 trials with intervals of 95%, sorted from the least to the most accurate. Left of
the dashed line, the drug reduces the number of deaths. Most single trials do not decide the question:
their intervals contain 0.
```

#### The mean and the next hospital

```{figure} assets/hierarchical_normal_model_trials_result.svg
:alt: Left, arrows from the estimate of each trial to its effect. All effects lie between minus 0.4 and minus 0.1. Right, two histograms. The one for the mean is narrow and completely left of 0. The one for the next hospital is wider and its right end crosses 0.

Left: each trial moves from its estimate (gray) to its effect (blue). Right: the draws of the mean and of
the effect in the next hospital. Right of the dashed line, the drug would do harm.
```

On average, the drug multiplies the odds of dying by about 0.78. This is almost certain: the chance that
it helps on average is nearly 100%. For the next hospital, the middle is the same, but the factor can be
between about 0.57 and 1.07. The chance that the drug helps there is 95%, and not 100%.

Both numbers are right. They answer different questions. Somebody who decides about the drug for a whole
country needs the first one. A single hospital needs the second one.

Six gray points are right of the dashed line: the trials 1, 5, 14, 17, 18, and 19. They suggest that the
drug does harm there. After the model has seen all trials, their expected effects are negative like all
others. This does not prove that the drug helps there. It says that these six results are easily explained
by chance.

**Before you use this with your own data,** check four things:

1. Are the groups comparable? If some trials gave a different dose, the model hides this difference in
   the spread.
2. Do you ask about the average or about a new group?
3. Is a count 0? Then the logarithm does not exist. A model for the counts themselves, written with PyMC,
   is the better way.
4. Are studies missing? Results without success are often not published. No model can correct for studies
   that it has never seen.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Learning from few data](../../tutorials/tutorial-21-learning-from-few-data.md): eight schools with the
  same course, in the advanced notebook.

## References and Further Reading

Numbers of equations, tables, and pages of Gelman and coauthors belong to the third edition.

```{footbibliography}
```
