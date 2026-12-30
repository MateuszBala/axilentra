# Ledoit–Wolf covariance estimate

## Overview

A covariance matrix calculated from few observations is unreliable: it makes some
combinations of variables look much less variable than they are. The estimate of Ledoit
and Wolf moves the matrix towards a simple one, in which all variables have the same
variance and no relation. The data determine how far.

The input is a table with one observation per row. The result is a covariance matrix and
the weight of the simple matrix, a number between 0 and 1.

You need the [covariance matrix](covariance_matrix.md).

In Axilentra, the method identifier is `statistics.ledoit_wolf_covariance` and the source
catalog entry is [C0319](../../IMPLEMENTATION_PROGRESS.md#c0319).

## Axilentra usage

The function needs scikit-learn, which the `scikit-learn` extra installs:

```bash
python -m pip install "axilentra[scikit-learn]"
```

```python
from axilentra.statistics import ledoit_wolf_covariance

result = ledoit_wolf_covariance([[2, 0], [-2, 0], [0, 1], [0, -1]])
assert round(result.shrinkage, 3) == 0.944
```

The full signature is `ledoit_wolf_covariance(values, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is
available from version 0.3.0.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_{ij}$ | Variable $j$ of observation $i$ | $n \ge 2$ rows and $p \ge 1$ columns of finite numbers | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"sklearn"` | `None`: `"sklearn"` |
| `result.covariance` | $\Sigma^*$ | Estimated covariance matrix | $p \times p$; product of the units of two variables | — |
| `result.shrinkage` | $\delta$ | Weight of the simple matrix | $0 \le \delta \le 1$ | — |

## Mathematical formulation

Let $x_i$ be row $i$ minus the mean of all rows, written as a column. The covariance
matrix of the sample is $S = \frac{1}{n} \sum_i x_i x_i^\top$. Write
$\lVert A \rVert^2 = \sum_{jk} A_{jk}^2$ and calculate

$$
m = \frac{1}{p} \sum_{j} S_{jj}, \qquad
d^2 = \lVert S - m I \rVert^2, \qquad
b^2 = \min\Bigl( \frac{1}{n^2} \sum_{i} \lVert x_i x_i^\top - S \rVert^2,\ d^2 \Bigr) .
$$ (ledoit-wolf-terms)

The estimate is {footcite:p}`ledoit-2004`

$$
\Sigma^* = \delta\, m I + (1 - \delta)\, S, \qquad \delta = \frac{b^2}{d^2} .
$$ (ledoit-wolf-estimate)

In the article, the norms are also divided by $p$, which does not change $\delta$. The article assumes that the
mean of every variable is known to be 0. Here, the mean of the rows is subtracted instead.

## Theory and mathematical reasoning

### Two kinds of errors

If the means are known, $S$ is correct on average, but it varies from sample to sample. The matrix $m I$ hardly
varies, but it is wrong unless all variables have the same variance and no relation. A
mixture can have a smaller expected error than either.

Suppose for a moment that the true covariance matrix $\Sigma$ is known, and let $\mu$ be
the mean of its diagonal. Let
$\alpha^2 = \lVert \Sigma - \mu I \rVert^2$ be the squared error of the simple matrix, and
$\beta^2$ the expected value of $\lVert S - \Sigma \rVert^2$. Since the error of $S$ is 0 on
average, the expected squared error of $\delta \mu I + (1 - \delta) S$ is

$$
\delta^2 \alpha^2 + (1 - \delta)^2 \beta^2 .
$$

It is smallest for $\delta = \beta^2 / (\alpha^2 + \beta^2)$: the less reliable $S$ is, the
larger the weight of the simple matrix. The denominator equals the expected value of
$\lVert S - \mu I \rVert^2$.

With estimated means, as in Axilentra, $S$ is too small on average by the factor $(n - 1)/n$, so
the reasoning holds only approximately. The factor is 0.9 for 10 observations and 0.99 for 100. It
is the same for all elements, so it changes neither correlations nor directions.

### Values that are known

The formulas {eq}`ledoit-wolf-terms` replace the unknown quantities with estimates: $m$ for
$\mu$, $d^2$ for the denominator, and $b^2$ for $\beta^2$. The last one measures how much
the matrices $x_i x_i^\top$ of single observations scatter around their mean $S$. The
article shows that the estimate is asymptotically as good as the best mixture, also if the
number of variables grows with the number of observations.

### The matrix becomes invertible

An eigenvalue $\lambda$ of $S$ becomes $\delta m + (1 - \delta) \lambda$. All eigenvalues move
towards their mean $m$, by the same share. If $\delta > 0$ and $m > 0$, none remains 0, so the
matrix has an inverse. $S$ itself has none if there are at least as many variables as
observations.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ observations and $p$ variables | $O(np^2)$ |
| Auxiliary memory | $O(np + p^2)$ |
| Input dimensions | 2 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** they raise `ValueError`, and so does a single
  observation.
- **Divisor:** $S$ is divided by $n$. [`covariance_matrix`](covariance_matrix.md) divides by
  $n - 1$ by default.
- **Units:** a common unit only scales the result. A different unit for one variable
  changes $\delta$ and the estimate. If the units are not comparable, standardize the
  variables first, for example with [`zscore`](zscore.md).
- **One variable or constant data:** $S$ equals the simple matrix, so every weight gives
  the same estimate. The reported weight is 0.
- **Accuracy:** Axilentra scales the data before scikit-learn processes them. Without this,
  very small values give a wrong weight and very large ones fail.
- **Execution:** the calculation runs on the CPU and needs all data in memory. There is no
  streaming interface.

## When, where, and why to use the method

Use the estimate when:

- there are many variables compared with the number of observations;
- the next step needs the inverse of the covariance matrix, such as a portfolio with
  minimum variance, Mahalanobis distances, or discriminant analysis.

Avoid it, or take care, when:

- the data contain outliers. The estimate is not robust; use the
  [minimum covariance determinant](minimum_covariance_determinant.md);
- you want to see which variables are related. No element becomes 0; use the
  [graphical lasso](graphical_lasso.md);
- there are many observations per variable. The result then hardly differs from the usual
  covariance matrix.

## Illustrations of the theory

```{figure} assets/ledoit_wolf_definition.svg
:alt: Two plots. Left, sorted eigenvalues of 30 variables. The true ones rise evenly from 0.5 to 2. Those of the sample range from almost 0 to about 4. Those of the Ledoit-Wolf estimate lie much closer to the true ones. Right, the error against the number of observations. The Ledoit-Wolf error is always below the error of the sample, and the two approach each other.

Simulated normal data with 30 variables. Left: 40 observations. The sample exaggerates the
largest eigenvalues and underestimates the smallest. Right: the error
$\lVert \cdot - \Sigma \rVert$ for more and more observations, as the average of 20
simulations.
```

The figures on this page are calculated with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/covariance_estimates.py).

