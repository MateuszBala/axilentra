# Bates–Granger combination

## Overview

Several models predict the same quantity. Which weights give the smallest mean square error of the
combination? If the models are wrong on different days, a weight for each model based on its own errors
is enough. If they are often wrong on the *same* days, the relation between the errors can be used, too.
The Bates–Granger combination finds the weights that are best for the past errors, including these
relations. It is also called the *optimal* or *minimum variance* combination.

The input is a table of past errors, with one row per observation and one column per model. The result
is one weight for each model. The weights add up to 1, but can be negative or larger than 1. A negative
weight is not a mistake: it subtracts an error that two models have in common.

**The method needs many observations.** "Best for the past" does not mean "best for the future". The
function requires more observations than models. For a useful result, **about three times as many
observations as models are the minimum, and about ten times as many are better**. With fewer, the simpler
[inverse error weighting](inverse_error_weighting.md) is often better, so read that page first. If the
errors of all models are strongly related and the models clearly differ in quality, a single model can be
better than both.

In Axilentra, the method identifier is `probability.bates_granger_combination` and the source catalog
entry is [E0143](../../IMPLEMENTATION_PROGRESS.md#e0143).

## Axilentra usage

```python
from axilentra.probability import bates_granger_combination

weights = bates_granger_combination([[1, 2], [-1, -1], [1, 1], [-1, -2]])
assert weights.round(12).tolist() == [2.0, -1.0]
```

The full signature is `bates_granger_combination(errors, *, backend=None)`. Pass the **errors**, that
is, the predictions minus the observed values. See the [API reference](../../api/probability.md) for
accepted types and errors. The function is available from version 0.5.0 and is part of every
installation.

To combine new predictions, multiply them by the weights and add up: `new_predictions @ weights`, for a
table with one row per observation and one column per model.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `errors` | $e_{ti}$ | Error of the model $i$ in the observation $t$: the prediction minus the observed value | Finite numbers, shape $(n, K)$ for $n$ observations and $K$ models, with $n > K$. For $K = 1$, one row is enough | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $w_1, \dots, w_K$ | Weight of each model, in the order of the columns | `float64` array of shape $(K,)$ with the sum 1; negative values and values above 1 are possible; no unit | Not applicable |

## Mathematical formulation

Collect the mean products of the errors in the matrix $S$ with $K$ rows and columns:

$$
S_{ij} = \frac{1}{n} \sum_{t=1}^{n} e_{ti} e_{tj} .
$$ (bates-granger-matrix)

The diagonal contains the mean square errors. The other entries are large if two models tend to be wrong
on the same days and in the same direction. The weights solve

$$
\text{minimize } w^\mathsf{T} S\, w \quad \text{with } \sum_{i=1}^{K} w_i = 1 , \qquad \text{so} \qquad
w = \frac{S^{-1} \mathbf{1}}{\mathbf{1}^\mathsf{T} S^{-1} \mathbf{1}} ,
$$ (bates-granger-definition)

where $\mathbf{1}$ is a column of $K$ ones. The number $w^\mathsf{T} S\, w$ is the mean square error of
the combination for the given observations.

Wang and others give this formula in the equation (1), and the estimate {eq}`bates-granger-matrix` in
the equation (6). They attribute the version for two forecasts to Bates and Granger, and the one for
more to Newbold and Granger {footcite:p}`wang-2023`.

**Squares around zero.** The mean of the errors is not subtracted in $S$. A model with a constant offset
therefore gets a smaller weight. The page on [inverse error weighting](inverse_error_weighting.md)
explains why this is useful. Wang and others and de Menezes and others write the first formula with the
covariance matrix of the errors, which subtracts the means, and assume forecasts without a constant
offset {footcite:p}`wang-2023,menezes-2000`. The mean of each error is then 0, so both matrices and both
formulas are the same. Only with an offset do they differ.

## Theory and mathematical reasoning

### Why this formula

The error of the combination in the observation $t$ is $\sum_i w_i e_{ti}$. Square it and take the mean
over the observations: the result is $\sum_{i,j} w_i w_j S_{ij} = w^\mathsf{T} S\, w$.

At the smallest value, moving a little weight from one model to another must not change the result. The
change in the direction of the model $i$ is $2 (S w)_i$, so all entries of $S w$ must be equal: $S w =
\lambda \mathbf{1}$ for some number $\lambda$. Therefore $w$ is proportional to $S^{-1} \mathbf{1}$, and
the division makes the sum 1.

Two consequences follow **for the given observations**:

- no other weights with the sum 1 give a smaller mean square error;
- in particular, the combination is at least as good as every single model and as equal weights.

If the errors are not related, $S$ has only a diagonal, and the formula becomes [inverse error
weighting](inverse_error_weighting.md).

### Two models, and why weights become negative

For two models, the formula is

$$
w_1 = \frac{S_{22} - S_{12}}{S_{11} + S_{22} - 2 S_{12}} , \qquad w_2 = 1 - w_1 .
$$ (bates-granger-two)

The weight $w_2$ is negative exactly if $S_{12} > S_{11}$: the common part of the errors is larger than
the whole mean square error of the better model 1. Model 2 is then wrong in the same way, only more
strongly. The difference between the two predictions shows the direction of the common error, and the
negative weight subtracts it.

For example, let both models be wrong on the same days, the second one about twice as much. If the
second prediction is above the first one, both are probably too high. The best guess lies below both.

### The price of estimated weights

The weights are calculated from $n$ observations and carry their noise. How much does this cost on *new*
observations? Assume that the errors are independent from observation to observation and have a normal
distribution with the mean 0. The mean square error on new observations is then on average

$$
\frac{n - 1}{n - K} \text{ times the smallest possible one, for } n > K .
$$ (bates-granger-cost)

The formula follows in five steps. You can skip them and continue with the numbers below.

*Step 1: the weights are a least-squares fit.* Because the weights add up to 1, the error of the
combination in one observation is

$$
e_K - \sum_{j<K} w_j (e_K - e_j) = y - \sum_{j=1}^{r} w_j d_j , \qquad y = e_K , \quad d_j = e_K - e_j , \quad
r = K - 1 .
$$

So the weights describe $y$ by the $r$ differences $d_j$, with the smallest mean square of the rest and
without a constant. De Menezes and others mention this relation in section 2, method (3), and attribute
it to Granger and Ramanathan {footcite:p}`menezes-2000`.

*Step 2: the error of the fitted weights.* Let $\beta$ contain the ideal weights of the differences, and
let $u = y - d^\mathsf{T} \beta$ be the error that remains with them. Its mean square $s^2$ is the
smallest possible one. At this smallest value, $u$ is not correlated with the differences. For normal
distributions, this means that $u$ is independent of them. Now collect the differences of the $n$ past
observations in a matrix $D$ with $n$ rows and $r$ columns. The least-squares fit gives

$$
\hat{\beta} = (D^\mathsf{T} D)^{-1} D^\mathsf{T} y = \beta + (D^\mathsf{T} D)^{-1} D^\mathsf{T} u .
$$

The second part is the error of the weights. For a given $D$, it has the mean 0. Its covariance
matrix, which holds the variances and the mean products of its entries, is $s^2 (D^\mathsf{T} D)^{-1}$.

*Step 3: a new observation.* Its error is $u - d^\mathsf{T} (\hat{\beta} - \beta)$, with a new $u$ and
new differences $d$. Both parts are independent, so their mean squares add up to

$$
s^2 \left( 1 + E[\, d^\mathsf{T} (D^\mathsf{T} D)^{-1} d \,] \right) ,
$$ (bates-granger-new)

where $E$ is the mean over all possible histories and new observations.

*Step 4: simple inputs are enough.* Replace the differences by other combinations of them, that is, $D$
by $D A$ and $d$ by $A^\mathsf{T} d$ with an invertible matrix $A$. All factors $A$ cancel in
{eq}`bates-granger-new`. Choose $A$ such that the new inputs are independent and have the variance 1.
Then $E[d_i d_j]$ is 1 for $i = j$ and 0 otherwise. Only the diagonal of the matrix remains, and the mean is
the sum of the $r$ numbers $E[((D^\mathsf{T} D)^{-1})_{jj}]$.

*Step 5: one number on the diagonal.* The entry $j$ of the diagonal is 1 divided by a sum of squares:
what remains of column $j$ of $D$ if you fit it by the other $r - 1$ columns. The column has $n$
independent normal numbers with the variance 1, and the fit uses up $r - 1$ of them. The remaining sum
behaves like a sum of $m = n - r + 1$ squares of independent standard normal numbers. Its distribution
is called *chi-square with $m$ degrees of freedom*. The mean of 1 divided by such a sum follows from
its density, where $\Gamma$ is the gamma function with $\Gamma(a) = (a - 1)\, \Gamma(a - 1)$:

$$
\int_0^\infty \frac{1}{x} \cdot \frac{x^{m/2 - 1} e^{-x/2}}{2^{m/2}\, \Gamma(m/2)}\, dx
= \frac{2^{m/2 - 1}\, \Gamma(m/2 - 1)}{2^{m/2}\, \Gamma(m/2)} = \frac{1}{m - 2} \quad \text{for } m > 2 .
$$

For $m \le 2$, the integral is infinite: sums close to 0 are too frequent.

*Result.* There are $r$ such terms, each with the mean $\frac{1}{m - 2} = \frac{1}{n - r - 1}$. The
factor is $1 + \frac{r}{n - r - 1} = \frac{n - 1}{n - r - 1}$, and $r = K - 1$ gives
{eq}`bates-granger-cost`. The condition $m > 2$ is the same as $n > K$. This is exactly the number of
observations that the function requires.

For $n = K$, the average cost is infinite, and just above it is large. To lose at most 10% on
average, you need $n \ge 11 K - 10$, that is, 45 observations for 5 models. Real errors are often less
friendly. With 5 models and 20 observations, the formula gives 1.27. In a simulation with errors that
were related from day to day (correlation 0.8 between neighboring days), the factor was 1.8.

### How many observations are enough?

The following table counts how often the combination was **worse than the best single model** on new
data. All errors are simulated with a normal distribution and the correlation 0.8 between all models.
The standard deviations have equal steps from 1 to 2, for example 1, 1.25, 1.5, 1.75, and 2 for 5
models. Each percentage in this section comes from at least 200,000 simulated tables of errors.

| Observations $n$ | Average cost by {eq}`bates-granger-cost` for $K = 5$ | $K = 3$ | $K = 5$ | $K = 10$ |
| --- | --- | --- | --- | --- |
| $K$ (refused by the function) | infinite | 80% | 92% | 97% |
| $K + 1$ | 5.0 | 72% | 87% | 94% |
| $2K$ | 1.8 | 57% | 63% | 42% |
| $3K$ | 1.4 | 41% | 38% | 8% |
| $5K$ | 1.2 | 21% | 11% | below 1% |
| $10K$ | 1.09 | 4% | below 1% | below 1% |

- With $n = K$, the function raises `ValueError`. The row was calculated with the formula, to show why.
- With $n = K + 1$, which the function accepts, the result is hardly better.
- **About three times as many observations as models are the minimum, and about ten times as many are
  better.** With $3K$, the combination beats the best model in more than half of the cases, but for 3
  and 5 models it still loses in about 40%. With $10K$, it hardly ever loses, and the average cost is
  about 10%.

If the errors are *not* related, [inverse error weighting](inverse_error_weighting.md) is almost always
the better choice. In the same simulation with the correlation 0 and $K = 5$, it was better in 92% of
the cases for $n = K + 1$ and in 89% for $n = 3K$.

With a short history, **a single model can be better than both combinations**. In practice, nobody knows
the truly best model, so take the one with the smallest past error. In the simulation of the table with
$K = 5$, it was better than both combinations in 70% of the cases for $n = K + 1$, in 53% for $n = 2K$,
and in 33% for $n = 3K$. This advice needs two conditions:

- **The errors of all models are strongly related.** If only the models 1 and 2 and the models 3 and 4 had
  related errors, the single model was practically never better, because the independent errors cancel.
- **The models clearly differ in quality.** With standard deviations from 1 to 1.2 instead of 1 to 2, the
  single model was better than both in only 9% of the cases for $n = K + 1$. With equal ones, it never was.

If one of the conditions is not met, use inverse error weighting for a short history.

These limits are experience from simulations, not laws. They depend on the relation between the errors
and on how different the models are.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ observations and $K$ models | $O(n K^2)$ |
| Auxiliary memory | $O(nK)$ |
| Input dimensions | 2 |
| Processes arrays in bulk | Yes, the whole table at once |

- **Calculation:** the function divides each column by its length and uses the [singular value
  decomposition](../statistics/singular_value_decomposition.md) of the table. It does not form $S$,
  because this would square the effect of rounding errors.
- **Too few observations:** if there are several models and not more observations than models, the
  function raises `ValueError`.
- **Dependent models:** if one column of errors is a combination of others, or nearly so, the weights
  are not defined, and the function raises `ValueError`. The limit is a smallest singular value of at
  most $2^{-22} \approx 2.4 \cdot 10^{-7}$ times the largest one.
- **Models that are almost the same:** they pass the limit, but get huge weights with opposite signs.
  With the weights 20 and $-19$, an error of 0.1 in one prediction changes the result by about 2.
  Weights in the hundreds are a sign that a model should be removed.
- **Rounded data hide a dependence.** Take two forecasts near 280 K and their average as a third
  "model". In double precision, the function refuses the table. If the forecasts are stored in
  `float32`, it accepts it and returns weights of several thousand. Use double precision, and do not add
  averages of the models as further models.
- **A model without any error:** if all errors of a model are 0, the function raises `ValueError`,
  because a perfect history usually means wrong data.
- **Range:** with negative weights, the combined prediction can lie outside the range of the single
  ones.
- **Missing values:** they raise `ValueError`. All models need errors for the same observations.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Judging the weights by the past errors.* The combination always looks best there. Keep some
  observations aside.
- *Cutting negative weights to 0.* The result is not the best combination with weights from 0 to 1; that
  is another problem with its own solution.
- *Passing predictions instead of errors*, or errors on the training data of the models.
- *A long history of a changing world.* The relations between models can change, too.

## When, where, and why to use the method

Use the Bates–Granger combination when:

- the errors of the models are strongly related, and the models differ in quality;
- there are enough observations: about three times as many as models are the minimum, and about ten times
  as many are better;
- you can test the result on observations that were not used for the weights.

Avoid it, or take care, when:

- there are fewer than about $3K$ observations. Use [inverse error
  weighting](inverse_error_weighting.md) instead. Only if the errors of *all* models are strongly related
  *and* the models clearly differ in quality, the model with the smallest past error is often better than
  both methods;
- the errors are hardly related. Inverse error weighting is then better, for short and long histories;
- there are between about $3K$ and $10K$ observations. Use the method only if the test on separate data
  is convincing;
- negative weights are not acceptable, or the predictions must stay in a fixed range.

The method comes from economic forecasting. The review by de Menezes and others advises it for large
samples, and simpler methods for small ones or for errors of similar size {footcite:p}`menezes-2000`.
Wang and others report that the errors in the estimated weights are especially large if there are many
forecasts {footcite:p}`wang-2023`.

## Illustrations of the theory

```{figure} assets/bates_granger_combination_definition.svg
:alt: Two plots. Left, the best weights of two models with the mean square errors 1 and 4 against the correlation of their errors. At 0, they are 0.8 and 0.2. At the correlation 0.5, they are 1 and 0. Beyond, the first weight is above 1 and the second below 0. Right, the average cost of estimated weights against the number of observations per model, for 3, 5, and 10 models. All curves rise steeply near 1. At three observations per model, they are between 1.3 and 1.5, and at ten, between 1.07 and 1.1. Dashed lines mark both places.

Left: best weights for two models. Right: the average cost {eq}`bates-granger-cost`.
```

On the left, the weight of the worse model becomes negative at the correlation 0.5. On the right, follow
a curve from right to left: with fewer observations per model, the cost first grows slowly and then very
quickly. The value 1 means that nothing is lost.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py).

