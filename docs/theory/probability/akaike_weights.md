# Akaike weights

## Overview

Several models were fitted to the same data, and an *information criterion* gives a number for each
of them. The best known one is the AIC, the Akaike information criterion. The lower the number, the
better the model. But how much better is 202 than 204? The bare numbers do not tell. Akaike weights
turn them into shares that add up to 1, for example 73% and 27%.

The input is one criterion value for each model. The result is one weight for each model. The
weights show whether one model is clearly the best, or whether several are almost equally good. They
can also be used to average the predictions of the models.

An information criterion judges two things together: how well the model fits the data, and how many
numbers were adjusted for this. Without the second part, the most complicated model would always win.

You need to know what a fitted model is. The same formula also turns the BIC, another criterion,
into weights, which are then called *Schwarz weights*. The guide [AIC and BIC, step by
step](../guides/model_selection_criteria.md) explains both criteria from the beginning.

In Axilentra, the method identifier is `probability.akaike_weights` and the source catalog entry is
[E0142](../../IMPLEMENTATION_PROGRESS.md#e0142).

## Axilentra usage

```python
from axilentra.probability import akaike_weights

weights = akaike_weights([204, 202])
assert weights.round(4).tolist() == [0.2689, 0.7311]
```

The full signature is `akaike_weights(criteria, *, backend=None)`. The function does not fit the
models and does not compute the criterion. See the [API reference](../../api/probability.md) for
accepted types and errors. The function is available from version 0.5.0 and is part of every
installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `criteria` | $c_1, \dots, c_K$ | Value of the criterion for each of the $K$ models; **lower is better** | At least one number, shape $(K,)$. Plus infinity is allowed and gives the weight 0 | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $w_1, \dots, w_K$ | Weight of each model, in the given order | `float64` array of shape $(K,)$, from 0 to 1, with the sum 1 | Not applicable |

## Mathematical formulation

For the model $i$, let $L_i$ be the largest *likelihood*: the probability (or density) of the data
for the best values of its parameters. Let $k_i$ be the number of parameters that were adjusted. The
AIC is

$$
\text{AIC}_i = -2 \ln L_i + 2 k_i .
$$ (akaike-criterion)

The first part is small for a good fit. The second part, the *penalty*, grows with the number of
parameters. The function needs only the finished values $c_i$. It computes the distance of each
model from the best one, and from this the weights:

$$
\Delta_i = c_i - \min_j c_j , \qquad
w_i = \frac{\exp(-\Delta_i / 2)}{\sum_{j=1}^{K} \exp(-\Delta_j / 2)} .
$$ (akaike-definition)

In words: the best model gets the size 1, every other model a size below 1, and all sizes are divided
by their sum. These are the equations (1), (2), and (4) of Wagenmakers and Farrell
{footcite:p}`wagenmakers-2004`.

**Related criteria** use the same weights:

- AICc, for few data. It adds $2 k (k + 1) / (n - k - 1)$ to the AIC, where $n$ is the number of
  observations. Wagenmakers and Farrell quote the advice to use it if there are fewer than 40
  observations for each parameter {footcite:p}`wagenmakers-2004`.
- BIC $= -2 \ln L + k \ln n$. For $n \ge 8$, its penalty is larger than that of the AIC, so it prefers
  simpler models.

## Theory and mathematical reasoning

### Why the exponential function and the factor 1/2

By {eq}`akaike-criterion`, $\exp(-\text{AIC}_i / 2) = L_i\, e^{-k_i}$. The step back from the criterion
therefore gives a likelihood again, reduced by the factor $e$ for every parameter. The ratio of two
weights is the ratio of these sizes:

$$
\frac{w_i}{w_j} = \exp\!\left( \frac{c_j - c_i}{2} \right) = \frac{L_i}{L_j}\, e^{k_j - k_i} .
$$ (akaike-ratio)

Some values are worth remembering:

| Difference of the criterion | Ratio of the weights |
| --- | --- |
| 0 | 1 |
| 2 | 2.7 |
| 10 | 148 |

Only differences matter. If the same number is added to all criteria, the weights stay the same. So
constants that are equal for all models can be left out of $-2 \ln L$.

### What a weight means, and what not

The AIC estimates how much information is lost if the model replaces the unknown true distribution.
Wagenmakers and Farrell describe a weight as the probability that the model is the best one *in this
sense*, given the data and the set of models {footcite:p}`wagenmakers-2004`. Three limits follow:

- A weight is **not** the probability that the model is true. No model in the list has to be true.
- The weights depend on the list. The best of several bad models also gets a large weight.
- The weights come from one sample. Another sample gives other weights.

The second point has a side effect. Take a model with a criterion that is lower by 2 than that of one
other model: its weight is 73%. If ten equally good variants of the other model are in the list, it is
only 21%, although nothing about the best model has changed. Do not add many small variants of one
model.

### Averaging predictions

If each model predicts a number $\mu_i$, the average $\sum w_i \mu_i$ uses all models in
proportion to their weights. This is often reasonable if no model is clearly the best. The function
[bayesian_model_averaging](bayesian_model_averaging.md) also gives the uncertainty of such an
average. With equal probabilities before the data, its weights are the same as
`akaike_weights(-2 * log_evidences)`.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $K$ models | $O(K)$ |
| Auxiliary memory | $O(K)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes, all models at once |

- **Calculation:** the function subtracts the smallest value first. The direct way over
  $\exp(-c / 2)$ fails for ordinary data: for the criteria 2000 and 2002, both exponentials round to 0,
  and the division is impossible. After the subtraction, the best model always has the size 1.
- **Very bad models:** from a difference of 1491 on, the weight rounds to exactly 0. To compare two
  such models, use the difference of their criteria, not the ratio of the weights.
- **Infinity:** plus infinity means that the data are impossible for the model. The weight is 0. At
  least one value must be finite.
- **Minus infinity and missing values:** they raise `ValueError`. Minus infinity usually means that a
  model describes one observation with a spread of 0, which is an error of the model and not a
  perfect fit.
- **One model:** its weight is 1, which says nothing about its quality.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Passing the log-likelihood.* A higher log-likelihood is better, so the order is reversed. For $-100$
  and $-98$, the worse model gets the weight 73%, without an error. Pass the AIC, or at least
  $-2 \ln L + 2k$.
- *Different data.* All models must be fitted to exactly the same observations. If one model skips
  rows with missing values, its criterion cannot be compared.
- *Different forms of the target.* A model for $y$ and a model for $\ln y$ have criteria on different
  scales.
- *Mixing criteria.* Use the AIC for all models, or the BIC for all models.
- *Passing a mean square error or $R^2$.* They are not information criteria. The function cannot
  notice this.
- *Counting parameters wrongly.* The variance of the noise is also a parameter if it is estimated.

## When, where, and why to use the method

Use Akaike weights when:

- you have the AIC, AICc, or BIC of several models for the same data;
- you want to report how clear the choice of a model is, and not only the winner;
- several models are almost equally good, and you want to average their predictions.

Avoid them, or take care, when:

- you have measured how well the models predict new data. Weights from these errors are more direct:
  use [inverse error weighting](inverse_error_weighting.md) or the [Bates–Granger
  combination](bates_granger_combination.md);
- the models were not fitted by the largest likelihood. The AIC is not defined for them;
- you need the probability of each model under explicit assumptions. Use [Bayesian model
  averaging](bayesian_model_averaging.md);
- you need to know whether the best model is any good. Look at its errors.

Wagenmakers and Farrell recommend the weights as an addition to the bare AIC values in psychology,
where several theories often explain the same experiment {footcite:p}`wagenmakers-2004`.

## Illustrations of the theory

```{figure} assets/akaike_weights_definition.svg
:alt: Two plots. Left, the weights of two models against the difference of their criteria. Both are 50% at 0. At 2, they are 73% and 27%, and at 10 the worse model has almost 0. Right, the weight of the best model against the number of other models that are worse by 2, 5, or 10. For 2, it falls from 73% to 21% for ten others. For 5, it falls to 55%. For 10, it stays above 93%.

Left: two models. Right: the best model together with 1 to 10 equally good others.
```

On the left, a difference of 2 still leaves a clear chance for the worse model, and a difference of
10 almost none. On the right, follow the lowest line: many rivals that are only slightly worse take
most of the weight together.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py).