## Worked practical example

### Problem statement

Two funds had these returns in four months, as deviations from their means in percent:

| Month | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| Fund A | 2 | −2 | 0 | 0 |
| Fund B | 0 | 0 | 1 | −1 |

Fund B looks four times less variable, measured by the variance. Is this reliable after
four months? The data are constructed for this example.

### Mathematical setup

There are $n = 4$ observations and $p = 2$ variables. Calculate {eq}`ledoit-wolf-terms` and
{eq}`ledoit-wolf-estimate`.

### Step-by-step mathematical solution

The covariance matrix is diagonal with $S_{11} = 8/4 = 2$ and $S_{22} = 2/4 = 0.5$. So
$m = 1.25$ and

$$
d^2 = 0.75^2 + 0.75^2 = 1.125 .
$$

In months 1 and 2, $x_i x_i^\top$ has the diagonal $(4, 0)$ and differs from $S$ by
$(2, -0.5)$. In months 3 and 4, it has the diagonal $(0, 1)$ and differs by $(-2, 0.5)$. Each
month contributes $4 + 0.25 = 4.25$, so

$$
b^2 = \min\left( \frac{4 \cdot 4.25}{4^2},\ 1.125 \right) = 1.0625, \qquad
\delta = \frac{1.0625}{1.125} = \frac{17}{18} \approx 0.944 .
$$

The estimated variances are

$$
\tfrac{17}{18} \cdot 1.25 + \tfrac{1}{18} \cdot 2 \approx 1.292, \qquad
\tfrac{17}{18} \cdot 1.25 + \tfrac{1}{18} \cdot 0.5 \approx 1.208 .
$$

Four months are not enough evidence: the estimate treats the funds as almost equally
variable.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.statistics import ledoit_wolf_covariance

returns = [[2, 0], [-2, 0], [0, 1], [0, -1]]

result = ledoit_wolf_covariance(returns)
print(f"weight of the simple matrix: {result.shrinkage:.3f}")
print("variances:", result.covariance.diagonal().round(3))

# Compare with the solution above; allow a few roundings in double precision.
assert math.isclose(result.shrinkage, 17 / 18, rel_tol=1e-14)
np.testing.assert_allclose(result.covariance, [[31 / 24, 0], [0, 29 / 24]], rtol=1e-14)
```

The example needs the `scikit-learn` extra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
weight of the simple matrix: 0.944
variances: [1.292 1.208]
```

