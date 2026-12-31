# Independent component analysis

## Overview

Two machines run at the same time, and two microphones record a mixture of both. Independent
component analysis (ICA) recovers the single sounds from the mixtures, without knowing how loud
each machine is at each microphone. It uses only one assumption: the sources are independent of
each other and not normally distributed.

The input is a table with one observation per row and one mixture per column. The result
contains the sources and the matrix that mixes them.

You need the [principal component analysis](principal_component_analysis.md) and the idea of
independent quantities.

In Axilentra, the method identifier is `statistics.independent_component_analysis` and the
source catalog entry is [C0279](../../IMPLEMENTATION_PROGRESS.md#c0279).

## Axilentra usage

```python
from axilentra.statistics import independent_component_analysis

result = independent_component_analysis([[3, 3], [1, -1], [-1, 1], [-3, -3]])
assert sorted(result.mixing.round(4).T.tolist()) == [[1.0, 2.0], [2.0, 1.0]]
```

The default backend needs no further package. The alternative backend uses the Picard-O
algorithm, which the `picard` extra installs:

```bash
python -m pip install "axilentra[picard]"
```

Select it with `backend="picard"`. The [comparison](#comparison-of-the-two-backends) helps you to
choose.

The full signature is `independent_component_analysis(values, *, seed=0, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is
available from version 0.3.0.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_i$ | Observation $i$, with one mixture per element | $n > d$ rows and $d \ge 1$ columns of finite numbers | Required |
| `seed` | Not applicable | Seed of the random starts | Non-negative integer | 0 |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` or `"picard"` | `None`: `"numpy"` |
| `result.mean` | $\mu$ | Mean of each variable | $d$ numbers | — |
| `result.mixing` | $A$ | Effect of each source on each variable | $d \times d$; one column per source | — |
| `result.unmixing` | $A^{-1}$ | Inverse of `mixing` | $d \times d$ | — |
| `result.sources` | $s_i$ | Sources of observation $i$ | $n \times d$; mean 0 and variance 1 per column | — |

## Mathematical formulation

The model is

$$
x_i = \mu + A s_i ,
$$ (ica-model)

where the elements of $s_i$ are independent of each other. Both $A$ and $s_i$ are unknown. The
data are first *whitened*: a matrix $V$ makes the elements of

$$
z_i = V (x_i - \mu)
$$ (ica-whitening)

uncorrelated, with the variance 1. Then a rotation $R$ gives the sources $s_i = R z_i$.
It is chosen to maximize the sum over the sources of

$$
J(s) = k_1 \Bigl( \frac{1}{n} \sum_i s_i e^{-s_i^2/2} \Bigr)^2
     + k_2 \Bigl( \frac{1}{n} \sum_i e^{-s_i^2/2} - \frac{1}{\sqrt{2}} \Bigr)^2 ,
$$ (ica-contrast)

with $k_1 = 36/(8\sqrt{3} - 9) \approx 7.41$ and $k_2 = 24/(16\sqrt{3} - 27) \approx 33.7$. Both means are
compared with their values for a standard normal variable, 0 and $1/\sqrt{2}$. $J$ approximates the
*negentropy*, which measures how much a distribution differs from a normal one
{footcite:p}`hyvarinen-1998`.

## Theory and mathematical reasoning

### Uncorrelated is not independent

[Principal component analysis](principal_component_analysis.md) already gives uncorrelated
components. But if $z$ is uncorrelated with the variances 1, then so is $R z$ for *every*
rotation $R$, because the covariance matrix $R I R^\top$ is again $I$. Correlations therefore
cannot tell which rotation is right. Whitening solves a part of the problem, and the rotation
remains {footcite:p}`hyvarinen-2000`.

### Mixtures are closer to a normal distribution

By the central limit theorem, a sum of independent quantities is usually closer to a normal
distribution than each of them. Every wrong rotation mixes the sources. So the rotation whose
results are *least* normal is the one that undoes the mixture. This is the reason for
{eq}`ica-contrast`.

The first term of $J$ measures the asymmetry of a source. The second one measures its shape: whether many
values lie near 0, as for rare pulses, or few, as for a switch with two states. Both functions stay bounded
for large values. Extreme values therefore influence them less than third and fourth powers, which the skewness and the
kurtosis use {footcite:p}`hyvarinen-1998`.

### Why two terms

Many programs use only one term, usually with the function $\log\cosh s$ {footcite:p}`hyvarinen-1999`. It is the
same for $s$ and $-s$, so it does not see asymmetry. For some distributions, a mixture then looks *less* normal than
the sources. For two independent counts with a Poisson distribution of mean 1, the sum of the squared
differences of $\log\cosh$ from the normal value is largest at a rotation by 45°, exactly halfway between the sources. More observations do not help, because the criterion
itself points there.

We calculated the best rotation exactly for 3000 random distributions with two to six possible values, with two sources
of the same distribution. It was wrong by more than 3° for 377 of them with $\log\cosh$ alone, and for 21 with
{eq}`ica-contrast`. So the term for the asymmetry removes most of these errors, but there is no
guarantee.

### Why normal sources cannot be separated

The density of several independent standard normal variables depends only on the distance from
0. It looks the same after every rotation, so no rotation is better than another
{footcite:p}`hyvarinen-2000`. One normal source is no problem, since the others determine the
rotation. With two or more, the method cannot separate them from each other, and the result for
them is arbitrary.

### What stays unknown

Doubling a source and halving its column of $A$ gives the same data. So does a change of both
signs, or another order of the sources. The scale, the sign, and the order therefore cannot be
found from the data {footcite:p}`hyvarinen-2000`. Axilentra fixes them by convention:

- each source has the variance 1, with the divisor $n$;
- the first of the largest elements of each column of $A$ is positive, after each variable was
  divided by its standard deviation;
- sources with a larger $J$ come first.

### The search in the default backend

The backend `"numpy"` starts with a random rotation. Each step turns every pair of sources by a
small angle, calculated from the first and second derivatives of the sum of $J$ (a Newton step
for each pair). A step that does not increase the sum is halved. The steps end at a maximum. This
is repeated for 10 random starts, because there can be several maxima, and the result with the
largest sum is returned. For two sources, all rotations can be tried, and the result agreed with
the best of them in our tests. For many sources, it need not be the global maximum.

The contrast {eq}`ica-contrast` is published, but this search is Axilentra's own combination of known steps and
not a published algorithm. The best-known algorithm, *FastICA* {footcite:p}`hyvarinen-1999`, is usually applied to one
function. Some of its results lie halfway between two correct solutions, and selecting among
results by the contrast is a published remedy {footcite:p}`tichavsky-2006`.

### Picard-O, the alternative backend

*Picard-O* {footcite:p}`ablin-2018` is a published algorithm for the same model. It maximizes the
*likelihood*: how probable the data are if each source has a certain density. For whitened data and
the densities used here, this means minimizing the sum of

$$
\pm \frac{1}{n} \sum_i \log \cosh s_i .
$$ (ica-likelihood)

The sign is chosen for each source during the search: usually plus for sources with more extreme values
than normal ones, and minus for flatter ones. Let $\gamma \approx 0.3746$ be the mean of $\log\cosh$ for a normal variable.
The mean for a source is usually below $\gamma$ with the sign plus, and above it with the sign minus. Then Picard-O
maximizes the sum of

$$
D(s) = \Bigl\lvert \frac{1}{n} \sum_i \log\cosh s_i - \gamma \Bigr\rvert .
$$ (ica-distance)

This does not always hold. Picard-O takes the sign from other means, $1 - \tanh^2 s$ and $s \tanh s$. For
sources that are nearly normal, the two can disagree, and then its result has a smaller sum of $D$ than possible.

The steps differ as well. Picard-O turns all sources together. It approximates the second derivatives and corrects them
with the changes seen in the last steps (the *L-BFGS* method). Axilentra uses the
authors' package, starts it from the same 10 random rotations, and returns the result with the largest sum of
$D$.

### Comparison of the two backends

| | `"numpy"` (default) | `"picard"` |
| --- | --- | --- |
| Algorithm | Axilentra's own search | Picard-O, published {footcite:p}`ablin-2018` |
| Maximizes | approximate negentropy {eq}`ica-contrast` {footcite:p}`hyvarinen-1998` | likelihood {eq}`ica-likelihood` |
| Sees the asymmetry of a source | yes | no |
| Step | Newton step for each pair, exact second derivative | L-BFGS step for all pairs, approximate second derivatives |
| Extra package | none | `picard` extra |

We simulated 200 mixtures for each row with up to 100 observations, and 100 for the others. The table shows the mean
*Amari index*. It is 0 for a perfect separation:

| Sources | Number | Observations | `"numpy"` | `"picard"` |
| --- | --- | --- | --- | --- |
| exponential | 2 | 50 | 0.09 | 0.26 |
| exponential | 3 | 100 | 0.07 | 0.15 |
| exponential | 3 | 1000 | 0.020 | 0.035 |
| Poisson, mean 1 | 3 | 100 | 0.12 | 0.38 |
| Poisson, mean 1 | 3 | 1000 | 0.034 | 0.391 |
| 0 or 1, with 20% ones | 3 | 100 | 0.04 | 0.33 |
| 0 or 1, with 20% ones | 3 | 1000 | 0.013 | 0.351 |
| two-sided exponential | 2 | 50 | 0.19 | 0.20 |
| two-sided exponential | 3 | 100 | 0.13 | 0.12 |
| two-sided exponential | 3 | 1000 | 0.029 | 0.030 |
| uniform | 2 | 50 | 0.11 | 0.11 |
| uniform | 3 | 100 | 0.070 | 0.067 |
| uniform | 3 | 1000 | 0.020 | 0.019 |
| exponential, two-sided exponential, uniform | 3 | 100 | 0.11 | 0.15 |
| exponential, two-sided exponential, uniform | 3 | 1000 | 0.035 | 0.045 |

- **Asymmetric sources:** `"numpy"` is clearly better. For the rare events, `"picard"` stays wrong with
  any number of observations: its criterion points to a mixture, as described in [Why two terms](#why-two-terms). For
  the Poisson counts, its criterion points to the sources, but only weakly, so it needs far more than 1000 observations.
- **Symmetric sources:** both are about equally good.
- **Many symmetric sources and few observations:** with 1000 observations of 50 uniform or 100 two-sided
  exponential sources, `"numpy"` did not reach a maximum within its 1000 steps and raised `ConvergenceError`. `"picard"`
  returned a result. With 10,000 observations of 50 uniform sources, or 1000 of 50 exponential ones, both worked.
- **Time:** it depends on the data, and neither is always faster. In our measurements, both needed
  about 0.5 to 2 seconds for 100,000 observations of 3 variables. The benchmarks of the project measure both.

Which one should you use?

- Start with `"numpy"`.
- Use `"picard"` if you want a published algorithm, or if `"numpy"` does not converge and the sources are symmetric.
- Use both as a check. If they disagree, look at the histograms of the sources: for asymmetric or discrete ones,
  trust `"numpy"` more. Otherwise the data may not determine the sources well.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time per step for $n$ observations and $d$ variables | $O(nd^2 + d^3)$ |
| Auxiliary memory | $O(nd)$ |
| Input dimensions | 2 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** they raise `ValueError`. So do constant variables,
  variables that are a linear combination of others, and tables without more rows than columns.
- **Number of sources:** it equals the number of variables. With fewer sources than variables,
  keep only the largest principal components first, as in the advanced example. With more
  sources than variables, the model cannot recover them.
- **Noise:** the model contains none. Normal noise in several variables acts like several normal
  sources.
- **Convergence:** if no start reaches a maximum, the function raises `ConvergenceError`. This is
  rare for few variables. With about 50 variables or more and few observations, the default backend can need too
  many steps; use more observations, fewer variables, or `backend="picard"`. A result without an error can contain normal sources, which are arbitrary.
- **Time:** the order of the rows does not matter. The method does not use that neighboring rows
  of a signal are similar.
- **Units:** other units change only the rows of $A$ and not the sources.
- **Random starts:** equal input and `seed` give equal results with the same versions of the
  packages. Equal results for several seeds do not show that the sources are correct. Compare two halves of
  the data instead, as in the advanced example.
- **Execution:** the calculation runs on the CPU and needs all data in memory. There is no
  streaming interface.
- **Threads:** `"picard"` hides a warning of its package during the calculation. If several threads call it at the
  same time, the warning filters of your program can remain changed. The results are not affected.
  Use `"numpy"` or separate processes to avoid this.

## When, where, and why to use the method

Use the method when:

- several sensors measure different mixtures of the same sources, and the effects simply add up;
- you want the sources themselves, and not only a smaller table;
- the sources are clearly not normal, such as pulses, switches, or periodic signals.

Avoid it, or take care, when:

- you want to reduce the number of variables. [Principal component
  analysis](principal_component_analysis.md) keeps the most variance;
- the amounts cannot be negative, such as concentrations. [Nonnegative matrix
  factorization](nonnegative_matrix_factorization.md) uses this;
- the sources depend on each other, for example because one machine controls the other;
- sources reach the sensors with different delays or echoes. The model contains only
  simultaneous effects;
- the sources are discrete with few values, such as counts. The contrast can then prefer a mixture, even with many
  observations, and the check with two halves does not show it;
- there are few observations, such as fewer than 1000. Some directions then look non-normal by chance, and
  the estimated sources can still be mixtures.

## Illustrations of the theory

```{figure} assets/independent_component_analysis_definition.svg
:alt: Four scatter plots of the same points. The two sources fill a square. Their mixtures fill an oblique parallelogram. After whitening, the points fill a square that stands on a corner. After the rotation, they fill an upright square again.

Two independent sources with uniform distributions, their mixtures, the whitened mixtures, and the estimated
sources.
```

Each point is one observation, and all four plots show the same ones. The mixture distorts the
square. Whitening makes the shape as wide as high in every direction, so the correlation is 0,
but the square is still turned: if one coordinate is at its largest value, the other one must be
near the middle. The coordinates still depend on each other. Only the rotation in the last plot
removes this. It may exchange the axes or their directions.

The figures on this page are calculated with the [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/latent_structure.py).

## Worked practical example

### Problem statement

Two machines switch between a loud and a quiet state, independently of each other. Two
microphones record the level, as a deviation from its mean:

| Observation | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| Microphone 1 | 3 | 1 | −1 | −3 |
| Microphone 2 | 3 | −1 | 1 | −3 |

When was each machine loud, and how strongly does each microphone hear it? The data are
constructed for this example.

### Mathematical setup

There are $n = 4$ observations and $d = 2$ variables, and the means are 0. Whiten the data with
{eq}`ica-whitening`, and find the rotation with the largest {eq}`ica-contrast`.

### Step-by-step mathematical solution

1. The covariance matrix, with the divisor 4, is

   $$
   \frac{1}{4} \begin{pmatrix} 20 & 16 \\ 16 & 20 \end{pmatrix}
   = \begin{pmatrix} 5 & 4 \\ 4 & 5 \end{pmatrix} .
   $$

   It has the eigenvalues 9 and 1, with the directions $(1, 1)/\sqrt{2}$ and $(1, -1)/\sqrt{2}$.
2. Project each observation on both directions, and divide by $\sqrt{9} = 3$ and $\sqrt{1} = 1$. This gives
   the whitened points

   $$
   (\sqrt{2},\, 0), \quad (0,\, \sqrt{2}), \quad (0,\, -\sqrt{2}), \quad (-\sqrt{2},\, 0) .
   $$

   The coordinates are uncorrelated. They are not independent: whenever one is not 0, the other one is.
3. Rotate by 45°. The points become

   $$
   (1,\, 1), \quad (1,\, -1), \quad (-1,\, 1), \quad (-1,\, -1) .
   $$

   All four combinations occur once, so the coordinates are independent.
4. Compare {eq}`ica-contrast`. The first term is 0 in both cases, because the values are symmetric. Before the
   rotation, the mean of $e^{-s^2/2}$ is $\frac{1}{2}(e^{-1} + 1) \approx 0.6839$, so
   $J \approx 33.7 \, (0.6839 - 0.7071)^2 \approx 0.018$ for each coordinate. After it, the mean is
   $e^{-1/2} \approx 0.6065$ and $J \approx 0.341$, much larger.
5. The sources are $s_1 = (1, 1, -1, -1)$ and $s_2 = (1, -1, 1, -1)$. The columns of $A$ are the means of the
   recorded values multiplied by a source: for $s_1$, $(3 + 1 + 1 + 3)/4 = 2$ and $(3 - 1 - 1 + 3)/4 = 1$. So
   machine 1 has the effects $(2, 1)$ and, in the same way, machine 2 the effects $(1, 2)$.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import independent_component_analysis

levels = [[3, 3], [1, -1], [-1, 1], [-3, -3]]
result = independent_component_analysis(levels)
# Both sources differ equally from normal data, so rounding decides their order. Fix it here.
order = np.argsort(-result.mixing[0])
print("sources:")
# Adding 0 turns -0 into 0.
print((result.sources[:, order].round(6) + 0).astype(int))
print("effects on the microphones:")
print(result.mixing[:, order].round(4))
```

### Results and example visualizations

The program prints:

```text
sources:
[[ 1  1]
 [ 1 -1]
 [-1  1]
 [-1 -1]]
effects on the microphones:
[[2. 1.]
 [1. 2.]]
```

```{figure} assets/independent_component_analysis_example.svg
:alt: Three plots with four numbered points each. The recorded levels lie at (3, 3), (1, minus 1), (minus 1, 1) and (minus 3, minus 3). The whitened points lie on the axes at a distance of 1.41 from the center. The sources lie at the four corners (1, 1), (1, minus 1), (minus 1, 1) and (minus 1, minus 1).

The recorded levels, the whitened data, and the sources. The numbers are the observations.
```

**How to read the figure.** Follow one number through the three plots. In the left plot, both
arrows start at the mean and show the effect of a machine on both microphones. In the middle,
the points lie on the axes: knowing that the first coordinate is $\sqrt{2}$ tells you that the
second one is 0. On the right, the points are the corners of a square. Knowing one coordinate
tells you nothing about the other.

**What it means for the machines.** Machine 1 was loud in observations 1 and 2, and machine 2 in
observations 1 and 3. Microphone 1 hears machine 1 twice as strongly as machine 2, and
microphone 2 the other way around. The names "1" and "2" are arbitrary. So is "loud": the
calculation could also have returned both signs reversed. Four observations suffice only because
every combination occurs exactly once and there is no noise.

## Advanced example: six sensors on one machine

### Problem statement

Six vibration sensors sit on a machine. A motor turns, a valve opens and closes, and sometimes
something knocks. Each sensor records a mixture and its own small noise. What does each source
look like?

The data are simulated, so the true sources are known and can be compared. Unlike in the simple
example, there are more sensors than sources, the number of sources is unknown, and there is
noise.

### Mathematical setup

The recorded values are

$$
x_i = A s_i + e_i, \qquad A \in \mathbb{R}^{6 \times 3},
$$

with three sources and six independent normal noises $e_i$ with the standard deviation 0.1.
Proceed in three steps:

1. count the sources with a principal component analysis;
2. apply the method to the scores of these components only;
3. check whether two halves of the recording give the same sources.

### Step-by-step mathematical solution

*Why the number of sensors matters.* Without noise, the covariance matrix $A A^\top$ would have
only three eigenvalues different from 0. The noise adds $0.1^2$ to each of the six. So three
components have a standard deviation of exactly 0.1 for the exact covariance matrix, and they
contain nothing but noise. Whitening would multiply them by 10, until they are as large as the
sources. Then there would be three normal "sources", which no rotation can separate.

*Why the scores are enough.* The first three components span the same plane as the columns of
$A$, up to the noise. The scores are again mixtures of the three sources, $y_i \approx B s_i$
with a $3 \times 3$ matrix $B$. The model {eq}`ica-model` holds for them.

*A check without the truth.* If the sources are real, both halves of the recording give the same
ones. Apply both unmixing matrices to the whole table, and correlate the results. Values close
to 1 mean that the sources are determined by the data.

### Reproduction with Python and Axilentra

```python
import math
import random

import numpy as np

from axilentra.statistics import (
    correlation_matrix,
    independent_component_analysis,
    principal_component_analysis,
)

generator = random.Random(12)
time = np.arange(3000) / 100
names = ["motor", "valve", "shocks"]
sources = np.column_stack(
    [
        np.sin(2 * math.pi * 1.7 * time),
        np.where(time % 0.9 < 0.3, 1.0, 0.0),
        [generator.gauss(0, 4) if generator.random() < 0.05 else 0.0 for _ in time],
    ]
)
sources = (sources - sources.mean(axis=0)) / sources.std(axis=0)
effects = np.array(
    [
        [1.0, 0.8, 0.5],
        [0.7, 1.0, 0.2],
        [0.9, 0.3, 0.8],
        [0.4, 0.9, 0.9],
        [1.0, 0.5, 0.3],
        [0.6, 0.6, 1.0],
    ]
)
noise = np.array([[generator.gauss(0, 0.1) for _ in range(6)] for _ in time])
sensors = sources @ effects.T + noise


def similarity(estimates, references):
    """Return the largest correlation of each reference with an estimate."""
    count = references.shape[1]
    matrix = correlation_matrix(np.column_stack([references, estimates]))
    return np.abs(matrix[:count, count:]).max(axis=1)


components = principal_component_analysis(sensors)
print("standard deviations of the components:", np.sqrt(components.variances).round(2))
reduced = components.scores[:, :3]
separated = independent_component_analysis(reduced)
for title, estimates in [("components", reduced), ("sources", separated.sources)]:
    values = similarity(estimates, sources)
    print(f"{title:10}", *(f"{n} {v:.2f}" for n, v in zip(names, values, strict=True)))


def stability(table):
    """Compare the sources of both halves, applied to the whole table."""
    halves = [independent_component_analysis(part) for part in np.array_split(table, 2)]
    first, second = ((table - half.mean) @ half.unmixing.T for half in halves)
    return similarity(second, first)


print("same in both halves:", np.sort(stability(reduced))[::-1].round(2))
other = independent_component_analysis(reduced, backend="picard")
print("same with Picard-O:", np.sort(similarity(other.sources, separated.sources))[::-1].round(2))
print("all six sensors:   ", np.sort(stability(sensors))[::-1].round(2))
```

### Results and example visualizations

The program prints:

```text
standard deviations of the components: [2.97 0.82 0.69 0.1  0.1  0.1 ]
components motor 0.64 valve 0.78 shocks 0.83
sources    motor 0.99 valve 0.99 shocks 0.99
same in both halves: [1. 1. 1.]
same with Picard-O: [1. 1. 1.]
all six sensors:    [1.   1.   1.   0.82 0.73 0.65]
```

#### The data

```{figure} assets/independent_component_analysis_data.svg
:alt: Six lines over six seconds, one per sensor. All show a similar mixture of a wave, steps, and single sharp pulses, with different proportions.

The first six seconds of the six sensors, drawn above each other.
```

**How to read the plot.** Each line is one sensor. All lines contain a wave, steps, and thin
pulses, but in different proportions: the pulses are
much higher in sensor 6 than in sensor 2. No sensor shows one source alone. That all lines look related does not tell how many
sources there are.

#### The separated sources

```{figure} assets/independent_component_analysis_advanced.svg
:alt: Six plots in two columns over six seconds. Left, the principal components: each one still contains waves, steps and pulses. Right, the independent components: a clean wave, clean steps, and single pulses, each nearly identical to the dotted true source.

Left: the three principal components, with the variance 1. Right: the three independent components and the true sources
(dotted). For the comparison, each was assigned to the source it resembles most, with the matching sign.
```

**How to read the plots.** Compare the columns. On the left, the first component is the sum that
all sensors share, and the others are differences. They are uncorrelated, but each one still
shows several sources at once. On the right, each plot shows one kind of signal, and the dotted
true source is almost covered by the line.

**What it means for the machine.** The first three standard deviations are far above the last
three, which equal the noise. So there are three sources. The correlations with the truth are
between 0.64 and 0.83 for the principal components, and 0.99 for the independent ones. With real
data, you cannot calculate these numbers. The check with two halves works there too, and it
gives 1.00 for all three. The second backend also finds the same sources.

With all six sensors at once, the function also returns six "sources", without an error. Three of
them agree completely between the halves. The other three are the normal "sources" from above and
contain only noise. Their correlations of 0.65 to 0.82 look high for pure noise, but each is the best of six matches. So only values very close to 1 confirm a source, and it is safer to remove the noise
first.

**Before you use this with your own data:**

- Count the sources first, and remove the components that contain only noise.
- Compare the sources of two halves of the data, and of both backends. Ignore those that change.
- Do not interpret the order, the sign, or the scale of a source.
- Ask whether the effects add up at the same moment. Sound in a room arrives with delays and
  echoes, and this method does not describe them.
- A source is a pattern with its own distribution. Whether it is the motor is for you to find
  out, for example by switching the motor off.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Hidden groups and sources](../../tutorials/tutorial-09-hidden-groups-and-sources.md): the signals
  behind mixed recordings.

## References and Further Reading

The tutorial by Hyvärinen and Oja explains the method and its limits. The article by Hyvärinen
from 1998 derives the contrast, and the one from 1999 FastICA. We read the tutorial, and in the two articles the sections that define the contrasts and the algorithm. The article by
Tichavský and others analyzes the accuracy of FastICA and its wrong results. The article
by Ablin and others defines Picard-O; the form {eq}`ica-distance` and the comparison are our own.

```{footbibliography}
```
