# Minimum covariance determinant

## Overview

A few wrong values can change the mean and the covariance matrix completely. The minimum
covariance determinant (MCD) describes the majority of the data instead: it looks for the
half of the observations that lie closest together, and measures the distance of every
observation from it. Observations with a large distance are possible outliers.

The input is a table with one observation per row. The result contains a center, a
covariance matrix, the distances, and the information which observations were used.

You need the [covariance matrix](covariance_matrix.md). Determinants are explained below.

In Axilentra, the method identifier is `statistics.minimum_covariance_determinant` and the
source catalog entry is [C0391](../../IMPLEMENTATION_PROGRESS.md#c0391).

## Axilentra usage

The function needs SciPy, which the `scipy` extra installs:

```bash
python -m pip install "axilentra[scipy]"
```

```python
from axilentra.statistics import minimum_covariance_determinant

table = [[0, 0], [1, 0], [0, 1], [1, 1], [2, 1], [1, 2], [2, 2], [90, 9]]
result = minimum_covariance_determinant(table)
assert result.location.tolist() == [1, 1]
assert result.support.tolist() == [True] * 7 + [False]
```

The full signature is `minimum_covariance_determinant(values, *, seed=0, backend=None)`. See
the [API reference](../../api/statistics.md) for accepted types and errors. The function is
available from version 0.3.0.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_{ij}$ | Variable $j$ of observation $i$ | $n$ rows and $p$ columns of finite numbers, $n > p$ | Required |
| `seed` | Not applicable | Start of the random numbers for the search | Integer $\ge 0$ | `0`; equal seeds give equal results |
| `backend` | Not applicable | Implementation that performs the calculation | `"scipy"` | `None`: `"scipy"` |
| `result.location` | $\hat{\mu}$ | Center | $p$ numbers in the units of the variables | — |
| `result.covariance` | $\hat{\Sigma}$ | Covariance matrix | $p \times p$; product of the units of two variables | — |
| `result.distances` | $D_i$ | Distance of observation $i$ from the center | $n$ numbers $\ge 0$, no unit | — |
| `result.support` | $w_i$ | Whether observation $i$ was used | $n$ truth values | — |

## Mathematical formulation

The distance of $x$ from a center $\mu$, measured with a covariance matrix $\Sigma$, is

$$
D(x; \mu, \Sigma) = \sqrt{(x - \mu)^\top \Sigma^{-1} (x - \mu)} .
$$ (mcd-distance)

For one variable, this is $|x - \mu|$ divided by the standard deviation. The estimate has two
steps {footcite:p}`hubert-2017`:

1. Among all subsets of $h = \lfloor (n + p + 1) / 2 \rfloor$ observations, take the one whose
   covariance matrix has the smallest determinant. Its mean is $\hat{\mu}_0$. Its covariance
   matrix, multiplied by $c(h/n)$, is $\hat{\Sigma}_0$.
2. Let $w_i = 1$ if $D(x_i; \hat{\mu}_0, \hat{\Sigma}_0)^2 \le \chi^2_{p;\,0.975}$, and otherwise
   $w_i = 0$. The mean of the observations with $w_i = 1$ is $\hat{\mu}$. Their covariance matrix,
   multiplied by $c(0.975)$, is $\hat{\Sigma}$.

Covariance matrices are divided by the number of observations used. $\chi^2_{p;\,a}$ is the
quantile of the chi-squared distribution with $p$ degrees of freedom at the level $a$, and

$$
c(a) = \frac{a}{F_{p+2}(\chi^2_{p;\,a})}
$$ (mcd-factor)

with the distribution function $F_{p+2}$ for $p + 2$ degrees of freedom.

## Theory and mathematical reasoning

### Why the determinant

The points with the same distance {eq}`mcd-distance` form an ellipse, or an ellipsoid. Its
volume is proportional to $\sqrt{\det \Sigma}$. A small determinant therefore means that the
observations fill a small volume. Including a distant outlier increases the volume, so the
best subset avoids outliers as long as enough other observations remain.

### Why about half

With $h$ observations in the subset, up to $n - h$ outliers can be left out. A subset must be a
majority, since otherwise the outliers themselves could form it. The value of $h$ above
tolerates the most outliers.

### Why the factors

The $h$ observations closest to the center vary less than all of them. For normal data,
$D^2$ follows the chi-squared distribution with $p$ degrees of freedom. The factor
{eq}`mcd-factor` is the ratio between the covariance of all normal data and of the share
$a$ closest to the center.

### Why a second step

Half of the good observations are not used in step 1, which makes it imprecise. Step 2 adds
all observations that fit the first estimate. For normal data, this is about 97.5% of them.

### The search

Trying all subsets is only possible for tiny tables. The FAST-MCD algorithm uses a
*concentration step*: calculate the distances from the current estimate, and take the $h$
closest observations as the next subset. The determinant never increases
{footcite:p}`hubert-2017`. The steps end in a subset that they cannot improve, but another
start could lead to a better one. Axilentra does the following:

1. Draw 500 random subsets of $p + 1$ observations, and apply two concentration steps to
   each. Tables with more than 1500 rows are represented by 1500 random rows here.
2. Continue the 10 best candidates with all rows until the determinant stops decreasing, and
   keep the best result.

The small size of the first subsets matters. If 40% of the observations are outliers, a
subset of 4 has none with the probability $0.6^4 \approx 13\%$. A random half of 100
observations practically always contains some. scikit-learn 1.10 starts from random halves.
In our simulations with 40% of outliers in one distant cluster and 5 variables, it always
returned an estimate that included them. This is why Axilentra has its own search.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ observations and $p$ variables | $O(np^2)$ per concentration step, with at least 1000 steps on up to 1500 rows |
| Auxiliary memory | $O(np)$ |
| Input dimensions | 2 |
| Processes arrays in bulk | Yes; a loop runs over the random starts, not over the observations |

- **Missing values and infinities:** they raise `ValueError`.
- **Enough data:** $n > p$ is required, and $n \ge 5p$ is recommended
  {footcite:p}`hubert-2017`.
- **No volume:** if at least $h$ observations share the value of a variable, or lie on a line
  or plane, the smallest determinant is 0. The function then raises `ValueError`. The same can happen for slightly
  fewer than $h$ such observations, if only they remain after the reweighting.
- **Almost dependent variables:** a variable counts as dependent if the others explain its variance up
  to a share of $10^{-12}$. If two variables are almost equal, replace one of them by their
  difference, which contains the same information.
- **Units:** changing the unit of a variable changes the result accordingly, and not which
  observations are used.
- **Randomness:** the search can miss the best subset. Try several values of `seed`. If the
  result changes clearly, the data have no distinct majority.
- **Small samples:** there is no additional correction for small samples. For normal data,
  more than 2.5% of the observations are then left out.
- **Execution:** the calculation runs on the CPU and needs all data in memory. There is no
  streaming interface.

## When, where, and why to use the method

Use the method when:

- a table can contain errors or a second, smaller group;
- you look for unusual combinations of values. Each value can be normal on its own.

Avoid it, or take care, when:

- half or more of the observations are unusual. The method then describes them;
- the data form several groups of similar size, or are strongly skewed. The threshold assumes
  approximately normal data;
- there are many variables compared with the observations. Use the
  [Ledoit–Wolf estimate](ledoit_wolf_covariance.md), which does not resist outliers.

An observation with a large distance is not necessarily wrong. Check it before you remove it.

## Illustrations of the theory

```{figure} assets/mcd_definition.svg
:alt: Two plots. Left, 70 points along a rising ellipse and a cluster of 30 points to the lower right. The dashed ellipse of the usual covariance matrix covers both groups. The solid ellipse of the MCD covers only the larger group. Right, the distances of all observations. With the usual estimate, all outliers stay below the threshold 2.7. The MCD distances of the 30 outliers lie far above it.

Simulated data with 30% of outliers. Left: the ellipses that should contain 97.5% of normal
data. Right: with the usual estimate, no outlier exceeds the threshold, because the outliers
have changed the estimate itself.
```

The figures on this page are calculated with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/covariance_estimates.py).

