# Gaussian variational inference

## Overview

You have a model with unknown numbers and some data. The *posterior distribution* says which values of
these numbers are plausible now. Usually, no formula describes it. [No-U-turn
sampling](no_u_turn_sampling.md) explores it with thousands of draws. This can take long if the model is
large, or if the unknown numbers are closely related.

Gaussian variational inference works differently. It does not explore the distribution. It *replaces* it
by a simple one: a normal distribution for each unknown number, all independent of each other. Then it
searches for the centers and widths with which this simple distribution comes closest to the real one. So
a problem of drawing becomes a problem of searching for the best values.

The price is accuracy. The centers are often good. The widths, and thus the uncertainty, can be clearly
wrong. The method is also not always faster: [in our measurements](#variational-time), it often took
longer. **Start with no-U-turn sampling. Use this method only if the sampling takes too long, and do
not base conclusions on its widths.** If draws diverge, use a larger `target_accept` or
[another form of the model](no_u_turn_sampling.md#nuts-rewrite) instead: this method has trouble with the same models.

The input is a model written with [PyMC](https://www.pymc.io). The result contains the means, the
standard deviations, draws from the approximation, and three numbers that help to judge it. You need to
know what a normal distribution and a correlation are. If the topic is new to you, read the guide
[Variational inference, step by step](../guides/variational_inference.md) first.

The method is also known as *automatic differentiation variational inference* (ADVI) in its *mean-field*
form. "Mean-field" means that the unknown numbers are treated as independent. In Axilentra, the method
identifier is `probability.gaussian_variational_inference` and the source catalog entry is
[C0710](../../IMPLEMENTATION_PROGRESS.md#c0710).

## Axilentra usage

The function needs PyMC, which the `pymc` extra installs. This extra does not work with NumPy 2.6 yet, see the
[installation guide](../../guide/installation.md#requirements).

```bash
python -m pip install "axilentra[pymc]"
```

```python
import pymc as pm

from axilentra.probability import gaussian_variational_inference

# We expect about 10 °C in a lake, give or take 4. A thermometer with the error 2 shows 12.
with pm.Model() as model:
    lake = pm.Normal("lake", 10, 4)
    pm.Normal("thermometer", lake, 2, observed=12)

result = gaussian_variational_inference(model)
print(f"mean: {result.means['lake']:.1f}")
print(f"standard deviation: {result.standard_deviations['lake']:.1f}")
```

```text
mean: 11.6
standard deviation: 1.8
```

The exact values are 11.6 and 1.79. The posterior distribution is normal here, so nothing is lost. The
page on [no-U-turn sampling](no_u_turn_sampling.md#worked-practical-example) solves the same problem by
hand.

The full signature is
`gaussian_variational_inference(model, *, iterations=20_000, draws=4000, seed=0, backend=None)`. See the
[API reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0.

**Put every quantity that you need into the model.** The function judges only the variables of the model.
Sums and differences that you calculate later from `draws` are not checked, and their uncertainty can be
wrong. The [simple example](#worked-practical-example) shows it.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `model` | $p(x, \zeta)$ | PyMC model with the data $x$ and the unknown numbers $\zeta$ | At least one unknown variable, all continuous | Required |
| `iterations` | $I$ | Steps of the search | Integer, at least 1000 | 20,000 |
| `draws` | Not applicable | Number of draws in the result; it does not change the approximation | Integer, at least 1 | 4000 |
| `seed` | Not applicable | Start of the random numbers | Integer, 0 or larger | 0 |
| `backend` | Not applicable | Implementation that performs the calculation | `"pymc"` | `None`: the same |
| `result.means` | Not applicable | Mean of each variable, by name | Units of the variable | Not applicable |
| `result.standard_deviations` | Not applicable | Standard deviation of each variable | Units of the variable | Not applicable |
| `result.draws` | $q$ | Draws from the approximation | Number of draws, then the shape of the variable | Not applicable |
| `result.lower_bounds` | $\text{ELBO}(q)$ | Noisy value of the bound in each step | Shape $(I,)$ | Not applicable |
| `result.correction` | Not applicable | How wrong a mean or a standard deviation seems to be, as a share of the standard deviation. Large errors can be larger than this | 0 is best | Not applicable |
| `result.pareto_shape` | $\hat k$ | How extreme the largest weights are | Below 0.7 is good | Not applicable |
| `result.relative_effective_size` | $r_\text{eff}$ | How equal the weights are | 0 to 1; 1 is best | Not applicable |

The means and standard deviations belong to the variables as you wrote them, also if the function works
with their logarithms.

## Mathematical formulation

Let $x$ be the data and $\zeta = (\zeta_1, \dots, \zeta_d)$ the unknown numbers. Numbers with limits are
first changed to numbers without limits, for example a positive one to its logarithm. The approximation
$q$ is a product of normal distributions {footcite:p}`blei-2017,kucukelbir-2017`:

$$
q(\zeta) = \prod_{i=1}^d N(\zeta_i; m_i, w_i^2) .
$$ (variational-family)

So there are $2 d$ numbers to find: a center $m_i$ and a width $w_i$ for each unknown number.

How close is $q$ to the posterior distribution $p(\zeta \mid x)$? The usual measure is the *Kullback–Leibler
divergence*, or KL:

$$
\text{KL}(q) = E_q \left[ \log \frac{q(\zeta)}{p(\zeta \mid x)} \right] .
$$ (variational-kl)

$E_q$ is the average over values from $q$. The KL is 0 if both distributions are equal, and positive
otherwise. We cannot calculate it, because it contains the unknown posterior density. But we can
calculate something that differs from it only by its sign and a constant:

$$
\text{ELBO}(q) = E_q[\log p(x, \zeta)] - E_q[\log q(\zeta)] .
$$ (variational-elbo)

It contains only $p(x, \zeta)$, the prior density times the probability of the data, and the model gives
this directly. The name means *evidence lower bound*.

The function searches for the $m_i$ and $w_i$ with the largest ELBO.

## Theory and mathematical reasoning

### Why the largest bound gives the closest distribution

The posterior density is $p(\zeta \mid x) = p(x, \zeta) / p(x)$, where $p(x)$ is the *evidence*: the
probability of the data under the model. Put this into {eq}`variational-kl`:

$$
\text{KL}(q) = E_q[\log q(\zeta)] - E_q[\log p(x, \zeta)] + \log p(x) .
$$

The first two terms are the ELBO with the opposite sign. So

$$
\log p(x) = \text{ELBO}(q) + \text{KL}(q) .
$$ (variational-identity)

The left side does not depend on $q$. If the ELBO grows, the KL must shrink by the same amount. And
because the KL is never negative, the ELBO is never above $\log p(x)$. This explains the name "lower
bound".

In the example of the lake, the data are one number with the distribution $N(10, 4^2 + 2^2)$ before the
measurement, so $\log p(x) = -2.5168$. The exact solution $N(11.6, 1.79^2)$ reaches this value. A worse
guess, for example "the thermometer is right", $N(12, 2^2)$, has the ELBO $-2.5552$. The difference 0.0384
is exactly its KL.

### How the function searches

The slope of the ELBO shows in which direction $m_i$ and $w_i$ should change. It is an average, and the
function estimates it from 10 random points in each step. So the slope is noisy. This is a problem for a
simple search: with large steps, it never comes to rest, and with small ones, it takes too long.

The function uses the optimizer *Adam* {footcite:p}`kingma-2015`. Adam divides each slope by its usual
size. So a change depends on the chosen step and not on the units of the variable. The step begins with
1, which is enough to travel far. After a quarter of the iterations, it falls steadily, until it is 0.001
after three quarters. At the end, the function averages the numbers over the last eighth of the
iterations. This removes most of the remaining noise.

Then it checks whether the search has arrived. At the best place, the slope of the ELBO is 0. The
function estimates the slope again, with 50,000 points. If it is above 0.25, measured in widths, it
raises `ConvergenceError`. The message says that the search has not settled. There are three typical
reasons, and the message names a remedy for each:

- The search was too short. Use more `iterations`.
- A variable has very large or very small units. Write the model so that the unknown numbers are about 1.
- The model is a regression, and its level and slopes are closely related. Subtract the mean from its
  predictors.

The unfinished result is in the attribute `result` of the error, so that you can look for the reason. If
the search breaks off because a number becomes infinite or `NaN`, there is another message and no result.
The remedy is usually the units.

### When the standard deviation is too small

The approximation treats the unknown numbers as independent. What happens if they are not?

For a normal posterior distribution, we can answer exactly. Let $\Lambda$ be the inverse of its
covariance matrix. The part of the ELBO that depends on the width $w_i$ is
$\log w_i - \tfrac{1}{2} \Lambda_{ii} w_i^2$. Its slope is 0 for

$$
w_i = \frac{1}{\sqrt{\Lambda_{ii}}} .
$$ (variational-width)

This is not the standard deviation of the variable. It is its standard deviation *if all others are
known*. For two variables with the correlation $\rho$, it is smaller by the factor $\sqrt{1 - \rho^2}$:

| Correlation $\rho$ | Share of the standard deviation that remains |
| --- | --- |
| 0.3 | 95% |
| 0.5 | 87% |
| 0.8 | 60% |
| 0.95 | 31% |

The means are exact in this case. So the result looks good, but is too sure. Blei and coauthors describe
this as a common effect of the method {footcite:p}`blei-2017`.

Why does the method not choose larger widths? The KL punishes values that are plausible for $q$ but not
for the posterior distribution. A wide $q$ would put many points beside the narrow ellipse of the real
distribution. To leave out a part of it costs much less.

### When the standard deviation is too large

"The method always underestimates the uncertainty" is a popular rule, and it is wrong. Take a positive
number with the exponential distribution: its mean and its standard deviation are both 1. The function
works with the logarithm, so its approximation for the number itself has the same form as a log-normal
distribution. The best one has the correct mean 1, but the standard deviation $\sqrt{e - 1} = 1.31$. It
is 31% too large. This happens with skewed distributions.

Sums and differences can also become too uncertain. If two numbers have a negative correlation, their
errors partly cancel in the sum. The approximation does not know this.

### How the function judges the result

There is a way to compare the approximation with the exact distribution without knowing the latter
completely. Each of the 50,000 points from $q$ gets the weight $p(x, \zeta) / q(\zeta)$. A point that $q$
visits too rarely gets a large weight. With a perfect approximation, all weights are equal. Three numbers
summarize them:

- **`correction`.** The function calculates the means and standard deviations again, now with the
  weights. This is the largest change, divided by the standard deviation. If it is 0.3, some mean or
  standard deviation is probably wrong by about 30% or more. Before this, the largest weights are
  smoothed, so that a few of them do not decide everything.
- **`pareto_shape`.** It describes how extreme the largest weights are. Above 0.7, even the corrected
  numbers are not reliable {footcite:p}`yao-2018`.
- **`relative_effective_size`.** It is 1 if all weights are equal, and close to 0 if a few points have
  almost all of the weight.

You get a `ConvergenceWarning` in three cases:

1. `correction` is above 0.15. The message names the variable. If the model is a regression, first subtract
   the mean from its predictors. Otherwise, use no-U-turn sampling.
2. `pareto_shape` is above 0.7 and `relative_effective_size` is below 0.99.
3. A derived value is infinite or `NaN` in some of the 50,000 internal draws, with which the function checks
   the result. The message names it. Check its formula: a typical reason is the logarithm of a number that
   can be negative. `correction` leaves out such values, so a small
   `correction` says nothing about them.

There is also a warning if the function cannot calculate the weights, for example because the density is 0
for a part of the approximation. Then `correction` is infinite.

**If the error is large, `correction` is too small.** The weights can only correct what the points from $q$ have seen. If
$q$ is much too narrow, almost no point lies in the outer part of the real distribution. For two normal
variables with the standard deviation 1, we found with three seeds:

| Correlation | Needed change of the standard deviation | `correction` |
| --- | --- | --- |
| 0.5 | 15% | 14–16% |
| 0.7 | 40% | 31–36% |
| 0.9 | 129% | 58–70% |

Therefore, the message says, for example, "may be wrong by about 69% or more of its standard deviation".
Read `correction` as an alarm, and not as the size of the error. Do not use it to repair the result.

The limit 0.7 is from Yao and coauthors. The limits 0.15 and 0.99
are our own, from tests with known distributions. The last one is necessary because the shape has no
meaning if all weights are almost equal.

(variational-misses)=
### Three errors, often without a warning

**No warning does not prove that the uncertainty is right.** We know three cases. Here are the standard
deviations:

| Case | Exact | Approximation | `correction` |
| --- | --- | --- | --- |
| Heavy tails: t-distribution, 3 degrees of freedom | 1.73 | 1.25 to 1.27 | 0.09 to 0.11 |
| Two peaks at −5 and 5 with the width 1 | 5.10 | 0.99 to 1.01 | below 0.01 |
| Sum of 20 variables, correlation 0.1, from `draws` | 7.6 | 4.3 to 4.5 | 0.04 to 0.08 |

1. **Heavy tails.** The weights would show the problem only with points far away, and $q$ almost never
   goes there.
2. **A missed peak.** The approximation fits one peak perfectly. It has no point in the other one, so it
   cannot know about it.
3. **Sums from `draws`.** Each of the 20 standard deviations is only about 3% too small. This is
   usually no reason for a warning: only two of ten runs with different seeds gave one. But in the sum, all
   small errors point in the same direction.

There is a remedy for the third case. Add the sum to the model:

```py
pm.Deterministic("total", pm.math.sum(x))
```

Then the function judges it as well: `correction` rises from about 0.05 to 0.72, and you get the warning. This
does not repair the number, which stays 4.3. It only tells you that you need [no-U-turn
sampling](no_u_turn_sampling.md).

## Properties, computational characteristics, and limitations

- **Time.** The calculation takes $O((10 I + S) \, g)$ for $I$ iterations, $S = 50{,}000$ points for the
  checks, and the time $g$ for one slope of the density. This is not always less than for no-U-turn
  sampling, see [below](#variational-time).
- **One peak only.** A normal distribution has one peak. Which one the search finds can depend on the
  seed.
- **The form of the model matters.** The same model in other variables gives another approximation,
  because "independent" and "normal" then mean something else.
- **Only continuous variables.** A model with an unknown whole number raises `ValueError`.
- **No random parts of the data.** Other programs often use this method with `pm.Minibatch`, which takes
  a few random rows of the data in each step. This function raises `ValueError` for it, because its checks
  need the same density each time. Use all data.
- **Other models that cannot work** also raise `ValueError`, for example a lone `pm.Flat` or data that are
  impossible at the start. The [table for no-U-turn sampling](no_u_turn_sampling.md#nuts-refused) is valid
  here too. This function does not move the start at random. If the density is 0 exactly at the start,
  choose another start with the argument `initval` of a variable.
- **Same seed, same result** on the same computer with the same versions of the packages.
- **`lower_bounds` is for a plot, not for choosing a model.** A model with a larger bound can be worse,
  because the distance between the bound and the evidence is unknown. See [Bayesian model
  averaging](bayesian_model_averaging.md) for the use of the evidence.

(variational-time)=
### Is it faster than no-U-turn sampling?

Often not. We measured regressions with simulated data, 20,000 iterations here and 4 chains of 1000 draws
there. The times include the compilation of the model. They are from two runs on one processor core, and
another computer gives other numbers. The correlation is the one between the predictors. The last column
compares the widths of this method with those of the sampling. For example, 33% means that they are only a
third as large:

| Rows, predictors | Correlation | This method | Sampling | Widths |
| --- | --- | --- | --- | --- |
| 200, 5 | 0 | 6–8 s | 4 s | Right |
| 1000, 20 | 0 | 9–20 s | 3–5 s | Right |
| 1000, 20 | 0.9 | 9–10 s | 11–13 s | 33%, with a warning |
| 2000, 10 | 0.99 | 10–11 s | 45–49 s | 10%, with a warning |

The reason is simple. The search always takes the same number of steps, also for an easy model. No-U-turn
sampling needs short paths for an easy model, and long ones if the unknown numbers are closely related.
So this method was clearly faster only in the case in which its widths were unusable.

### Frequent mistakes

1. **Using the standard deviations for a decision.** Check them with no-U-turn sampling first.
2. **Calculating sums, differences, or predictions from `draws` without a check.** Put them into the
   model.
3. **Forgetting to subtract the mean in a regression.** The level and the slope of a line are then
   closely related, and both standard deviations become much too small. The advanced example shows it.
4. **Using large or tiny units.** Write the model so that the unknown numbers are roughly of the order of
   1: kilometers and not millimeters, thousands and not single units.
5. **Confusing a mean with a single measurement.** `pm.Deterministic("use", level + slope * 3)` is the
   expected value. A single new measurement also has noise. It needs a new random variable, for example
   `pm.Normal("new", level + slope * 3, noise)`.
6. **Increasing `iterations` after a warning about the correction.** The search has already found the
   best approximation of this form. More steps help only after a `ConvergenceError`.
7. **Forgetting `observed`.** Without this argument, the model has no data. The result is then only what
   you assumed before the measurement, often without a warning.

## When, where, and why to use the method

Use it if

- no-U-turn sampling takes too long for your model,
- you have measured that this method is really faster there,
- a rough answer is useful, and you need mostly the means.

Do not use it if the uncertainty decides, for example for risks, safety limits, or intervals in a report.

Alternatives:

- [No-U-turn sampling](no_u_turn_sampling.md) has none of the systematic errors above, except for the
  missed peak. Use it whenever you can wait.
- For estimates with standard errors from several groups, the [hierarchical normal
  model](hierarchical_normal_model.md) is better. In such models, the spread between groups is exactly
  the kind of number for which this approximation is bad.
- For a single unknown number, a fine grid is exact.

**How to check the result.** Look at the three numbers first. Then run no-U-turn sampling once for a
smaller version of the same problem, for example with a part of the data. If the standard deviations
agree there, you can trust them more for the large problem.

## Illustrations of the theory

The [script for the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/bayesian_methods.py)
calculates all of them, also those of the examples below.

```{figure} assets/gaussian_variational_inference_misfit.svg
:alt: Left, an exponential density and its approximation, which is 0 at 0, has a peak at about 0.3, and a longer tail. Right, a density with two peaks at minus 5 and 5. The approximation covers only the right one and is twice as high.

Two distributions for which a normal approximation is wrong (gray: exact, blue: approximation). Left: an
exponential distribution. The mean is right, but the standard deviation is 31% too large. Right: two
peaks. The approximation has found one of them, and nothing tells it about the other.
```

```{figure} assets/gaussian_variational_inference_bound.svg
:alt: The lower bound over 20,000 iterations for the example of the lake. It rises quickly, is very noisy in the first quarter, and then becomes a flat line at minus 2.52. A dashed line marks the logarithm of the evidence at the same height.

The ELBO during the search, for the example of the lake. While the step is 1, the values jump. When the
step becomes smaller, they come to rest at $\log p(x)$, because the approximation is exact here. If the
curve of your model still rises at the end, use more iterations.
```

## Worked practical example

### Problem statement

Two parcels are weighed. A bad scale shows 11 kg for the first and 14 kg for the second, each with an
error of 2 kg. Then both are put on a better scale together. It shows 20.5 kg, with an error of 1 kg. How
heavy are the parcels, and how well do we know it?

The example is small enough for an exact solution. It shows what the method does with two related
numbers.

### Mathematical setup

The unknown numbers are the weights $\zeta_1$ and $\zeta_2$. Before the measurements, all values are
equally plausible. The posterior density is then

$$
\log p(\zeta \mid x) = -\frac{(\zeta_1 - 11)^2}{2 \cdot 4} - \frac{(\zeta_2 - 14)^2}{2 \cdot 4} - \frac{(\zeta_1 + \zeta_2 - 20.5)^2}{2 \cdot 1} + \text{constant} .
$$

This is a normal distribution in two dimensions. The two weights are related: if the first parcel is
heavier, the second must be lighter, because the sum is well known.

### Step-by-step mathematical solution

**The means.** The single measurements have the sum 25, but the common one says 20.5. So they are 4.5 kg
too high together. For reasons of symmetry, both parcels lose the same amount $\delta$. The best $\delta$
makes the sum of the squares $2 \delta^2 / 4 + (4.5 - 2 \delta)^2$ as small as possible. This gives
$\delta = 2$, and the weights are 9 and 12 kg.

**The exact uncertainty.** The matrix of the second derivatives is

$$
\Lambda = \begin{pmatrix} \tfrac{1}{4} + 1 & 1 \\ 1 & \tfrac{1}{4} + 1 \end{pmatrix}, \qquad \Lambda^{-1} = \frac{1}{0.5625} \begin{pmatrix} 1.25 & -1 \\ -1 & 1.25 \end{pmatrix} = \begin{pmatrix} 2.222 & -1.778 \\ -1.778 & 2.222 \end{pmatrix} .
$$

$\Lambda^{-1}$ contains the variances and covariances. Each weight has the standard deviation
$\sqrt{2.222} = 1.49$ kg. The correlation is $-1.778 / 2.222 = -0.8$.

**The approximation.** From {eq}`variational-width`, both widths are $1 / \sqrt{1.25} = 0.89$ kg. This is
only 60% of the exact value.

**Sum and difference.** In the exact solution, the covariance enters with the sign plus for the sum and
minus for the difference. In the approximation, it is 0:

| Quantity | Mean | Exact standard deviation | Approximation |
| --- | --- | --- | --- |
| Each parcel | 9 and 12 | $\sqrt{2.222} = 1.49$ | $\sqrt{0.8} = 0.89$ |
| Sum | 21 | $\sqrt{2 \cdot 2.222 - 2 \cdot 1.778} = 0.94$ | $\sqrt{0.8 + 0.8} = 1.26$ |
| Difference | 3 | $\sqrt{2 \cdot 2.222 + 2 \cdot 1.778} = 2.83$ | $\sqrt{0.8 + 0.8} = 1.26$ |

The means are right. The uncertainty of each parcel and of the difference is too small, and that of the
sum is too large.

### Reproduction with Python and Axilentra

```python
import pymc as pm

from axilentra.probability import gaussian_variational_inference

with pm.Model() as model:
    first = pm.Flat("first")
    second = pm.Flat("second")
    pm.Normal("alone", pm.math.stack([first, second]), 2, observed=[11, 14])
    pm.Normal("together", first + second, 1, observed=20.5)

result = gaussian_variational_inference(model)  # Gives a ConvergenceWarning.
for name in ("first", "second"):
    print(f"{name}: {result.means[name]:.1f} ({result.standard_deviations[name]:.2f})")
total = result.draws["first"] + result.draws["second"]
difference = result.draws["second"] - result.draws["first"]
print(f"sum: {total.mean():.1f} ({total.std():.2f})")
print(f"difference: {difference.mean():.1f} ({difference.std():.2f})")
print("correction above 0.15:", result.correction > 0.15)

# Compare with the solution above.
assert abs(result.means["first"] - 9) < 0.1
assert abs(result.standard_deviations["first"] - 0.894) < 0.05
```

```text
first: 9.0 (0.89)
second: 12.0 (0.88)
sum: 21.0 (1.27)
difference: 3.0 (1.24)
correction above 0.15: True
```

### Results and example visualizations

```{figure} assets/gaussian_variational_inference_simple.svg
:alt: The weight of the second parcel over that of the first. Two long narrow ellipses, tilted from the upper left to the lower right, show the exact distribution. Two smaller circles in their center show the approximation. Lines mark the three measurements.

The data of this example are the three measurements (dashed lines: each parcel alone, dotted line: both
together). The ellipses contain 50% and 95% of the exact distribution. The circles are the same for the
approximation. They have the right center, but miss the long ends.
```

The output agrees with the calculation. The function also gives a warning: `correction` is about 0.55.
The exact error is $1.49 / 0.89 - 1 = 0.67$, so the correction finds the problem, but not its full size.
Treat it as an alarm and not as a repair.

If you need the weight of one parcel, the approximation is too sure. If you need the sum, it is not sure
enough. This simple problem does not need an approximation at all. In a large model, you would not know
the exact numbers, and only the warning would tell you.

## Advanced example: how much gas on a cold day?

### Problem statement

A building is heated with gas. For 40 days, we know the outside temperature and the gas use in cubic
meters. The company wants to know how much gas the building needs on average on a day with 0 °C, and how
sure this number is. It also wants to know how much each degree saves.

The data are simulated, so we know the truth: 30 m³ at 0 °C, and 1.5 m³ less for each degree. Single days
vary by 2 m³.

This example is harder than the first one. There are 40 measurements and three unknown numbers. And there
are two ways to write the same model. Both look right, but the approximation works only for one of them.

### Mathematical setup

The gas use $u_i$ on a day with the temperature $t_i$ is a line with noise:

$$
u_i \sim N\bigl( \alpha + \beta \, (t_i - c), \; \sigma^2 \bigr) .
$$

The unknown numbers are the level $\alpha$, the slope $\beta$, and the noise $\sigma$. The number $c$ is
our choice:

- With $c = 0$, $\alpha$ is the gas use at 0 °C. This is what we want to know, so it looks like the
  natural choice.
- With $c = \bar t$, the mean temperature, $\alpha$ is the gas use on an average day. The value at 0 °C
  is then $\alpha - \beta \, \bar t$.

The line is the same in both cases.

### Step-by-step mathematical solution

For a known $\sigma$ and almost flat prior distributions, the posterior distribution of $\alpha$ and
$\beta$ is normal, and

$$
\Lambda = \frac{1}{\sigma^2} \begin{pmatrix} n & \sum (t_i - c) \\ \sum (t_i - c) & \sum (t_i - c)^2 \end{pmatrix} .
$$

With $c = \bar t$, the sum beside the diagonal is 0. The two numbers are independent, which is exactly
what the method assumes. So it will be right.

With $c = 0$, it is not 0. The data have $n = 40$, $\bar t = 7.32$, and $\sum (t_i - \bar t)^2 = 859.1$.
So $\sum t_i = 292.6$ and $\sum t_i^2 = 2999.4$, and the correlation of $\alpha$ and $\beta$ is

$$
\rho = -\frac{292.6}{\sqrt{40 \cdot 2999.4}} = -0.84 .
$$

The approximation keeps only the share $\sqrt{1 - \rho^2} = 0.54$ of both standard deviations. In words:
if the line is higher at 0 °C, it must be steeper to fit the data. The approximation does not know this.

### Reproduction with Python and Axilentra

```python
import numpy as np
import pymc as pm

from axilentra.probability import gaussian_variational_inference, no_u_turn_sampling

generator = np.random.default_rng(5)
temperature = generator.uniform(0, 15, 40).round(1)
gas = (30 - 1.5 * temperature + generator.normal(0, 2, 40)).round(1)


def build_model(center):
    """Describe the same line, with its level at the temperature center."""
    with pm.Model() as model:
        level = pm.Normal("level", 0, 100)
        slope = pm.Normal("slope", 0, 10)
        noise = pm.HalfNormal("noise", 10)
        pm.Deterministic("cold", level + slope * (0 - center))
        pm.Normal("gas", level + slope * (temperature - center), noise, observed=gas)
    return model


middle = temperature.mean()
natural = gaussian_variational_inference(build_model(0))  # Gives a ConvergenceWarning.
centered = gaussian_variational_inference(build_model(middle))
sample = no_u_turn_sampling(build_model(middle), 1000)
exact = {name: (values.mean(), values.std()) for name, values in sample.draws.items()}

for name in ("cold", "slope", "noise"):
    print(name)
    for form, result in (("natural ", natural), ("centered", centered)):
        mean, deviation = result.means[name], result.standard_deviations[name]
        print(f"  {form}: {mean:.2f} ({deviation:.2f})")
    print(f"  sampling: {exact[name][0]:.2f} ({exact[name][1]:.2f})")
print("warning for natural:", natural.correction > 0.15)
print("warning for centered:", centered.correction > 0.15)

# One single day with 0 °C: the noise comes on top of the uncertain mean.
cold = centered.draws["cold"]
day = cold + centered.draws["noise"] * generator.normal(size=len(cold))
for name, values in (("average", cold), ("single", day)):
    low, high = np.quantile(values, [0.025, 0.975])
    print(f"{name} cold day: {low:.1f} to {high:.1f}")
```

```text
cold
  natural : 29.78 (0.31)
  centered: 29.78 (0.58)
  sampling: 29.79 (0.59)
slope
  natural : -1.47 (0.04)
  centered: -1.47 (0.07)
  sampling: -1.47 (0.07)
noise
  natural : 2.01 (0.23)
  centered: 2.01 (0.23)
  sampling: 2.01 (0.24)
warning for natural: True
warning for centered: False
average cold day: 28.6 to 30.9
single cold day: 25.8 to 34.0
```

### Results and example visualizations

#### The data

```{figure} assets/gaussian_variational_inference_gas_data.svg
:alt: Forty points that fall from about 30 cubic meters at 0 degrees to about 8 at 15 degrees, with a straight line through them.

The gas use on 40 simulated days, and the line of the centered model. The open circle marks the value
that the company needs.
```

#### How sure is the line?

```{figure} assets/gaussian_variational_inference_gas_result.svg
:alt: Standard deviation of the line over the temperature. The curve of no-U-turn sampling is a valley with its lowest point at 7.3 degrees and about 0.6 at 0 degrees. The curve of the centered model lies on it. The curve of the natural model starts at 0.3 at 0 degrees and only rises.

The uncertainty of the average gas use at each temperature. The reference (gray) is lowest at the mean
temperature, where most is known. The centered approximation (blue) agrees. The natural one (orange) is
too sure on cold days and too unsure in the middle.
```

All three calculations agree about the means: 29.8 m³ at 0 °C, and 1.47 m³ less for each degree. But with
the natural form, the standard deviation at 0 °C is 0.31 instead of 0.59, and that of the slope is also
only half as large as it should be. The function warns. With the centered form, there is no warning, and
the standard deviations agree with the sampling.

So after a warning, first ask whether the model can be written in another way. In a regression, subtract
the mean from each explaining variable. If this does not help, use no-U-turn sampling.

The last two lines answer a question that is easily confused with the first. The *average* gas use at 0
°C is between about 28.6 and 30.9. On a *single* day, it is between about 25.8 and 34.0. To order gas for
tomorrow, the company needs the second interval.

**Before you use this with your own data,** check four things:

1. Is there a warning? Then the standard deviations are probably wrong, even if the means look good.
2. Are the explaining variables centered, and are all numbers of the order of 1?
3. Is every quantity that you report in the model, and not only in your own code after it? In the last
   step above, we broke this rule. It is acceptable there, because the noise of a single day is much
   larger than every other uncertainty.
4. Have you compared the result once with no-U-turn sampling?

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Learning from few data](../../tutorials/tutorial-21-learning-from-few-data.md): the approximation
  compared with
  exact numbers, at the end of the advanced notebook.

## References and Further Reading

The approximation itself is calculated with [PyMC](https://www.pymc.io).

```{footbibliography}
```
