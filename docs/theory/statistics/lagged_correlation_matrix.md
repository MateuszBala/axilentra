# Lagged correlation matrix

## Overview

Some quantities react later than others: the water in a river rises hours after the rain. This method compares each quantity of a table with the others some
steps earlier or later. A large number at a delay of 3 steps suggests that one quantity follows the other after 3 steps.

The input is a table whose rows are equally spaced times. The *lag* is the number of rows between the two values. The result is a table of
[correlations](correlation_matrix.md) for each lag, between −1 and 1 and without a unit.

In Axilentra, the method identifier is `statistics.lagged_correlation_matrix`. The source catalog entry is
[C0316](../../IMPLEMENTATION_PROGRESS.md#c0316).
With one lag, the method also covers the entry [C0349](../../IMPLEMENTATION_PROGRESS.md#c0349).

## Axilentra usage

```python
from axilentra.statistics import lagged_correlation_matrix

# The second column repeats the first one a row later.
values = [[0, 0], [1, 0], [0, 1], [0, 0], [0, 0]]
result = lagged_correlation_matrix(values, 1)
assert result.shape == (2, 2)
assert result[1, 0] > 0.9
```

The full signature is `lagged_correlation_matrix(values, lag, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_{t,i}$ | Variable $i$ at the time $t$ | Numbers; shape $(n, p)$ with $n, p \ge 1$; rows ordered by time | Required |
| `lag` | $h$ | Rows between the later and the earlier value | Integer with $\lvert h \rvert \le n - 1$, or $k$ of them | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $R(h)$ | Correlations with the lag $h$ | Shape $(p, p)$, or $(k, p, p)$ for $k$ lags; no units | — |

## Mathematical formulation

Let $\bar x_i$ be the mean of variable $i$ over **all** times. For $0 \le h \le n - 1$ {footcite:p}`noble-time-series`,

$$
R_{ij}(h) = \frac{\sum_{t=1}^{n-h} (x_{t+h,i} - \bar x_i)(x_{t,j} - \bar x_j)}
{\sqrt{\sum_{t=1}^{n} (x_{t,i} - \bar x_i)^2}\, \sqrt{\sum_{t=1}^{n} (x_{t,j} - \bar x_j)^2}} , \qquad R(-h) = R(h)^\mathsf{T} .
$$ (lagged-definition)

**The sign.** For a positive lag, the row variable $i$ is the later one. A large $R_{ij}(3)$ suggests that $i$ follows $j$ after three steps.

For $h = 0$, this is the ordinary correlation matrix. The diagonal contains the *autocorrelations*: the correlation of each variable with its own past.

## Theory and mathematical reasoning

### The range

Divide the deviations of each variable by the root of their sum of squares, and call the results $z_{t,i}$. Then $R_{ij}(h) = \sum_t z_{t+h,i}\, z_{t,j}$. By the Cauchy–Schwarz inequality,

$$
\lvert R_{ij}(h) \rvert \le \sqrt{\sum_{t > h} z_{t,i}^2 \; \sum_{t \le n - h} z_{t,j}^2} \le 1 .
$$ (lagged-bound)

### Why a delayed copy gives less than 1

The denominator of {eq}`lagged-definition` uses all times, but the numerator has only $n - h$ terms. In {eq}`lagged-bound`, the first $h$ values of one variable and the last $h$ values of the other are missing. So
even an exact copy gives less than 1, unless the missing values equal the mean. For $h$ much smaller than $n$, the difference is small.

One could use only the overlapping rows for the means and the denominator: `cross_correlation_matrix(values[h:], values[:-h])` for $h > 0$. Then a copy gives 1. But each lag has its own means. Two variables that only rise in equal steps then have the correlation 1 for
every lag. With {eq}`lagged-definition`, 20 values on a line and $h = 5$ give 0.28.

### All lags together

Set $z_t = 0$ outside the observed times. For any vectors $a_1, \dots, a_m$,

$$
\sum_{i,j} a_i^\mathsf{T} R(i - j)\, a_j = \sum_s \Big( \sum_i a_i^\mathsf{T} z_{s+i} \Big)^2 \ge 0 .
$$ (lagged-psd)

So the matrices of all lags fit together like the correlations of one large table. Methods that predict a series from its past need this. Dividing by $n - h$ instead of $n$ can destroy it, and can even give numbers beyond ±1.

### False alarms from slow changes

Take two **independent** series of a certain kind (linear processes, without a trend). For a large $n$, $R_{12}(h)$ is approximately normal with the mean 0 and the variance {footcite:p}`noble-time-series`

$$
\frac1n \sum_{j=-\infty}^{\infty} \rho_1(j)\, \rho_2(j) ,
$$ (lagged-variance)

where $\rho_1$ and $\rho_2$ are their autocorrelations. If one of the series has none, this is $1/n$, and 5% of the results lie beyond the common limits $\pm 1.96/\sqrt n$.

If both change slowly, the variance is larger. Suppose each value is $\varphi$ times the previous one plus independent noise, with $\lvert \varphi \rvert < 1$. Then $\rho(j) = \varphi^{\lvert j \rvert}$, and the geometric series gives

$$
\sum_{j=-\infty}^{\infty} \varphi^{2 \lvert j \rvert} = \frac{1 + \varphi^2}{1 - \varphi^2} .
$$ (lagged-ar)

For $\varphi = 0.9$, this is 9.5. The standard deviation is about three times larger, and about half of the results lie beyond the common limits. More data do not help, because the limits
shrink as fast as the results.

## Properties, computational characteristics, and limitations

For $n$ times, $p$ variables, and $k$ lags:

| Property | Value |
| --- | --- |
| Time | $O(knp^2)$ |
| Auxiliary memory | $O(np + p^2)$ |
| Output | $kp^2$ numbers |
| Input dimensions | Exactly 2; give one series as a table with one column |
| Processes arrays in bulk | Yes; one matrix product per lag |

- **Large lags:** the results shrink roughly by the factor $1 - h/n$, and near $h = n - 1$ they depend on very few pairs.
- **Constant variable:** its row and column are `NaN`, without a warning.
- **Missing values:** a `NaN` or an infinity makes the row and the column of its variable `NaN` for every lag, because the mean is unknown.
- **Gaps in time:** the method counts rows, not hours. A removed row changes the meaning of the lag for all rows around it.
- **Other programs:** `ccf` in R uses the same sign and divisor. `ccf` in statsmodels has the same sign, but needs `adjusted=False` for the same divisor.

## When, where, and why to use the method

Use it when:

- quantities were measured together at equal intervals, and one can react later;
- you need the autocorrelations of several series.

Avoid it, or take care, when:

- the series have a trend or a common daily or yearly pattern. Many lags then give large numbers. Remove a trend, for example with differences, and a daily pattern by subtracting the mean of each hour of the day. Differences do not remove a daily pattern, and they can create new autocorrelations, so check the diagonal of $R(1)$ again;
- the series change slowly. Use the second example below;
- you search many lags. The largest of many numbers is usually too optimistic. Check it with later data;
- leading is to prove a cause. A third quantity can act on both, at different speeds.

## Illustrations of the theory

```{figure} assets/lagged_correlation_matrix_definition.svg
:alt: Left, two rows of eight squares for the earlier variable j and the later variable i. Lines connect square t of the lower row with square t plus 2 of the upper row; two squares at the start and two at the end have no partner. Right, two curves for 0 and 0.9 with the shares of results beyond the limits, against the number of data on a logarithmic axis. The first stays near 5 percent, the second near 50 percent.

Left: the pairs for the lag 2. Right: the share of false alarms of two independent series for $\varphi = 0$ and $\varphi = 0.9$, measured in simulations.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/dependence_methods.py).

## Worked practical example

### Problem statement

For five hours, the temperature level outside was 1, 2, 3, 4, 5, and the power of an air conditioner was 5, 2, 1, 4, 3 kW. What are the correlations with a lag of one hour? The data are constructed for this example.

### Mathematical setup

Variable 1 is the temperature and variable 2 the power, with $n = 5$ and $h = 1$. Apply {eq}`lagged-definition`.

### Step-by-step mathematical solution

1. Both means are 3. The deviations are $a = (-2, -1, 0, 1, 2)$ and $b = (2, -1, -2, 1, 0)$. Both sums of squares are 10, so every denominator is 10.
2. $R_{11}(1)$, the temperature with itself an hour earlier: $(-1)(-2) + 0 \cdot (-1) + 1 \cdot 0 + 2 \cdot 1 = 4$, divided by 10 is 0.4.
3. $R_{12}(1)$, the temperature after the power: $(-1) \cdot 2 + 0 \cdot (-1) + 1 \cdot (-2) + 2 \cdot 1 = -2$, so −0.2.
4. $R_{21}(1)$, the power after the temperature: $(-1)(-2) + (-2)(-1) + 1 \cdot 0 + 0 \cdot 1 = 4$, so 0.4.
5. $R_{22}(1)$: $(-1) \cdot 2 + (-2)(-1) + 1 \cdot (-2) + 0 \cdot 1 = -2$, so −0.2.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import lagged_correlation_matrix

hours = [[1, 5], [2, 2], [3, 1], [4, 4], [5, 3]]  # temperature, power
later, earlier = lagged_correlation_matrix(hours, [1, -1])
print("lag  1:", later.round(2).tolist())
print("lag -1:", earlier.round(2).tolist())

np.testing.assert_allclose(later, [[0.4, -0.2], [0.4, -0.2]])
np.testing.assert_array_equal(earlier, later.T)
```

### Results and example visualizations

The program prints:

```text
lag  1: [[0.4, -0.2], [0.4, -0.2]]
lag -1: [[0.4, 0.4], [-0.2, -0.2]]
```

```{figure} assets/lagged_correlation_matrix_example.svg
:alt: Two lines over five hours, the temperature and the power. Below them, four products of the power with the temperature one hour earlier: 2, 2, 0, 0.

Top: both quantities. Bottom: the four products of the deviations for $R_{21}(1)$, the power after the temperature. Their sum is 4.
```

**How to read the figure.** Each product uses the power of an hour and the temperature of the hour before. The first power value has no partner. Five hours are only enough to
show the calculation, not to find a relation.

## Advanced example: are two sensors related?

### Problem statement

Two sensors measured slowly changing quantities at 500 times. An engineer computes the correlations for the lags from −20 to 20 and finds that many are beyond the limits for chance. Are the sensors related?

The simple example only showed the calculation. Here, the method gives misleading numbers, and the data must be prepared first. The data are simulated: the sensors are **independent**.

### Mathematical setup

Each value is 0.9 times the previous one plus normal noise. The common limit is $1.96/\sqrt{500} = 0.088$. Then estimate $\varphi$ of each series from the diagonal of $R(1)$, subtract $\varphi$ times the
previous deviation, and repeat the calculation with these *residuals*. Repeat everything with 200 new data sets.

### Step-by-step mathematical solution

By {eq}`lagged-variance` and {eq}`lagged-ar`, the standard deviation of each number is about $\sqrt{9.53/500} = 0.138$. The common limit is only $0.088/0.138 = 0.63$ standard deviations away. A normal variable is beyond that
with a probability of about 53%.

The residuals of such a series are the noise, which has no autocorrelation. For them, {eq}`lagged-variance` gives $1/n$, so 5% are expected.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import lagged_correlation_matrix


def simulate(generator, count=500):
    """Draw two independent series that change slowly."""
    noise = generator.normal(size=(count + 200, 2))
    values = np.zeros_like(noise)
    for t in range(1, len(noise)):
        values[t] = 0.9 * values[t - 1] + noise[t]
    return values[200:]


def remove_past(values):
    """Subtract the part that follows from the previous value."""
    factors = np.diagonal(lagged_correlation_matrix(values, 1))
    deviations = values - values.mean(axis=0)
    return deviations[1:] - factors * deviations[:-1]


lags = range(-20, 21)
limit = 1.96 / 500**0.5
sensors = simulate(np.random.default_rng(1))
before = lagged_correlation_matrix(sensors, lags)[:, 0, 1]
after = lagged_correlation_matrix(remove_past(sensors), lags)[:, 0, 1]
for name, result in (("sensors", before), ("residuals", after)):
    beyond = (abs(result) > limit).sum()
    print(f"{name:9}  largest {abs(result).max():.2f}, beyond the limit {beyond} of {len(lags)}")

shares = []
for seed in range(200):
    repeated = simulate(np.random.default_rng([2, seed]))
    for data in (repeated, remove_past(repeated)):
        shares.append((abs(lagged_correlation_matrix(data, lags)[:, 0, 1]) > limit).mean())
print(f"200 data sets: sensors {np.mean(shares[::2]):.0%}, residuals {np.mean(shares[1::2]):.0%}")
```

### Results and example visualizations

The program prints:

```text
sensors    largest 0.18, beyond the limit 27 of 41
residuals  largest 0.09, beyond the limit 2 of 41
200 data sets: sensors 49%, residuals 5%
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/lagged_correlation_matrix_data.svg
:alt: Two irregular lines over 500 times. Both stay above or below 0 for longer periods.

Both sensors. Each stays above or below its mean for a while.
```

**How to read the figure.** Whenever two such periods overlap by chance, many neighboring lags give similar numbers. The 41 results are therefore not 41 independent confirmations.

#### Before and after the preparation

```{figure} assets/lagged_correlation_matrix_advanced.svg
:alt: Two plots of the correlation against the lag from minus 20 to 20, with dashed limits at plus and minus 0.088. Left, for the sensors, the values form a smooth wave, and most of them are beyond the limits. Right, for the residuals, the values change irregularly, and two are slightly beyond a limit.

Correlations of the sensors (left) and of the residuals (right). The dashed lines are the limits $\pm 1.96/\sqrt n$.
```

**What this means for the decision.** There is no evidence that the sensors are related. The numbers beyond the limits come from the slow changes of each sensor. After removing them, two of 41 lags are beyond the limit, as many
as expected by chance.

In the 200 data sets, the raw series give a false alarm for about half of the lags, as {eq}`lagged-variance` predicts, and the residuals for about 5%.

**Before you use this with your own data:**

- Look at the diagonal of $R(1)$ first. If both numbers are large, the common limits are wrong.
- This preparation fits series whose past acts mainly through the previous value. Check that the residuals have small autocorrelations.
- Remove trends before you estimate $\varphi$.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Finding relations with a delay](../../tutorials/tutorial-13-relations-with-a-delay.md):
  the delay between two quantities, and false alarms from slow changes.

## References and Further Reading

The course notes of Noble define the estimator (section 6.3) and state the variance for independent series (theorem 6.9), without a proof. The simulations above agree with it.

```{footbibliography}
```