## Worked practical example

### Problem statement

Five deliveries took 10, 11, 12, 14, and 50 minutes. Which of them are unusual, and how long
does a usual delivery take? The data are constructed for this example.

### Mathematical setup

There is $p = 1$ variable with $n = 5$ values, so $h = \lfloor 7 / 2 \rfloor = 3$. The covariance
matrix is a single number, the variance.

### Step-by-step mathematical solution

*Step 1.* For one variable, the best subset consists of neighboring values:

| Subset | Mean | Variance |
| --- | --- | --- |
| 10, 11, 12 | 11 | 0.667 |
| 11, 12, 14 | 12.33 | 1.556 |
| 12, 14, 50 | 25.33 | 304.9 |

The first subset is the best. With $a = 3/5$, $\chi^2_{1;\,0.6} = 0.708$ and
$F_3(0.708) = 0.129$, so $c = 0.6 / 0.129 = 4.66$ and $\hat{\Sigma}_0 = 4.66 \cdot 0.667 = 3.11$.

*Step 2.* The threshold is $\chi^2_{1;\,0.975} = 5.02$. The value 14 has the squared distance
$3^2 / 3.11 = 2.9$ and is used. The value 50 has $39^2 / 3.11 = 489$ and is not. The mean of the
four others is $\hat{\mu} = 11.75$, and their variance is