## Worked practical example

### Problem statement

On four days, a first model was wrong by $1, -1, 1, -1$ °C and a second one by $2, -1, 1, -2$ °C. Which
weights would have been best on these days? The page on [inverse error
weighting](inverse_error_weighting.md) uses the same numbers. There, the combination was worse than the
first model alone.

### Mathematical setup

There are $n = 4$ observations and $K = 2$ models:

$$
e = \begin{pmatrix} 1 & 2 \\ -1 & -1 \\ 1 & 1 \\ -1 & -2 \end{pmatrix} .
$$

### Step-by-step mathematical solution

*Mean products.* By {eq}`bates-granger-matrix`,

$$
S_{11} = \tfrac{1 + 1 + 1 + 1}{4} = 1 , \qquad S_{22} = \tfrac{4 + 1 + 1 + 4}{4} = \tfrac{5}{2} , \qquad
S_{12} = \tfrac{2 + 1 + 1 + 2}{4} = \tfrac{3}{2} .
$$

*Weights.* Here $S_{12} > S_{11}$, so expect a negative weight for the second model. By
{eq}`bates-granger-two`,

$$
w_1 = \frac{\frac{5}{2} - \frac{3}{2}}{1 + \frac{5}{2} - 3} = \frac{1}{\frac{1}{2}} = 2 , \qquad w_2 = -1 .
$$

