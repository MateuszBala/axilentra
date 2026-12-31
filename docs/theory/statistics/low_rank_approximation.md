# Low-rank approximation

## Overview

A large table often follows a few patterns. For example, the hourly power use of many houses is mostly a mixture of a morning, an evening, and a night pattern. This method finds the closest table that consists
of only $r$ patterns. It shows the main structure and can remove noise.

The input is a matrix and the number $r$. The result is a matrix of the same shape and in the same units. Its *rank* is at most $r$: each row is a mixture of the same $r$ rows.

You need the [singular value decomposition](singular_value_decomposition.md) (SVD).

In Axilentra, the method identifier is `statistics.low_rank_approximation`. The source catalog entry is
[E0278](../../IMPLEMENTATION_PROGRESS.md#e0278).

## Axilentra usage

```python
from axilentra.statistics import low_rank_approximation

result = low_rank_approximation([[2, 1], [1, 2]], 1)
assert result.round(12).tolist() == [[1.5, 1.5], [1.5, 1.5]]
```

The full signature is `low_rank_approximation(values, rank, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $A$ | Matrix to approximate | Finite numbers; shape $(m, n)$ | Required |
| `rank` | $r$ | Number of patterns to keep | Integer; $0 \le r \le \min(m, n)$ | Required; 0 gives zeros |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $A_r$ | Closest matrix of rank $r$ or less | Shape $(m, n)$; unit of the data | — |

## Mathematical formulation

Let $s_1 \ge s_2 \ge \dots \ge 0$ be the singular values of $A$, and $u_i, v_i$ the singular vectors. The result keeps the first $r$ terms of the SVD {footcite:p}`gavish-2017`:

$$
A_r = \sum_{i=1}^{r} s_i u_i v_i^\mathsf{T} .
$$ (low-rank-definition)

The sum of the squared errors is

$$
\sum_{j,k} (A - A_r)_{jk}^2 = \sum_{i > r} s_i^2 .
$$ (low-rank-error)

## Theory and mathematical reasoning

### No other matrix is closer

Let $B$ have the rank $r$ or less. Its rows lie in a space with $r$ perpendicular directions of length 1, the columns of a matrix $Q$. For this space, the closest choice is the projection of each row of $A$, which is
$A Q Q^\mathsf{T}$. By the theorem of Pythagoras, with $\lVert \cdot \rVert$ for the root of the sum of squares,

$$
\lVert A - B \rVert^2 \ge \lVert A \rVert^2 - \lVert A Q \rVert^2 .
$$ (low-rank-pythagoras)

Insert the SVD. Then $\lVert A Q \rVert^2 = \sum_i s_i^2 w_i$ with $w_i = \lVert Q^\mathsf{T} v_i \rVert^2$. Each $w_i$ is at most 1, because it is the squared length of a projection, and $\sum_i w_i \le r$. The sum is therefore largest if the
$r$ largest singular values get the weight 1. This gives at most $\sum_{i \le r} s_i^2$, so

$$
\lVert A - B \rVert^2 \ge \sum_{i > r} s_i^2 .
$$ (low-rank-bound)

$A_r$ reaches this bound. This is the theorem of Eckart and Young.

### Equal singular values

If $s_r = s_{r+1} > 0$, the choice is not unique. For the matrix with 1 on the diagonal and 0 elsewhere, and $r = 1$, every $v v^\mathsf{T}$ with a vector $v$ of length 1 has the same error 1. The function returns one of these
matrices without a warning.

### Closest to the data, not to the truth

The bound compares the result with the *data*. If the data contain noise, a larger $r$ always fits them better, but from some point on, it only copies noise. See the advanced example.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(mn \min(m, n))$ |
| Auxiliary memory | $O(mn)$ |
| Input dimensions | Exactly 2 |
| Processes arrays in bulk | Yes |

- **The mean is not subtracted.** If all values are large, the first pattern describes mainly the mean.
- **Other kinds of numbers:** the result of counts or of positive data can contain fractions and negative numbers.
- **Units:** a column with larger numbers has more influence. Bring the columns to similar units first.
- **Extreme values:** one very large wrong value can use a whole pattern. See
  [robust PCA](robust_principal_component_analysis.md).
- **Tiny elements** next to huge ones have an error of about $10^{-16} s_1$.

## When, where, and why to use the method

Use it when:

- you know how many patterns to keep, or want to compare several numbers;
- you need a smooth version of a table. The result is as large as the data. To save memory,
  keep only the [first singular values and vectors](singular_value_decomposition.md#keeping-only-the-largest-singular-values).

Avoid it, or take care, when:

- the variation around the mean matters. Use
  [principal component analysis](principal_component_analysis.md);
- the number of patterns is unknown and the data contain noise. Use the
  [optimal threshold](optimal_singular_value_threshold.md) or the
  [optimal shrinkage](singular_value_shrinkage.md);
- the patterns must not be negative. Use the
  [nonnegative matrix factorization](nonnegative_matrix_factorization.md).

## Illustrations of the theory

```{figure} assets/low_rank_approximation_definition.svg
:alt: Four colored grids next to each other. The data are a smooth pattern with irregular cells. The approximation of rank 1 shows only stripes that cross at right angles, rank 2 shows the main shape, and rank 5 looks almost like the data.

A simulated table of 20 rows and 30 columns and its approximations. Each rank adds one pattern.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/low_rank_methods.py).

## Worked practical example

### Problem statement

Shop 1 sold 2 boxes of tea and 1 box of coffee, and shop 2 sold 1 box of tea and 2 boxes of coffee. Describe both shops with one common pattern. How large is the error? The data are constructed for this example.

### Mathematical setup