## Worked practical example

### Problem statement

Five models were fitted to the same experiment. Their AIC values are 204, 202, 206, 206, and 214. How
strongly do the data support the second model? The first and the second model are two versions of the
same theory. How strong is the support for this theory? The numbers are the made-up example of
Wagenmakers and Farrell, Table 1 {footcite:p}`wagenmakers-2004`.

### Mathematical setup

There are $K = 5$ models. The smallest value is $\min_j c_j = 202$, so the differences are

$$
\Delta = (2, 0, 4, 4, 12) .
$$

### Step-by-step mathematical solution

*Sizes.* By {eq}`akaike-definition`, take $\exp(-\Delta_i / 2)$:

| Model | $\Delta_i$ | $\exp(-\Delta_i / 2)$ | Weight $w_i$ |
| --- | --- | --- | --- |
| 1 | 2 | 0.36788 | 0.2242 |
| 2 | 0 | 1 | 0.6094 |
| 3 | 4 | 0.13534 | 0.0825 |
| 4 | 4 | 0.13534 | 0.0825 |
| 5 | 12 | 0.00248 | 0.0015 |
| Sum | | 1.64103 | 1 |

*Weights.* Divide each size by the sum, for example $0.36788 / 1.64103 = 0.2242$.

*Second against first model.* By {eq}`akaike-ratio`, the ratio is $e^{2/2} = 2.718$.

