# Quantile regression

## Overview

Quantile regression fits a line, or a plane for several variables, to a
[quantile](quantile.md) of a response. At the level 0.5 it describes how the median of
the response changes with the variables. At the level 0.9, about 90% of the observations
lie below the line. Ordinary regression describes the mean instead.

The input is a table of variables, a response for each row, and a level between 0 and 1.
The result is an intercept and one coefficient per variable.

You need the [quantile](quantile.md) and the equation of a line.

In Axilentra, the method identifier is `statistics.quantile_regression` and the source
catalog entry is [C0536](../../IMPLEMENTATION_PROGRESS.md#c0536).

## Axilentra usage

The function needs SciPy, which the `scipy` extra installs:

```bash
python -m pip install "axilentra[scipy]"
```

```python
from axilentra.statistics import quantile_regression

result = quantile_regression([0, 1, 2, 3], [1, 3, 5, 100], 0.5)
assert round(result.intercept, 6) == 1
assert result.coefficients.round(6).tolist() == [2]
```

The full signature is `quantile_regression(x, y, level, *, backend=None)`. To predict the
quantile for new rows, calculate `result.intercept + rows @ result.coefficients`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is
available from version 0.3.0.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_{ij}$ | Variable $j$ of observation $i$ | $n$ rows and $p$ columns of finite numbers, or one dimension if $p = 1$ | Required |
| `y` | $y_1, \dots, y_n$ | Response | $n$ finite numbers | Required |
| `level` | $\tau$ | Level of the quantile | $0 < \tau < 1$ | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"scipy"` | `None`: `"scipy"` |
| `result.intercept` | $b_0$ | Fitted quantile if all variables are 0 | Units of $y$ | — |
| `result.coefficients` | $b_1, \dots, b_p$ | Change of the fitted quantile per unit of a variable | Units of $y$ per unit of the variable | — |

## Mathematical formulation

For the coefficients $b$, the residual of observation $i$ is

$$
r_i = y_i - b_0 - \sum_{j=1}^{p} b_j x_{ij} .
$$

Quantile regression selects the coefficients with the smallest loss

$$
L(b) = \sum_{i=1}^{n} \rho_\tau(r_i), \qquad
\rho_\tau(r) = \begin{cases} \tau\, r & r \ge 0 \\ (1 - \tau)\,|r| & r < 0 . \end{cases}
$$ (quantile-regression-loss)

In words: an observation above the line costs $\tau$ per unit of distance, and one below
it costs $1 - \tau$ {footcite:p}`koenker-2001`.

## Theory and mathematical reasoning

### Why this loss gives quantiles

Take a model without variables, a single number $b_0$. If $b_0$ moves up a little, the
loss falls by $\tau$ for every value above it and grows by $1 - \tau$ for every value
below it. The loss is smallest where neither direction helps: about the share $\tau$ of
the values lies below. This number is a $\tau$-quantile. For $\tau = 0.5$ the loss is
half the sum of the absolute distances, and the result is a median.

Quantile regression replaces the number with a line. The same argument, applied to the
intercept, shows that at most $\tau n$ observations lie below the line and at most
$(1 - \tau) n$ above it. The rest lie on the line.

### The line passes through observations

The loss consists of linear pieces that meet where a residual is 0. Its minimum is
reached at a corner, where at least $p + 1$ residuals are 0. So there is always a best
model that passes through $p + 1$ observations. If the loss has a flat bottom, several
models are equally good. Axilentra then returns one of them, and which one can depend on
the version of SciPy.

### The distance of an extreme response does not matter

Move an observation above the line further up. The slope of its loss stays the same, so
the best line stays the same too. Only the side on which an observation lies matters
{footcite:p}`koenker-overview`. This does not hold for the variables: an extreme value
of $x$ can change the line strongly.

### A lower bound for the loss

Assign a number $a_i$ between 0 and 1 to each observation such that

$$
\sum_i a_i = (1 - \tau)\, n \quad \text{and} \quad
\sum_i a_i x_{ij} = (1 - \tau) \sum_i x_{ij} \text{ for every } j .
$$ (quantile-regression-constraints)

Let $w_i = a_i - (1 - \tau)$. Then $w_i r_i \le \rho_\tau(r_i)$, because $w_i$ lies between
$\tau - 1$ and $\tau$. The conditions remove the coefficients from the sum of $w_i r_i$,
so for *every* model

$$
\sum_i w_i y_i = \sum_i w_i r_i \le L(b) .
$$ (quantile-regression-bound)

If a model and numbers $a_i$ give the same value on both sides, no model can be better.
Finding the largest lower bound is called the *dual* problem.

### Calculation

Minimizing {eq}`quantile-regression-loss` is a linear program: a linear cost with linear
conditions. SciPy solves its dual, which has only $p + 1$ equations, with an
interior-point method that ends at a corner {footcite:p}`scipy-linprog`. The coefficients
follow from the same solution.

Axilentra first scales the data, so that the units do not affect the accuracy. It cuts
off residuals that are more than 1000 times larger than a typical one, since their
distance does not matter. Then it compares the loss of the complete data with the bound
{eq}`quantile-regression-bound`. If they differ, it fits the remaining residuals again.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ observations and $p$ variables | $O(np^2)$ for the checks and $O(np^2)$ per step of the solver; the number of steps depends on the data |
| Auxiliary memory | $O(np)$ |
| Input dimensions | `x`: 1 or 2; `y`: 1 |
| Processes arrays in bulk | Yes, except that SciPy copies the solution of the solver value by value |

- **Missing values and infinities:** they raise `ValueError`.
- **Unsuitable variables:** a constant variable, a variable that depends linearly on the
  others, or fewer than $p + 1$ observations raise `ValueError`.
- **Units:** multiplying $y$ by a positive number multiplies the result by it. Multiplying
  a variable divides its coefficient.
- **Accuracy:** the loss exceeds the smallest one by at most about $10^{-9}$ of it, apart
  from rounding. If this cannot be reached, the function raises
  `axilentra.errors.ConvergenceError`. This can happen if the magnitudes within a variable
  differ by many orders.
- **Crossing lines:** lines for different levels are fitted separately. If they are not
  parallel, they cross somewhere, and beyond this point the order of the quantiles is
  wrong.
- **Not included:** confidence intervals, weights, and penalties for large coefficients.
- **Execution:** the calculation runs on the CPU and needs all data in memory. There is no
  streaming interface.

## When, where, and why to use the method

Use quantile regression when:

- you need a limit that a given share of cases stays below, and it depends on other
  quantities, such as a delivery time that is kept in 90% of cases;
- the spread of the response changes with the variables;
- the response contains extreme values that should not decide the result.

Avoid it, or take care, when:

- the level is close to 0 or 1 and the sample is small. Few observations then determine
  the line;
- the relation is not linear. Add transformed variables, such as squares, as columns;
- you need the mean, for example to add up expected costs.

## Illustrations of the theory

```{figure} assets/quantile_regression_definition.svg
:alt: Two plots. Left, the loss against the residual for the levels 0.5 and 0.9. Both are 0 at 0. For 0.5 the sides are equally steep; for 0.9 the right side is nine times steeper than the left. Right, points whose spread grows from left to right, with fitted lines for the levels 0.1, 0.5 and 0.9 that diverge.

Left: the cost of one residual. At the level 0.9, observations above the line cost nine
times as much, which pushes the line up. Right: simulated data whose spread grows. The
three lines show this, while a single line for the mean would hide it.
```

The figures on this page are calculated with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/quantile_regression.py).

## Worked practical example

### Problem statement

A courier records the distance and the duration of five trips:

| Distance (km) | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Duration (minutes) | 12 | 14 | 16 | 18 | 60 |

On the last trip, a road was closed. How long does a typical trip take, depending on the
distance? The data are constructed for this example.

### Mathematical setup

"Typical" is the median here, so $\tau = 0.5$. There is one variable, the distance.

### Step-by-step mathematical solution

The first four trips lie on the line $10 + 2x$. Its only residual that is not 0 is
$60 - 20 = 40$ for the last trip, so the loss is $0.5 \cdot 40 = 20$.

To show that no line is better, use the bound {eq}`quantile-regression-bound` with
$a = (0.6,\ 0.8,\ 0.1,\ 0,\ 1)$. The conditions {eq}`quantile-regression-constraints` hold:
the sum is $2.5 = 0.5 \cdot 5$, and
$0.6 \cdot 1 + 0.8 \cdot 2 + 0.1 \cdot 3 + 1 \cdot 5 = 7.5 = 0.5 \cdot 15$. With
$w_i = a_i - 0.5$, the bound is

$$
0.1 \cdot 12 + 0.3 \cdot 14 - 0.4 \cdot 16 - 0.5 \cdot 18 + 0.5 \cdot 60 = 20 .
$$

It equals the loss of the line. A typical trip takes 10 minutes plus 2 minutes per
kilometer.

For comparison, least squares gives the line $-6 + 10x$: one closed road changes the
slope from 2 to 10 minutes per kilometer.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import quantile_regression

distance = [1, 2, 3, 4, 5]
duration = [12, 14, 16, 18, 60]

result = quantile_regression(distance, duration, 0.5)
slope = result.coefficients[0]
print(f"{result.intercept:.1f} minutes and {slope:.1f} minutes per km")

# Compare with the solution above; allow a few roundings in double precision.
assert math.isclose(result.intercept, 10, rel_tol=1e-12)
assert math.isclose(slope, 2, rel_tol=1e-12)
```

The example needs the `scipy` extra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
10.0 minutes and 2.0 minutes per km
```

The numbers agree with the solution above.

```{figure} assets/quantile_regression_example.svg
:alt: Five trips as points. Four lie on the solid line of the median regression, 10 plus 2 x. The fifth lies far above it at 60 minutes. The dashed line of least squares, minus 6 plus 10 x, is much steeper and passes only through the second trip.

The median regression ignores how far the last trip lies above the line. Least squares
follows it.
```

## References and Further Reading

Koenker and Hallock introduce the method and its loss. Koenker's overview supports the
statement on extreme responses and describes the dual problem. The method goes back to
R. Koenker and G. Bassett, "Regression Quantiles", Econometrica 46 (1978), 33–50
([doi:10.2307/1913643](https://doi.org/10.2307/1913643)), which was not consulted for this
page.

```{footbibliography}
```
