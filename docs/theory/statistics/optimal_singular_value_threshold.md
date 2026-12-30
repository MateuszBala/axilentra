# Optimal singular value threshold

## Overview

Noisy data have more patterns than the truth behind them: noise adds small singular values. This method computes the limit that separates them. If the noise is equally strong everywhere, singular values at or above the limit are worth keeping. The
smaller ones contain mostly noise.

The input is a matrix and, if known, the size of the noise. The result is one number in the unit of the data. You then keep the patterns above it, with a [low-rank approximation](low_rank_approximation.md).

You need the [singular value decomposition](singular_value_decomposition.md).

In Axilentra, the method identifier is `statistics.optimal_singular_value_threshold`. The source catalog entry is
[E0280](../../IMPLEMENTATION_PROGRESS.md#e0280).

## Axilentra usage

```python
from axilentra.statistics import (
    low_rank_approximation,
    optimal_singular_value_threshold,
    singular_value_decomposition,
)

values = [[10, 0, 0], [0, 1, 0], [0, 0, 1]]
threshold = optimal_singular_value_threshold(values)
sizes = singular_value_decomposition(values).singular_values
rank = int((sizes >= threshold).sum())
assert rank == 1
cleaned = low_rank_approximation(values, rank)
```

The full signature is `optimal_singular_value_threshold(values, *, noise_level=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $Y$ | Data | Finite numbers; shape $(m, n)$ | Required |
| `noise_level` | $\sigma$ | Standard deviation of the noise in one element | Positive finite number; unit of the data | `None`: estimated from the data |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $\tau$ | Smallest singular value to keep | Number of at least 0; unit of the data | — |

## Mathematical formulation

The model of the data is

$$
Y = X + \sigma Z .
$$ (threshold-model)

$X$ is the *signal*, a matrix of low rank. The elements of $Z$ are independent, with mean 0 and standard deviation 1, and $\sigma$ is the *noise level*. The noise has the same distribution everywhere, without heavy tails: its fourth moment is finite. The theory describes growing matrices with a fixed number of patterns. Let $N$ be the larger one of the numbers of rows and columns, and
$\beta$ the smaller one divided by the larger one, so $0 < \beta \le 1$.

If the noise level is known, the threshold is {footcite:p}`gavish-2014`

$$
\tau = \lambda(\beta) \sqrt{N}\, \sigma, \qquad
\lambda(\beta) = \sqrt{2 (\beta + 1) + \frac{8 \beta}{\beta + 1 + \sqrt{\beta^2 + 14 \beta + 1}}} .
$$ (threshold-known)

For square matrices, $\lambda(1) = 4/\sqrt 3 \approx 2.309$. For large matrices, this threshold gives the smallest squared error among all thresholds, whatever the signal is.

If the noise level is unknown, it is estimated from the median $s_\text{med}$ of all $\min(m, n)$ singular values:

$$
\hat\sigma = \frac{s_\text{med}}{\sqrt{N \mu_\beta}}, \qquad \tau = \frac{\lambda(\beta)}{\sqrt{\mu_\beta}}\, s_\text{med} .
$$ (threshold-unknown)

Here, $\mu_\beta$ is the median of the Marchenko–Pastur distribution, defined below. For square matrices, $\tau = 2.858\, s_\text{med}$.

## Theory and mathematical reasoning

### Singular values of noise

For a large matrix of pure noise, the squares of the singular values, divided by $N \sigma^2$, follow the *Marchenko–Pastur distribution*. It lies between $(1 - \sqrt\beta)^2$ and $(1 + \sqrt\beta)^2$ and has the density

$$
f(t) = \frac{\sqrt{\big((1 + \sqrt\beta)^2 - t\big)\big(t - (1 - \sqrt\beta)^2\big)}}{2 \pi \beta t} .
$$ (threshold-density)

So noise alone gives singular values of up to about $(1 + \sqrt\beta) \sqrt{N} \sigma$. A signal with few patterns changes only few singular values, so the median still shows the noise. This gives {eq}`threshold-unknown`.

In the freely available versions of both cited articles, the factor $\beta$ is missing in the denominator of {eq}`threshold-density`. Without it, the total would be $\beta$ instead of 1. The published table of $\lambda(\beta)/\sqrt{\mu_\beta}$ agrees with the formula used here, up to 0.001.

### Why the limit is above the noise

A singular value just above the noise is still not useful. Let $x \sqrt{N} \sigma$ be a singular value of the signal. In a large matrix, it appears in the data as $y \sqrt{N} \sigma$ with

$$
y^2 = \Big(x + \frac 1x\Big)\Big(x + \frac \beta x\Big) \qquad \text{for } x > \beta^{1/4} .
$$ (threshold-inflation)

It is larger than $x$, and the singular vectors are turned by the noise. Removing the pattern gives the squared error $x^2$, and keeping it gives $y^2 + x^2 - 2 y\, \eta(y)$. Here, $\eta(y)$ is the best possible weight of the pattern, see
[optimal shrinkage](singular_value_shrinkage.md). So keeping it pays off if $y \le 2 \eta(y)$. The equation $y = 2\eta(y)$ becomes

$$
\tfrac 34 y^4 - 2 (\beta + 1) y^2 + (1 - \beta)^2 = 0 ,
$$ (threshold-equation)

and its larger solution is $y = \lambda(\beta)$.

### The median

The substitution $t = 1 + \beta + 2 \sqrt\beta \cos\theta$ turns the integral of {eq}`threshold-density` into one of a smooth function. Newton's method then finds $\mu_\beta$ in at most five steps. For $\beta = 1$, $\mu_1 = 0.6528$, and for very long tables, $\mu_\beta$ approaches 1.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(mn \min(m, n))$; for a known noise level, only a check of the data |
| Auxiliary memory | $O(mn)$ |
| Input dimensions | Exactly 2 |
| Processes arrays in bulk | Yes |

- **Large matrices:** the theory holds for large matrices with few patterns. In a small matrix, the signal increases the median, and the estimated noise is too large.
- **Equal, independent noise:** noise that differs between columns, or changes slowly along them, looks like patterns. See the advanced example.
- **Heavy tails:** the median does not protect from extreme values. They create patterns above the threshold.
- **One row or one column:** the only singular value is also the median and always below the threshold. The function therefore raises `ValueError`. With `noise_level`, it works.
- **Data without noise:** if more than half of the singular values are 0, the threshold is 0 up to rounding. The number of patterns above it is then arbitrary.
- **The mean is not subtracted.** A large mean counts as one pattern.

## When, where, and why to use the method

Use it when:

- a table is a sum of few patterns and of similar, independent errors;
- the number of patterns is unknown, and a rule without a choice is needed.

Avoid it, or take care, when:

- an estimate of the signal is the only aim. The [optimal shrinkage](singular_value_shrinkage.md) is more accurate for large matrices;
- the columns have different units or errors. Divide each by its error first, and multiply the
  columns of the approximation by the errors afterwards;
- the table has only a few rows or columns.

## Illustrations of the theory

```{figure} assets/optimal_singular_value_threshold_definition.svg
:alt: Histogram of the singular values of noise between 0 and 2, with the curve of the theory on top of it. Vertical lines mark the median at 0.81, the largest value of noise at 2, and the threshold at 2.31.

Singular values of a square matrix of noise with 1000 rows, divided by $\sqrt{N} \sigma$.
```

**How to read the figure.** The threshold is about 15% above the largest singular value of noise. Patterns between the two lines exist, but keeping them increases the error.

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/low_rank_methods.py).

## Worked practical example

### Problem statement

A table of three sensors and three channels has the values 10, 1, and 1 on its diagonal and 0 elsewhere. Which patterns should be kept if the noise level is unknown? The data are constructed so that the singular values are visible.
A real table should be much larger.

### Mathematical setup

The singular values are 10, 1, and 1, and $\beta = 3/3 = 1$. Apply {eq}`threshold-unknown`.

### Step-by-step mathematical solution

1. The median of 10, 1, 1 is $s_\text{med} = 1$.
2. $\lambda(1) = \sqrt{4 + 8 / (2 + \sqrt{16})} = \sqrt{16/3} = 2.3094$.
3. With $\mu_1 = 0.65278$, the factor is $2.3094 / \sqrt{0.65278} = 2.8584$.
4. $\tau = 2.8584 \cdot 1$. Only the singular value 10 is above it.
5. The estimated noise level is $\hat\sigma = 1 / \sqrt{3 \cdot 0.65278} = 0.715$.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.statistics import optimal_singular_value_threshold

table = np.diag([10, 1, 1])
threshold = optimal_singular_value_threshold(table)
print(f"threshold: {threshold:.4f}")
print(f"threshold for the noise level 0.715: {optimal_singular_value_threshold(table, noise_level=0.715):.2f}")

assert math.isclose(threshold, 2.8584, abs_tol=1e-4)
```

### Results and example visualizations

The program prints:

```text
threshold: 2.8584
threshold for the noise level 0.715: 2.86
```

```{figure} assets/optimal_singular_value_threshold_example.svg
:alt: Three bars with the heights 10, 1, and 1. A dashed line at 2.86 separates the first bar from the other two.

Only the first singular value is above the threshold.
```

**How to read the figure.** Keep the bars that reach the dashed line.

## Advanced example: patterns that do not exist

### Problem statement

50 sensors record 200 values each. All sensors follow **one** common pattern. The errors of the sensors differ: the best one has the standard deviation 1, and the worst one 10. How many patterns does the threshold find?

The simple example used the method as intended. Here, one of its assumptions is wrong. The data are simulated, so the right answer is known: one.

### Mathematical setup

The signal has one singular value of 60. Compare three tables: with equal errors of the size 1, with unequal errors, and with unequal errors after each column was divided by the error of its sensor. Then repeat the count for 100 tables of pure noise.

### Step-by-step mathematical solution

For equal errors, noise gives singular values of up to about $\sqrt{200} + \sqrt{50} = 21.2$, and the threshold is about 25. The signal with 60 is clearly above it.

For unequal errors, the few worst sensors give much larger singular values than the others. The median describes the typical sensors, so the worst ones look like additional patterns.

Division by the known errors makes them equal. It also changes the signal, but not its rank.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import optimal_singular_value_threshold, singular_value_decomposition


def count_patterns(table):
    """Count the singular values at or above the threshold."""
    sizes = singular_value_decomposition(table).singular_values
    return int((sizes >= optimal_singular_value_threshold(table)).sum())


generator = np.random.default_rng(7)
times = generator.normal(size=200)
signal = 60 * np.outer(times / np.linalg.norm(times), np.full(50, 50**-0.5))
errors = np.logspace(0, 1, 50)  # one standard deviation per sensor, from 1 to 10

noise = generator.normal(size=(200, 50))
tables = {
    "equal errors": signal + noise,
    "unequal errors": signal + errors * noise,
    "divided by errors": (signal + errors * noise) / errors,
}
for name, table in tables.items():
    print(f"{name:18} {count_patterns(table):2} patterns")

print("tables without a signal, mean number of patterns:")
repeated = generator.normal(size=(100, 200, 50))
changes = {"equal errors": lambda x: x, "unequal errors": lambda x: x * errors,
           "slow changes": lambda x: x.cumsum(axis=0)}  # fmt: skip
means = {name: np.mean([count_patterns(change(x)) for x in repeated])
         for name, change in changes.items()}  # fmt: skip
for name, mean in means.items():
    print(f"{name:18} {mean:4.1f}")
```

### Results and example visualizations

The program prints:

```text
equal errors        1 patterns
unequal errors     13 patterns
divided by errors   1 patterns
tables without a signal, mean number of patterns:
equal errors        0.0
unequal errors     12.9
slow changes       14.0
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/optimal_singular_value_threshold_data.svg
:alt: Two colored grids with 200 rows and 50 columns. With equal errors, all columns look alike. With unequal errors, the columns on the right are much more irregular than those on the left.

The table with equal and with unequal errors. The sensors are ordered from the best to the worst.
```

**How to read the figure.** In the right table, a few columns dominate. This is the first thing to look for in your own data.

#### The singular values

```{figure} assets/optimal_singular_value_threshold_advanced.svg
:alt: Three plots of 50 decreasing singular values with a dashed threshold. With equal errors, one point is far above the line and the others are below. With unequal errors, a smooth curve crosses the line, and many points are above. After division by the errors, one point is above the line.

Singular values and the threshold. Orange points are kept.
```

**What this means for the decision.** With unequal errors, the method reports patterns that do not exist. After each column is divided by its error, it finds the one real pattern.

The warning sign is in the middle plot: the singular values cross the threshold without a gap. For the right kind of noise, there is a clear step.

**Before you use this with your own data:**

- Compare the errors of the columns, for example from repeated measurements, and divide by them. The standard deviation of a column is no substitute: it also contains the signal. Multiply the columns of the approximation by the errors afterwards.
- Look at the noise along the rows. Slow changes also create false patterns.
- Expect a clear gap at the threshold. If there is none, do not trust the number.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Finding a simple structure in tables](../../tutorials/tutorial-14-simple-structure-in-tables.md):
  the number of patterns in a noisy table.

## References and Further Reading

Both articles contain the threshold, the estimated noise level, and the behavior of large matrices {eq}`threshold-inflation` {footcite:p}`gavish-2017`. That {eq}`threshold-equation` has the solution {eq}`threshold-known` follows by solving a quadratic equation for $y^2$.

```{footbibliography}
```
