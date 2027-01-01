# No-U-turn sampling

## Overview

You have a model with unknown numbers and some data. Which values of the unknown numbers are plausible
now? The answer is the *posterior distribution*: it gives every possible value a plausibility, after the
data are known. For small models, a formula describes it. For most models, no formula exists.

No-U-turn sampling answers the question with *draws*. It returns thousands of values, and plausible
values occur among them more often. With draws, every question becomes counting: the average is the
average of the draws, and the probability that a number is above 5 is the share of the draws above 5.

To find the draws, the method treats the distribution as a landscape. Plausible values lie in the
valleys. A ball rolls through this landscape without friction. Each time, it gets a push in a random
direction, rolls until it would turn back, and one point of its path becomes the next draw. This explains
the name: no U-turn.

The input is a model written with [PyMC](https://www.pymc.io). The result contains the draws and three
checks that say whether you can use them. You need to know what a [probability
density](../statistics/kernel_density.md) is. Everything else is explained here. If the topic is new to you,
read the guide [Bayesian sampling, step by step](../guides/bayesian_sampling.md) first. It has exercises
with solutions.

Methods in which each draw starts from the previous one are called *Markov chain Monte Carlo*, or MCMC.
No-U-turn sampling, or NUTS, is the member of this family that Axilentra offers. The method identifier is
`probability.no_u_turn_sampling`, and the source catalog entry is
[C0380](../../IMPLEMENTATION_PROGRESS.md#c0380), "MCMC". It also covers the entry
[C0048](../../IMPLEMENTATION_PROGRESS.md#c0048), "Bayesian Inference (sampling)".

## Axilentra usage

The function needs PyMC, which the `pymc` extra installs. This extra does not work with NumPy 2.6 yet, see the
[installation guide](../../guide/installation.md#requirements).

```bash
python -m pip install "axilentra[pymc]"
```

Seven of ten seeds have grown. What do we know about the share of all such seeds that grow? Before the
experiment, every share from 0 to 1 was equally plausible.

```python
import pymc as pm

from axilentra.probability import no_u_turn_sampling

with pm.Model() as model:
    share = pm.Uniform("share", 0, 1)
    pm.Binomial("grown", 10, share, observed=7)

sample = no_u_turn_sampling(model, 1000)
share = sample.draws["share"]
print("shape:", share.shape)
print(f"mean {share.mean():.2f}, standard deviation {share.std():.2f}")
print(f"chance that more than half grow: {(share > 0.5).mean():.2f}")
```

```text
shape: (4, 1000)
mean 0.67, standard deviation 0.13
chance that more than half grow: 0.89
```

The exact values are 0.667, 0.131, and 0.887. The last line shows why draws are useful: we only count.

The full signature is
`no_u_turn_sampling(model, draws, *, warmup=1000, chains=4, target_accept=0.9, seed=0, backend=None)`.
See the [API reference](../../api/probability.md) for accepted types and errors. The function is
available from version 0.5.0.

**The model describes everything.** A variable without `observed` is unknown, and its distribution says
what you believe before the data. This is the *prior distribution*. A variable with `observed` holds the
data.

**Ask for derived values in the model or later.** `pm.Deterministic("name", ...)` adds a value that the
model calculates, and the function also checks it. If it is infinite or `NaN` in some draws, you get a
warning with its name. You can also calculate the value from the draws afterwards. Keep the draws of all
variables in the same order, because numbers in the same place belong together.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `model` | $\pi(q)$ | PyMC model. It defines the posterior density of the unknown numbers $q$ | At least one unknown variable, all continuous | Required |
| `draws` | $n$ | Draws of each chain | Integer, at least 100 | Required |
| `warmup` | $w$ | Steps at the start that only adapt the sampler; they are not returned | Integer, at least 1 | 1000 |
| `chains` | $c$ | Independent runs | Integer, at least 2 | 4 |
| `target_accept` | Not applicable | How accurate a path should be; larger means smaller steps | Between 0 and 1 | 0.9 |
| `seed` | Not applicable | Start of the random numbers | Integer, 0 or larger | 0 |
| `backend` | Not applicable | Implementation that performs the calculation | `"pymc"` | `None`: the same |
| `result.draws` | $q^{(1)}, q^{(2)}, \dots$ | Draws of each variable, by name | Shape $(c, n)$, then the shape of the variable | Not applicable |
| `result.divergences` | Not applicable | Steps whose calculation failed | Booleans, $(c, n)$ | Not applicable |
| `result.convergence_ratios` | $\hat R$ | Do the chains agree? | 1 is best | Not applicable |
| `result.effective_sizes` | $n_\text{eff}$ | Number of independent draws that would be equally accurate | Larger is better | Not applicable |
| `result.standard_errors` | Not applicable | Error of the mean that comes from the limited number of draws | Units of the variable | Not applicable |

The last three are dictionaries like `draws`, with one number for each element of a variable.

## Mathematical formulation

Let $q$ be the list of all unknown numbers. Numbers with limits are first changed to numbers without
limits, for example a positive one to its logarithm. Let $\pi(q)$ be the posterior density. It is enough
to know it up to a constant factor: the prior density times the probability of the data.

The height of the landscape at $q$ is $-\log \pi(q)$. It is low where the values are plausible. The ball
also has a *momentum* $p$: the direction and the strength of its motion. Together, they give the energy
{footcite:p}`betancourt-2017`:

$$
H(q, p) = -\log \pi(q) + \tfrac{1}{2} p^T M^{-1} p .
$$ (nuts-energy)

The second part is the energy of the motion. The matrix $M$ plays the role of a mass. It gives each
variable its own scale.

The computer cannot follow the smooth path of the ball. It makes small steps of size $\varepsilon$,
called *leapfrog* steps:

$$
\begin{aligned}
p' &= p + \tfrac{\varepsilon}{2} \nabla \log \pi(q), \\
q_\text{new} &= q + \varepsilon M^{-1} p', \\
p_\text{new} &= p' + \tfrac{\varepsilon}{2} \nabla \log \pi(q_\text{new}) .
\end{aligned}
$$ (nuts-leapfrog)

The *gradient* $\nabla \log \pi$ points to where the density grows fastest. So the slope changes the
momentum, and the momentum moves the ball.

For each draw, the method does the following:

1. Give the ball a new random momentum from a normal distribution with the variance $M$.
2. Follow the path forwards and backwards in time, with 1, 2, 4, 8, … new steps.
3. Stop if the path starts to turn back, if a step fails, or after 1023 steps.
4. Use one point of the path as the draw.

How is this point chosen? Each point with the energy $H$ has the weight $e^{-H}$, so plausible points
count more. The choice is made in parts, while the path grows:

- Inside the steps that were just added, the chance of a point is proportional to its weight.
- The chosen point then replaces the previous choice with the chance
  $\min(1, W_\text{new} / W_\text{old})$. Here, $W_\text{new}$ is the sum of the weights of the new
  steps, and $W_\text{old}$ the sum for the path before them.
- If the path turns back inside the new steps, or if one of them fails, none of them is used.

Betancourt calls this *biased progressive sampling* {footcite:p}`betancourt-2017` (p. 59). It prefers new
steps, which are usually farther from the start. So the draws depend less on each other, and the
distribution stays correct.

With $S$, the sum of the momenta of all points of the path, the path turns back if

$$
S^T M^{-1} p_\text{first} \leq 0 \quad \text{or} \quad S^T M^{-1} p_\text{last} \leq 0 .
$$ (nuts-turn)

In words: $S$ points from the beginning of the path to its end, and one of the two ends no longer moves
in this direction.

**This is not exactly the algorithm of the original publication.** Axilentra uses the sampler of PyMC.
Hoffman and Gelman {footcite:p}`hoffman-2014` describe a slightly different one:

- Their algorithm 6 first draws a random limit for the energy, and then chooses among the points below
  this limit. PyMC has no such limit and uses the weights $e^{-H}$ instead.
- Their condition (4) compares the direction of the ends with the line between them. PyMC uses
  {eq}`nuts-turn`, and checks it also where two parts of the path meet.
- They keep $M$ the same for all variables, while PyMC learns a scale for each variable during the
  warmup.

Betancourt describes the first two changes in appendix A.5 and A.4.2. Both versions draw from the same
distribution.

## Theory and mathematical reasoning

### One step by hand

Take one unknown number with a standard normal posterior distribution. Then $-\log \pi(q) = q^2 / 2$ plus
a constant, the gradient is $-q$, and $M = 1$. The ball starts at $q = 1$ with the momentum $p = 0.5$.
The step is $\varepsilon = 0.5$:

$$
\begin{aligned}
p' &= 0.5 - 0.25 \cdot 1 = 0.25, \\
q_\text{new} &= 1 + 0.5 \cdot 0.25 = 1.125, \\
p_\text{new} &= 0.25 - 0.25 \cdot 1.125 = -0.03125 .
\end{aligned}
$$

The ball has moved uphill, away from the most plausible value 0, and has lost almost all of its momentum.
Now it will roll back. The energy was $(1^2 + 0.5^2)/2 = 0.625$ and is $(1.125^2 + 0.03125^2)/2 = 0.633$
now. Without the error of the finite step, it would be the same.

This is important. If the energy stays the same, every point of the path is as good as the start, so the
ball may go far and still find plausible values. A method that only tries small random moves would need
many more draws to cross the distribution.

### When a step diverges

The error of the energy depends on the step. Here is the same start with other steps:

| Step $\varepsilon$ | Largest error of the energy in the first 10 steps |
| --- | --- |
| 0.5 | 0.03 |
| 1.0 | 0.13 |
| 1.9 | 1.1 |
| 2.1 | 12,857 |

Below 2, the error stays small, no matter how long the path is. Above 2, every step makes it larger, and
the ball flies away. The limit is 2 because the width of this distribution is 1. In general, the step has
to be smaller than about twice the width of the *narrowest* part of the distribution.

A draw is called *divergent* if the energy grows by more than 1000 on its path. Hoffman and Gelman
suggest this number (p. 1601). An accurate calculation never comes near it.

A divergent draw is not just one bad number. It shows that the ball has reached a place that is too
narrow for its step. It could not go there, so the draws from there are missing
{footcite:p}`betancourt-2017`. This is why the function warns after a single one.

### How the step is chosen

During the warmup, the sampler tries different steps. It aims at `target_accept`: on average, a point of
the path should have the factor $e^{-(\text{rise of the energy})}$ close to this number. With 0.9, the
steps are small enough for most models. A larger number makes them smaller, so the calculation takes
longer and narrow places become easier to reach. At the same time, the sampler learns the width of each
variable and puts it into $M$.

### The three checks

**Do the chains agree?** Each chain is a run of its own with another start. If all describe the same
distribution, they must look alike. $\hat R$, read "R-hat", compares two variances. $W$ is the average
variance within the chains. $B$ is $n$ times the variance of the averages of the chains. Then
{footcite:p}`vehtari-2021`

$$
\hat R = \sqrt{\frac{\frac{n - 1}{n} W + \frac{1}{n} B}{W}} .
$$ (nuts-rhat)

If all chains have the same average, $B$ is small and $\hat R$ is about 1. If they are in different
places, it is larger. The function uses the improved version of Vehtari and his coauthors. It splits each
chain into two halves, so that a slow drift is also found, and uses ranks instead of values, so that a
few huge values do no harm. Above 1.01, you get a warning.

**How many draws are they worth?** Each draw starts from the previous one, so neighbors can be similar.
Ten thousand similar draws contain less information than ten thousand independent ones. The *effective
sample size* gives the number of independent draws that would be equally accurate:

$$
n_\text{eff} = \frac{c \, n}{1 + 2 (\rho_1 + \rho_2 + \dots)} ,
$$ (nuts-ess)

where $\rho_t$ is the correlation between draws that are $t$ steps apart. The function takes the smaller
one of two numbers: one for the center of the distribution, and one for its two ends. Below 400, you get
a warning. This is also the limit that Vehtari and his coauthors recommend, because $\hat R$ itself is
not reliable with less.

The error of a mean is the standard deviation divided by $\sqrt{n_\text{eff}}$. With 400, it is 5% of the
standard deviation. For one more correct digit, you need 100 times more draws.

**Did a path fail?** These are the divergent draws above.

If any $\hat R$ is above 1.1, also that of a derived value, or if a draw of an unknown variable is not a
finite number, the function raises `ConvergenceError`. The draws are in the attribute `result` of the error, so that you can look for
the reason. Do not draw conclusions from them.

For a derived value, an infinite or missing number (`NaN`) gives only a warning, because the draws of the
unknown variables can still be good. The warning contains the name of the value and the number of such
draws. The mean, $\hat R$, and the effective size of this value are then not usable. Values that are
calculated from it can be wrong too, even if they are finite: a comparison with `NaN` is always false.

### What the checks cannot see

All three checks look at places that the chains have visited. They cannot know about a place where no
chain has ever been.

Take a distribution with two separate peaks: half of the probability is around −5 and half around 5, each
with the standard deviation 1. Between them is a wall that the ball almost never crosses. Each chain
stays where it starts. We repeated the calculation with 20 seeds:

| Chains found | Runs | Mean (exact: 0) | Message |
| --- | --- | --- | --- |
| Different peaks | 17 of 20 | From −5 to 5 | `ConvergenceError` |
| The same peak | 3 of 20 | −5 | **None** |

In the three bad runs, $\hat R$, the effective size, and the divergences all look perfect, but half of
the distribution is missing. Geyer calls this *pseudo-convergence* {footcite:p}`geyer-2011`. More draws
do not help. More chains do: each one is another chance to find the other peak. With four chains and two
equal peaks, all start in the same one with the chance $2 \cdot (1/2)^4 = 1/8$, and with eight chains
with the chance $1/128$. If one peak is small or hard to reach, even many chains can miss it. So ask
yourself whether your model *can* have two answers. Typical examples are mixtures of groups, and models
in which two unknown numbers can exchange their roles.

(nuts-rewrite)=
### If smaller steps do not help, write the model differently

Many models have groups: schools, patients, or machines. Each group has its own effect, and the effects
vary around a common mean with an unknown spread. The direct way to write this is:

```py
effects = pm.Normal("effects", mean, spread, shape=8)
```

If the spread is large, the effects may lie anywhere. If it is almost 0, all effects must be almost equal
to the mean. The distribution looks like a funnel: wide at one end and extremely narrow at the other. No
single step fits both ends.

The same model can be written in units of the spread:

```py
units = pm.Normal("units", 0, 1, shape=8)
effects = pm.Deterministic("effects", mean + spread * units)
```

The effects have the same distribution as before. But now the sampler moves through `units`, whose width
is always 1. The funnel is gone. The first form is called *centered* and the second *non-centered*
{footcite:p}`papaspiliopoulos-2007`.

We compared both with the data of eight schools {footcite:p}`gelman-2013`, for 10 seeds, with 4 chains of
1000 draws. The mean has a normal prior distribution with the standard deviation 20, and the spread a
half-Cauchy one with the scale 10. The effective size is the one of the spread. The last column is the
share of draws with a spread below 1, and the exact probability is 0.143:

| Form | `target_accept` | Divergent draws | Effective size | Spread below 1 |
| --- | --- | --- | --- | --- |
| Centered | 0.9 | 21–361 | 10–345 | 0.02–0.17 |
| Centered | 0.99 | 5–562 | 7–236 | 0.06–0.30 |
| Non-centered | 0.9 | 0–3 | 1374–2240 | 0.13–0.16 |

In the centered form, most runs miss the narrow end: they find a small spread much less often than they
should. With smaller steps, they reach it more often, but the draws are still worth very little. In
total, 3 of these 20 runs ended with a `ConvergenceError`, and the other 17 with a warning. The
non-centered form repairs the problem. Two of its 10 runs warned, because of 2 or 3 divergent draws. Then
`target_accept=0.99` is the right answer.

The non-centered form is not always better. If each group has a lot of data, the data fix its effect, and
then the centered form is the good one. If smaller steps do not remove the divergent draws, Betancourt
recommends changing the model itself, for example with stronger prior distributions or another form. He
names the change between these two forms as a common example {footcite:p}`betancourt-2017` (p. 45). For
groups with known standard errors, you do not have to do this yourself: the [hierarchical normal
model](hierarchical_normal_model.md) uses a form without this problem.

## Properties, computational characteristics, and limitations

- **Exact in the limit.** With more and more draws, the results approach the posterior distribution of *your
  model*. They say nothing about whether the model itself is right.
- **Time.** The calculation takes $O(c \, (w + n) \, L \, g)$ for paths of $L$ steps, at most 1023, and
  the time $g$ for one gradient. PyMC first compiles the model, which usually takes a few seconds.
- **Memory.** The calculation needs $O(c \, (w + n))$ for each number in the model, also for derived ones.
  The draws of the warmup are not in the result, but they are kept until the end of the calculation.
- **One processor core.** The chains run one after the other. The same seed gives the same draws on the
  same computer with the same versions of the packages. Elsewhere, they can differ slightly.
- **Only continuous variables.** The ball needs a slope. A model with an unknown whole number raises
  `ValueError`. Often, you can sum over its values instead, as `pm.NormalMixture` does.

(nuts-refused)=
### Models that the function refuses

The function checks the model at the beginning. These problems raise a `ValueError` that names the
reason:

| Problem | Example | What to do |
| --- | --- | --- |
| A variable without influence | `pm.Flat` without data | Add a prior distribution or data |
| The density itself is random | `pm.Minibatch` | Use all data |
| No unknown number | All variables have size 0 | Check the shapes |
| Shapes do not fit | 3 effects, 4 measurements | Check the shapes |
| The start is impossible | 12 successes in 10 trials | Check the data, or choose another start with the argument `initval` of a variable |

For an impossible start, the message names the variable. The sampler moves the start at random and tries
it several times, so a model that is impossible only at a single point is not refused. Without these checks, the sampler could return
numbers that look normal but mean nothing. A variable without any influence on the density, for example,
has no distribution that could be sampled.

### Frequent mistakes

1. **Ignoring a warning because the numbers look reasonable.** In the 10 runs above with the centered form
   and `target_accept=0.9`, the common mean was between 7.3 and 7.7. This is close to the exact 7.45. But
   in most of these runs, small spreads were almost missing.
2. **Trusting the result because there is no warning.** See the two peaks above.
3. **Using huge or tiny units.** Write the model so that the unknown numbers are roughly between 0.01 and 100.
   In our test, a single normal variable with the standard deviation $10^{150}$ had not finished after
   one minute.
4. **Reading a mean that does not exist.** Some distributions have such heavy tails that they have no
   mean. An example is the Cauchy distribution. In eight runs, the mean was anywhere between −3.4 and 1.9,
   and three of these runs gave no warning. The median is reliable. Use it and other quantiles.
5. **Too many digits.** Look at `standard_errors`. If it is 0.05, the second decimal place of the mean is
   chance.
6. **Comparing the function with other programs draw by draw.** Two samplers agree only within their
   standard errors.
7. **Forgetting `observed`.** Without this argument, a variable is unknown, and the model has no data.
   The function then returns only what you assumed before the measurement, often without a warning.

## When, where, and why to use the method

Use it if

- you can describe how the data arise, but no formula gives the answer,
- you need the full uncertainty and not only the best value, for example for a decision with a risk,
- the unknown numbers are continuous, from one to some thousands.

Other methods can be better:

- For groups with an estimate and a standard error each, use the [hierarchical normal
  model](hierarchical_normal_model.md). You do not have to write a model, and it contains an additional
  check.
- If the sampling takes too long, you can try [Gaussian variational
  inference](gaussian_variational_inference.md). It is not always faster, and its uncertainty can be
  clearly wrong.
- For one or two unknown numbers, a fine grid is simple and exact. The advanced example uses one as a
  check.
- To combine the predictions of several finished models, use [Bayesian model
  averaging](bayesian_model_averaging.md).

**How many draws?** Start with 1000 for each chain. If you only need the mean and a rough interval, this
is usually enough. For the ends of an interval, use 2000 or more. If you get a warning about the
effective size, double the draws. If you get one about divergent draws, first try `target_accept=0.99`,
and then another form of the model.

**A derived value is infinite or `NaN`?** More draws do not help. Check its formula. Typical reasons are
the logarithm or the square root of a number that can be negative, and a division by a number that can
be 0. Either the formula is wrong, or the model allows values that are impossible in reality. In the
second case, give the variable a distribution without these values, for example `pm.HalfNormal`.
If such a formula is a part of the density itself, the function sees only the consequences, such as
divergent draws. So check these formulas before you follow the advice of a message.

## Illustrations of the theory

The [script for the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/bayesian_methods.py)
calculates all of them, also those of the examples below.

```{figure} assets/no_u_turn_sampling_path.svg
:alt: Left, tilted ellipses with one curved path of points. It starts at the upper right, bends around the center, and ends at the bottom. Right, the error of the energy for three step sizes. It stays small for 0.5 and 1.9, and explodes for 2.1.

Left: one path through the landscape of two related variables. The ball starts at the orange square and
crosses the distribution before it turns back, so the next draw can be far away. Right: the error
of the energy along a path, for a normal distribution with the width 1. If the step is a little larger
than 2, the calculation diverges.
```

```{figure} assets/no_u_turn_sampling_funnel.svg
:alt: Two clouds of points with the effect of school A on the horizontal axis and the spread on a logarithmic vertical axis. In the left cloud, no point is below 0.5, and orange divergent points lie at its lower edge. In the right cloud, the points continue far below 0.1.

The same model of eight schools in both forms, with the seed 0. Left, the centered form: the draws stop
at a spread of about 0.5, and the divergent ones (orange) gather near the narrow end. Everything below is
missing. Right, the non-centered form reaches it.
```

```{figure} assets/no_u_turn_sampling_peaks.svg
:alt: A curve with two equal peaks at minus 5 and 5. The histogram of the draws covers only the left peak and is twice as high as the curve.

The distribution with two peaks and the draws for the seed 0. All four chains are in the left peak. No
check reports a problem.
```

## Worked practical example

### Problem statement

How warm is a lake today? From earlier years, we expect about 10 °C at this time, and a standard
deviation of 4 °C. A simple thermometer shows 12 °C. Its error has a standard deviation of 2 °C. What do
we believe now?

This problem has an exact solution, so we can check the draws.

### Mathematical setup

The unknown number is the temperature $q$. Before the measurement, it has a normal distribution with the
mean 10 and the variance $4^2 = 16$. For a given temperature, the measurement $y = 12$ has a normal
distribution with the mean $q$ and the variance $2^2 = 4$. The landscape is

$$
-\log \pi(q) = \frac{(q - 10)^2}{2 \cdot 16} + \frac{(12 - q)^2}{2 \cdot 4} + \text{constant} .
$$

### Step-by-step mathematical solution

The sum of two parabolas is a parabola, so the posterior distribution is normal. The inverse variances
add up:

$$
\frac{1}{16} + \frac{1}{4} = \frac{5}{16}, \qquad \text{variance} = \frac{16}{5} = 3.2, \qquad \text{standard deviation} = 1.789 .
$$

The mean is the average of both numbers, weighted with the inverse variances:

$$
\frac{10 / 16 + 12 / 4}{5 / 16} = 11.6 .
$$

The thermometer is more accurate than our expectation, so it gets the weight 0.8, and the result is
closer to 12. An interval with the probability 95% is $11.6 \pm 1.96 \cdot 1.789$, so from 8.1 to 15.1.

How accurate will 4000 draws be? If they are worth about 1500 independent ones, the error of the mean is
$1.789 / \sqrt{1500} = 0.05$.

### Reproduction with Python and Axilentra

```python
import numpy as np
import pymc as pm

from axilentra.probability import no_u_turn_sampling

with pm.Model() as model:
    lake = pm.Normal("lake", 10, 4)
    pm.Normal("thermometer", lake, 2, observed=12)

sample = no_u_turn_sampling(model, 1000)
lake = sample.draws["lake"].ravel()
print(f"mean: {lake.mean():.1f}")
print(f"standard deviation: {lake.std():.1f}")
low, high = np.quantile(lake, [0.025, 0.975])
print(f"95% interval: {low:.1f} to {high:.1f}")
print(f"error of the mean: {sample.standard_errors['lake']:.2f}")

# Compare with the solution above.
assert abs(lake.mean() - 11.6) < 0.2 and abs(lake.std() - 1.789) < 0.2
```

```text
mean: 11.6
standard deviation: 1.8
95% interval: 8.1 to 15.2
error of the mean: 0.05
```

### Results and example visualizations

```{figure} assets/no_u_turn_sampling_simple.svg
:alt: Three curves over the temperature. The expectation before the measurement is wide around 10. The measurement is narrower around 12. The exact posterior curve is the narrowest, around 11.6, and the histogram of the draws follows it.

The data of this example are the single measurement 12 (dotted line). The gray curve shows what we
expected before it, the dashed curve how well each temperature explains it, and the blue curve the exact
result. The bars are the draws.
```

The draws agree with the exact solution. The small differences are as large as the last line of the
output says. We now believe in about 11.6 °C, and the lake is between 8 and 15 °C with a probability of
95%. The single measurement has reduced the standard deviation from 4 to 1.8 °C.

## Advanced example: which pressure may we allow?

### Problem statement

A factory tests seals for water pipes. At each of six pressures, it tests ten seals and counts the broken
ones:

| Pressure in bar | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- |
| Broken, of 10 | 0 | 1 | 3 | 6 | 8 | 10 |

The data are invented. A seal is acceptable at a pressure if at most 5% of all seals break there. Which
pressure may the factory allow?

This is harder than the simple example for three reasons. There are two unknown numbers, and they are
related. The allowed pressure is not one of them: it is calculated from both. And the best estimate is
not a good answer, because it would be too high in half of all cases. The factory wants to be 95% sure.

### Mathematical setup

The chance $c(x)$ that a seal breaks grows with the pressure $x$ from 0 to 1. A common curve with this
form is the logistic one:

$$
\log \frac{c(x)}{1 - c(x)} = a + b \, (x - 4.5) .
$$

We subtract 4.5, the average of the tested pressures. Then $a$ describes the middle of the data, and $b$
the slope. Without this, $a$ would describe the pressure 0, far from all data, and $a$ and $b$ would
depend strongly on each other. We measured it: then the same number of draws is worth only about a third.

The number of broken seals at each pressure has a binomial distribution with 10 trials and the chance
$c(x)$. Before the test, $a$ and $b$ have normal distributions with the mean 0 and the standard deviation 5.
This is wide: it allows almost every curve. In the code, $a$ is called `level` and $b$ is called `slope`.

The pressure at which 5% break follows from the curve:

$$
x_{5\%} = 4.5 + \frac{\log(0.05 / 0.95) - a}{b} = 4.5 - \frac{2.944 + a}{b} .
$$

### Step-by-step mathematical solution

There is no formula for the posterior distribution, but we can calculate its density for every pair
$(a, b)$, up to a constant factor. With $k_i$ broken seals at the pressure $x_i$,

$$
\log \pi(a, b) = \sum_i \left[ k_i \log c(x_i) + (10 - k_i) \log (1 - c(x_i)) \right] - \frac{a^2 + b^2}{2 \cdot 25} .
$$

Here are three pairs:

| $a$ | $b$ | Chance at 2, 3, 4, 5, 6, 7 bar | $\log \pi$ | $x_{5\%}$ |
| --- | --- | --- | --- | --- |
| 0 | 1 | 0.08, 0.18, 0.38, 0.62, 0.82, 0.92 | −23.11 | 1.56 |
| −0.3 | 1.5 | 0.02, 0.07, 0.26, 0.61, 0.88, 0.97 | −21.95 | 2.74 |
| −0.5 | 2 | 0.00, 0.03, 0.18, 0.62, 0.92, 0.99 | −23.08 | 3.28 |

The second pair is the most plausible, by a factor of $e^{23.11 - 21.95} = 3.2$ compared with the first.
But the other two are far from impossible, and they lead to very different pressures. This is the reason
why one best curve is not enough.

The sampler does the same with thousands of pairs, and visits plausible ones more often. For each pair,
we calculate $x_{5\%}$. The allowed pressure is the value below which 5% of these numbers lie: then the
true value is higher with a probability of 95%.

As an independent check, we calculate the density on a fine grid of 400 × 600 pairs. With two unknown
numbers, this is possible. With ten, it would need far too many points.

### Reproduction with Python and Axilentra

```python
import numpy as np
import pymc as pm

from axilentra.probability import no_u_turn_sampling

pressure = np.array([2, 3, 4, 5, 6, 7])
broken = np.array([0, 1, 3, 6, 8, 10])
middle = pressure.mean()

with pm.Model() as model:
    level = pm.Normal("level", 0, 5)
    slope = pm.Normal("slope", 0, 5)
    pm.Binomial("broken", 10, logit_p=level + slope * (pressure - middle), observed=broken)

sample = no_u_turn_sampling(model, 2000)
level, slope = sample.draws["level"].ravel(), sample.draws["slope"].ravel()
for name, values in (("level", level), ("slope", slope)):
    print(f"{name}: {values.mean():.2f} ({values.std():.2f})")


def find_pressure(chance, level, slope):
    """Return the pressure at which this share of the seals breaks."""
    return middle + (np.log(chance / (1 - chance)) - level) / slope


for chance in (0.5, 0.05):
    low, median, high = np.quantile(find_pressure(chance, level, slope), [0.025, 0.5, 0.975])
    print(f"{chance:.0%} break at {median:.1f} bar, from {low:.1f} to {high:.1f}")
allowed = np.quantile(find_pressure(0.05, level, slope), 0.05)
print(f"allowed pressure: {allowed:.1f}")

# Compare with a fine grid of all pairs.
levels, slopes = np.meshgrid(np.linspace(-3, 3, 400), np.linspace(0.01, 5, 600))
log_density = -(levels**2 + slopes**2) / 50
for x, count in zip(pressure, broken):
    line = levels + slopes * (x - middle)
    log_density += count * line - 10 * np.logaddexp(0, line)
weights = np.exp(log_density - log_density.max())
pressures = find_pressure(0.05, levels, slopes)
order = np.argsort(pressures, axis=None)
risk = np.cumsum(weights.ravel()[order]) / weights.sum()
exact = pressures.ravel()[order][np.searchsorted(risk, 0.05)]
print(f"allowed pressure from the grid: {exact:.1f}")
```

```text
level: -0.32 (0.40)
slope: 1.54 (0.36)
50% break at 4.7 bar, from 4.2 to 5.3
5% break at 2.8 bar, from 1.4 to 3.6
allowed pressure: 1.7
allowed pressure from the grid: 1.7
```

### Results and example visualizations

#### The data

```{figure} assets/no_u_turn_sampling_seals_data.svg
:alt: Six points that show the share of broken seals at pressures from 2 to 7 bar. The share rises from 0 to 1. A dashed line marks 5 percent, below all points except the first.

The tests: the share of broken seals at each pressure. The dashed line is the limit of 5%. Only one point
is below it, so the data say little about exactly the part that we need.
```

#### The curve and the allowed pressure

```{figure} assets/no_u_turn_sampling_seals_result.svg
:alt: Left, the measured shares, a rising S-shaped curve through them, and a band around it that is widest in the middle. Right, a histogram of the pressure at which 5 percent break, from about 1 to 4 bar, with a line for the median at 2.8 and a line for the allowed pressure at 1.7.

Left: the mean curve and the band that contains 95% of all curves. Right: the draws of the pressure at
which 5% of the seals break. Half of them are below 2.8 bar. Only 5% of them are below the allowed
pressure.
```

Half of the seals break at about 4.7 bar, and this is well known: between 4.2 and 5.3. The pressure at
which 5% break is much less certain. Its median is 2.8 bar, but it can also be 1.4. So the factory may
allow about 1.7 bar, and not 2.8. The exact calculation on the grid gives the same pressure.

The median would have been the natural mistake. It answers another question: "which pressure is as likely
too high as too low?"

There is a further problem that no sampler can solve. The answer lies below 2 bar, where nothing was
tested. It depends on the form of the curve, which is an assumption. The best advice to the factory is
therefore not a better calculation, but more tests between 1.5 and 3 bar.

**Before you use this with your own data,** check four things:

1. Did the function warn? Then first repair the sampling.
2. Is the answer inside the range of your data? If not, it depends on the assumed curve.
3. Does the prior distribution matter? Repeat the calculation with a narrower and a wider one. Here, the
   standard deviations 2.5 and 10 instead of 5 change the allowed pressure by less than 0.05 bar.
4. Do you need the middle of the distribution or one of its ends? Decisions with a risk usually need an
   end.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Learning from few data](../../tutorials/tutorial-21-learning-from-few-data.md): the failure curve of
  seals in the simple notebook, and two forms of one model in the advanced one.

## References and Further Reading

The appendix of Betancourt is numbered as in the version on arXiv. The sampler itself is part of
[PyMC](https://www.pymc.io).

```{footbibliography}
```
