# Bandwidth for local polynomial regression

## Overview

A smooth curve through noisy points can be found by fitting a line to the neighbors of each place. How far should the neighborhood reach? If it is too small, the curve follows the noise. If it is too large, it misses the shape.

This method answers the question with the data: for each candidate, it predicts every observation from the others and compares. The result is the distance, called the *bandwidth*, with the smallest prediction error, and the errors of all candidates. It does not return the curve.

In Axilentra, the method identifier is `statistics.local_polynomial_bandwidth`. The source catalog entry is
[E0277](../../IMPLEMENTATION_PROGRESS.md#e0277).

## Axilentra usage

```python
from axilentra.statistics import local_polynomial_bandwidth

result = local_polynomial_bandwidth([0, 1, 2], [0, 1, 0], [1.5, 3], degree=0)
assert result.bandwidth == 3
```

The full signature is `local_polynomial_bandwidth(x, y, bandwidths, *, degree=1, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_1, \dots, x_n$ | Explanatory variable | $n \ge 1$ finite numbers in any order; shape $(n,)$ | Required |
| `y` | $y_1, \dots, y_n$ | Response | $n$ finite numbers; shape $(n,)$ | Required |
| `bandwidths` | $h$ | Candidates | Finite positive numbers in the unit of `x`; shape $(k,)$ | Required |
| `degree` | $p$ | Degree of the polynomials | Integer $p \ge 0$; 0 to 3 are useful | `1`: straight lines |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| `bandwidth` of the result | $\hat h$ | Selected candidate | Unit of `x` | — |
| `prediction_errors` of the result | $\mathrm{CV}(h)$ | Prediction error of each candidate | Unit of `y`; shape $(k,)$; infinity if not determined | — |

## Mathematical formulation

For the place $x_i$ and the bandwidth $h$, let $P$ be the polynomial of degree $p$ that minimizes

$$
\sum_{j \ne i} K\!\left(\frac{x_j - x_i}{h}\right) \bigl( y_j - P(x_j) \bigr)^2 , \qquad K(u) = \max(0, 1 - u^2) .
$$ (local-polynomial-fit)

Its value $\hat y_{(i)} = P(x_i)$ predicts $y_i$ without using it. The prediction error of $h$ is {footcite:p}`wasserman-2006`

$$
\mathrm{CV}(h) = \sqrt{ \frac1n \sum_{i=1}^{n} \bigl( y_i - \hat y_{(i)} \bigr)^2 } .
$$ (local-polynomial-error)

The source uses its square, which has its minimum at the same place. The result is the candidate with the smallest error. If several errors are equal up to rounding, the largest of these bandwidths wins.

The weights $K$ are those of the *Epanechnikov kernel* without its constant factor. Observations at the distance $h$ or farther have the weight 0.

## Theory and mathematical reasoning

### Why the observation itself must be left out

If $y_i$ took part in its own prediction, small bandwidths would usually win. In the extreme case of a mean without any neighbors, the curve passes through every point, and the error is 0. Without $y_i$, following the noise is no advantage. This is called *leave-one-out cross-validation*.

### What the error measures

For independent noise with the standard deviation $\sigma$, $\hat y_{(i)}$ does not depend on the noise of $y_i$. So the expected square of {eq}`local-polynomial-error` is

$$
\sigma^2 + \text{mean squared error of the predictions} .
$$ (local-polynomial-expected)

The first part is the same for all candidates. The error of the best one is therefore on average slightly larger than $\sigma$, and differences between good candidates look small.

### If the errors are related

If neighbors have similar errors, as in many time series, they predict the noise of $y_i$ too. {eq}`local-polynomial-expected` is then wrong, and small bandwidths win. The advanced example shows this.

### Not enough neighbors

A polynomial of degree $p$ needs observations at more than $p$ different places within the window. If this is not the case for a single $x_i$, the candidate gets the error infinity. Leaving out only this $x_i$ would be unfair: the candidates would be compared with different observations.

## Properties, computational characteristics, and limitations

For $n$ observations, $k$ candidates, and at most $m$ observations in a window:

| Property | Value |
| --- | --- |
| Time | $O(k\, n\, m\, (p + 1)^2)$ |
| Auxiliary memory | $O(k n + m p)$, plus blocks of at most about 100 MB |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes |

- **Speed:** one bandwidth with 10 000 observations took about a second with 2000 neighbors and 4 seconds with all of them in one measurement on a laptop. For larger samples, a random part of the data gives a first idea of the range. The best bandwidth becomes smaller with more data, so the one chosen for a part is usually too large for all of them.
- **Isolated observations:** a single one excludes all bandwidths that do not reach enough neighbors. Look for it if many errors are infinite.
- **Repeated `x`:** only one observation is left out. If the others at the same place have related errors, small bandwidths get an advantage.
- **Units:** the bandwidths have the unit of `x`. Neither adding a constant to `y` nor multiplying it by a positive number changes the choice.
- **Other kernels:** the number suits only the kernel {eq}`local-polynomial-fit`. Other programs can define the bandwidth differently.
- **One bandwidth for all places:** if the smoothness changes, use [Lepski's selection](lepski_selection.md).
- **Extreme values:** a single huge `y` can decide the choice.
- **Missing values:** `NaN` and infinities raise `ValueError`.

## When, where, and why to use the method

Use it when:

- you want a smooth curve and know nothing about its shape;
- the errors of the observations are independent.

Avoid it, or take care, when:

- the errors are related in time or space;
- the shape is known. [Isotonic](isotonic_regression.md) and [convex regression](convex_regression.md) need no bandwidth.

## Illustrations of the theory

```{figure} assets/local_polynomial_bandwidth_definition.svg
:alt: Left, a point is left out; its neighbors are darker the more weight they have. A straight line through them gives a prediction, and the vertical distance to the point is marked. Right, three curves through the same points: too wiggly, suitable, and almost straight.

Left: one observation (orange) is predicted by the line through its neighbors; darker points have more weight. Right: curves with a small, a suitable, and a large bandwidth.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/shape_and_window_methods.py).