*Result.* The errors of the combination are $2 e_{t1} - e_{t2} = 0, -1, 1, 0$, with the mean square
$\frac{1}{2}$. The first model alone has 1, equal weights have $\frac{13}{8} = 1.625$, and inverse
errors have $\frac{65}{49} \approx 1.327$.

On the days when both models are wrong by different amounts, the combination removes the error
completely. But four days are very few. The next example shows what such a result is worth.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import bates_granger_combination, inverse_error_weighting

errors = np.array([[1, 2], [-1, -1], [1, 1], [-1, -2]])
weights = {
    "first model alone": np.array([1, 0]),
    "equal weights": np.array([0.5, 0.5]),
    "inverse errors": inverse_error_weighting(errors),
    "Bates-Granger": bates_granger_combination(errors),
}
for name, values in weights.items():
    print(f"{name:18} {values.round(3)!s:15} {np.mean((errors @ values) ** 2):.3f}")

# Compare with the solution above.
np.testing.assert_allclose(weights["Bates-Granger"], [2, -1], rtol=1e-14)
```

### Results and example visualizations

The program prints weights and mean square errors:

```text
first model alone  [1 0]           1.000
equal weights      [0.5 0.5]       1.625
inverse errors     [0.714 0.286]   1.327
Bates-Granger      [ 2. -1.]       0.500
```

The numbers agree with the solution above.

```{figure} assets/bates_granger_combination_example.svg
:alt: Two bar charts. Left, the errors of both models and of the combination on four days. The combination has the error 0 on the first and the last day, where the second model is wrong by 2 and the first by 1. Right, the mean square errors: 1 for the first model, 1.625 for equal weights, 1.327 for inverse errors, and 0.5 for Bates–Granger.