*The common theory.* The weights of its two versions add up to $0.2242 + 0.6094 = 0.8335$ (with
unrounded weights).

The second model is the best one, but a weight of 61% is no certainty. The support for the theory
behind the first two models is clearer than the support for one of its versions.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.probability import akaike_weights

aic = [204, 202, 206, 206, 214]
weights = akaike_weights(aic)
print("weights:", weights.round(4).tolist())
print(f"second model against the first: {weights[1] / weights[0]:.3f}")
print(f"first two models together: {weights[:2].sum():.3f}")

# Compare with the solution above, written with exact numbers.
sizes = [math.exp(-1), 1, math.exp(-2), math.exp(-2), math.exp(-6)]
np.testing.assert_allclose(weights, np.array(sizes) / sum(sizes), rtol=1e-14)
```

### Results and example visualizations

The program prints:

```text
weights: [0.2242, 0.6094, 0.0825, 0.0825, 0.0015]
second model against the first: 2.718
first two models together: 0.834
```

The numbers agree with the solution above. The published table shows 0.0824 for the third and fourth
model. The exact value is 0.08247, so 0.0825 is the correctly rounded one.

```{figure} assets/akaike_weights_example.svg
:alt: Two bar charts for five models. Left, the AIC values 204, 202, 206, 206, and 214, as differences from the best value: 2, 0, 4, 4, and 12. Right, the weights: 22%, 61%, 8%, 8%, and 0.2%.

Left: the data, as differences from the lowest AIC. Right: the weights.
```

**How to read the figure.** On the left, a short bar is good, and the second model has no bar because
it is the best. On the right, a long bar is good. A difference of 12 on the left becomes a weight that
is hardly visible on the right.

## Advanced example: how sure is the shape of a curve?

### Problem statement

A sensor was read at 30 settings between $-1$ and $1$. The readings follow a smooth curve, with some
noise. *Which degree must a polynomial have to describe the curve, and how sure is this choice?*

In the simple example, the criteria were given. Here, they must be computed, and there are two traps.
The first is to judge the models only by their fit. The second is to take the weight of one sample as
a fixed fact.

The data are simulated, so the answer is known: the curve is $1 + 0.8 x - 1.2 x^2$, with the
degree 2. The noise has a normal distribution with the standard deviation 0.3.

### Mathematical setup

A polynomial of the degree $d$ has $d + 1$ coefficients. The variance of the noise is not known and
is estimated, too. So there are $k = d + 2$ parameters.

For normal noise, the largest likelihood is reached by least squares. With the sum $R$ of the squared
differences between the readings and the fitted curve,

$$
-2 \ln L = n \ln \frac{R}{n} + \text{constant} .
$$

The constant is the same for all degrees and can be left out. With only $n = 30$ readings for up to 7
parameters, use the AICc.

### Step-by-step mathematical solution

*A small instance.* Calculate the AICc for the degrees 2 and 3 by hand. The program below gives
$-2 \ln L = -74.42$ and $-75.07$, without the constant. The numbers of parameters are $k = 4$ and
$k = 5$:

$$
\begin{aligned}
\text{degree 2:} &\quad -74.42 + 8 + \tfrac{2 \cdot 4 \cdot 5}{30 - 4 - 1} = -74.42 + 8 + 1.60 = -64.82 , \\
\text{degree 3:} &\quad -75.07 + 10 + \tfrac{2 \cdot 5 \cdot 6}{30 - 5 - 1} = -75.07 + 10 + 2.50 = -62.57 .
\end{aligned}
$$

The degree 3 fits slightly better, by 0.65, but pays 2.90 more for its additional parameter. The
ratio of the weights is $e^{(64.82 - 62.57) / 2} = e^{1.125} \approx 3.1$ in favor of the degree 2.

*Why the fit alone is misleading.* A polynomial of a higher degree can copy every polynomial of a
lower degree by setting the additional coefficients to 0. So $R$ can never grow with the degree, and
$-2 \ln L$ always prefers the highest degree in the list.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import akaike_weights

x = np.linspace(-1, 1, 30)
degrees = range(6)


def true_curve(x):
    return 1 + 0.8 * x - 1.2 * x**2


def criteria(y):
    """Fit polynomials of the degrees 0 to 5 and compute -2 ln L and AICc of each."""
    n = len(y)
    fit, corrected = [], []
    for degree in degrees:
        columns = np.vander(x, degree + 1)
        rest = y - columns @ np.linalg.lstsq(columns, y, rcond=None)[0]
        k = degree + 2  # the coefficients and the variance of the noise
        fit.append(n * np.log(np.mean(rest**2)))  # -2 ln L without a common constant
        corrected.append(fit[-1] + 2 * k + 2 * k * (k + 1) / (n - k - 1))
    return np.array(fit), np.array(corrected)


y = true_curve(x) + np.random.default_rng(2).normal(0, 0.3, 30)
fit, aicc = criteria(y)
weights = akaike_weights(aicc)
print("degree      ", "".join(f"{degree:8}" for degree in degrees))
print("-2 ln L     ", "".join(f"{value:8.2f}" for value in fit))
print("AICc        ", "".join(f"{value:8.2f}" for value in aicc))
print("weight      ", "".join(f"{value:8.3f}" for value in weights))
print("from -2 ln L", "".join(f"{value:8.3f}" for value in akaike_weights(fit)))

# The same experiment 1000 times: how much do the weights change?
generator = np.random.default_rng(100)
repeated = np.array(
    [akaike_weights(criteria(true_curve(x) + generator.normal(0, 0.3, 30))[1]) for _ in range(1000)]
)
best = repeated.argmax(axis=1)
print("degree 2 has the largest weight in", f"{np.mean(best == 2):.0%}", "of the samples")
print("its weight: middle 90% from", np.quantile(repeated[:, 2], [0.05, 0.95]).round(2).tolist())
```

