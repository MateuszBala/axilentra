# Singular value shrinkage

## Overview

Noise has two effects on a table with few patterns: it adds small singular values, and it makes the large ones too large. This method corrects both. It removes the small singular values and reduces the others by the right amount. The
result is an estimate of the table without noise.

The input is a matrix and, if known, the size of the noise. The result is a matrix of the same shape and in the same unit.

You need the [low-rank approximation](low_rank_approximation.md).

In Axilentra, the method identifier is `statistics.singular_value_shrinkage`. The source catalog entry is
[E0282](../../IMPLEMENTATION_PROGRESS.md#e0282).

## Axilentra usage

```python
import numpy as np

from axilentra.statistics import singular_value_shrinkage

result = singular_value_shrinkage(np.diag([5, 3, 1, 0]), noise_level=1)
assert np.allclose(result, np.diag([3, 0, 0, 0]))
```

The full signature is `singular_value_shrinkage(values, *, noise_level=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $Y$ | Data | Finite numbers; shape $(m, n)$ | Required |
| `noise_level` | $\sigma$ | Standard deviation of the noise in one element | Positive finite number; unit of the data | `None`: estimated from the data |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $\hat X$ | Estimate of the signal | Shape $(m, n)$; unit of the data | — |

## Mathematical formulation

The model of the data is

$$
Y = X + \sigma Z .
$$ (shrinkage-model)

$X$ is the *signal*, a matrix of low rank. The elements of $Z$ are independent, with mean 0 and standard deviation 1, and $\sigma$ is the *noise level*. The noise has the same distribution everywhere, without heavy tails: its fourth moment is finite. The theory describes growing matrices with a fixed number of patterns. Let $N$ be the larger one of the numbers of rows and columns, and
$\beta$ the smaller one divided by the larger one, so $0 < \beta \le 1$.

Let $s_i$ be the singular values of $Y$, with the vectors $u_i, v_i$. Divide them by the unit of the noise: $y_i = s_i / (\sqrt N \sigma)$. The result is {footcite:p}`gavish-2017`

$$
\hat X = \sqrt N \sigma \sum_i \eta(y_i)\, u_i v_i^\mathsf{T}, \qquad
\eta(y) = \begin{cases} \frac 1y \sqrt{(y^2 - \beta - 1)^2 - 4 \beta} & \text{if } y > 1 + \sqrt\beta, \\ 0 & \text{otherwise.} \end{cases}
$$ (shrinkage-definition)

If $\sigma$ is unknown, it is estimated from the median of the singular values, as for the
[optimal threshold](optimal_singular_value_threshold.md).

## Theory and mathematical reasoning

### The best weight of one pattern

Suppose the signal has one pattern $x\, a b^\mathsf{T}$ with vectors $a, b$ of length 1, and the data show $y\, u v^\mathsf{T}$. We look for the weight $\eta$ with the smallest squared error:

$$
\lVert \eta\, u v^\mathsf{T} - x\, a b^\mathsf{T} \rVert^2 = \eta^2 + x^2 - 2 x \eta\, (u^\mathsf{T} a)(v^\mathsf{T} b) .
$$ (shrinkage-error)

This is a parabola in $\eta$ with its minimum at $\eta = x\, (u^\mathsf{T} a)(v^\mathsf{T} b)$. Both products are at most 1 in size. So the best weight is **smaller** than the true strength $x$, because the noise has turned the vectors.

For large matrices, $x$ and both products are known functions of $y$ {footcite:p}`gavish-2017`. Inserting them gives {eq}`shrinkage-definition`. If the signal has several patterns, their errors add up.

### Comparison with a threshold

A threshold keeps $y$ or removes it. At the [optimal threshold](optimal_singular_value_threshold.md), $\eta(y) = y/2$: there, the data are exactly twice as large as the best weight. For no $y$ does the shrinkage have a larger error in {eq}`shrinkage-error`, so in large matrices it is never worse.

*Soft thresholding* is another method: it subtracts the same number from every singular value. The function does not do this.

### Calculation

The root is calculated as a product, $(y^2 - (1 + \sqrt\beta)^2)(y^2 - (1 - \sqrt\beta)^2)$. This keeps the digits of singular values just above the limit.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(mn \min(m, n))$ |
| Auxiliary memory | $O(mn)$ |
| Input dimensions | Exactly 2 |
| Processes arrays in bulk | Yes |

- **Smaller than the data:** each singular value becomes smaller, on purpose. Do not use the result to read off single measured values.
- **Small matrices:** the theory holds for large matrices with few patterns. In a small one, the estimated noise is too large, and too much is removed. See the advanced example.
- **Heavy tails:** extreme values look like patterns and are kept.
- **Equal, independent noise** is assumed, as for the threshold. Unequal noise creates false patterns.
- **One row or one column:** the noise cannot be estimated. The function raises `ValueError` unless `noise_level` is given.
- **Data without noise:** if more than half of the singular values are 0, the estimated noise is 0, and the data return unchanged up to rounding.
- **The mean is not subtracted.**

## When, where, and why to use the method

Use it when:

- the aim is the most accurate table without noise, and the matrix has at least some tens of rows and columns;
- the number of patterns is unknown.

Avoid it, or take care, when:

- you need the number of patterns or the patterns themselves. Use the
  [threshold](optimal_singular_value_threshold.md);
- single readings are completely wrong. Use
  [robust PCA](robust_principal_component_analysis.md);
- the errors of the columns differ. Divide each column by its error first, and multiply the
  result by the same number afterwards.

## Illustrations of the theory

```{figure} assets/singular_value_shrinkage_definition.svg
:alt: Weight against the singular value from 0 to 5. A dotted diagonal shows no change. The curve of the shrinkage is 0 up to 2, rises steeply, and approaches the diagonal from below. The threshold is 0 up to 2.31 and then jumps to the diagonal.

The weight $\eta(y)$ for square matrices, compared with a threshold.
```

**How to read the figure.** The curve has no jump, so a small change of the data cannot switch a pattern on or off. Large singular values are almost unchanged.

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/low_rank_methods.py).

## Worked practical example

### Problem statement

A table with four rows and four columns has the values 5, 3, 1, and 0 on its diagonal and 0 elsewhere. The errors have the standard deviation 1. Estimate the table without noise. The numbers are constructed so that the calculation has no
long fractions; a real table should be larger.

### Mathematical setup

The singular values are 5, 3, 1, 0. $N = 4$, $\beta = 1$, and $\sigma = 1$. Apply {eq}`shrinkage-definition`. For $\beta = 1$, $\eta(y) = \sqrt{y^2 - 4}$ if $y > 2$.

### Step-by-step mathematical solution

1. The unit of the noise is $\sqrt 4 \cdot 1 = 2$, so $y = 2.5, 1.5, 0.5, 0$.
2. Only $y = 2.5$ is above the limit $1 + \sqrt 1 = 2$.
3. $\eta(2.5) = \sqrt{6.25 - 4} = 1.5$.
4. Multiply by the unit: $2 \cdot 1.5 = 3$. The other singular values become 0.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import singular_value_shrinkage

result = singular_value_shrinkage(np.diag([5, 3, 1, 0]), noise_level=1)
print(result.round(6))

np.testing.assert_allclose(result, np.diag([3, 0, 0, 0]), atol=1e-14)
```

### Results and example visualizations

The program prints:

```text
[[3. 0. 0. 0.]
 [0. 0. 0. 0.]
 [0. 0. 0. 0.]
 [0. 0. 0. 0.]]
```

```{figure} assets/singular_value_shrinkage_example.svg
:alt: Pairs of bars for four singular values. The data have 5, 3, 1, and 0. After the shrinkage, only the first bar remains, with the height 3. A dashed line at 4 marks the limit.

The singular values before and after the shrinkage.
```

**How to read the figure.** The second singular value, 3, is lost, although it may contain a signal: noise alone can be as large. The first one is reduced from 5 to 3.

## Advanced example: when is it better than counting patterns?

### Problem statement

Which estimate of a table is the most accurate: the data, the approximation with the *true* number of patterns, the approximation with the [optimal threshold](optimal_singular_value_threshold.md), or the shrinkage? And does the answer hold for a small table?

The simple example showed the calculation. Here, we measure the error, which needs a known truth. We simulate it and repeat each case 300 times, so that the result is no accident.

### Mathematical setup

The large table has 120 rows, 40 columns, and patterns with the singular values 40, 25, 17, and 14. The small one has 6 rows, 5 columns, and the singular values 9 and 6. The errors have the standard deviation 1, which the methods do not know. Compute the typical error, the root of the mean squared error.

### Step-by-step mathematical solution

*Large table.* $\sqrt N \sigma = 10.95$ and $\beta = 1/3$. The weakest pattern has $x = 14 / 10.95 = 1.28$. By the formula for large matrices, it appears as $y = \sqrt{(x + 1/x)(x + \beta/x)} = 1.78$ and gets the weight $\eta(1.78) = 0.80$, less than half of $y$. Keeping it
with its full size does slightly more harm than removing it.

*Small table.* Two of five singular values belong to the signal, so the median is no longer one of pure noise. The noise is overestimated, and patterns are lost.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import (
    low_rank_approximation,
    optimal_singular_value_threshold,
    singular_value_decomposition,
    singular_value_shrinkage,
)


def compare(shape, strengths, generator):
    """Return the mean squared errors of four estimates of a random signal."""
    rank = len(strengths)
    left, right = (np.linalg.qr(generator.normal(size=(n, rank)))[0] for n in shape)
    signal = (left * strengths) @ right.T
    data = signal + generator.normal(size=shape)
    sizes = singular_value_decomposition(data).singular_values
    kept = int((sizes >= optimal_singular_value_threshold(data)).sum())
    estimates = (data, low_rank_approximation(data, rank),
                 low_rank_approximation(data, kept), singular_value_shrinkage(data))  # fmt: skip
    return [np.mean((estimate - signal) ** 2) for estimate in estimates], data, signal


generator = np.random.default_rng(3)
names = ["data", "true number", "threshold", "shrinkage"]
cases = {"120 x 40": ((120, 40), [40, 25, 17, 14]), "6 x 5": ((6, 5), [9, 6])}
typical = {}
for case, (shape, strengths) in cases.items():
    errors = [compare(shape, strengths, generator)[0] for _ in range(300)]
    typical[case] = np.sqrt(np.mean(errors, axis=0))
    print(case)
    for name, error in zip(names, typical[case]):
        print(f"  {name:12} {error:.3f}")
```

### Results and example visualizations

The program prints:

```text
120 x 40
  data         1.000
  true number  0.398
  threshold    0.400
  shrinkage    0.339
6 x 5
  data         0.994
  true number  0.809
  threshold    1.203
  shrinkage    1.105
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/singular_value_shrinkage_data.svg
:alt: Singular values of one table of each size. In the large table, the four values of the data are above those of the signal, and a long row of noise values follows. In the small table, two larger values and only three small ones follow each other.

Singular values of the signal and of the data, for one table of each size.
```

**How to read the figure.** In the large table, a long row of 36 values shows how large the noise is. In the small table, only three values belong to the noise, and the median is the largest of them. So the noise is overestimated.

#### The error

```{figure} assets/singular_value_shrinkage_advanced.svg
:alt: Two groups of four bars. For 120 by 40 values, the shrinkage has the smallest error, 0.34, and the data the largest, 1.0. For 6 by 5 values, the true number of patterns has the smallest error, 0.8, and threshold and shrinkage are worse than the data.

Typical error of the four estimates.
```

**What this means for the decision.** For the large table, use the shrinkage. The threshold is not better than the true number of patterns here. The estimated noise is about 3% too large, so in about a quarter of the tables, the third pattern is removed as well. The shrinkage is more accurate than an approximation with the true number of patterns, although it does not know this number.

For the small table, do not use it: the error is larger than that of the unchanged data. If the noise level is known from another source, pass it as `noise_level`.

**Before you use this with your own data:**

- Check that the table has at least some tens of rows and columns, and few patterns.
- Check that the errors of all columns are similar.
- Do not judge the result by its distance from the data. A good estimate must differ from them by about the noise.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Finding a simple structure in tables](../../tutorials/tutorial-14-simple-structure-in-tables.md):
  a noisy table and its patterns.

## References and Further Reading

The article derives the weight for the squared error and for two other measures of the error. The view as the minimum of a parabola is taken from it.

```{footbibliography}
```
