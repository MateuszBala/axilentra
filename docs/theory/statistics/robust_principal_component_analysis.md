# Robust principal component analysis

## Overview

A single wrong number, such as a failed reading, can change the patterns that [principal component analysis](principal_component_analysis.md) (PCA) or a [low-rank approximation](low_rank_approximation.md) finds. This method splits a table into two parts: one with
few patterns, and one with few, possibly very large, errors. It finds the wrong elements and estimates what they should be.

The input is a matrix. The results are two matrices of the same shape and in the same unit, whose sum is the data. Nobody has to say how many patterns or errors there are.

You need the [singular value decomposition](singular_value_decomposition.md).

In Axilentra, the method identifier is `statistics.robust_principal_component_analysis`. The source catalog entry is
[C0573](../../IMPLEMENTATION_PROGRESS.md#c0573).

## Axilentra usage

```python
import numpy as np

from axilentra.statistics import robust_principal_component_analysis

values = np.ones((4, 4))
values[0, 0] = 11  # one wrong value
result = robust_principal_component_analysis(values)
assert np.allclose(result.low_rank, 1, atol=1e-4)
assert np.count_nonzero(result.sparse) == 1
```

The full signature is `robust_principal_component_analysis(values, *, penalty=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $M$ | Data | Finite numbers; shape $(m, n)$ | Required |
| `penalty` | $\lambda$ | Weight of the errors | Positive finite number; no unit | `None`: $1/\sqrt{\max(m, n)}$ |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| `result.low_rank` | $L$ | Part with few patterns | Shape $(m, n)$; unit of the data | — |
| `result.sparse` | $S$ | Errors; exactly 0 where there is none | Shape $(m, n)$; unit of the data | — |

## Mathematical formulation

The parts solve {footcite:p}`candes-2011`

$$
\min_{L, S}\; \lVert L \rVert_* + \lambda \lVert S \rVert_1 \qquad \text{with } L + S = M .
$$ (robust-definition)

$\lVert L \rVert_*$ is the sum of the singular values of $L$, and $\lVert S \rVert_1$ the sum of the magnitudes of the elements of $S$. This problem is called *principal component pursuit*.

## Theory and mathematical reasoning

### Why these two sums

We would like to minimize the number of patterns and the number of errors. Counting is hard to minimize, because the counts jump. The two sums replace them: a sum of magnitudes is smallest when many of its terms are exactly 0. So the first sum
prefers few singular values, and the second one few errors. The problem becomes *convex*: it has no local minima besides the global one.

### When the parts are recovered

Under suitable conditions, the solution is exactly the true pair, with a probability close to 1 for large matrices {footcite:p}`candes-2011`. The conditions say, in short:

- $L$ has a low rank, and its patterns are spread over many rows and columns;
- the errors are in random places, and not too many. Their size does not matter.

The same theorem justifies the default $\lambda = 1/\sqrt{\max(m, n)}$.

### Very large and very small weights

For $\lambda \ge 1$, $L = M$ and $S = 0$ is a solution, because the sum of the singular values of $S$ is at most the sum of the magnitudes of its elements:

$$
\lVert M \rVert_* \le \lVert L \rVert_* + \lVert S \rVert_* \le \lVert L \rVert_* + \lVert S \rVert_1 .
$$ (robust-large)

For $\lambda \le 1/\sqrt{mn}$, $L = 0$ and $S = M$ is a solution, because $\lVert L \rVert_* \ge \lVert L \rVert \ge \lVert L \rVert_1 / \sqrt{mn}$, where $\lVert L \rVert$ is the root of the sum of squares. The function returns these solutions directly. For one row or one column with several values, the default is exactly this second case.

### Proof that a solution is right

For every matrix $Y$ with singular values of at most 1 and elements of at most $\lambda$ in size,

$$
\sum_{jk} M_{jk} Y_{jk} \le \lVert L \rVert_* + \lambda \lVert S \rVert_1 .
$$ (robust-dual)

So each such $Y$ gives a lower bound of the minimum. If it agrees with the value of a pair $L, S$, this pair is a solution. The worked example uses this.

### Calculation

The algorithm alternates between both parts: it reduces all singular values of one matrix by the same amount, and all elements of another one. A matrix $Y$ collects the remaining difference
{footcite:p}`candes-2011,lin-2026`.

The rule for stopping in the first article checks only that $L + S$ agrees with $M$. This does not show that the sums are minimal. Axilentra therefore also computes the gap between both sides of {eq}`robust-dual`. It stops when the gap is at most $10^{-6}$ of the sum, and the error of $L + S$ at most
$10^{-6}$ of the length of $M$.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(mn \min(m, n))$ per step; tens of steps if both parts are recovered, hundreds or thousands otherwise |
| Auxiliary memory | $O(mn)$ |
| Input dimensions | Exactly 2 |
| Processes arrays in bulk | Yes |

- **A wrong row or column** can end up in either part. Equal errors in all $k$ elements cost $\lambda k$ in $S$ and $\sqrt{k}$ in $L$, so errors along the shorter side of the table tend to be marked, and others tend to stay. If many elements of one row or column are marked, do not replace them; look for the cause. See the advanced example.
- **Noise in all elements** is not part of the model. It ends up in both parts: many elements of $S$ are then small but not 0. Look for the large ones.
- **The mean is not subtracted.** If the columns have large means, subtract their medians first. For noisy data, the calculation is then usually faster too.
- **Units:** a column with larger numbers has more influence. Bring the columns to similar units first.
- **Accuracy:** the sum of the parts agrees with the data up to $10^{-6}$ of their length, not exactly.
- **No convergence:** after 20,000 steps, the function raises `ConvergenceError`. In tests with more than a thousand tables, this happened only for columns whose sizes differed by many powers of ten. Use similar units for all columns.

## When, where, and why to use the method

Use it when:

- single readings are wrong, in places that are not known, and the table has few patterns;
- the wrong readings themselves are of interest, such as moving objects in front of a fixed background.

Avoid it, or take care, when:

- all values contain noise, but no large errors. Use the [optimal shrinkage](singular_value_shrinkage.md);
- whole rows are unusual. Use the
  [minimum covariance determinant](minimum_covariance_determinant.md);
- there are few rows or columns. Then errors and patterns cannot be told apart.

## Illustrations of the theory

```{figure} assets/robust_principal_component_analysis_definition.svg
:alt: Three colored grids. The data show stripes with some isolated bright and dark cells. The part of low rank shows only the stripes, and the sparse part only the isolated cells on an empty background.

A simulated table of 20 rows and 30 columns is split into patterns and errors.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/low_rank_methods.py).

