# Inverse error weighting

## Overview

Several models predict the same quantity, for example three weather services the temperature of
tomorrow. Instead of choosing one, average them. A service with small errors in the past should count
more than one with large errors. Inverse error weighting does this in the simplest way: the weight is
proportional to 1 divided by the mean square error.

The input is a table of past errors, with one row per day and one column per model. The result is one
weight for each model. The weights are never negative and add up to 1.

An average helps because errors in different directions partly cancel. The weights are the best
possible ones if the errors of the models are not related. The method does not check this. If the
errors of all models are strongly related and the models clearly differ in quality, the result can be
worse than the best single model.

You need the ideas of a mean and a square. The [Bates–Granger combination](bates_granger_combination.md)
also uses the relations between the errors, but needs many more observations.

In Axilentra, the method identifier is `probability.inverse_error_weighting` and the source catalog
entry is [E0145](../../IMPLEMENTATION_PROGRESS.md#e0145).

## Axilentra usage

```python
from axilentra.probability import inverse_error_weighting

weights = inverse_error_weighting([[1, 2], [-1, -2], [1, -2]])
assert weights.round(12).tolist() == [0.8, 0.2]
```

The full signature is `inverse_error_weighting(errors, *, backend=None)`. Pass the **errors**, that is,
the predictions minus the observed values, and not the predictions. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0 and is part of every installation.

To combine new predictions, multiply and add up:

```python
import numpy as np

new_predictions = np.array([[20.0, 25.0], [18.0, 19.0]])  # one row per day
assert (new_predictions @ weights).round(12).tolist() == [21.0, 18.2]
```

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `errors` | $e_{ti}$ | Error of the model $i$ in the observation $t$: the prediction minus the observed value | Finite numbers, shape $(n, K)$ for $n \ge 1$ observations and $K \ge 1$ models, all in the same unit | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $w_1, \dots, w_K$ | Weight of each model, in the order of the columns | `float64` array of shape $(K,)$, not negative, with the sum 1; no unit | Not applicable |

## Mathematical formulation

The *mean square error* of the model $i$ is

$$
s_i = \frac{1}{n} \sum_{t=1}^{n} e_{ti}^2 .
$$ (inverse-error-size)

The weights are the reciprocals, divided by their sum:

$$
w_i = \frac{1 / s_i}{\sum_{j=1}^{K} 1 / s_j} .
$$ (inverse-error-definition)

The factor $1/n$ cancels, so sums of squares give the same weights. Wang and others give this formula
as the equation (5), as one of five proposals of Bates and Granger {footcite:p}`wang-2023`. Because the
error is squared, a model with errors twice as large gets a quarter of the weight, not half.

**Squares around zero.** The errors are squared as they are. Their mean is not subtracted first. The
theory section explains why this matters.

## Theory and mathematical reasoning

### Why the reciprocal of the square error

Combine the predictions with any weights that add up to 1. The error of the combination in one
observation is then $\sum_i w_i e_{ti}$, because the observed value is subtracted exactly once.

Assume that the errors of different models are *not related*: the mean of $e_{ti} e_{tj}$ is 0 for
$i \ne j$. If you square the sum and take the mean, all products of different models vanish:

$$
\text{mean square error of the combination} = \sum_{i=1}^{K} w_i^2 s_i .
$$ (inverse-error-combined)

Which weights make this smallest? Move a small amount $\varepsilon$ of the weight from the model $j$ to
the model $i$. The sum changes by about $2 \varepsilon (w_i s_i - w_j s_j)$. At the smallest value, no
such move helps, so $w_i s_i$ must be the same for all models. This means $w_i \propto 1 / s_i$, which
is {eq}`inverse-error-definition`. Inserted in {eq}`inverse-error-combined`, it gives

$$
\frac{1}{\sum_{i=1}^{K} 1 / s_i} .
$$

This is smaller than every single $s_i$. Under this assumption, every additional model helps, even a
bad one. For $s = (1, 4)$, the result is 0.8.

### What happens if the errors are related

Real models often use the same data and are wrong on the same days. Take two models with the mean
square errors 1 and 4 and the correlation $\rho$ between their errors. The weights are $0.8$ and $0.2$
in all cases. The combination then has the mean square error

$$
0.8^2 \cdot 1 + 0.2^2 \cdot 4 + 2 \cdot 0.8 \cdot 0.2 \cdot 2 \rho = 0.8 + 0.64\, \rho .
$$

For $\rho > 0.3125$, this is more than 1, and the first model alone would be better. The function
cannot warn about this, because it looks at each column separately.

This sounds like a reason to always use the relations. But they must be estimated from the past, and
the estimate is uncertain. In their review, Wang and others report that combinations which ignore the
relations were often more successful {footcite:p}`wang-2023`.

### A constant offset counts as an error

Suppose that a model is always too high by nearly 10: its errors are 10.1, 9.9, 10.1, 9.9. Another model
has the errors 1, $-1$, $-1$, 1. The first one hardly *varies*, but it is always wrong. Compare the
weights from the squares around zero with weights from the variance, which subtracts the mean first:

| Weights from | First model | Second model | Mean square error of the combination |
| --- | --- | --- | --- |
| squares around zero | 0.0099 | 0.9901 | 0.99 |
| variance | 0.9901 | 0.0099 | 98.0 |

Weights that add up to 1 cannot remove an offset. So the variance rewards exactly the wrong model,
unless you also correct its future predictions. The advanced example does this.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ observations and $K$ models | $O(nK)$ |
| Auxiliary memory | $O(nK)$ |
| Input dimensions | 2 |
| Processes arrays in bulk | Yes, all models at once |

- **Range:** the combined prediction always lies between the smallest and the largest single one.
- **Unit:** if all errors are multiplied by the same number, the weights stay the same.
- **Few observations:** one row is enough for the formula, but the weights are then mostly chance.
- **Distant values:** a single huge error dominates the sum of squares and takes nearly all weight away
  from the model.
- **A model without any error:** if all errors of a model are 0, the function raises `ValueError`. The
  formula would divide by 0, and a perfect history usually means wrong data.
- **Very different sizes:** the function scales each column first, so the squares do not overflow. A
  hopeless model can get the weight 0 by rounding.
- **Missing values:** they raise `ValueError`. All models need errors for the same observations.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Passing the predictions.* The function cannot notice it. The model with the smallest predictions
  then gets the largest weight.
- *Errors on the training data.* A model that was adjusted to these observations looks better than it
  is. Use errors for observations that the model had not seen.
- *Swapped rows and columns.* The number of weights must be the number of models.
- *A long history of a changing world.* If the quality of the models changes, use only the recent rows.

## When, where, and why to use the method

Use inverse error weighting when:

- you have past errors of several models for the same observations;
- the history is short. Only one number per model is estimated;
- the models work in different ways, so that their errors are hardly related;
- the weights must be easy to explain and never negative. It is a good first choice.

Avoid it, or take care, when:

- the errors of *all* models are strongly related *and* the models clearly differ in quality. With a
  short history, the model with the smallest past error is then often better than this method and the
  [Bates–Granger combination](bates_granger_combination.md). In 200,000 simulated histories with 5 models,
  10 observations, the correlation 0.8, and standard deviations from 1 to 2, it was better than both in
  53% of the cases. With standard deviations from 1 to 1.2, this fell to 12%. With a long history, try the
  Bates–Granger combination;
- all models are about equally good. Equal weights are then as good and need no history;
- one model has an offset. Correct it first, as in the advanced example;
- you have no past errors, but an information criterion. Use [Akaike weights](akaike_weights.md).

Combining forecasts is common in economics and business. The review by de Menezes and
others advises this method for histories of medium length with a low correlation between the errors, and
equal weights if the errors have a similar size and a weak correlation {footcite:p}`menezes-2000`.

## Illustrations of the theory

```{figure} assets/inverse_error_weighting_definition.svg
:alt: Two plots. Left, the weights of two models against the ratio of their typical errors. Both are 0.5 at the ratio 1. At the ratio 2, they are 0.8 and 0.2, and at 4 they are 0.94 and 0.06. Right, the mean square error of the combination of two models against the correlation of their errors, for inverse errors, equal weights, and the best possible weights. The line for inverse errors crosses the level of the best single model at a correlation of 0.31.

Left: weights of two models. Right: mean square error of a combination of two models with the mean square
errors 1 and 4.
```

On the left, the weight of the worse model falls quickly, because the errors are squared. On the right,
the dashed horizontal line is the first model alone. Left of 0.31, combining with inverse errors helps.
Right of it, the first model alone is better. At the correlation 0, inverse errors are the best possible
weights.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py).