## Worked practical example

### Problem statement

Three measurements at the places 0, 1, and 2 gave 0, 1, and 0. Should a weighted mean of neighbors reach 1.5 or 3 units? The data are constructed for this example.

### Mathematical setup

A mean is a polynomial of degree 0. Calculate {eq}`local-polynomial-error` for both candidates.

### Step-by-step mathematical solution

1. For $h = 1.5$, only direct neighbors count. The predictions are 1, $(0 + 0)/2 = 0$, and 1. All errors have the size 1, so $\mathrm{CV} = 1$.
2. For $h = 3$, the weights are $1 - 1/9 = 8/9$ at the distance 1 and $1 - 4/9 = 5/9$ at the distance 2.
3. The first and the last prediction are $\frac{8/9 \cdot 1 + 5/9 \cdot 0}{8/9 + 5/9} = 8/13$. The middle one is 0.
4. The mean square is $\frac13 \left( 2 \cdot \frac{64}{169} + 1 \right) = \frac{99}{169}$, so $\mathrm{CV} = 0.765$. The larger bandwidth wins.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import local_polynomial_bandwidth

result = local_polynomial_bandwidth([0, 1, 2], [0, 1, 0], [1.5, 3], degree=0)
print("bandwidth:", result.bandwidth)
print("errors:", result.prediction_errors.round(3).tolist())

assert math.isclose(result.prediction_errors[1], math.sqrt(99 / 169))
```

### Results and example visualizations

The program prints:

```text
bandwidth: 3.0
errors: [1.0, 0.765]
```

```{figure} assets/local_polynomial_bandwidth_example.svg
:alt: Three points with predictions for two bandwidths. For 1.5 the predictions are 1, 0, 1; for 3 the outer ones are about 0.6.

The measurements (blue) and their predictions from the others for both bandwidths.
```

**How to read the figure.** For the outer places, the predictions with $h = 3$ are closer. For the middle one, both are 0.

## Advanced example: a smooth curve and related errors

### Problem statement

A quantity was measured at 80 random places. Which bandwidth gives the best curve, and can the answer be trusted? What happens if the errors of neighbors are related?

The simple example had two candidates and three points. Here, the prediction errors are compared with the true errors, and the choice is repeated with independent and related noise. The data are simulated, so the true curve is known.

### Mathematical setup

The true curve is $\sin(6x)$, and the noise has the standard deviation 0.2. Compare twelve bandwidths from 0.05 to 2. For the second part, 200 places in equal steps get noise with the correlation 0.8 between neighbors, and the same standard deviation.

### Step-by-step mathematical solution

*What to expect.* By {eq}`local-polynomial-expected`, a curve with the true error $e$ has a prediction error of about $\sqrt{0.2^2 + e^2}$. For $e = 0.06$, this is 0.209, close to the noise 0.2. For $e = 0.43$, it is 0.47.

*The value of the line at a place.* With $S_k = \sum_j K_j (x_j - x)^k$ and $T_k = \sum_j K_j (x_j - x)^k y_j$, the fitted line has the value $(S_2 T_0 - S_1 T_1)/(S_0 S_2 - S_1^2)$ at $x$. The function `smooth` below uses this formula.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import local_polynomial_bandwidth


def smooth(x, y, places, bandwidth):
    """Return the value of the local line at each place."""
    offsets = x - places[:, np.newaxis]
    weights = np.maximum(1 - (offsets / bandwidth) ** 2, 0)
    s0, s1, s2 = (np.sum(weights * offsets**k, axis=1) for k in range(3))
    t0, t1 = (np.sum(weights * offsets**k * y, axis=1) for k in range(2))
    return (s2 * t0 - s1 * t1) / (s0 * s2 - s1**2)


generator = np.random.default_rng(0)
x = np.sort(generator.random(80))
y = np.sin(6 * x) + generator.normal(0, 0.2, size=80)
bandwidths = np.geomspace(0.05, 2, 12)
result = local_polynomial_bandwidth(x, y, bandwidths)
print(f"selected bandwidth: {result.bandwidth:.2f}")
true_errors = []
for bandwidth, predicted in zip(bandwidths, result.prediction_errors, strict=True):
    difference = smooth(x, y, x, bandwidth) - np.sin(6 * x)
    true_errors.append(np.sqrt(np.mean(difference**2)))
    print(f"{bandwidth:.2f}: prediction error {predicted:.3f}, true error {true_errors[-1]:.3f}")

# Repeat the choice with independent and with related noise.
places = np.linspace(0, 1, 200)
choices, noises = {}, {}
for relation in (0, 0.8):
    choices[relation], best = [], []
    for _ in range(50):
        noise = generator.normal(0, 0.2, size=200)
        for i in range(1, 200):
            noise[i] = relation * noise[i - 1] + (1 - relation**2) ** 0.5 * noise[i]
        values = np.sin(6 * places) + noise
        choices[relation].append(local_polynomial_bandwidth(places, values, bandwidths).bandwidth)
        errors = [
            np.mean((smooth(places, values, places, h) - np.sin(6 * places)) ** 2)
            for h in bandwidths
        ]
        best.append(bandwidths[np.argmin(errors)])
    noises[relation] = noise
    print(f"relation {relation}: selected {np.median(choices[relation]):.2f}, best {np.median(best):.2f}")
```