## Worked practical example

### Problem statement

Four scales each weigh the same four parts. All parts weigh 1 kg, but the first scale shows 11 kg for the first part. Find the error without knowing the weight. The data are constructed for this example.

### Mathematical setup

$M$ has 16 elements: 11 in the first corner and 1 elsewhere. The default weight is $\lambda = 1/\sqrt 4 = 0.5$. We test the pair: $L$ is 1 everywhere, and $S$ is 10 in the corner and 0 elsewhere.

### Step-by-step mathematical solution

1. $L$ has one singular value, 4. So the value of {eq}`robust-definition` is $4 + 0.5 \cdot 10 = 9$.
2. For the lower bound, take $Y = \frac 14 J + \frac 49 v v^\mathsf{T}$. All elements of $J$ are 1, and $v = (\frac 34, -\frac 14, -\frac 14, -\frac 14)$.
3. The elements of $v$ add up to 0, so both terms act in perpendicular directions. The singular values of $Y$ are 1 and $\frac 49 \lVert v \rVert^2 = \frac 49 \cdot \frac 34 = \frac 13$. Neither exceeds 1.
4. The elements are $\frac 14 + \frac 49 \cdot \frac{9}{16} = \frac 12$ in the corner, $\frac 14 - \frac 1{12} = \frac 16$ in the rest of the first row and column, and $\frac 14 + \frac 1{36} = \frac 5{18}$ elsewhere. None exceeds $\lambda = \frac 12$.
5. The lower bound {eq}`robust-dual` is $11 \cdot \frac 12 + 6 \cdot \frac 16 + 9 \cdot \frac 5{18} = 5.5 + 1 + 2.5 = 9$.

Both values are 9, so the pair is a solution.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import robust_principal_component_analysis

readings = np.ones((4, 4))
readings[0, 0] = 11
result = robust_principal_component_analysis(readings)
print("weights in the first row:", result.low_rank[0].round(3))
print("errors in the first row: ", result.sparse[0].round(3))
print("number of errors:", np.count_nonzero(result.sparse))

np.testing.assert_allclose(result.low_rank, 1, atol=1e-4)
```

### Results and example visualizations

The program prints:

```text
weights in the first row: [1. 1. 1. 1.]
errors in the first row:  [10.  0.  0.  0.]
number of errors: 1
```

```{figure} assets/robust_principal_component_analysis_example.svg
:alt: Bars for the four readings of the first scale. The data are 11, 1, 1, 1. The ordinary approximation of rank 1 gives about 10.9 for the first part and 1.3 for the others. The robust part is 1 for all four.

