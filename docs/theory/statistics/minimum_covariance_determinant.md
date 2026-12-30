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
  or plane, the smallest determinant is 0. The function then raises `ValueError`.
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
| mean | 19.4 | 15.4 | −11.3 to 50.1 |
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

## References and Further Reading

The review by Hubert, Debruyne, and Rousseeuw defines the estimate and describes the search;
the statements above were checked in its preprint. The algorithm goes back to
P. J. Rousseeuw and K. Van Driessen, "A Fast Algorithm for the Minimum Covariance
Determinant Estimator", Technometrics 41 (1999), 212–223
([doi:10.1080/00401706.1999.10485670](https://doi.org/10.1080/00401706.1999.10485670)), which
was not consulted for this page.

```{footbibliography}
```