Left: the data and the errors of the combination. Right: mean square errors on the same days.
```

**How to read the figure.** On the left, look at the first and the last day: the second model is wrong
by twice as much as the first, and "twice the first minus the second" is exactly right. On the right, a
short bar is good. Note that these are the days from which the weights were calculated.

## Advanced example: how long must the history be?

### Problem statement

Five models predict the daily demand of a shop. Their errors have a correlation of 0.8, because all use
the same sales data. *From how many days on should the shop use the Bates–Granger combination instead of
the best model?*

In the simple example, the weights were judged on the same days from which they came. This is the trap:
the past error is always small, and is smallest when the history is much too short.

The errors are simulated, so the exact mean square error on new days can be calculated for any weights.
The standard deviations of the models are 1, 1.25, 1.5, 1.75, and 2, as in the table above. The best
model has the mean square error 1.

### Mathematical setup

Let $T$ be the true matrix of the mean products. For given weights, the mean square error on new days is
$w^\mathsf{T} T\, w$. With $T$ in place of $S$, {eq}`bates-granger-definition` gives the ideal weights,
which nobody knows in practice.

For each length of the history, simulate many histories. Calculate the weights from each, and then both
errors: on the days of the history, and on new days.

### Step-by-step mathematical solution

*Ideal weights.* The smallest value of $w^\mathsf{T} T\, w$ is $1 / (\mathbf{1}^\mathsf{T} T^{-1}
\mathbf{1})$. All correlations are equal to $\rho = 0.8$, so $T^{-1}$ has a simple form. With the
standard deviations $\sigma_i$, $a = \sum 1 / \sigma_i$ and $b = \sum 1 / \sigma_i^2$,

$$
\mathbf{1}^\mathsf{T} T^{-1} \mathbf{1} = \frac{1}{1 - \rho} \left( b - \frac{\rho\, a^2}{1 + (K - 1) \rho} \right) .
$$

Here $a = 3.5381$ and $b = 2.6610$, so the value is $5 \left( 2.6610 - \frac{0.8 \cdot 12.5181}{4.2}
\right) = 1.383$, and the smallest error is $1 / 1.383 = 0.723$. The combination can save at most 28%
compared with the best model.

*Expected result.* By {eq}`bates-granger-cost`, the average error for 10 days is $0.723 \cdot
\frac{9}{5} = 1.30$, worse than the best model. For 15 days, it is $0.723 \cdot \frac{14}{10} = 1.01$,
about the same. For 50 days, it is $0.723 \cdot \frac{49}{45} = 0.79$, clearly better. The program
prints medians, which are smaller than the averages, because a few histories give very bad weights.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import bates_granger_combination, inverse_error_weighting

models = 5
spread = np.linspace(1, 2, models)
related = np.full((models, models), 0.8) + 0.2 * np.eye(models)
matrix = related * np.outer(spread, spread)  # the true mean products of the errors
factor = np.linalg.cholesky(matrix)
generator = np.random.default_rng(1)


def draw(count):
    """Simulate the errors of all models for some days."""
    return generator.normal(size=(count, models)) @ factor.T


def new_error(weights):
    """Compute the exact mean square error on new days; the best model has 1."""
    return weights @ matrix @ weights


def formula(errors):
    """Solve the equation directly, also for as many days as models."""
    weights = np.linalg.solve(errors.T @ errors, np.ones(models))
    return weights / weights.sum()


ideal = formula(factor.T)
print(f"ideal weights {ideal.round(2)}, error {new_error(ideal):.3f}")

print("days   past   new   worse than best model   inverse errors, new")
results = {}
for count in (5, 6, 10, 15, 25, 50, 150):
    rows = []
    for _ in range(2000):
        errors = draw(count)
        # The function refuses 5 days for 5 models. The formula shows why.
        weights = formula(errors) if count == models else bates_granger_combination(errors)
        past = np.mean((errors @ weights) ** 2)
        rows.append((past, new_error(weights), new_error(inverse_error_weighting(errors))))
    results[count] = np.array(rows)
    past, new, simple = np.median(rows, axis=0)
    worse = np.mean(results[count][:, 1] > 1)
    print(f"{count:4}  {past:5.2f} {new:5.2f}  {worse:22.0%}  {simple:20.2f}")
```