## Worked practical example

### Problem statement

On four days, a first thermometer model was wrong by $1, -1, 1, -1$ °C and a second one by
$2, -1, 1, -2$ °C. For tomorrow, they predict 20 °C and 27 °C. What is the combined prediction? The
numbers are constructed for this example.

### Mathematical setup

There are $n = 4$ observations and $K = 2$ models:

$$
e = \begin{pmatrix} 1 & 2 \\ -1 & -1 \\ 1 & 1 \\ -1 & -2 \end{pmatrix} .
$$

### Step-by-step mathematical solution

*Mean square errors.* By {eq}`inverse-error-size`, $s_1 = \frac{4}{4} = 1$ and
$s_2 = \frac{4 + 1 + 1 + 4}{4} = \frac{5}{2}$.

*Weights.* The reciprocals are $1$ and $\frac{2}{5}$, with the sum $\frac{7}{5}$:

$$
w = \left( \tfrac{5}{7}, \tfrac{2}{7} \right) \approx (0.7143, 0.2857) .
$$

*Tomorrow.* $\frac{5}{7} \cdot 20 + \frac{2}{7} \cdot 27 = 22$ °C.

*Was the average better in the past?* Its errors on the four days are $\frac{9}{7}, -1, 1,
-\frac{9}{7}$, with the mean square $\frac{65}{49} \approx 1.33$. This is **worse** than the first model
alone, which has 1. The reason is visible in the table: both models are always wrong in the same
direction, so nothing cancels. The [Bates–Granger combination](bates_granger_combination.md) uses the
same numbers and makes something of this relation.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import inverse_error_weighting

