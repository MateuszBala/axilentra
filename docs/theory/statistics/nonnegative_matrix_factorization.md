# Nonnegative matrix factorization

## Overview

Many quantities cannot be negative: amounts, counts, or the brightness of light. This method describes a table of such numbers as a sum of a few *parts*, also without negative numbers. For example, it can describe mixtures of paint by a few pigments. Because
nothing is subtracted, the parts are often easy to interpret.

The input is a table and the number of parts. The results are the parts, called *components*, and their amounts in each row, called *scores*.

You need the [low-rank approximation](low_rank_approximation.md).

In Axilentra, the method identifier is `statistics.nonnegative_matrix_factorization`. The source catalog entry is
[C0427](../../IMPLEMENTATION_PROGRESS.md#c0427).

## Axilentra usage

```python
from axilentra.statistics import nonnegative_matrix_factorization

result = nonnegative_matrix_factorization([[3, 4, 0], [0, 0, 2], [6, 8, 1]], 2)
assert result.components.round(6).tolist() == [[0.6, 0.0], [0.8, 0.0], [0.0, 1.0]]
assert result.scores.round(6).tolist() == [[5.0, 0.0], [0.0, 2.0], [10.0, 1.0]]
```

The full signature is `nonnegative_matrix_factorization(values, components, *, seed=0, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0. It needs the extra `scikit-learn`: `pip install "axilentra[scikit-learn]"`.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $X$ | Table: observations in rows, variables in columns | Finite numbers of at least 0; shape $(n, p)$ | Required |
| `components` | $k$ | Number of parts | Integer; $1 \le k \le \min(n, p)$ | Required |
| `seed` | Not applicable | Seed of the random starts | Integer of at least 0 | 0 |
| `backend` | Not applicable | Implementation that performs the calculation | `"sklearn"` | `None`: `"sklearn"` |
| `result.scores` | $W$ | Amount of each part in each row | Shape $(n, k)$; unit of the data | — |
| `result.components` | $H$ | Parts as columns, each of length 1 | Shape $(p, k)$; no unit | — |

## Mathematical formulation

The factors solve {footcite:p}`gillis-2014`

$$
\min_{W \ge 0,\, H \ge 0}\; \lVert X - W H^\mathsf{T} \rVert^2 ,
$$ (nmf-definition)

where $\lVert \cdot \rVert^2$ is the sum of the squares of all elements. Multiplying a column of $W$ by a number and dividing the same column of $H$ by it changes nothing. To fix this, each column of $H$ gets the length 1. The components are ordered from the longest column of
$W$ to the shortest.

## Theory and mathematical reasoning

### Conditions of a minimum

For fixed $H$, let $G = (W H^\mathsf{T} - X) H$. This is the *gradient* of half of the sum of squares: $G_{ij}$ tells how fast it grows if $W_{ij}$ is increased. At a minimum, for each element,

$$
W_{ij} \ge 0, \qquad G_{ij} \ge 0, \qquad W_{ij} G_{ij} = 0 ,
$$ (nmf-conditions)

and the same holds for $H$ {footcite:p}`gillis-2014`. Either an element is positive and its gradient is 0, or it is 0 and increasing it would not help. The function checks these conditions and raises `ConvergenceError` if they are not satisfied.

The conditions are necessary but not sufficient: they also hold at *local* minima and at saddle points. Finding the global minimum is a hard problem in general. The function therefore starts 20 times and continues with the best attempts.

### When the best solution is certain

No matrix of rank $k$ is closer to $X$ than the [low-rank approximation](low_rank_approximation.md) $X_k$, with or without negative numbers. If $W H^\mathsf{T} = X_k$ is possible, it is therefore a global minimum. The function tries this directly: it moves the components of each attempt into the space of the rows of $X_k$, and then away from the mean of the rows until one element of each
component is 0. For $k = 1$, $X_1$ can be chosen without negative elements, so the solution is always the best one.

### Solutions are often not unique

All mixtures of the components with amounts of at least 0 form a *cone*. For two variables and two components, it is the area between two arrows, as in the figure below. Every row of $W H^\mathsf{T}$ must lie in the cone, and the cone itself must not
contain negative numbers.

Between these two limits, there is often room: several cones contain the rows, and each gives different components with the same error. The components are certain only if

- the cone cannot be narrower, for example because some rows contain only one part, **and**
- the cone cannot be wider, because the components themselves have zeros in suitable places.

An exact factorization is unique, apart from the order and the scale of the parts, in this simple case: for each part, some row contains only this part, and some variable occurs only in this part.

The first condition alone is not enough. If all parts share a constant background, the components can be wrong although pure rows exist.

### Rank and number of parts

A table of rank $r$ can need more than $r$ nonnegative parts. An exact factorization always exists for $k = \min(n, p)$, and for a table of rank 2 with $k = 2$: its rows lie in a plane, and the two outermost rows span a cone that contains all others.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(npk)$ per step, for 20 starts; depending on the data and the computer, from less than one second to more than ten for $200 \times 100$ values and 10 components, and from a few seconds to several minutes for $2000 \times 200$ values and 20 components |
| Auxiliary memory | $O(np + (n + p) k)$ |
| Input dimensions | Exactly 2 |
| Processes arrays in bulk | Yes |

- **Good fit, wrong parts:** a small error does not show that the parts are the real ones. See the advanced example.
- **Parts for different $k$:** those for $k$ are not a subset of those for $k + 1$, unlike in PCA.
- **Do not subtract the mean** and do not use [z-scores](zscore.md): both give negative numbers. Dividing columns by positive numbers is allowed. Multiply the rows of `components` by the same numbers afterwards; their length is then no longer 1.
- **Columns of very different size:** the error adds up squares, so columns with small values
  hardly count. If the sizes differ by a factor of about 1000 or more, for example amounts of
  money next to flags with the values 0 and 1, the result can miss the small columns
  completely, without an error. Divide each column by its largest value first. Only for
  $k = \min(n, p)$ does the function check each row and column.
- **No convergence:** the function raises `ConvergenceError` if the solution is not accurate
  enough. This happens mainly for columns of very different size together with more components
  than the data contain. Divide each column by its largest value, or use fewer components.
- **A large constant part** hides the variation. Subtract the minimum of each column first.
- **Too many components:** if fewer would be enough, the others usually divide the parts
  further. Rarely, one contains only zeros; it comes last.
- **Repeatability:** the same seed gives the same result for the same versions on the same computer.
- **Threads:** several threads run the steps in scikit-learn one after another. Use separate processes to calculate at
  the same time.

## When, where, and why to use the method

Use it when:

- the data are sums of parts that cannot be negative, such as spectra, counts of words, or amounts of substances;
- the parts should be interpreted.

Avoid it, or take care, when:

- the data contain negative numbers, or only the best approximation matters. Use the
  [low-rank approximation](low_rank_approximation.md);
- the signals go up and down independently of each other. Use [independent components](independent_component_analysis.md);
- all parts are present in all rows, or all parts share a background. The components are then
  not unique;
- single values are wrong by a large amount. The squares give them much weight.

## Illustrations of the theory

```{figure} assets/nonnegative_matrix_factorization_definition.svg
:alt: Two scatter plots of points in a plane between two arrows from the origin. Left, the arrows lie on the axes, and some points lie on the arrows. Right, the points lie well inside, and a second pair of dashed arrows also encloses all points.

Rows with two variables, and components as arrows. Every point must lie between the arrows.
```

**How to read the figure.** Left, the points touch both arrows, so the arrows cannot be closer together. The arrows lie on the axes, so they cannot be further apart without negative numbers. Right, there is room, and both pairs of arrows describe the points without an error.

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/low_rank_methods.py).

## Worked practical example

### Problem statement

Three drinks contain sugar, juice, and salt, in grams: $(3, 4, 0)$, $(0, 0, 2)$, and $(6, 8, 1)$. They were mixed from two basic drinks. Find these and their amounts. The data are constructed for this example.

### Mathematical setup

$X = \begin{pmatrix} 3 & 4 & 0 \\ 0 & 0 & 2 \\ 6 & 8 & 1 \end{pmatrix}$ and $k = 2$. Look for $X = W H^\mathsf{T}$ without negative numbers.

### Step-by-step mathematical solution

1. The third row is twice the first one plus half of the second one. So the first two rows are candidates for the basic drinks.
2. The lengths are $\sqrt{9 + 16} = 5$ and 2. The components of length 1 are $(0.6, 0.8, 0)$ and $(0, 0, 1)$.
3. The scores are the amounts: $(5, 0)$, $(0, 2)$, and $2 \cdot (5, 0) + \frac 12 \cdot (0, 2) = (10, 1)$.
4. The columns of $W$ have the lengths $\sqrt{125}$ and $\sqrt 5$, so the order is right.
5. The solution is unique. Every component must be a mixture $a (3, 4, 0) + b (0, 0, 1)$, and without negative numbers, $a \ge 0$ and $b \ge 0$. The first two rows are the edges of this cone, so they must be components.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import nonnegative_matrix_factorization

drinks = np.array([[3, 4, 0], [0, 0, 2], [6, 8, 1]])
result = nonnegative_matrix_factorization(drinks, 2)
print("components in columns:")
print(result.components.round(3))
print("amounts:")
print(result.scores.round(3))

np.testing.assert_allclose(result.scores @ result.components.T, drinks, atol=1e-7)
```

### Results and example visualizations

The program prints:

```text
components in columns:
[[0.6 0. ]
 [0.8 0. ]
 [0.  1. ]]
amounts:
[[ 5.  0.]
 [ 0.  2.]
 [10.  1.]]
```

```{figure} assets/nonnegative_matrix_factorization_example.svg
:alt: Stacked bars for three drinks. The first contains 5 units of component 1, the second 2 units of component 2, and the third 10 units of component 1 and 1 unit of component 2.

The amounts of both components in each drink.
```

**How to read the figure.** The first two drinks are pure, and the third one is a mixture.

## Advanced example: can the substances be trusted?

### Problem statement

A laboratory measures 60 mixtures of three unknown substances. Each measurement contains the absorbed light at 40 wavelengths, the *spectrum*. How many substances are there, and what are their spectra?

The simple example had pure drinks without common ingredients, so the answer was unique. Here, we compare two series: in the first one, substances are sometimes absent, and in the second one, all are always present. The data are simulated, so the true spectra are known.

### Mathematical setup

Each mixture is a sum of the three spectra, with random amounts and errors with the standard deviation 0.01. For $k = 1, \dots, 5$, compute the error $\lVert X - W H^\mathsf{T} \rVert / \lVert X \rVert$. Then compare each true spectrum with the most similar component: both have the length 1, so the sum of their products is 1 if they agree.

### Step-by-step mathematical solution

*Number of substances.* The error should fall clearly up to $k = 3$. After that, only noise remains.

*Uniqueness.* Some mixtures contain only one substance, so the cone cannot be narrower. The spectra are almost 0 at different wavelengths, so it cannot be much wider either. Together, this fixes the components. If all are always present, all mixtures lie inside the cone, and several sets of components fit equally well.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import nonnegative_matrix_factorization

generator = np.random.default_rng(4)
waves = np.arange(40)
peaks = [[(8, 3), (25, 4)], [(15, 4)], [(20, 6), (33, 3)]]  # positions and widths
spectra = np.array([
    sum(np.exp(-0.5 * ((waves - center) / width) ** 2) for center, width in substance)
    for substance in peaks
])  # fmt: skip
spectra /= np.linalg.norm(spectra, axis=1, keepdims=True)

amounts = generator.random((60, 3))
series = {"sometimes absent": np.where(amounts > 0.4, amounts, 0), "always present": 1 + amounts}
tables, found = {}, {}
for name, shares in series.items():
    noise = generator.normal(0, 0.01, size=(60, 40))
    table = tables[name] = np.maximum(shares @ spectra + noise, 0)
    errors = []
    for k in range(1, 6):
        result = nonnegative_matrix_factorization(table, k)
        rest = table - result.scores @ result.components.T
        errors.append(np.linalg.norm(rest) / np.linalg.norm(table))
    print(f"{name}: errors for 1 to 5 components", np.round(errors, 3))
    found[name] = [
        nonnegative_matrix_factorization(table, 3, seed=seed).components for seed in range(3)
    ]
    for seed, components in enumerate(found[name]):
        print(f"  seed {seed}, similarity to the truth", (spectra @ components).max(axis=1).round(3))
```

### Results and example visualizations

The program prints:

```text
sometimes absent: errors for 1 to 5 components [0.287 0.155 0.043 0.042 0.04 ]
  seed 0, similarity to the truth [0.997 1.    0.999]
  seed 1, similarity to the truth [0.997 1.    0.999]
  seed 2, similarity to the truth [0.997 1.    0.999]
always present: errors for 1 to 5 components [0.073 0.042 0.015 0.014 0.014]
  seed 0, similarity to the truth [0.947 0.891 0.915]
  seed 1, similarity to the truth [0.96  0.918 0.983]
  seed 2, similarity to the truth [0.965 0.913 0.927]
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/nonnegative_matrix_factorization_data.svg
:alt: Two plots with ten spectra each. When substances are sometimes absent, the curves have very different shapes. When all are present, all curves have a similar shape.

Ten measured spectra of each series.
```

**How to read the figure.** On the right, all curves look alike. Little in the data tells the three substances apart.

#### The components

```{figure} assets/nonnegative_matrix_factorization_advanced.svg
:alt: Two rows of three plots, one for each substance, with the true spectrum in black and the components for three seeds in color. In the first row, all curves agree. In the second row, the components differ from the true spectrum and from one another, with additional peaks and missing parts.

True spectra (black) and the most similar components for three seeds.
```

**What this means for the decision.** In both series, the errors show three substances. For the first series, the spectra can be used. For the second one, they cannot: the fit is just as good, but the components contain peaks of other substances.

The error does not warn about this, and the seeds only weakly. Their components differ a little, mainly for substance 3. But all of them have the same wrong peaks.

**Before you use this with your own data:**

- Repeat the calculation with several seeds. Interpret the components only if they agree.
- Add measurements of single parts, if possible. This helps, but it is not always enough. It is enough, for example, if each part also has a column in which only it occurs. A background shared by all parts can still give wrong components, and the seeds may agree on them.
- Agreement between seeds is necessary but no proof. Compare with known parts.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Finding a simple structure in tables](../../tutorials/tutorial-14-simple-structure-in-tables.md):
  the parts of a table without negative numbers.

## References and Further Reading

The report defines the problem and its conditions, and gives an example with two exact solutions. The function uses the coordinate descent of scikit-learn {footcite:p}`sklearn-nmf`, whose own rule for stopping compares the violation of {eq}`nmf-conditions` only with that of the first step. This does not show how accurate the result is.

```{footbibliography}
```