### Results and example visualizations

The program prints:

```text
ideal weights [ 1.18  0.36 -0.02 -0.21 -0.31], error 0.723
days   past   new   worse than best model   inverse errors, new
   5   0.06  2.32                     91%                  1.51
   6   0.17  1.73                     87%                  1.51
  10   0.39  1.11                     63%                  1.50
  15   0.50  0.93                     38%                  1.49
  25   0.59  0.84                     13%                  1.49
  50   0.65  0.78                      0%                  1.49
 150   0.70  0.74                      0%                  1.49
```

The columns contain medians of 2000 histories. The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/bates_granger_combination_data.svg
:alt: Errors of five models on 30 days, drawn as five lines. The lines rise and fall together on most days. The line of the fifth model has the largest swings, from about minus 5 to 4.

One simulated history of 30 days. Each line is a model, with its standard deviation in the legend.
```

**How to read the figure.** Follow the lines from day to day: they move up and down together. This is
the correlation of 0.8. The common movement is what the combination can use, and it is also why a simple
average helps little: it cannot cancel an error that all models share.

#### Past and new errors

```{figure} assets/bates_granger_combination_advanced.svg
:alt: Two plots against the length of the history from 5 to 150 days. Left, the median mean square error. On past days it rises from 0.06 to 0.70, and on new days it falls from 2.3 to 0.74. The curve for new days crosses the level of the best model between 10 and 15 days. Inverse errors stay at 1.5. Right, the share of histories for which the combination is worse than the best model. It falls from 91% at 5 days to 63% at 10, 38% at 15, 13% at 25, and 0% at 50. Dashed lines mark two, three, and ten times as many days as models.