The numbers agree with the solution above.

```{figure} assets/ledoit_wolf_example.svg
:alt: Two plots. Left, the returns of both funds in four months; fund A moves by 2 and fund B by 1 percent. Right, two lines over the weight from 0 to 1. The variance of fund A falls from 2 to 1.25 and that of fund B rises from 0.5 to 1.25. A dashed vertical line marks the calculated weight 0.944, where the variances are 1.29 and 1.21.

The returns (left), and the estimated variances for every possible weight (right). The dashed line
marks the weight that the data determine.
```

**How to read the figure.** The left plot shows the data: each fund moved in only two of the four
months. On the right, the horizontal axis shows how much the simple matrix counts, and each line shows the resulting variance of one fund:

- At the left edge, the weight is 0. The variances are those of the sample, 2 for fund A and
  0.5 for fund B.
- At the right edge, the weight is 1. Only the simple matrix counts, so both funds have the
  mean variance 1.25.
- The dashed line crosses the lines at the result: 1.292 for fund A and 1.208 for fund B.

The vertical gap between the lines on the right is the difference in variance that the estimate accepts.
It shrinks from 1.5 at the left edge to 0.083 at the dashed line, which is $1/18$ of it.

**What this means for the funds.** The dashed line lies close to the right edge: the four
returns of each fund vary so much from month to month that they say little about a difference.
In the sample, fund A has four times the variance of fund B; in the estimate, only 1.07 times.
An investor should not prefer fund B as the calmer one because of these data. This does not
show that the funds are equally variable. With more months, and the same difference, the
dashed line would move to the left and the gap would grow.

## Advanced example: a portfolio of 30 stocks

### Problem statement

An investor has the returns of 30 stocks in 48 months and looks for the portfolio with the
smallest risk. Risk is the standard deviation of the monthly return in percent. Which covariance
matrix leads to the better portfolio, and can the investor trust the risk that it predicts?

The returns are simulated: a common market movement, to which each stock reacts more or less
strongly, plus a movement of its own. This makes it possible to observe each portfolio in 600
further months, which the investor does not have.

This example differs from the first one in three ways: there are many variables, they are
correlated, and the matrix is not the result but the input of the next calculation.

### Mathematical setup

There are $n = 48$ observations and $p = 30$ variables. Let $w$ be the shares of the stocks, which
add up to 1. A negative share is a bet on a falling price. With the covariance matrix $\Sigma$, the
variance of the portfolio is $w^\top \Sigma w$. It is smallest for

$$
w = \frac{\Sigma^{-1} \mathbf{1}}{\mathbf{1}^\top \Sigma^{-1} \mathbf{1}}, \qquad
w^\top \Sigma w = \frac{1}{\mathbf{1}^\top \Sigma^{-1} \mathbf{1}},
$$ (ledoit-wolf-portfolio)

where $\mathbf{1}$ is a column of ones. All returns are percentages, so the variables are not
standardized: their different variances are part of the problem.

### Step-by-step mathematical solution

*A small instance.* For the two funds of the first example, the matrices are diagonal, so the
shares are proportional to $1 / \Sigma_{jj}$:

| Matrix | Share of A | Share of B | Predicted variance |
| --- | --- | --- | --- |
| Sample, $\operatorname{diag}(2, 0.5)$ | $0.5 / 2.5 = 0.2$ | 0.8 | $1 / 2.5 = 0.4$ |
| Ledoit–Wolf, $\operatorname{diag}(1.292, 1.208)$ | 0.483 | 0.517 | 0.624 |

The sample leads to a more extreme portfolio with a smaller predicted risk.

*Why the prediction is too good.* The calculation looks for the shares with the smallest variance
*in the given months*. It prefers combinations whose movements happened to cancel, and rewards
chance. The more variables there are, the more combinations it can choose from. In terms of
eigenvalues, the inverse in {eq}`ledoit-wolf-portfolio` depends most on the smallest eigenvalues of
$\Sigma$, and these are the ones that the sample underestimates most. The Ledoit–Wolf estimate
raises them.

*What to compare.* The predicted risk $\sqrt{w^\top \Sigma w}$ is calculated from the same months as
$w$. A fair test needs other months. As a reference, use equal shares, which need no matrix.

### Reproduction with Python and Axilentra

