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
- **Threads:** several threads run the steps in scikit-learn one after another. Use separate processes to calculate at
  the same time.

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
:alt: Three plots. Left, sales against temperature for the four days: two points at 0 sales, one high on the warm side, and one low on the cold side. Middle and right: the covariance falls along a straight line from 0.5 at the penalty 0 to 0 at the penalty 0.5 and stays 0. The element of the precision matrix rises along a curve from minus 2 to 0 at the same penalty and stays 0. Dashed lines mark 0.25 and minus 0.571 at the penalty 0.25.

The four days (left), and the covariance and the element of the precision matrix for different
penalties. Both are
exactly 0 from the penalty 0.5 on. The dashed lines mark the penalty of the example.
```

**How to read the figure.** The left plot shows the data: day 1 was warm with high sales, and day 2 cold
with low sales. The other two days do not follow this pattern. The other plots show the relation between temperature and sales, the
element in row 1 and column 2 of a matrix. The penalty grows from left to right. To read the
result for a penalty, go up or down to the curve and then left to the axis, as the dashed lines
do for 0.25:

- In the middle, the covariance is 0.25. Without a penalty, it would be 0.5, the value of the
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

## Advanced example: a network of ten sensors

### Problem statement

Ten sensors measure the water temperature in a heating network. The plan of the pipes is lost. Which
sensors are directly connected? Five sensors report °C and five °F.

The 300 measurements are simulated, so the answer is known: water flows from sensor 1 through the
branches 1–2–3–4, 2–5–6, 1–7–8–9, and 8–10. Each sensor follows the previous one with some deviation.

Unlike in the first example, all pairs of variables are correlated, the units differ, and nobody
provides a penalty.

### Mathematical setup

There are $n = 300$ observations and $p = 10$ variables, so 45 pairs, of which 9 are connected.

*Units.* Standardize each variable. $S$ is then the correlation matrix, and one penalty has the same
meaning for all pairs.

*Strength.* The elements of $\Theta$ depend on the scale of the variables. The *partial correlation*
does not. It is the correlation of two variables after the linear effect of all others is removed:

$$
\rho_{jk} = - \frac{\Theta_{jk}}{\sqrt{\Theta_{jj} \Theta_{kk}}} .
$$ (graphical-lasso-partial)

*Penalty.* Split the measurements into five parts. For each penalty, estimate $\Theta$ from four parts
and evaluate how well it describes the fifth part with the covariance matrix $S_5$:

$$
\log \det \Theta - \operatorname{tr}(S_5 \Theta) .
$$ (graphical-lasso-score)

These are the first two terms of {eq}`graphical-lasso-objective` with the opposite sign, so larger is
better. Repeat this for each part and add the results.

### Step-by-step mathematical solution

*A small instance.* Take the chain 1–2–3 with the correlation 0.6 between neighbors. Sensors 1 and 3
then have the correlation $0.6 \cdot 0.6 = 0.36$, although they are not connected. The inverse is

$$
\begin{pmatrix} 1 & 0.6 & 0.36 \\ 0.6 & 1 & 0.6 \\ 0.36 & 0.6 & 1 \end{pmatrix}^{-1}
= \begin{pmatrix} 1.5625 & -0.9375 & 0 \\ -0.9375 & 2.125 & -0.9375 \\ 0 & -0.9375 & 1.5625 \end{pmatrix} .
$$

The indirect relation is 0, and the direct ones have the partial correlation
$0.9375 / \sqrt{1.5625 \cdot 2.125} = 0.51$. With exact correlations, no penalty would be necessary.
With 300 measurements, the 0 becomes a small random number, and the penalty has to remove it.

*Why the best penalty keeps too much.* The penalty also weakens the correct relations. A small
penalty describes new data better, because it weakens them less, even if some wrong relations
remain. So {eq}`graphical-lasso-score` is suitable for choosing a good covariance matrix, but not for
counting relations. The scikit-learn guide gives the same warning {footcite:p}`sklearn-covariance`.

*Procedure.* Choose the penalty with {eq}`graphical-lasso-score`, and then sort the remaining pairs by
{eq}`graphical-lasso-partial`. Look for a gap between strong and weak relations.

### Reproduction with Python and Axilentra

```python
import random

import numpy as np

from axilentra.statistics import correlation_matrix, graphical_lasso, zscore

generator = random.Random(1)
previous = [None, 0, 1, 2, 1, 4, 0, 6, 7, 7]
rows = []
for _ in range(300):
    row = []
    for source in previous:
        if source is None:
            row.append(generator.gauss(0, 1))
        else:
            row.append(0.6 * row[source] + generator.gauss(0, 0.8))
    rows.append(row)
celsius = 60 + 5 * np.array(rows)
table = celsius.copy()
table[:, 5:] = 1.8 * celsius[:, 5:] + 32

penalties = [0.01, 0.02, 0.03, 0.05, 0.07, 0.1, 0.15, 0.2, 0.3]
part = np.arange(300) % 5
scores = []
for penalty in penalties:
    score = 0.0
    for left_out in range(5):
        training, new = table[part != left_out], table[part == left_out]
        # Standardize the new data with the values of the training data.
        new = (new - training.mean(axis=0)) / training.std(axis=0)
        precision = graphical_lasso(zscore(training, axis=0), penalty).precision
        fit = np.trace(new.T @ new / len(new) @ precision)
        score += np.linalg.slogdet(precision).logabsdet - fit
    scores.append(score)