Left: the same weights on past and on new days. Right: how often the best single model would have been better.
```

**How to read the figure.** On the left, the distance between the two curves is the self-deception. With
5 days, the past error is 0.06 and the new one above 2. Both curves approach the ideal value from
different sides. On the right, look for the point where you find the risk acceptable.

**What this means for the shop.**

- With 5 or 6 days, the combination is usually harmful. The function refuses 5 days. It accepts 6, but
  this is no recommendation.
- With 10 days, that is $2K$, it is still worse than the best model in 63% of the cases.
- With 15 days, or $3K$, it is better in about six of ten cases. This is the minimum. With 25 days, it is
  better in 87% of the cases.
- With 50 days, or $10K$, it is practically always better.
- So the shop should use the model with the smallest past error for about the first 15 days. Between 15 and
  50 days, it should use the combination if a test on separate days confirms it. From about 50 days on,
  there is little risk.
- Inverse errors are worse than the best model here, for every length of the history. The errors of all
  models are strongly related, and the models clearly differ in quality. If one of the two were not true,
  inverse errors would be a good choice for the first days.

**Before you use this with your own data:**

- Count the observations and the models. About $3K$ observations are the minimum, and about $10K$ are
  better. With fewer than $3K$, use inverse error weighting, or remove models. Use the best model
  only if the errors of all models are strongly related and the models clearly differ in quality.
- Calculate the weights from the older part of the data, and compare the errors on the newer part with
  the best model, with equal weights, and with inverse errors.
- Look at the weights. If some are in the hundreds, two models are almost the same.
- Calculate the weights again for another part of the data. If they change a lot, do not trust them.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Combining several models](../../tutorials/tutorial-17-combining-models.md): weights for
  three weather services, and the number of past days that they need.

## References and Further Reading

Wang and others give the formula with its assumptions (pages 7 and 10 of the preprint). De Menezes and
others summarize when it is better than simpler methods; see their sections 3.4 and 4. The original
article of Bates and Granger from 1969 was not used for this page. The derivations and simulations are
our own.

```{footbibliography}
```
