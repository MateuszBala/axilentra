# Bayesian model averaging

## Overview

Several models predict the same quantity, and the data do not decide clearly between them. A common
way is to take the best model and forget the others. The prediction then looks more certain than it
is, because the doubt about the model is lost. Bayesian model averaging, often called BMA, keeps all
models. It weights each one by its probability after the data, and gives the mean and the variance
of the combined prediction.

The input for each model is the logarithm of its *evidence*, the mean of its prediction, and the
variance of its prediction. The evidence is the probability of the data under the model. The variance
of the result has two parts: the uncertainty within the models, and their disagreement.

You need the ideas of a mean and a variance. The [Akaike weights](akaike_weights.md) are a simpler
relative that needs only a fitted model and no evidence.

In Axilentra, the method identifier is `probability.bayesian_model_averaging`. The source catalog
entries are [C0049](../../IMPLEMENTATION_PROGRESS.md#c0049) and
[C0050](../../IMPLEMENTATION_PROGRESS.md#c0050), "M models, C model cost". The second is another
description of the same method, with the time it takes written in the name. One function covers both.

## Axilentra usage

```python
from math import log

from axilentra.probability import bayesian_model_averaging

result = bayesian_model_averaging([log(3), 0], means=[0, 4], variances=[1, 3])
assert result.weights.round(12).tolist() == [0.75, 0.25]
assert (round(result.mean, 12), round(result.variance, 12)) == (1.0, 4.5)
```

The full signature is
`bayesian_model_averaging(log_evidences, means, variances, *, prior=None, backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0 and is part of every installation.

The function does not fit the models and does not compute their evidence.

**Many points at once.** The weights depend on the data, not on the predicted point. For a whole
curve, pass tables with **one point per row and one model per column**:

```python
curve = bayesian_model_averaging([log(3), 0], [[0, 4], [2, 2]], [[1, 3], [1, 1]])
assert curve.mean.round(12).tolist() == [1.0, 2.0]
assert curve.variance.round(12).tolist() == [4.5, 1.0]
```

If there are as many points as models, the function cannot notice swapped rows and columns.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `log_evidences` | $\ln Z_1, \dots, \ln Z_K$ | Natural logarithm of the evidence of each of the $K$ models | At least one number, shape $(K,)$. Minus infinity is allowed and gives the weight 0 | Required |
| `means` | $\mu_k$ | Mean of the prediction of each model | Finite, shape $(K,)$ for one point or $(m, K)$ for $m$ points | Required |
| `variances` | $v_k$ | **Variance** of the prediction of each model, not the standard deviation | Finite, not negative, the same shape as `means`; squared unit of the prediction | Required |
| `prior` | $\pi_k$ | Probability of each model before the data | $K$ numbers from 0 to 1 with the sum 1, with a tolerance of $10^{-6}$ | `None`: all equal, $1/K$ |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| `result.weights` | $w_k$ | Probability of each model after the data | `float64` array of shape $(K,)$ with the sum 1 | Not applicable |
| `result.mean` | $\mu$ | Mean of the combined prediction | `float`, or an array of shape $(m,)$ | Not applicable |
| `result.variance` | $\sigma^2$ | Variance of the combined prediction | `float`, or an array of shape $(m,)$; squared unit | Not applicable |

## Mathematical formulation

The *evidence* of the model $k$ is the probability of the data, averaged over all values $\theta$ of
its parameters. The average uses the distribution $p(\theta \mid k)$ that was assumed for the
parameters before the data:

$$
Z_k = \int p(\text{data} \mid \theta, k)\, p(\theta \mid k)\, d\theta .
$$ (bma-evidence)

The probabilities of the models after the data, and the two numbers that describe the combined
prediction, are

$$
w_k = \frac{Z_k \pi_k}{\sum_{l=1}^{K} Z_l \pi_l} , \qquad
\mu = \sum_{k=1}^{K} w_k \mu_k , \qquad
\sigma^2 = \sum_{k=1}^{K} w_k v_k + \sum_{k=1}^{K} w_k (\mu_k - \mu)^2 .
$$ (bma-definition)

In words: a model is probable if it was plausible before and predicted the data well. The combined
mean is the weighted average of the means. The first part of the variance is the average uncertainty
*within* the models, and the second part grows if the models *disagree*.

Hoeting and others give the weights and the evidence in the equations (2) and (3), and below them the
mean and the variance {footcite:p}`hoeting-1999`. They write the variance as
$\sum w_k (v_k + \mu_k^2) - \mu^2$. This is the same, because
$\sum w_k (\mu_k - \mu)^2 = \sum w_k \mu_k^2 - \mu^2$.

## Theory and mathematical reasoning

### Where the weights come from

The weights are Bayes' rule, applied to models. The probability that the model $k$ is right *and* the
data occur is $\pi_k Z_k$. Divide it by the sum over all models, which is the probability of the data.
This assumes that exactly one model of the list is right. If none is, the weights still order the
models by how well they predicted the data.

### Where the two parts of the variance come from

Imagine the prediction as two steps: draw a model with the probabilities $w_k$, and then a number
from its prediction. The square of the distance from $\mu$ is, for a given model, on average
$v_k + (\mu_k - \mu)^2$. The average over the models gives {eq}`bma-definition`.

So the combined variance is never smaller than the average variance of the models. It can be smaller
than that of a single, very uncertain model.

### Why the evidence is not the largest likelihood

The evidence averages over all parameter values that were possible before the data. A model with many
parameters can describe many different data sets and must spread its probability over all of them. It
gets a high evidence only if the additional parameters are really needed. The largest likelihood has
no such brake: it always prefers the model with more parameters, if one contains the other.

If the evidence is hard to compute, the BIC gives an approximation, $\ln Z \approx -\text{BIC} / 2$ with
$\text{BIC} = -2 \ln L + d \ln n$ for $d$ parameters and $n$ observations
{footcite:p}`wagenmakers-2004`. With equal prior probabilities, the weights are then the same as
`akaike_weights(bic)`; see the [Akaike weights](akaike_weights.md).

### What may be left out of the evidence

A constant that is **the same for all models** cancels in {eq}`bma-definition`. A constant that
**differs** between the models must stay, for example the constant factor of the distribution of the
parameters.

For the same reason, the assumed distribution of the parameters must have the integral 1. "All values
are equally likely, without a limit" does not define an evidence. The result would contain an
arbitrary factor.

### The assumed width of the parameters matters

This is the most surprising property. Take 20 measurements with the mean 0.5 and the known standard
deviation 1. Model 1 says that the true value is 0. Model 2 says that it is unknown, with a normal
distribution of the mean 0 and the standard deviation $\tau$ before the data. For $n$ measurements
with the mean $\bar{x}$, the integral {eq}`bma-evidence` gives

$$
\ln \frac{Z_2}{Z_1} = -\frac{1}{2} \ln(1 + n \tau^2) + \frac{n \bar{x}^2}{2} \cdot \frac{n \tau^2}{1 + n \tau^2} .
$$ (bma-width)

| $\tau$ | 0.5 | 1 | 10 | 100 |
| --- | --- | --- | --- | --- |
| Weight of model 2 | 0.766 | 0.702 | 0.214 | 0.027 |

The data are the same in all columns. A very wide assumption makes model 2 *less* probable, because
it wasted most of its probability on values that did not occur. A wide distribution is therefore not
a careful choice here. The *estimate* within model 2 hardly changes with $\tau$, but the weight does.

### Two numbers do not describe everything

The combined prediction is a *mixture*. If the models disagree, it has several peaks, and a mean
between them may be a value that no model expects. The rule "95% within two standard deviations"
does not have to hold. For the weights 0.9 and 0.1, the means 0 and 10, and the variances 1, the
interval $\mu \pm 2\sigma$ contains only 90% of the prediction. It misses the second model almost
completely.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $m$ points and $K$ models | $O(mK)$ |
| Auxiliary memory | $O(mK)$ |
| Input dimensions | 1 for the evidences; 1 or 2 for the means and variances |
| Processes arrays in bulk | Yes, all points and models at once |

- **Calculation:** the function works with logarithms and subtracts the largest one first, so a very
  small evidence such as $e^{-5000}$ is no problem.
- **Large means:** the disagreement is computed from the differences of the means. For the means
  $10^8$ and $10^8 + 1$ with equal weights and the variances 1, the result is 1.25, as it should be. The
  form with squares, $\sum w_k (v_k + \mu_k^2) - \mu^2$, gives 0 in double precision.
- **Models with the weight 0:** they do not affect the mean and the variance, whatever their numbers
  are. This includes models whose tiny weight was rounded to 0.
- **Prior probabilities of 0:** they are allowed and exclude a model. At least one model with a
  positive prior probability needs a finite evidence.
- **Overflow:** if a result or an intermediate result is too large for double precision, the function
  raises `OverflowError`.
- **Missing values:** they raise `ValueError`.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *The largest likelihood instead of the evidence.* The function cannot notice it, and complicated
  models get too much weight.
- *Standard deviations instead of variances.* Square them first.
- *Logarithms with another base.* The function expects natural logarithms.
- *Many copies of one model.* With equal prior probabilities, three almost equal models get three
  times the weight of one. Give them a smaller `prior` instead.
- *Reading the variance as complete.* It contains only the doubt about the models in the list.

## When, where, and why to use the method

Use Bayesian model averaging when:

- the evidence of each model can be computed, or well approximated;
- several models remain plausible, and their predictions differ;
- the uncertainty of the prediction matters as much as its mean.

Avoid it, or take care, when:

- you cannot justify the assumed distribution of the parameters. Try several widths and see whether
  the conclusion changes;
- you have errors of past predictions. They judge the models directly; use [inverse error
  weighting](inverse_error_weighting.md) or the [Bates–Granger
  combination](bates_granger_combination.md);
- you only have the AIC or the BIC. The [Akaike weights](akaike_weights.md) are enough.

Hoeting and others use the method to predict the course of a liver disease and the share of body fat.
In the first example, the most probable model has only 17% of the total probability. They call equal
prior probabilities a reasonable neutral choice if little is known {footcite:p}`hoeting-1999`.

## Illustrations of the theory

```{figure} assets/bayesian_model_averaging_definition.svg
:alt: Two plots. Left, the weight of the model with an unknown value against the assumed width on a logarithmic scale. It rises from about 0.5 to a peak of about 0.77 near the width 0.5 and then falls to nearly 0 for the width 1000. Right, the combined variance against the distance of two means. The part within the models is constant at 1, and the part between them grows as a parabola and is larger from the distance 2 on.

Left: the weight of model 2 in {eq}`bma-width`. Right: both parts of the variance for two models with
equal weights and the variance 1.
```

On the left, the same data give almost any weight, depending on the assumed width. On the right, the
disagreement soon dominates the variance if the means are far apart.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py).

## Worked practical example

### Problem statement

Two models predict the temperature of tomorrow, as the difference from the usual value. The first
expects 0 °C with the variance 1, the second 4 °C with the variance 3. The data of the past weeks are
three times as probable under the first model as under the second. What is the combined prediction?
And what changes if experience says that the second model is right three times as often? The numbers
are constructed for this example.

### Mathematical setup

There are $K = 2$ models with $\mu = (0, 4)$ and $v = (1, 3)$. Only the ratio of the evidences is
known, $Z_1 / Z_2 = 3$. This is enough, because a common factor cancels. Set $\ln Z = (\ln 3, 0)$. In
the first question, $\pi = \left( \frac{1}{2}, \frac{1}{2} \right)$, and in the second,
$\pi = \left( \frac{1}{4}, \frac{3}{4} \right)$.

### Step-by-step mathematical solution

*Equal prior probabilities.* The products $Z_k \pi_k$ are $\frac{3}{2}$ and $\frac{1}{2}$, and
their sum is 2. So

$$
w = \left( \tfrac{3}{4}, \tfrac{1}{4} \right) , \qquad
\mu = \tfrac{3}{4} \cdot 0 + \tfrac{1}{4} \cdot 4 = 1 .
$$

The two parts of the variance are

$$
\text{within: } \tfrac{3}{4} \cdot 1 + \tfrac{1}{4} \cdot 3 = \tfrac{3}{2} , \qquad
\text{between: } \tfrac{3}{4} (0 - 1)^2 + \tfrac{1}{4} (4 - 1)^2 = 3 , \qquad
\sigma^2 = \tfrac{9}{2} .
$$

*Other prior probabilities.* The products are $\frac{3}{4}$ and $\frac{3}{4}$, so both weights are
$\frac{1}{2}$. The mean is 2, and the variance is $2 + 4 = 6$.

In the first case, the forecast is 1 °C with a standard deviation of $\sqrt{4.5} \approx 2.1$ °C. Two
thirds of the variance come from the disagreement. Someone who trusts only the first model would
report 0 °C ± 1 °C and hide most of the doubt.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.probability import bayesian_model_averaging

for prior in (None, [1 / 4, 3 / 4]):
    result = bayesian_model_averaging([math.log(3), 0], [0, 4], [1, 3], prior=prior)
    print(
        f"weights {result.weights.round(4)}, mean {result.mean:.4f}, variance {result.variance:.4f}"
    )

# Compare with the solution above.
np.testing.assert_allclose(result.weights, [1 / 2, 1 / 2], rtol=1e-14)
np.testing.assert_allclose([result.mean, result.variance], [2, 6], rtol=1e-14)
```

### Results and example visualizations

The program prints:

```text
weights [0.75 0.25], mean 1.0000, variance 4.5000
weights [0.5 0.5], mean 2.0000, variance 6.0000
```

The numbers agree with the solution above.

```{figure} assets/bayesian_model_averaging_example.svg
:alt: Densities of the predicted temperature difference from minus 5 to 11 degrees. The first model is a narrow peak at 0, the second a low, wide one at 4. The combined prediction has a high peak near 0 and a second, low one at 4. Its mean, 1, lies on the falling side of the peak, with a line from minus 1.1 to 3.1 for one standard deviation on both sides.

The data are the two predictions, multiplied by their weights. The combined prediction is their sum.
```

**How to read the figure.** The two dashed curves are the predictions of the models. The solid curve
adds them. It is not a bell curve: it has a second, low peak at 4 °C. The dot shows the mean and the
line the standard deviation. They summarize the curve but do not show its shape.

## Advanced example: a prediction outside the data

### Problem statement

A sensor was read at 30 settings between $-1$ and $1$. The result is needed at the setting $1.5$,
where nobody has measured. *What is the prediction, and how uncertain is it?*

In the simple example, the evidences were given. Here, they must be computed from the data. The trap
is to choose the best model and to trust its uncertainty: the models agree where there are data, and
differ strongly outside.

The data are simulated, with the same curve as on the page on [Akaike weights](akaike_weights.md):
$1 + 0.8 x - 1.2 x^2$, with a normal noise of the standard deviation 0.3. The true value at $1.5$ is
$-0.5$. The sample was chosen because its best model fails outside the data. The last lines of the
program show how often this happens.

### Mathematical setup

The models are the polynomials of the degrees 0 to 5. The standard deviation of the noise, $s = 0.3$,
is known. Before the data, each coefficient has a normal distribution with the mean 0 and the standard
deviation $\tau = 1$, the *prior width*.

Then all quantities have exact formulas. Let the matrix $X$ have one row for each reading, with the
powers $1, x, x^2, \dots$ of its setting, and let $y$ contain the readings. Before the data, $y$ has a
normal distribution with the mean 0 and the covariance matrix $C = s^2 I + \tau^2 X X^\mathsf{T}$, where
$I$ is the matrix with ones on the diagonal and zeros elsewhere. So

$$
\ln Z = -\frac{1}{2} \left( y^\mathsf{T} C^{-1} y + \ln \det C + n \ln 2\pi \right) .
$$ (bma-linear-evidence)

After the data, the coefficients have a normal distribution with the covariance matrix $A = \left(
X^\mathsf{T} X / s^2 + I / \tau^2 \right)^{-1}$ and the mean $A X^\mathsf{T} y / s^2$. For a new setting
with the powers $g$, the prediction has the mean $g^\mathsf{T} A X^\mathsf{T} y / s^2$ and the variance
$g^\mathsf{T} A g$.

This is the uncertainty of the *curve*. A new *reading* at this setting also contains noise. To predict
it, add $s^2 = 0.09$ to the variance of each model. The program below describes the curve.

### Step-by-step mathematical solution

*A small instance.* Take one reading $y = 1$ at the setting $x = 1$, with $s = \tau = 1$, and compare
the degrees 0 and 1. All matrices are then simple:

- Degree 0: $X = (1)$, so $C = 1 + 1 = 2$ and $\ln Z = -\frac{1}{2} \left( \frac{1}{2} + \ln 2 + \ln
  2\pi \right) = -1.516$.
- Degree 1: $X = (1, 1)$, so $C = 1 + 2 = 3$ and $\ln Z = -\frac{1}{2} \left( \frac{1}{3} + \ln 3 + \ln
  2\pi \right) = -1.635$.

The weights are in the ratio $e^{-1.516 + 1.635} = e^{0.119}$, that is, 0.530 and 0.470. A single
reading can hardly separate the models. The simpler one is slightly ahead, because it expected a smaller
range of readings.

*Prediction at $x = 2$.* For the degree 0, $A = \frac{1}{2}$, so the mean is 0.5 and the variance 0.5.
For the degree 1, both coefficients have the mean $\frac{1}{3}$, which gives $\frac{1}{3} + \frac{2}{3}
= 1$. The variance is $1 + 4 - \frac{(1 + 2)^2}{3} = 2$. The two models already disagree outside the
data.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import bayesian_model_averaging

x = np.linspace(-1, 1, 30)
noise = 0.3
degrees = range(6)
places = np.linspace(-1, 1.5, 101)  # the last fifth lies outside the data


def true_curve(x):
    return 1 + 0.8 * x - 1.2 * x**2


def fit_all(y, points, width=1.0):
    """Compute the log evidence, the means and the variances for the degrees 0 to 5."""
    evidences, means, variances = [], [], []
    for degree in degrees:
        columns = np.vander(x, degree + 1, increasing=True)
        # Covariance matrix of the data, if the coefficients are not known.
        matrix = noise**2 * np.eye(len(x)) + width**2 * columns @ columns.T
        distance = y @ np.linalg.solve(matrix, y)
        evidences.append(
            -(distance + np.linalg.slogdet(matrix)[1] + len(x) * np.log(2 * np.pi)) / 2
        )
        # Distribution of the coefficients after the data.
        covariance = np.linalg.inv(columns.T @ columns / noise**2 + np.eye(degree + 1) / width**2)
        new = np.vander(points, degree + 1, increasing=True)
        means.append(new @ covariance @ columns.T @ y / noise**2)
        variances.append(((new @ covariance) * new).sum(axis=1))
    # One row for each point and one column for each model.
    return np.array(evidences), np.transpose(means), np.transpose(variances)


y = true_curve(x) + np.random.default_rng(2).normal(0, noise, 30)
evidences, means, variances = fit_all(y, places)
result = bayesian_model_averaging(evidences, means, variances)
best = int(result.weights.argmax())
print("weights of the degrees 0 to 5:", result.weights.round(3))
print("x     true   best model      average")
for index in (40, 80, 100):
    print(
        f"{places[index]:.1f}  {true_curve(places[index]):5.2f}  "
        f"{means[index, best]:5.2f} ± {variances[index, best] ** 0.5:.2f}  "
        f"{result.mean[index]:5.2f} ± {result.variance[index] ** 0.5:.2f}"
    )

for width in (0.3, 1, 10, 100):
    changed = bayesian_model_averaging(*fit_all(y, places, width))
    print(f"prior width {width:5}: weights {changed.weights.round(3)}")

# How often is the true value at x = 1.5 within two standard deviations?
generator = np.random.default_rng(100)
hits = []
for _ in range(1000):
    sample = true_curve(x) + generator.normal(0, noise, 30)
    evidences_new, center, spread = fit_all(sample, places[-1:])
    both = bayesian_model_averaging(evidences_new, center, spread)
    single = both.weights.argmax()
    truth = true_curve(1.5)
    hits.append(
        (
            abs(center[0, single] - truth) < 2 * spread[0, single] ** 0.5,
            abs(both.mean[0] - truth) < 2 * both.variance[0] ** 0.5,
        )
    )
print("true value covered: best model {:.1%}, average {:.1%}".format(*np.mean(hits, axis=0)))
```

### Results and example visualizations

The program prints:

```text
weights of the degrees 0 to 5: [0.    0.    0.319 0.116 0.321 0.244]
x     true   best model      average
0.0   1.00   0.96 ± 0.09   1.00 ± 0.10
1.0   0.60   0.14 ± 0.21   0.23 ± 0.24
1.5  -0.50  -4.26 ± 1.74  -3.33 ± 2.78
prior width   0.3: weights [0.    0.    0.011 0.008 0.544 0.437]
prior width     1: weights [0.    0.    0.319 0.116 0.321 0.244]
prior width    10: weights [0.    0.    0.946 0.042 0.01  0.002]
prior width   100: weights [0.    0.    0.995 0.004 0.    0.   ]
true value covered: best model 89.1%, average 100.0%
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/bayesian_model_averaging_data.svg
:alt: Thirty readings between minus 1 and 1 with the true curve. The predictions of the degrees 2, 3, 4, and 5 are close together where there are readings. To the right of 1, they separate: at 1.5, they lie between about minus 1 and minus 6, and all below the true curve.

The readings and the means of the four models with a noticeable weight. The area without readings is
shaded.
```

**How to read the figure.** Left of the shaded area, all four curves pass through the readings and
nearly cover each other. In the shaded area, no reading holds them together, and they separate. No
statistic of the readings can tell which one is right.

#### The best model and the average

```{figure} assets/bayesian_model_averaging_advanced.svg
:alt: Two plots with the settings from minus 1 to 1.5. Left, the best model, the degree 4, with a band of two standard deviations. Its band lies below the true curve at 1.5. Right, the average with its band. The band is as narrow as the left one among the data, and much wider beyond 1, where it contains the true curve.

Predictions with a band of two standard deviations on each side.
```

**How to read the figure.** The band should contain the thick gray curve, the truth. Among the data,
both bands are narrow and similar. Outside, the band of the best model misses the truth, and the band
of the average becomes wide enough.

**What this means for the sensor.**

- At $1.5$, the best model predicts $-4.26 \pm 1.74$, and the true value $-0.5$ is outside two standard
  deviations. The average gives $-3.33 \pm 2.78$. It is also far off, but it says so.
- The degrees 2 and 4 have almost the same weight, 0.319 and 0.321. Calling the degree 4 "the best
  model" hides this.
- In 1000 new samples, the band of the best model contained the true value in 89.1% of the cases and not
  in about 95%, as one would expect from two standard deviations. The band of the average contained it
  always. It is on the cautious side here.
- The prior width matters. With $\tau = 0.3$, high degrees win, because the true coefficients 1, 0.8,
  and $-1.2$ are then surprisingly large for the simple model. With $\tau = 10$, the degree 2 gets 95%.

**Before you use this with your own data:**

- Compute the evidence with all factors that differ between the models.
- Repeat the calculation with two or three other prior widths, and report if the weights change.
- Look at the predictions of the single models. If they disagree, show the whole mixture and not only
  its mean.
- Do not expect that the average repairs a list without a good model.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Combining several models](../../tutorials/tutorial-17-combining-models.md): the prediction
  of six curves together, outside the data, in the advanced notebook.

## References and Further Reading

Hoeting and others give the formulas on page 383 and discuss how to choose the models and their
prior probabilities. Their equation (13) on page 388 gives the BIC approximation as $-d \ln n$; the
definition of the BIC leads to $-\frac{d}{2} \ln n$, which is used on this page. Wagenmakers and Farrell
define the BIC in the equation (5). The formula for the prior width and the linear models are derived
on this page.

```{footbibliography}
```