best = penalties[int(np.argmax(scores))]

precision = graphical_lasso(zscore(table, axis=0), best).precision
deviations = np.sqrt(precision.diagonal())
partial = -precision / np.outer(deviations, deviations)
pairs = [(j, k) for j in range(10) for k in range(j + 1, 10)]
connected = {(source, k) for k, source in enumerate(previous) if source is not None}
correlated = np.abs(correlation_matrix(table))
print("pairs with a correlation above 0.2:", sum(correlated[pair] > 0.2 for pair in pairs))
print(f"best penalty {best}, remaining pairs:", sum(partial[pair] != 0 for pair in pairs))

order = sorted(pairs, key=lambda pair: -abs(partial[pair]))
for j, k in order[:12]:
    print(f"{j + 1:2}-{k + 1:<2} {partial[j, k]:5.2f} {'pipe' if (j, k) in connected else ''}".rstrip())

# The nine strongest relations are the nine pipes.
assert set(order[:9]) == connected
```

### Results and example visualizations

#### The data

```{figure} assets/graphical_lasso_data.svg
:alt: Two plots. Left, the reported values of the ten sensors as columns of points. Sensors 1 to 5 lie around 60 and sensors 6 to 10 around 140, with a larger spread. Right, the 10 by 10 correlation matrix. All fields are white to red. The nine connected pairs are outlined and are among the darkest, but several other fields are also clearly red.

Left: all 300 measurements of each sensor. Right: their correlations. The outlined pairs are connected
by a pipe; in a real case, the outlines would be unknown.
```

**How to read the figure.** On the left, each point is one reported value. The two groups differ only
in the unit: 60 °C equals 140 °F. The values in °F also spread more, by the factor 1.8. Without
standardization, the penalty would treat this as a difference between the sensors. On the right, a darker
red means a stronger correlation.

The colors fade step by step with the distance along the pipes. The connected pairs have correlations
from 0.56 to 0.64, but sensors 2 and 7, which are not connected, still reach 0.46. If you did not see the
outlines, it would be hard to say where the direct relations end.

#### The estimated network

The program prints:

```text
pairs with a correlation above 0.2: 31
best penalty 0.03, remaining pairs: 24
 8-10  0.44 pipe
 1-7   0.42 pipe
 3-4   0.42 pipe
 2-5   0.41 pipe
 8-9   0.41 pipe
 5-6   0.41 pipe
 7-8   0.40 pipe
 2-3   0.37 pipe
 1-2   0.32 pipe
 3-6   0.09
 2-7   0.07
 4-6   0.05
```

```{figure} assets/graphical_lasso_advanced.svg
:alt: Two plots. Left, the score against the penalty on a logarithmic axis. It rises slightly to a maximum at 0.03 and then falls steeply. Numbers at the points show the remaining pairs. Right, the ten sensors drawn as a tree. Nine thick lines connect the sensors along the pipes. Thin dotted lines show the other remaining relations, which are all weak.

Left: the score of new data; the numbers count the remaining pairs. Right: the remaining relations
for the best penalty. Thick lines are partial correlations above 0.1, dotted lines weaker ones.
```

**How to read the figure.** On the left, the highest point marks the penalty that describes new data
best. Look also at the shape: near the maximum the curve is flat, so penalties next to it are almost
equally good, while the number of pairs changes considerably. On the right, each line is an element of
the precision matrix that is not 0. A missing line means that the estimate explains the relation of the two
sensors by the others. The position of the sensors has no meaning for the method; they were placed
along the pipes to make the picture readable.

**What this means for the network.**

- Correlations do not answer the question. Many more pairs are clearly correlated than are
  connected, because all sensors depend on sensor 1. The step from the weakest pipe (0.56) to the next
  pair (0.46) is small.
- The graphical lasso removes many pairs, but it keeps more than the nine pipes. "Not 0" does not
  mean "connected".
- The sorted list has a clear gap: the nine pipes have partial correlations of at least 0.3, all others
  less than 0.1. The gap, and not the number of zeros, gives the answer here.
- The lines have no direction. The result does not tell which way the water flows.

**Before you use this with your own data:**

- Standardize variables with different units, and mention it in the report.
- Do not report every element that is not 0 as a relation. Report its strength, and check whether it
  remains for other penalties and for a part of the data.
- Do not expect such a clear gap. In other simulations of this network, a single wrong pair sometimes
  exceeded 0.1 as well. With fewer measurements or weaker relations, the two groups overlap.
- The measurements here are independent. Values that follow one another in time are often similar, so
  they contain less information than their number suggests.
- A cause that was not measured creates relations. If sensor 1 were missing, sensors 2 and 7 would
  appear to be connected.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Covariance for difficult data](../../tutorials/tutorial-08-covariance-estimates.md): direct
  connections between sensors.

## References and Further Reading

The article introduces the algorithm; the statements above were checked in the authors' copy
of 2007. The scikit-learn guide describes the variant without a penalty on the diagonal and
recommends standardized variables.

```{footbibliography}
```