### Results and example visualizations

The program prints:

```text
degree              0       1       2       3       4       5
-2 ln L        -21.58  -36.89  -74.42  -75.07  -78.00  -79.25
AICc           -17.14  -29.97  -64.82  -62.57  -62.35  -60.16
weight          0.000   0.000   0.583   0.190   0.170   0.057
from -2 ln L    0.000   0.000   0.051   0.071   0.306   0.572
degree 2 has the largest weight in 84% of the samples
its weight: middle 90% from [0.18, 0.77]
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/akaike_weights_data.svg
:alt: Thirty readings between minus 1 and 1 with the fitted polynomials of the degrees 1, 2, and 5 and the true curve. The straight line misses the bend. The degree 2 stays close to the true curve. The degree 5 falls steeply at the right end, where the last three readings are low.

The readings, the true curve, and three of the six fitted polynomials.
```

**How to read the figure.** The dots are the readings. The straight line cannot bend and misses the
readings in the middle and at the ends. The degree 5 comes closest to the dots, but part of its
bending follows the noise: compare it with the thick gray curve.

#### The weights

```{figure} assets/akaike_weights_advanced.svg
:alt: Two plots. Left, the weights of the degrees 0 to 5 from the AICc and from the fit alone. The AICc gives 58% to the degree 2, 19% to 3, 17% to 4, and 6% to 5. The fit alone gives 57% to the degree 5. Right, a histogram of the weight of the degree 2 in 1000 simulated samples. Most weights lie between 0.6 and 0.8, but some are close to 0. A line marks the weight of the sample on the left, 0.58.

Left: weights with and without the penalty. Right: the weight of the degree 2 in 1000 new samples of
the same experiment.
```

**How to read the figure.** On the left, compare the two bars of each degree. With the penalty, the
degree 2 leads. Without it, the highest degree leads, as the theory predicts. On the right, each
sample contributes one weight. A wide histogram means that a single weight is not reliable.

**What this means for the sensor.**

- The degree 2 is the best choice, and the degrees 0 and 1 are excluded.
- The choice is not certain. The higher degrees have 42% of the weight together. This does not mean that
  the curve is more complicated, only that 30 readings cannot exclude it.
- In 1000 repetitions, the degree 2 had the largest weight in 84% of the samples. Its weight was
  between 0.18 and 0.77 in the middle 90% of them. So a weight of 0.58 can easily be 0.4 or 0.7 in the
  next experiment.

**Before you use this with your own data:**

- Check that all models were fitted to the same rows of the data.
- Count all estimated parameters, also the variance of the noise, and use the AICc for few data.
- Look at the fit of the best model. The weights do not show whether it is good.
- Report the weights of all models, not only the largest one. If several are large, average the
  predictions, or say openly that the data do not decide.

## Tutorials

These tutorials use the method in practice, each with a simple and an advanced notebook:

- [Combining several models](../../tutorials/tutorial-17-combining-models.md): weights for six
  curves through the same measurements, in the advanced notebook.
- [Distributions with heavy tails](../../tutorials/tutorial-19-distributions-with-heavy-tails.md): weights
  for seven distributions that were fitted to the same data, in the advanced notebook.

## References and Further Reading

Wagenmakers and Farrell explain the weights, their meaning, and the weights from the BIC on five
pages. The steps in the section on theory are derived on this page.

```{footbibliography}
```