The matrix is $A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$, and $r = 1$. Apply {eq}`low-rank-definition`.

### Step-by-step mathematical solution

1. $A$ is symmetric. $A (1, 1)^\mathsf{T} = (3, 3)^\mathsf{T}$ and $A (1, -1)^\mathsf{T} = (1, -1)^\mathsf{T}$, so the singular values are 3 and 1.
2. The first singular vectors are $u_1 = v_1 = (1, 1)^\mathsf{T} / \sqrt 2$.
3. $A_1 = 3 u_1 v_1^\mathsf{T}$ has the elements $3 \cdot \frac{1}{\sqrt 2} \cdot \frac{1}{\sqrt 2} = 1.5$.
4. All four errors are $\pm 0.5$. Their squares add up to 1, which is $s_2^2$, as in {eq}`low-rank-error`.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import low_rank_approximation

sales = np.array([[2, 1], [1, 2]])
pattern = low_rank_approximation(sales, 1)
print(pattern.round(3))
print("sum of squared errors:", round(np.square(sales - pattern).sum(), 3))

np.testing.assert_allclose(pattern, 1.5)
```

### Results and example visualizations

The program prints:

```text
[[1.5 1.5]
 [1.5 1.5]]
sum of squared errors: 1.0
```

```{figure} assets/low_rank_approximation_example.svg
:alt: Two points at (2, 1) and (1, 2) and a line through the origin and (1.5, 1.5). Dashed lines connect both points with the point (1.5, 1.5) on the line.

Each shop is a point. An approximation of rank 1 moves all points to one line through the origin.
```

**How to read the figure.** Both shops get the same point. The common pattern is "as much tea as coffee". The difference between the shops is lost; it belongs to the second pattern.

## Advanced example: how many patterns are worth keeping?

### Problem statement

120 stations measure the air for 40 hours. The true values are a mixture of four patterns, and each reading has an error. How many patterns give the best estimate of the true values, also called the *signal*?

The simple example had no errors, so more patterns were always better. Here, they can do harm. The data are simulated: only therefore can we compare with the truth.

### Mathematical setup

The true matrix $X$ has the singular values 40, 25, 17, and 8. The errors are normally distributed with the standard deviation 1. For each $r$, compute the typical error, the root of the mean squared difference, with respect to the data and to $X$.

### Step-by-step mathematical solution

*With respect to the data,* the error decreases with every pattern, by {eq}`low-rank-error`.

*With respect to the truth,* a new pattern has two effects: it adds a part of the signal, and a part of the noise. The largest singular value of pure noise is about $\sqrt{120} + \sqrt{40} = 17.3$. The fourth pattern has only the strength 8, so the noise hides it.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import low_rank_approximation, singular_value_decomposition

generator = np.random.default_rng(7)

# Four patterns over 40 hours, with different strengths, at 120 stations.
places = np.linalg.qr(generator.normal(size=(120, 4)))[0]
patterns = np.linalg.qr(generator.normal(size=(40, 4)))[0]
signal = (places * [40, 25, 17, 8]) @ patterns.T
data = signal + generator.normal(size=signal.shape)

ranks = np.arange(9)
estimates = [low_rank_approximation(data, rank) for rank in ranks]
to_data = [np.sqrt(np.mean((estimate - data) ** 2)) for estimate in estimates]
to_signal = [np.sqrt(np.mean((estimate - signal) ** 2)) for estimate in estimates]
sizes = singular_value_decomposition(data).singular_values
print("singular values:", sizes[:7].round(1))
print("rank  error to data  error to signal")
for rank in ranks:
    print(f"{rank:4}  {to_data[rank]:13.3f}  {to_signal[rank]:15.3f}")
```

### Results and example visualizations

The program prints:

```text
singular values: [42.1 30.  22.4 16.6 16.3 15.4 15.2]
rank  error to data  error to signal
   0          1.250            0.733
   1          1.093            0.495
   2          1.004            0.390
   3          0.950            0.366
   4          0.920            0.421
   5          0.889            0.479
   6          0.861            0.527
   7          0.833            0.571
   8          0.804            0.609
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/low_rank_approximation_data.svg
:alt: Three colored grids with 120 rows and 40 columns. The true values show stripes that cross at right angles. The data look much more irregular. The approximation of rank 3 is similar to the true values.

The true values, the data, and the approximation of rank 3.
```

**How to read the figure.** The noise is stronger than the signal in most elements. The approximation uses that the noise has no common pattern.

#### The error

```{figure} assets/low_rank_approximation_advanced.svg
:alt: Two lines against the rank from 0 to 8. The error with respect to the data falls steadily from 1.25 to 0.80. The error with respect to the signal falls from 0.73 to 0.37 at rank 3 and then rises to 0.61.

Only the lower line has a minimum. In practice, only the upper one can be calculated.
```

**What this means for the decision.** Keep three patterns, although the truth has four. The fourth one contains more noise than signal, and adding it increases the error from 0.366 to 0.421.

The error with respect to the data says nothing about this. The singular values do: from the fourth on, 16.6, 16.3, 15.4, they decrease slowly, as for noise.

**Before you use this with your own data:**

- Plot the singular values, and look for the point from which they decrease slowly.
- Do not choose the rank by the error with respect to the data.
- Compare with the [optimal threshold](optimal_singular_value_threshold.md), which gives three patterns here too.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Finding a simple structure in tables](../../tutorials/tutorial-14-simple-structure-in-tables.md):
  a table with few patterns, noise, and wrong readings.

## References and Further Reading

The cited article defines the approximation and calls it the best one. The proof above is complete, except for the SVD itself.

```{footbibliography}
```
