# Gaussian mixture model

## Overview

Data often come from several groups, and nobody recorded which observation belongs to which
group. A Gaussian mixture model describes such data as a sum of normal distributions, one per
group. It estimates the size, the center, and the spread of each group, and the probability that
an observation belongs to it.

The input is a table with one observation per row and the number of groups. In this version, the
variables within a group are independent: the covariance matrix of a group is diagonal.

You need the mean and the variance, and the idea of a probability density.

In Axilentra, the method identifier is `statistics.gaussian_mixture` and the source catalog
entry is [C0228](../../IMPLEMENTATION_PROGRESS.md#c0228).

## Axilentra usage

The function needs scikit-learn, which the `scikit-learn` extra installs:

```bash
python -m pip install "axilentra[scikit-learn]"
```

```python
from axilentra.statistics import gaussian_mixture

result = gaussian_mixture([[1], [2], [3], [2], [21], [22], [23]], 2)
assert result.means.round(4).tolist() == [[2.0], [22.0]]
```

The full signature is `gaussian_mixture(values, components, *, seed=0, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is
available from version 0.3.0.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_{ij}$ | Variable $j$ of observation $i$ | $n \ge 3K$ rows and $d \ge 1$ columns of finite numbers | Required |
| `components` | $K$ | Number of groups | Positive integer | Required |
| `seed` | Not applicable | Seed of the random starts | Non-negative integer | 0 |
| `backend` | Not applicable | Implementation that performs the calculation | `"sklearn"` | `None`: `"sklearn"` |
| `result.weights` | $w_k$ | Share of group $k$ | $K$ positive numbers with the sum 1, largest first | — |
| `result.means` | $\mu_{kj}$ | Center of group $k$ | $K \times d$; units of the variable | — |
| `result.variances` | $\sigma_{kj}^2$ | Variance within group $k$ | $K \times d$; squared units | — |
| `result.responsibilities` | $r_{ik}$ | Probability that observation $i$ belongs to group $k$ | $n \times K$; each row has the sum 1 | — |
| `result.log_likelihood` | $\ell$ | Logarithm of the density of all observations | Real number | — |

## Mathematical formulation

The density of one observation is

$$
p(x_i) = \sum_{k=1}^{K} w_k\, p_k(x_i), \qquad
p_k(x_i) = \prod_{j=1}^{d} \frac{1}{\sqrt{2\pi \sigma_{kj}^2}}
\exp\Bigl( -\frac{(x_{ij} - \mu_{kj})^2}{2 \sigma_{kj}^2} \Bigr) .
$$ (mixture-density)

The parameters are chosen to make the logarithm of the likelihood large:

$$
\ell = \sum_{i=1}^{n} \log p(x_i) .
$$ (mixture-likelihood)

By Bayes' rule, observation $i$ belongs to group $k$ with the probability

$$
r_{ik} = \frac{w_k\, p_k(x_i)}{p(x_i)} .
$$ (mixture-responsibilities)

## Theory and mathematical reasoning

### If the groups were known

With known groups, each one would get its own mean and variance. With unknown groups, an
observation counts in every group, with the weight $r_{ik}$. Setting the derivatives of
{eq}`mixture-likelihood` to 0 gives, with $n_k = \sum_i r_{ik}$,

$$
w_k = \frac{n_k}{n}, \qquad
\mu_{kj} = \frac{1}{n_k} \sum_i r_{ik}\, x_{ij}, \qquad
\sigma_{kj}^2 = \frac{1}{n_k} \sum_i r_{ik}\, (x_{ij} - \mu_{kj})^2 .
$$ (mixture-update)

These are not solutions yet, because $r_{ik}$ depends on the same parameters.

### Two steps in turn

The *expectation-maximization* algorithm {footcite:p}`cs229-em` repeats two steps from a
starting point:

1. calculate $r_{ik}$ from the current parameters with {eq}`mixture-responsibilities`;
2. calculate new parameters from $r_{ik}$ with {eq}`mixture-update`.

No step makes the likelihood smaller, as the same lecture notes prove. So the algorithm climbs, but only
to the next summit. Which one this is depends on the start: two centers can end in the same
large group while one center covers two small groups. Axilentra therefore runs short searches
from 20 random starts, continues the best ones until a step hardly changes the likelihood, and
returns the best result.

### The likelihood has no upper limit

Let one component contract around a single observation. Its density there grows without limit as
the variance goes to 0, and so does $\ell$, although the model is useless
{footcite:p}`sklearn-mixture`. The largest likelihood is thus not the goal. Useful solutions are
local maxima in which every component describes several different observations. Axilentra
discards a result if a component has fewer than about three observations or a variance of almost
0. If no result remains, it raises an error.

### How many groups?

A further component always allows a larger likelihood, so $\ell$ alone cannot answer this. The
*Bayesian information criterion* (BIC) {footcite:p}`sklearn-information-criteria` adds a price for each of the
$2Kd + K - 1$ free parameters:

$$
\mathrm{BIC} = (2Kd + K - 1) \ln n - 2 \ell .
$$ (mixture-bic)

The number of components with the smallest value is preferred. This rule is derived for large samples: it finds
the true number if there are many observations and the data really come from such a mixture
{footcite:p}`sklearn-mixture`. For small samples, treat it as a guide. The number found is the number of *normal
distributions with independent variables* that describes the data well. This is not always the
number of groups: a group with another shape needs several components.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time per step for $n$ observations, $d$ variables, $K$ components | $O(nKd)$ |
| Auxiliary memory | $O(n(K + d))$ |
| Input dimensions | 2 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** they raise `ValueError`, and so do constant variables and
  fewer than three observations per component.
- **Equal values:** if many rows are equal, for example many zeros, a component collapses onto
  them. If this happens in every attempt, the function raises `ValueError`. The same happens for
  a single distant row if no component can cover it together with others.
- **Distant groups:** a component also counts as collapsed if its variance is below $10^{-10}$ times
  the variance of all data. If the distance between groups is 100,000 times their spread, the
  variances are about 0.4% too large, and much larger distances raise `ValueError`. Analyze such
  groups separately.
- **Units:** each variable can have its own unit. Axilentra gives all variables the variance 1
  during the calculation, so units do not change the groups. Scikit-learn alone can give a
  different result for other units, because its starts and its smallest variance depend on them.
- **Order:** components are sorted by their weights. The numbers of groups have no other
  meaning, and small changes of the data can exchange two groups of similar size.
- **Random starts:** equal input and `seed` give equal results with the same versions of the
  packages. If another seed gives another result, the data do not determine the groups well.
- **Large tables:** above 10,000 rows, the short searches use a random part of the rows. The
  final calculation uses all of them.
- **Convergence:** if the best result still improves after 5000 steps, the function raises
  `ConvergenceError`. Too many components are the usual reason.
- **Execution:** the calculation runs on the CPU and needs all data in memory. There is no
  streaming interface.
- **Threads:** several threads run the steps in scikit-learn one after another. Use separate processes to calculate at
  the same time.

## When, where, and why to use the method

Use the model when:

- you expect groups of similar observations and want their sizes, centers, and spreads;
- groups overlap, and you need to know how certain an assignment is;
- you want a smooth density with few parameters for data with several peaks.

Avoid it, or take care, when:

- variables are related within a group. The diagonal model then splits the group; transform the
  variables first, as in the advanced example;
- groups have long tails, sharp limits, or curved shapes. Each then needs several components;
- you only want a density and no groups. A [kernel density estimate](kernel_density.md) does not
  need a number of components;
- the data contain outliers. Each distant value pulls a component towards itself.

## Illustrations of the theory

```{figure} assets/gaussian_mixture_definition.svg
:alt: Two plots. Left, a density with two peaks as the sum of a tall narrow curve with the weight 0.7 and a low wide curve with the weight 0.3. Right, the log-likelihood over 60 steps for eight random starts. All curves rise, and they end on different levels.

Left: a mixture is a weighted sum of normal densities. Right: the algorithm from eight starts
for five groups in simulated data. The likelihood never falls, but after 60 steps
several starts are still far below the best one.
```

On the left, the dashed curves are the parts $w_k p_k(x)$ and the solid one is their sum. Where
the parts cross, an observation belongs to both groups with the probability 1/2. On the right,
every line is one start. A line that stays flat for some steps and then rises again shows why
the algorithm must not stop too early.

The figures on this page are calculated with the [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/latent_structure.py).

## Worked practical example

### Problem statement

A washing machine has a short and a long program. The log contains only the durations of
seven runs. In minutes above half an hour, they are 1, 2, 3, 2, 21, 22, and 23. How long are
the programs, and how often is each one used? The data are constructed for this example.

### Mathematical setup

There are $n = 7$ observations of $d = 1$ variable and $K = 2$ groups. The groups are so far
apart that each $r_{ik}$ is 0 or 1 up to a negligible error. Then {eq}`mixture-update` gives the
usual mean and variance of each group.

### Step-by-step mathematical solution

1. Group 1 contains 1, 2, 3, 2. Its weight is $w_1 = 4/7 \approx 0.571$, its mean
   $\mu_1 = 8/4 = 2$, and its variance $\sigma_1^2 = (1 + 0 + 1 + 0)/4 = 0.5$.
2. Group 2 contains 21, 22, 23. Its weight is $w_2 = 3/7 \approx 0.429$, its mean $\mu_2 = 22$, and
   its variance $\sigma_2^2 = (1 + 0 + 1)/3 = 2/3$.
3. Within a group, the squared deviations divided by $2\sigma_k^2$ add up to $n_k / 2$. So
   {eq}`mixture-likelihood` becomes

   $$
   \ell = 4 \ln \frac{4/7}{\sqrt{2\pi \cdot 0.5}} - \frac{4}{2}
   + 3 \ln \frac{3/7}{\sqrt{2\pi \cdot 2/3}} - \frac{3}{2} \approx -12.72 .
   $$

4. Compare with one group. All values have the mean 10.57 and the variance 98.53, which gives
   $\ell \approx -26.00$. The criterion {eq}`mixture-bic` is
   $2 \ln 7 + 52.00 \approx 55.9$ for one group and $5 \ln 7 + 25.44 \approx 35.2$ for two. Two groups are clearly better. The criterion is meant for large samples; with seven values, it only
   confirms what the gap in the data already shows.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import gaussian_mixture

durations = [[1], [2], [3], [2], [21], [22], [23]]
for components in (1, 2):
    result = gaussian_mixture(durations, components)
    criterion = (3 * components - 1) * math.log(7) - 2 * result.log_likelihood
    print("components:", components)
    print("  weights:  ", *(f"{x:.3f}" for x in result.weights))
    print("  means:    ", *(f"{x:.2f}" for x in result.means[:, 0]))
    print("  variances:", *(f"{x:.2f}" for x in result.variances[:, 0]))
    print(f"  log-likelihood {result.log_likelihood:.2f}, BIC {criterion:.1f}")
```

### Results and example visualizations

The program prints:

```text
components: 1
  weights:   1.000
  means:     10.57
  variances: 98.53
  log-likelihood -26.00, BIC 55.9
components: 2
  weights:   0.571 0.429
  means:     2.00 22.00
  variances: 0.50 0.67
  log-likelihood -12.72, BIC 35.2
```

```{figure} assets/gaussian_mixture_example.svg
:alt: Seven marks on a horizontal axis, four near 2 and three near 22. The density for two groups has a narrow peak at each place. The density for one group is a flat wide curve with its maximum near 10.6, where there is no mark.

The seven durations (marks), and the densities for one and for two groups.
```

**How to read the figure.** Each mark on the axis is a run. A curve is high where the model
expects runs. The dashed curve for one group is highest near 10.6, where no run ended. The
solid curve for two groups has a peak at each program and is almost 0 between them.

**What it means for the washing machine.** The short program is used in 4 of 7 runs. With so few
runs, this share is very uncertain: another week could easily give 3 or 5 of 7. The gap between
the programs, however, is beyond doubt.

## Advanced example: recognizing a worn tool

### Problem statement

A milling machine is idle, cuts with a good tool, or cuts with a worn tool. A sensor records the
power and the temperature, 900 times. Nobody recorded the state. Can a mixture model recognize
the worn tool?

The data are simulated, so the states are known here and can be compared. They are harder than
in the simple example in three ways: the number of groups is a question, the groups overlap, and
power and temperature are related. Each kilowatt warms the machine by 4 °C, in every state.

### Mathematical setup

The usual temperature is $20 + 4 P$ for the power $P$ in kilowatts. A worn tool causes
additional heat. Compare two tables:

- the raw table, with the power $P$ and the temperature $T$;
- a prepared table, with $P$ and the excess $E = T - 20 - 4P$.

Both contain the same information, because $T$ can be calculated from $P$ and $E$. For each
table, calculate {eq}`mixture-bic` for 1 to 7 components, and fit three components.

### Step-by-step mathematical solution

*Why the two tables differ.* Within the state "cutting", the power varies with the standard
deviation 1.5 kW, and the excess independently of it, also by 1.5 °C. In the raw table, the
covariance of power and temperature within this state is

$$
\operatorname{cov}(P, T) = \operatorname{cov}(P,\, 4P + E) = 4 \cdot 1.5^2 = 9 ,
$$

with the variances $1.5^2 = 2.25$ and $4^2 \cdot 2.25 + 1.5^2 = 38.25$. The correlation is
$9 / \sqrt{2.25 \cdot 38.25} \approx 0.97$. The group is a thin oblique strip. The model
{eq}`mixture-density` has only groups without a relation, so it must cover the strip with
several components, like a row of stones.

In the prepared table, $P$ and $E$ are independent within each state, exactly as the model
assumes.

*How far the states are apart.* The worn tool has an excess of 7 °C with the standard deviation
2, the good one of 0 °C with 1.5. In the temperature itself, this shift disappears: within a
state, the temperature already varies by $\sqrt{38.25} \approx 6.2$ °C because of the power.

### Reproduction with Python and Axilentra

```python
import math
import random

import numpy as np

from axilentra.statistics import gaussian_mixture

generator = random.Random(11)
# Usual power (kW), its spread, and the temperature beyond the usual warming.
states = {"idle": (2, 0.3, 0, 1), "cutting": (8, 1.5, 0, 1.5), "worn tool": (9, 1.5, 7, 2)}
labels = generator.choices(range(3), weights=[0.4, 0.45, 0.15], k=900)
rows = []
for label in labels:
    power, spread, excess, variation = list(states.values())[label]
    kilowatts = generator.gauss(power, spread)
    rows.append([kilowatts, 20 + 4 * kilowatts + generator.gauss(excess, variation)])
raw, labels = np.array(rows), np.array(labels)
prepared = np.column_stack([raw[:, 0], raw[:, 1] - 20 - 4 * raw[:, 0]])


def criterion(table, components):
    """Return the Bayesian information criterion; smaller is better."""
    result = gaussian_mixture(table, components)
    parameters = 2 * components * table.shape[1] + components - 1
    return parameters * math.log(len(table)) - 2 * result.log_likelihood


numbers = range(1, 8)
criteria = {
    name: [criterion(table, number) for number in numbers]
    for name, table in [("temperature", raw), ("excess temperature", prepared)]
}
models = {
    "temperature": gaussian_mixture(raw, 3),
    "excess temperature": gaussian_mixture(prepared, 3),
}
for name, model in models.items():
    best = 1 + int(np.argmin(criteria[name]))
    # Name each component after the state that most of its rows belong to.
    found = model.responsibilities.argmax(axis=1)
    names = np.array([np.bincount(labels[found == k], minlength=3).argmax() for k in range(3)])
    correct = names[found] == labels
    print(f"{name}: best number of components {best}")
    print("  shares with three:", *(f"{weight:.2f}" for weight in model.weights))
    worn = correct[labels == 2].mean()
    print(f"  worn tools recognized: {worn:.0%}, all rows: {correct.mean():.0%}")
sure = models["excess temperature"].responsibilities.max(axis=1) > 0.95
print(f"rows with a clear state: {sure.mean():.0%}, correct among them: {correct[sure].mean():.1%}")
print(f"correct among the others: {correct[~sure].mean():.0%}")
```

### Results and example visualizations

The program prints:

```text
temperature: best number of components 7
  shares with three: 0.39 0.33 0.29
  worn tools recognized: 0%, all rows: 85%
excess temperature: best number of components 3
  shares with three: 0.46 0.39 0.15
  worn tools recognized: 96%, all rows: 99%
rows with a clear state: 94%, correct among them: 100.0%
correct among the others: 84%
```

#### The data

```{figure} assets/gaussian_mixture_data.svg
:alt: Two scatter plots of 900 rows. Left, temperature against power: the idle state is a small cloud at 2 kilowatts, and the two cutting states are long parallel strips that rise to the right. Right, excess temperature against power: the good tool forms a horizontal cloud around 0 degrees and the worn tool a separate cloud around 7 degrees.

The same 900 rows as raw values (left) and with the excess temperature (right). Colors and markers show
the true states, which the model does not know.
```

**How to read the plots.** Each point is one record. On the left, look along the strips: the
worn tool lies above the good one *for the same power*, but the
temperatures of both strips overlap widely. A limit for the temperature alone would not separate
them. On the right, the
strips lie flat. Their distance is now visible on the vertical axis alone.

#### The groups that the model finds

```{figure} assets/gaussian_mixture_advanced.svg
:alt: Three plots. Left, the criterion against the number of components: for the raw table it falls up to seven components, and for the prepared table it has its minimum at three. Middle, three ellipses on the raw data: one covers the idle state, and two divide the strips into a lower and an upper part. Right, three ellipses on the prepared data, one for each state.

The information criterion (left), and the three components for the raw table (middle) and the prepared one
(right). Each ellipse shows two standard deviations around a center.
```

**How to read the plots.** On the left, lower is better. The two curves can be compared,
because subtracting $4P$ shifts the points without changing areas, and so densities stay equal. The
curve of the raw table still falls at seven components. The curve of the prepared table is lower
everywhere and has its minimum at three; after that, it rises slowly. In the middle, the axes of all
ellipses are horizontal and vertical, because the model knows no relation. Two ellipses divide
the strips by the *power*, not by the state of the tool. On the right, each ellipse covers one
state.

**What it means for the machine.** With raw values, the model finds three groups and reports
them without any warning, but none of them is the worn tool. It recognizes none of these
records. A user who expected three states would have named the groups wrongly. With the prepared
table, it recognizes 96% of them. The algorithm is the same. What changed is that the groups now
have the shape that the model assumes.

The probabilities $r_{ik}$ are useful too. For 94% of the records, one state has more than 95%,
and all of these assignments are correct. The errors are among the remaining ones. Treat those
as "unclear" instead of forcing a decision.

**Before you use this with your own data:**

- Plot pairs of variables. If a cloud is oblique, remove the relation with knowledge about the
  process, or use other variables.
- Do not read the number of components as the number of groups. If the criterion keeps falling,
  the shape of the groups does not fit the model.
- Compare the groups with some records whose state you know. The likelihood cannot tell you what
  a group means.
- Repeat the calculation with another `seed` and with half of the data. Keep only groups that
  remain.
- In practice, the factor of 4 °C per kilowatt has to be measured, for example while the tool is
  new.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Hidden groups and sources](../../tutorials/tutorial-09-hidden-groups-and-sources.md): groups
  without labels, and their number.

## References and Further Reading

The lecture notes derive the algorithm and show that the likelihood never falls. The user guide
describes the implementation that Axilentra uses, and the problem of infinite likelihoods. A second page of the
guide gives the formula of the information criterion and its assumptions.

```{footbibliography}
```