errors = np.array([[1, 2], [-1, -1], [1, 1], [-1, -2]])
weights = inverse_error_weighting(errors)
print("weights:", weights.round(4).tolist())
print("tomorrow:", round(float(weights @ [20, 27]), 4))
print("mean square error of the models:", np.mean(errors**2, axis=0).tolist())
print("of the combination:", round(float(np.mean((errors @ weights) ** 2)), 4))

# Compare with the solution above.
np.testing.assert_allclose(weights, [5 / 7, 2 / 7], rtol=1e-15)
```

### Results and example visualizations

The program prints:

```text
weights: [0.7143, 0.2857]
tomorrow: 22.0
mean square error of the models: [1.0, 2.5]
of the combination: 1.3265
```

The numbers agree with the solution above.

```{figure} assets/inverse_error_weighting_example.svg
:alt: Two bar charts. Left, the errors of both models and of the combination on four days. All three have the same sign on every day. Right, the mean square errors: 1 for the first model, 2.5 for the second, and 1.33 for the combination.

Left: the data and the errors of the combination. Right: mean square errors.
```

**How to read the figure.** On the left, look at the signs. On each day, all bars point in the same
direction, so the average lies between the errors of the models and cannot cancel them. On the right, a
short bar is good. Always make this comparison before you use a combination.

## Advanced example: a precise service with an offset

### Problem statement

Three weather services have predicted the temperature for 60 days. Service A is always about 2 °C too
high, but varies little. B and C have no offset, but vary more. *How should the forecasts be combined
for the coming days?*

The simple example only applied the formula. Here, the data must be understood first. Two traps wait:
weights from the variance, and a correction that is applied to the past but forgotten in the future.

The data are simulated, so the answer can be checked on 5000 further days. The errors are independent,
with the offsets 2, 0, 0 and the standard deviations 0.5, 1, 1.5 °C.

### Mathematical setup

An error consists of the offset $b_i$ and a varying part with the variance $\sigma_i^2$. Its mean
square is $s_i = b_i^2 + \sigma_i^2$. Compare three ways:

1. Weights from the errors as they are.
2. Subtract the past mean error of each service, and calculate the weights from what is left. Leave the
   new forecasts unchanged.
3. The same weights, but also subtract the past mean error from each new forecast.

### Step-by-step mathematical solution

*A small instance.* Take only A and B on four days, with the errors $2.5, 1.5, 2.5, 1.5$ and
$1, -1, -1, 1$. The sums of squares are $17$ and $4$, so the weights are $\frac{4}{21} = 0.190$ and
$\frac{17}{21} = 0.810$. After subtracting the mean 2, the errors of A are $\pm 0.5$ with the sum of
squares 1, and the weights become $\frac{4}{5}$ and $\frac{1}{5}$. The order is reversed.

*Expected result for 60 days, with exact values.* The mean squares are $s = (4.25, 1, 2.25)$, and the
variances are $(0.25, 1, 2.25)$.

| Way | Weights | Remaining offset | Root mean square error |
| --- | --- | --- | --- |
| 1 | 0.140, 0.595, 0.265 | 0.28 | $\sqrt{0.28^2 + 0.517} = 0.77$ |
| 2 | 0.735, 0.184, 0.082 | 1.47 | $\sqrt{1.47^2 + 0.184} = 1.53$ |
| 3 | 0.735, 0.184, 0.082 | 0 | $\sqrt{0.184} = 0.43$ |

The offset that remains is $2 w_1$. The varying part is $\sum w_i^2 \sigma_i^2$. In reality, the offset
and the weights must be estimated from the 60 days, so the results of the program differ a little.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import inverse_error_weighting

# The small instance: compare with the calculation by hand.
small = np.array([[2.5, 1], [1.5, -1], [2.5, -1], [1.5, 1]])
print("small instance:", inverse_error_weighting(small).round(3).tolist())

generator = np.random.default_rng(7)
offset, spread = [2.0, 0.0, 0.0], [0.5, 1.0, 1.5]
past = generator.normal(offset, spread, (60, 3))
new = generator.normal(offset, spread, (5000, 3))


def report(name, weights, errors):
    size = np.sqrt(np.mean((errors @ weights) ** 2))
    print(f"{name:34}  {np.round(weights, 3)!s:21}  {size:.3f}")


print(f"{'weights from':34}  {'weights':21}  error on new days")
for number in range(3):
    report(f"service {'ABC'[number]} alone", np.eye(3)[number], new)
report("equal weights", np.full(3, 1 / 3), new)
report("past errors", inverse_error_weighting(past), new)

centered = past - past.mean(axis=0)
report("spread only, forecasts unchanged", inverse_error_weighting(centered), new)
# Correct the new forecasts by the mean error of the past, too.
corrected = new - past.mean(axis=0)
report("spread only, forecasts corrected", inverse_error_weighting(centered), corrected)
```

