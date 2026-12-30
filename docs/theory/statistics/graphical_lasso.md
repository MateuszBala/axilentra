# Graphical lasso

## Overview

Two variables can be correlated only because both depend on a third one. The inverse of the
covariance matrix separates such indirect relations from direct ones: an element is 0 if two
variables have no linear relation once all others are known. Calculated from data, however, no
element is exactly 0. The graphical lasso estimates a covariance matrix whose inverse does
contain zeros, so that only the clear direct relations remain.

The input is a table with one observation per row and a penalty, a positive number. The result
is a covariance matrix and its inverse, the *precision matrix*.

You need the [covariance matrix](covariance_matrix.md) and the inverse of a matrix.

In Axilentra, the method identifier is `statistics.graphical_lasso` and the source catalog
entry is [C0243](../../IMPLEMENTATION_PROGRESS.md#c0243).

## Axilentra usage

The function needs scikit-learn, which the `scikit-learn` extra installs:

```bash
python -m pip install "axilentra[scikit-learn]"
```

```python
from axilentra.statistics import graphical_lasso

result = graphical_lasso([[1, 1], [-1, -1], [1, 0], [-1, 0]], 0.5)
assert result.precision.tolist() == [[1, 0], [0, 2]]
```

The full signature is `graphical_lasso(values, penalty, *, backend=None)`. Standardize
variables with different units first: `graphical_lasso(zscore(table, axis=0), 0.1)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is
available from version 0.3.0.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_{ij}$ | Variable $j$ of observation $i$ | $n$ rows and $p$ columns of finite numbers; no constant column | Required |
| `penalty` | $\lambda$ | Cost of elements that are not 0 | $\lambda > 0$, in the units of a covariance | Required; larger values give more zeros |
| `backend` | Not applicable | Implementation that performs the calculation | `"sklearn"` | `None`: `"sklearn"` |
| `result.covariance` | $W$ | Estimated covariance matrix | $p \times p$ | — |
| `result.precision` | $\Theta$ | Precision matrix, $W^{-1}$ | $p \times p$ | — |

## Mathematical formulation

Let $S$ be the covariance matrix of the sample with the divisor $n$. The precision matrix
minimizes, among all positive definite matrices,

$$
\operatorname{tr}(S \Theta) - \log \det \Theta
  + \lambda \sum_{j \ne k} |\Theta_{jk}| .
$$ (graphical-lasso-objective)

The first two terms measure how badly a normal distribution with this precision matrix fits
the data. The last one charges for relations. The original article also penalizes the
diagonal {footcite:p}`friedman-2008`; Axilentra follows scikit-learn, which does not
{footcite:p}`sklearn-covariance`.

## Theory and mathematical reasoning

### Zeros in the precision matrix

The density of a normal distribution with mean 0 is proportional to
$\exp(-\frac12 \sum_{jk} \Theta_{jk} x_j x_k)$. If $\Theta_{jk} = 0$, no term contains both $x_j$
and $x_k$. For fixed values of the other variables, the density is then a product of a function
of $x_j$ and a function of $x_k$, so the two are independent. For other distributions, a 0 only
says that no *linear* relation remains.

Drawing a line between $j$ and $k$ whenever $\Theta_{jk} \ne 0$ gives a graph, hence the name.

### Why the penalty gives zeros

The derivative of {eq}`graphical-lasso-objective` with respect to $\Theta_{jk}$ contains
$S_{jk} - W_{jk}$, because the derivative of $\log \det \Theta$ is $\Theta^{-1} = W$. The
absolute value contributes $\lambda$ or $-\lambda$, depending on the sign. At $\Theta_{jk} = 0$,
it has a corner, where any slope between $-\lambda$ and $\lambda$ is possible. The minimum
therefore satisfies

$$
W_{jj} = S_{jj}, \qquad
W_{jk} - S_{jk} = \lambda \operatorname{sign}(\Theta_{jk}) \text{ if } \Theta_{jk} \ne 0, \qquad
|W_{jk} - S_{jk}| \le \lambda \text{ if } \Theta_{jk} = 0 .
$$ (graphical-lasso-conditions)

In words: every covariance may differ from the sample by at most $\lambda$, and a relation is
0 if this freedom is enough to explain it by the others. The objective is convex, so a
positive definite matrix that satisfies the conditions is the solution.

If $\lambda$ is at least the largest $|S_{jk}|$ outside the diagonal, the diagonal matrix with
the elements $1 / S_{jj}$ satisfies the conditions: no relation remains.

### Calculation

The algorithm improves one row and column of $W$ at a time. Each of these problems is a
regression of one variable on the others with the same kind of penalty
{footcite:p}`friedman-2008`. scikit-learn repeats this until the matrix hardly changes.
Axilentra scales the data before, and then checks the conditions
{eq}`graphical-lasso-conditions` itself.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ observations and $p$ variables | $O(np^2)$ for $S$, then $O(p^3)$ per round for typical data |
| Auxiliary memory | $O(np + p^2)$ |
| Input dimensions | 2 |
| Processes arrays in bulk | Yes; the solver runs a loop over the variables |

- **Missing values and infinities:** they raise `ValueError`, and so does a constant variable.
- **Accuracy:** the conditions {eq}`graphical-lasso-conditions` hold up to $10^{-6}$ of the
  product of the two standard deviations. Otherwise, the function raises
  `axilentra.errors.ConvergenceError`. This can happen for a small penalty if variables are
  almost dependent, or if there are more variables than observations.
- **Units:** one penalty applies to all variables. Changing the unit of one of them changes
  which relations remain.
- **Choice of the penalty:** the function does not choose it. Try several values, and report
  the one you used.
- **Zeros are estimates:** with other data, other elements can be 0.
- **Execution:** the calculation runs on the CPU and needs all data in memory. There is no
  streaming interface.

## When, where, and why to use the method

Use the graphical lasso when:

- you want a short list of direct relations between many variables, for example between
  sensors, genes, or prices;
- you need the inverse of a covariance matrix, and most direct relations are plausibly 0.

Avoid it, or take care, when:

- you want to infer causes. The graph has no directions, and a common cause that was not
  measured creates relations;
- the data contain outliers. Look for them first, for example with the
  [minimum covariance determinant](minimum_covariance_determinant.md);
- all variables are strongly related. The [Ledoit–Wolf estimate](ledoit_wolf_covariance.md) is
  simpler and has no parameter to choose.

## Illustrations of the theory

```{figure} assets/graphical_lasso_definition.svg
:alt: Three square grids for eight variables. The true precision matrix has values only on the diagonal and next to it. The inverse of the sample covariance matrix has small values everywhere. The precision matrix of the graphical lasso has values on the diagonal, next to it, and at a few other places, and is white elsewhere.

Simulated chain of eight variables, each directly related only to its neighbors, with 60
observations. White means 0. The inverse of the sample covariance matrix hides the chain among
small random values. The graphical lasso with the penalty 0.15 sets most of them to 0.
```

The figures on this page are calculated with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/covariance_estimates.py).

## Worked practical example

### Problem statement

A kiosk compares the temperature with its sales on four days, as deviations from the means:

| Day | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| Temperature (10 °C) | 1 | −1 | 1 | −1 |
| Sales (100 ice creams) | 1 | −1 | 0 | 0 |

How does the estimated relation change with the penalty 0.25? The data are constructed for
this example.

### Mathematical setup

There are $n = 4$ observations and $p = 2$ variables. The covariance matrix of the sample is

$$
S = \begin{pmatrix} 1 & 0.5 \\ 0.5 & 0.5 \end{pmatrix} .
$$

### Step-by-step mathematical solution

By {eq}`graphical-lasso-conditions`, $W_{11} = 1$ and $W_{22} = 0.5$. Assume that
$\Theta_{12} \ne 0$. The covariance of two variables and the element of the precision matrix have
opposite signs, so $\Theta_{12} < 0$ and $W_{12} = 0.5 - 0.25 = 0.25$. The inverse of $W$ is

$$
\Theta = \frac{1}{1 \cdot 0.5 - 0.25^2}
\begin{pmatrix} 0.5 & -0.25 \\ -0.25 & 1 \end{pmatrix}
\approx \begin{pmatrix} 1.143 & -0.571 \\ -0.571 & 2.286 \end{pmatrix} .
$$

$\Theta_{12}$ is negative, as assumed, so this is the solution. The relation becomes weaker, but
does not disappear. This happens only for penalties of at least 0.5.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import graphical_lasso

days = [[1, 1], [-1, -1], [1, 0], [-1, 0]]

result = graphical_lasso(days, 0.25)
print(result.covariance.round(3))
print(result.precision.round(3))

# Compare with the solution above; the function accepts errors up to 1e-6.
np.testing.assert_allclose(result.covariance, [[1, 0.25], [0.25, 0.5]], atol=1e-6)
np.testing.assert_allclose(result.precision, np.array([[8, -4], [-4, 16]]) / 7, atol=1e-5)
```

The example needs the `scikit-learn` extra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
[[1.   0.25]
 [0.25 0.5 ]]
[[ 1.143 -0.571]
 [-0.571  2.286]]
```

The numbers agree with the solution above.

```{figure} assets/graphical_lasso_example.svg
:alt: The covariance falls along a straight line from 0.5 at the penalty 0 to 0 at the penalty 0.5 and stays 0. The element of the precision matrix rises along a curve from minus 2 to 0 at the same penalty and stays 0. Dashed lines mark 0.25 and minus 0.571 at the penalty 0.25.

The covariance and the element of the precision matrix for different penalties. Both are
exactly 0 from the penalty 0.5 on. The dashed lines mark the penalty of the example.
```

**How to read the figure.** Both plots show the relation between temperature and sales, the
element in row 1 and column 2 of a matrix. The penalty grows from left to right. To read the
result for a penalty, go up or down to the curve and then left to the axis, as the dashed lines
do for 0.25:

- On the left, the covariance is 0.25. Without a penalty, it would be 0.5, the value of the
  sample. The line falls by exactly the penalty, as {eq}`graphical-lasso-conditions` requires.
- On the right, the element of the precision matrix is −0.571. The negative sign means that the
  two quantities rise together. Its distance from 0 shows that a direct relation remains.

At the penalty 0.5, both curves reach 0 and stay there. This is the point at which the method
removes the relation.

**What this means for the kiosk.** Dividing the covariance by the variance of the temperature,
which is 1, gives the expected change of the sales. The sample suggests $0.5 \cdot 100 = 50$ more
ice creams for a day that is 10 °C warmer. With the penalty 0.25, it is a more cautious 25. Below
0.5, the kiosk concludes that warm days sell more; from 0.5 on, that the data show no relation.

The conclusion therefore depends on the penalty. A relation that disappears only at a large
penalty is strong compared with the others. Here, the correlation in the sample is 0.71, but
from only four days, so it is weak evidence. With more than two variables, there is one such
curve per pair, and the pairs whose curves are not yet 0 form the graph.

## References and Further Reading

The article introduces the algorithm; the statements above were checked in the authors' copy
of 2007. The scikit-learn guide describes the variant without a penalty on the diagonal and
recommends standardized variables.

```{footbibliography}
```