### Results and example visualizations

The program prints:

```text
selected bandwidth: 0.10
0.05: prediction error 0.217, true error 0.095
0.07: prediction error 0.204, true error 0.075
0.10: prediction error 0.198, true error 0.063
0.14: prediction error 0.201, true error 0.064
0.19: prediction error 0.213, true error 0.095
0.27: prediction error 0.243, true error 0.156
0.37: prediction error 0.306, true error 0.250
0.52: prediction error 0.367, true error 0.328
0.73: prediction error 0.429, true error 0.397
1.02: prediction error 0.458, true error 0.430
1.43: prediction error 0.455, true error 0.427
2.00: prediction error 0.454, true error 0.427
relation 0: selected 0.10, best 0.10
relation 0.8: selected 0.05, best 0.10
```

The last two lines show medians of 50 repetitions.

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/local_polynomial_bandwidth_data.svg
:alt: Eighty points around one period of a sine curve. The orange curve with the selected bandwidth stays close to the dashed true curve. A gray curve with a large bandwidth is much too flat.

The measurements (blue) with the curve for the selected bandwidth (orange), for the bandwidth 0.52 (gray), and the true curve (black, dashed).
```

**How to read the figure.** The orange curve follows the true one with small waves. The wide window cuts off the hill and the valley.

#### Prediction errors and true errors

```{figure} assets/local_polynomial_bandwidth_advanced.svg
:alt: Two curves against the bandwidth on a logarithmic axis. The prediction error is flat near 0.2 up to a bandwidth of 0.2 and then rises. The true error lies below, with its lowest point at almost the same bandwidth.

The error that the method can calculate (orange) and the true one (blue), which is known only in a simulation.
```

**What this means for the decision.** Use a bandwidth of about 0.1. The method found the best candidate here, although it did not know the true curve. The prediction error is flat between 0.07 and 0.14, so any of these values is fine.

With related errors, the method fails: it usually took the smallest candidate, although a bandwidth twice as large was best. The curve then follows the noise. The prediction errors alone give no warning; you would have to know the size of the noise. The selected smallest candidate is a hint, but it can have other reasons.

**Before you use this with your own data:**

- Plot all prediction errors. If the largest candidate wins, add larger ones. Stop when they are several times as large as the range of `x`: one polynomial then fits all data.
- If the smallest candidate wins, first check for related errors, and only then add smaller ones.
- If you know the size of the noise, compare it with the smallest prediction error. If the error is much smaller, neighbors probably have related errors.
- For time series, check whether the residuals of neighbors are related, for example with [lagged correlations](lagged_correlation_matrix.md). Use a curve with a clearly larger bandwidth for this. A curve that follows the noise hides the relation.
- The function `smooth` above fits lines, so it belongs to `degree=1`. Its result is meaningless where the window contains fewer than two different `x`: `nan`, an infinite value, or, because of rounding, a wrong number.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Fitting curves with known shape or chosen smoothness](../../tutorials/tutorial-15-curves-with-known-shape.md):
  a smooth curve without a known shape.

## References and Further Reading

Wasserman explains local polynomials, the choice of the bandwidth by leaving out observations, and a short formula for it. Axilentra makes each fit without the observation instead, because the formula divides by zero where the fit is not determined.

```{footbibliography}
```