```python
import random

import numpy as np

from axilentra.statistics import covariance_matrix, ledoit_wolf_covariance

generator = random.Random(1)
sensitivity = [generator.uniform(0.6, 1.4) for _ in range(30)]
own_risk = [generator.uniform(4, 10) for _ in range(30)]


def simulate_months(count):
    months = []
    for _ in range(count):
        market = generator.gauss(0, 4)
        months.append(
            [b * market + generator.gauss(0, s) for b, s in zip(sensitivity, own_risk)]
        )
    return np.array(months)


known, later = simulate_months(48), simulate_months(600)
estimate = ledoit_wolf_covariance(known)
print(f"weight of the simple matrix: {estimate.shrinkage:.2f}")

portfolios = {"equal shares": (np.full(30, 1 / 30), known.std(axis=0, ddof=1).mean())}
ones = np.ones(30)
for name, matrix in [("usual", covariance_matrix(known)), ("Ledoit-Wolf", estimate.covariance)]:
    solution = np.linalg.solve(matrix, ones)
    shares = solution / solution.sum()
    predicted = np.sqrt(shares @ matrix @ shares)
    # Both expressions of the formula for the smallest variance agree.
    assert np.isclose(predicted**2, 1 / solution.sum())
    portfolios[name] = shares, predicted
    print(
        f"{name:12} predicted risk {predicted:.1f}, later {(later @ shares).std():.1f}, "
        f"shares from {shares.min():.2f} to {shares.max():.2f}"
    )
print(f"equal shares: later risk {(later @ portfolios['equal shares'][0]).std():.1f}")
```

### Results and example visualizations

#### The data

```{figure} assets/ledoit_wolf_data.svg
:alt: Two plots. Left, 30 thin gray lines show the monthly returns, mostly between minus 20 and 20 percent. A thick line shows their mean, which moves between about minus 15 and 10 percent. Right, the 30 by 30 correlation matrix of these returns. Almost all fields are light to medium red, with an irregular pattern.

The 48 known months, from which both portfolios are calculated.
```

**How to read the figure.** On the left, each gray line is one stock. In many months, the gray lines
move in the same direction as their mean: this is the common market movement. The wide band around
the mean shows the movements of the single stocks. On the right, each field is the correlation of two
stocks. Red means that they rise and fall together, and white that they are not related.

Almost all correlations are positive, with a mean of 0.31, but they range from −0.08 to 0.68. The
true correlations of the simulated stocks range only from 0.09 to 0.49. A large part of the irregular
pattern is therefore chance: 48 months are few for 435 pairs. The usual matrix treats the pattern as
real, and the calculation of the portfolio takes advantage of it.

#### The portfolios

The program prints:

```text
weight of the simple matrix: 0.22
usual        predicted risk 2.3, later 5.6, shares from -0.27 to 0.43
Ledoit-Wolf  predicted risk 3.0, later 3.6, shares from -0.16 to 0.16
equal shares: later risk 4.0
```

```{figure} assets/ledoit_wolf_advanced.svg
:alt: Two plots. Left, bars for the usual matrix and the Ledoit-Wolf estimate. The usual matrix predicts the risk 2.3, but the later risk is 5.6. Ledoit-Wolf predicts 3.0 and reaches 3.6. A dashed line marks the later risk of equal shares, 4.0. Right, the sorted shares of the 30 stocks. Those of the usual matrix range from minus 0.27 to 0.43, those of Ledoit-Wolf from minus 0.16 to 0.16.

Left: the risk that each portfolio promised and the risk it had later. Right: the shares, sorted
separately for each portfolio.
```

**How to read the figure.** On the left, compare the two bars of each pair first. Their difference
shows how far the prediction was off. Then compare the dark bars, the later risk, with one
another and with the dashed line of equal shares: lower is better. On the right, a flat line
near $1/30 \approx 0.03$ would mean equal shares. The further the ends move away, the more the
portfolio relies on a few large bets.

**What this means for the investor.**

- The portfolio from the usual matrix looks best before the investment and is worst after it. Its
  later risk is more than twice the predicted one, and higher than with equal shares.
- The Ledoit–Wolf portfolio has the smallest later risk. Its prediction is also too low, although
  much less. The method reduces the problem and does not remove it.
- This is not a lucky draw: in four other simulations, the three portfolios had the same order.
- A weight of only 0.22 was enough. A small weight does not mean that the correction is
  unimportant.

**Before you use this with your own data:**

- Judge a result with data that were not used to calculate it. The predicted risk alone would have
  led to the wrong choice.
- Compare with a simple alternative, such as equal shares.
- Think about units. Here, all variables are percentages. For variables such as prices and
  volumes, the mean variance has no meaning, so standardize them first.
- Real returns contain extreme months and change over time. The simulation has neither, so the
  advantage in practice can be smaller or larger.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Covariance for difficult data](../../tutorials/tutorial-08-covariance-estimates.md): an estimate
  from few rows.

## References and Further Reading

The article defines the estimate and proves its properties. The statements above were
checked in the authors' manuscript of 2001.

```{footbibliography}
```