$$
\frac{1.75^2 + 0.75^2 + 0.25^2 + 2.25^2}{4} = 2.1875 .
$$

With $c(0.975) = 0.975 / F_3(5.02) = 1.175$, the result is $\hat{\Sigma} = 2.57$. The delivery of
50 minutes has the distance $(50 - 11.75) / \sqrt{2.57} = 23.9$. A usual delivery takes about 12
minutes; the mean of all five is 19.4 minutes.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import minimum_covariance_determinant

minutes = [[10], [11], [12], [14], [50]]

result = minimum_covariance_determinant(minutes)
print("used:", result.support.tolist())
print(f"center {result.location[0]:.2f}, variance {result.covariance[0, 0]:.2f}")
print("distances:", result.distances.round(1))

# Compare with the solution above; it was rounded to three digits.
assert result.support.tolist() == [True, True, True, True, False]
np.testing.assert_allclose(result.location, 11.75, rtol=1e-14)
np.testing.assert_allclose(result.covariance, 2.57, rtol=2e-3)
np.testing.assert_allclose(result.distances[-1], 23.9, rtol=3e-3)
```

The example needs the `scipy` extra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
used: [True, True, True, True, False]
center 11.75, variance 2.57
distances: [ 1.1  0.5  0.2  1.4 23.9]
```

The numbers agree with the solution above.

```{figure} assets/mcd_example.svg
:alt: Two rows with the five values as points. In the upper row, the mean 19.4 with a bar of two standard deviations covers a wide range, from below 0 to 50. In the lower row, the MCD center 11.75 with a short bar covers only the four usual values.

Center and two standard deviations in each direction. The unusual delivery moves the mean
away from all other values. The MCD ignores it.
```

**How to read the figure.** Both rows show the same five deliveries as gray points. The diamond
above them is the center, and the bar extends two standard deviations to each side. For normal
data, it would contain about 95% of the values:

| Row | Center | Standard deviation | Bar |
| --- | --- | --- | --- |
| mean (divisor $n$) | 19.4 | 15.4 | −11.3 to 50.1 |
| MCD | 11.75 | 1.6 | 8.5 to 15.0 |

Check two things: whether the diamond lies among the points, and which points the bar covers.

**What this means for the deliveries.** In the upper row, the diamond lies in the gap between
14 and 50, where no delivery was. The bar even contains negative times, which are impossible,
and it just reaches the 50 minutes. Judged by this row, the long delivery would not be unusual:
it has widened the bar that should reveal it.

In the lower row, the diamond lies among the four short deliveries, and the bar covers only
them. The 50 minutes lie far outside, 23.9 standard deviations from the center. So plan with
about 12 minutes, and find out separately what happened on the long delivery. The figure shows
that it is unusual, not why. With only five values, the exact ends of the bar are uncertain.

## Advanced example: 300 measurements of a pump

### Problem statement

A pump reports its temperature (°C), pressure (bar), flow (liters per minute), and vibration
(mm/s) once per hour. In the last 45 of 300 hours, a partly blocked filter reduced the flow by 30
liters per minute and raised the pressure by 0.3 bar. A limit for each
single sensor misses almost all of these hours. Can the method find them, and how many false alarms does it cause?