### Results and example visualizations

The program prints:

```text
small instance: [0.19, 0.81]
weights from                        weights                error on new days
service A alone                     [1. 0. 0.]             2.050
service B alone                     [0. 1. 0.]             0.986
service C alone                     [0. 0. 1.]             1.502
equal weights                       [0.333 0.333 0.333]    0.915
past errors                         [0.142 0.569 0.29 ]    0.774
spread only, forecasts unchanged    [0.78  0.145 0.075]    1.610
spread only, forecasts corrected    [0.78  0.145 0.075]    0.456
```

The last column is the root mean square error in °C. The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/inverse_error_weighting_data.svg
:alt: Past errors of three services on 60 days. The points of service A lie in a narrow band around plus 2 degrees. The points of B are spread around 0, mostly between minus 2 and 2. The points of C are spread more widely around 0, from about minus 4 to 2.5.

Errors of the three services on the 60 past days, with the mean error of each service as a line.
```

**How to read the figure.** The height of a point is the error of one day. Two things matter for each
service: the distance of its line from 0, which is the offset, and the spread of the points around the
line. Service A has the smallest spread and the largest offset.

#### The combinations on new days

```{figure} assets/inverse_error_weighting_advanced.svg
:alt: Two bar charts. Left, the weights of the services. From past errors, service B has the largest weight; from the spread only, service A has nearly 80%. Right, the root mean square error on new days: 2.05 for A alone, 0.99 for B, 1.50 for C, 0.91 for equal weights, 0.77 for past errors, 1.61 for the spread with unchanged forecasts, and 0.46 for the spread with corrected forecasts.

Left: the weights. Right: the error on 5000 new days.
```

**How to read the figure.** On the left, compare the share of service A. On the right, a short bar is
good. The two lowest bars use the same weights. Only the correction of the new forecasts differs.

**What this means for the forecasts.**

- Without any correction, the weights from past errors are a safe choice. They are better than each
  service and better than equal weights.
- Weights from the spread alone about double the error, because they trust the service with the offset.
- If the offset is stable, correct it. The precise service A then becomes the most useful one, and the
  error falls to 0.46 °C.
- For 2000 other histories of 60 days, the order was the same every time: corrected, past errors, equal
  weights, spread only.

**Before you use this with your own data:**

- Plot the errors first. Look for offsets, trends, and single huge errors.
- Correct an offset only if it is stable, and correct past and new forecasts in the same way.
- Compare the combination with the best model and with equal weights, on days that were not used for the
  weights.
- Check whether the models are wrong on the same days.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Combining several models](../../tutorials/tutorial-17-combining-models.md): weights for
  three weather services, judged on new days.

## References and Further Reading

Wang and others review the research on combined forecasts and give the formula among the weights based
on past performance (page 10 of the preprint). De Menezes and others compare the methods and give
practical advice; the page describes their method (4). They use the variances of the errors and assume
forecasts without a constant offset. The mean error is then 0, and the variance is the same as the mean
square error, so both formulas agree. With an offset, they differ, as the section on theory shows. The
steps in the section on theory are derived on this page.

```{footbibliography}
```