The first scale: data, ordinary approximation of rank 1, and the part of low rank.
```

**How to read the figure.** The ordinary approximation follows the wrong value. The robust method gives 1 kg for all parts, and the error of 10 kg is in the second result.

## Advanced example: wrong readings or a broken sensor?

### Problem statement

24 sensors measure for 100 days. The true values follow two common patterns. First, 5% of the readings are wrong by 15 units, in random places. Then, in another table, one sensor shows 15 too much every day. Does the method repair both?

The simple example had one error. Here, the errors are many, and the second kind breaks an assumption of the method. The data are simulated, so the truth is known.

### Mathematical setup

The true matrix has the rank 2 and elements of typically 1. Solve {eq}`robust-definition` with the default weight $1/\sqrt{100} = 0.1$. Compute the typical error, the root of the mean squared difference from the truth.

### Step-by-step mathematical solution

*Scattered errors.* About 120 of 2400 elements are wrong, and their places have no pattern. This fits the conditions.

*Broken sensor.* A column that is 15 too large is a pattern of rank 1. As a pattern, it costs one singular value of $15 \sqrt{100} = 150$. As 100 errors, it costs $0.1 \cdot 100 \cdot 15 = 150$ as well. So the method has no clear reason to call it an error, and splits it between both parts.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import low_rank_approximation, robust_principal_component_analysis

generator = np.random.default_rng(3)
true = generator.normal(size=(100, 2)) @ generator.normal(size=(2, 24))
wrong = generator.random(true.shape) < 0.05
table = true + np.where(wrong, generator.choice([-15, 15], size=true.shape), 0)


def measure(estimate):
    """Return the typical error with respect to the true values."""
    return np.sqrt(np.mean((estimate - true) ** 2))


result = robust_principal_component_analysis(table)
found = result.sparse != 0
print(f"wrong readings: {wrong.sum()}, found: {(found & wrong).sum()}, "
      f"false alarms: {(found & ~wrong).sum()}")  # fmt: skip
print(f"typical error of the data {measure(table):.2f}, "
      f"of rank 2 {measure(low_rank_approximation(table, 2)):.2f}, "
      f"robust {measure(result.low_rank):.2f}")  # fmt: skip

broken = true.copy()
broken[:, 5] += 15
second = robust_principal_component_analysis(broken)
remaining = second.low_rank[:, 5] - true[:, 5]
print(f"broken sensor: {np.sqrt(np.mean(remaining**2)):.1f} of 15 units remain")
```

### Results and example visualizations

The program prints:

```text
wrong readings: 136, found: 136, false alarms: 0
typical error of the data 3.57, of rank 2 1.65, robust 0.00
broken sensor: 13.4 of 15 units remain
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/robust_principal_component_analysis_data.svg
:alt: Two colored grids with 100 days and 24 sensors. The left one has isolated dark and bright cells everywhere. The right one has one bright column.

Scattered wrong readings, and one broken sensor.
```

**How to read the figure.** Look at the shape of the errors: single cells on the left, and a whole column on the right.

#### The result

```{figure} assets/robust_principal_component_analysis_advanced.svg
:alt: Two line plots over 100 days. Left, one sensor with wrong readings: the data jump by 15 on some days, and the robust part agrees with the true values. Right, the broken sensor: the robust part is close to the data, far above the true values.

One sensor of each table. The robust part should follow the true values.
```

**What this means for the decision.** Use the result for the scattered errors: all of them are found, and the readings are restored. For the broken sensor, do not use it. Most of the error remains in the "clean" part, without a warning.

The perfect result depends on the data. In 20 such tables with other random numbers, 16 were restored exactly. In the others, a small error remained.

**Before you use this with your own data:**

- Plot the large elements of `sparse`. If they form a row or a column, look for a broken device instead. Compare the medians of the columns of `low_rank` too: in the example, the broken sensor has 13.5, and the others at most 0.4.
- Check that the errors are rare. For a table of the size of the example, do not trust the result if a tenth of the elements or more is large. With 10% errors, only about half of such tables are restored exactly.
- Real data contain noise. Use a limit, such as five times the noise level, to decide which elements of `sparse` are errors.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Finding a simple structure in tables](../../tutorials/tutorial-14-simple-structure-in-tables.md):
  wrong readings in a table with few patterns.

## References and Further Reading

The first article contains the problem, the conditions, the default weight, and the algorithm. The second one describes the order of the steps and proves convergence for growing step sizes. For a constant step size, as in the last steps used here, it refers to other work, which was not checked. The gap {eq}`robust-dual` guards the
result in any case.

```{footbibliography}
```