The data are simulated, so it is known which hours are faulty. The four variables follow a common
load of the pump. Unlike in the first example, the variables have different units, they are
correlated, and one of them is skewed: vibration has many small and a few large values.

### Mathematical setup

There are $n = 300$ observations and $p = 4$ variables. The threshold for the distance is
$\sqrt{\chi^2_{4;\,0.975}} = \sqrt{11.14} = 3.34$. The different units need no preparation, because
the distances do not depend on them.

The skewness does. The threshold assumes approximately normal data, and the logarithm of the
vibration is normal here. With real data, compare a histogram of the variable and of its logarithm.

### Step-by-step mathematical solution

*Why single sensors do not show the fault.* In the simulation, the load has the standard deviation
1. It contributes 15 and the noise 5 to the deviation of the flow, together
$\sqrt{15^2 + 5^2} = 15.8$. For the pressure, it is $\sqrt{0.5^2 + 0.15^2} = 0.52$. The fault changes the
flow by $30 / 15.8 = 1.9$ and the pressure by $0.3 / 0.52 = 0.6$ standard deviations. Both are common
values.

*Why the combination shows it.* Pressure and flow normally rise together. Here, one rises and the
other falls. Let $a = (4, 0.5, 15, 0.3)$ be the effects of the load and
$d = (3^2, 0.15^2, 5^2, 0.8^2)$ the variances of the noise. The covariance matrix is
$\Sigma = \operatorname{diag}(d) + a a^\top$. For the shift $s = (0, 0.3, -30, 0)$, the squared distance
{eq}`mcd-distance` is

$$
s^\top \Sigma^{-1} s
= \sum_j \frac{s_j^2}{d_j} - \frac{\bigl(\sum_j a_j s_j / d_j\bigr)^2}{1 + \sum_j a_j^2 / d_j}
= 40 - \frac{(-11.33)^2}{23.03} = 34.4 .
$$

The distance is 5.9, well above 3.34. The noise of each hour adds $p = 4$ to the squared distance on
average, so a typical faulty hour has a distance of about $\sqrt{34.4 + 4} = 6.2$.

*How many false alarms to expect.* For normal data, 2.5% of the 255 correct hours exceed the
threshold, about 6.

### Reproduction with Python and Axilentra

```python
import math
import random

import numpy as np

from axilentra.statistics import covariance_matrix, minimum_covariance_determinant, zscore

generator = random.Random(1)
hours = []
for hour in range(300):
    load = generator.gauss(0, 1)
    pressure = 5 + 0.5 * load + generator.gauss(0, 0.15)
    flow = 120 + 15 * load + generator.gauss(0, 5)
    temperature = 60 + 4 * load + generator.gauss(0, 3)
    vibration = math.exp(0.3 * load + generator.gauss(0, 0.8))
    if hour >= 255:
        flow -= 30
        pressure += 0.3
    hours.append([temperature, pressure, flow, vibration])
raw = np.array(hours)
prepared = raw.copy()
prepared[:, 3] = np.log(raw[:, 3])

threshold = 3.34
deviations = prepared - prepared.mean(axis=0)
inverse = np.linalg.inv(covariance_matrix(prepared))
robust = minimum_covariance_determinant(prepared)
robust_raw = minimum_covariance_determinant(raw)
alarms = {
    "single sensors": (np.abs(zscore(prepared, axis=0)) > 3).any(axis=1),
    "usual distance": np.sum(deviations @ inverse * deviations, axis=1) > threshold**2,
    "MCD, raw": robust_raw.distances > threshold,
    "MCD, logarithm": robust.distances > threshold,
}
for name, alarm in alarms.items():
    print(f"{name:15} found {alarm[255:].sum():2} of 45, false alarms {alarm[:255].sum():2} of 255")

# Compare with the solution above; the estimate and the hours are random.
assert abs(np.median(robust.distances[255:]) - 6.2) < 0.5
print(f"median distance of the faulty hours: {np.median(robust.distances[255:]):.1f}")

# Another random search leads to the same alarms.
again = minimum_covariance_determinant(prepared, seed=1)
assert ((again.distances > threshold) == alarms["MCD, logarithm"]).all()
```

### Results and example visualizations

#### The data

```{figure} assets/mcd_data.svg
:alt: Four rows of plots for temperature, pressure, flow, and vibration over 300 hours, each with a histogram. The faulty hours 256 to 300 are marked. Their temperature, pressure, and vibration look like those of the other hours. Their flow is lower on average, but overlaps with the others. The histogram of the vibration has most values below 3 and a few up to 14; the other histograms are roughly symmetric.

All measurements that the example uses. In a real case, the marks of the faulty hours would be missing.
```

**How to read the figure.** Each row is one sensor. On the left, every point is one hour. On the right,
the length of a bar shows how many hours had such a value.

- *Temperature, pressure, and vibration:* the faulty hours look like all others.
- *Flow:* the faulty hours are lower on average, 91 instead of 121 liters per minute. However, most
  of them lie in the range of the correct hours, which starts at 78. A limit that catches most faulty
  hours would also catch many correct ones.
- *Vibration:* the histogram is not symmetric. Most values are below 3 mm/s, but correct hours reach
  14 mm/s. This is the skewness that the logarithm removes.

The plot of the flow also shows a lasting drop, because the faulty hours follow one another. The
method does not use the order of the hours. It would find the same hours if they were scattered over
the whole time, where this plot would not help.

#### The alarms

The program prints:

```text
single sensors  found  2 of 45, false alarms  1 of 255
usual distance  found  7 of 45, false alarms  1 of 255
MCD, raw        found 45 of 45, false alarms 40 of 255
MCD, logarithm  found 45 of 45, false alarms  4 of 255
median distance of the faulty hours: 6.2
```

```{figure} assets/mcd_advanced.svg
:alt: Two plots. Left, flow against pressure. The correct hours form a narrow rising band. The faulty hours form a parallel band below it, inside the usual range of each variable. Right, the distance for each hour with the logarithm of the vibration. The correct hours lie mostly below the threshold 3.34, and all 45 faulty hours at the right end lie above it, between 3.8 and 8.3.

Left: two of the four variables. Right: the robust distances, calculated with the logarithm of
the vibration.
```

**How to read the figure.** On the left, look at the position relative to the band and not at the
axes. Most faulty hours have a flow that also occurs in correct hours, and all have a usual pressure. But
they lie below the band: the flow is too small for this pressure. On the right, each point is one hour, and the dashed line is the
threshold. Look for two things: single points above the line, and long runs of them. Single points are
expected among correct hours. A run, as at the right end, is a sign of a lasting change.

**What this means for the pump.**

- Single sensors and the usual distance miss most of the faulty hours. The usual covariance matrix
  contains these hours, so it treats their unusual combination as part of the normal spread.
- The MCD finds all of them, both with and without the logarithm. Without it, however, the correct
  hours cause many times more false alarms: they are hours with strong but normal vibration.
- With the logarithm, the number of false alarms is about as expected. They are the price of the
  threshold and not an error of the method.

**Before you use this with your own data:**

- Look at each variable first, and transform skewed ones. The method does not warn you about them.
- Decide how many false alarms you accept. With 0.975, a table of 10,000 correct rows causes about
  250. A higher threshold reduces them and can miss weak faults.
- Repeat the calculation with another `seed`. If the alarms change, do not rely on them.
- The faulty rows must be a clear minority. If the filter had been blocked in most hours, the method
  would describe the blocked state as normal.
- An alarm tells you which rows to check. It does not tell you the cause.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Covariance for difficult data](../../tutorials/tutorial-08-covariance-estimates.md): faulty rows
  that are found by their distance.

## References and Further Reading

The review by Hubert, Debruyne, and Rousseeuw defines the estimate and describes the search;
the statements above were checked in its preprint. The algorithm goes back to
P. J. Rousseeuw and K. Van Driessen, "A Fast Algorithm for the Minimum Covariance
Determinant Estimator", Technometrics 41 (1999), 212–223
([doi:10.1080/00401706.1999.10485670](https://doi.org/10.1080/00401706.1999.10485670)), which
was not consulted for this page.

```{footbibliography}
```
