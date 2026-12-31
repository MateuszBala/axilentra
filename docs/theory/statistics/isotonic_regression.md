# Isotonic regression

## Overview

Isotonic regression fits values that never decrease when `x` increases. Use it if you know the direction of a relation, but not its form: a larger dose does not
reduce the effect, a heavier load does not shorten the braking distance.

The input is pairs of numbers. The result is one fitted value per observation. There is nothing to tune.

In Axilentra, the method identifier is `statistics.isotonic_regression`. The source catalog entry is
[E0275](../../IMPLEMENTATION_PROGRESS.md#e0275).

## Axilentra usage

```python
from axilentra.statistics import isotonic_regression

assert isotonic_regression([1, 2, 3], [0, 4, 2]).tolist() == [0, 3, 3]
```

The full signature is `isotonic_regression(x, y, *, increasing=True, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0. It needs the `scipy` extra: `pip install "axilentra[scipy]"`.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_1, \dots, x_n$ | Explanatory variable | $n \ge 1$ finite numbers in any order; shape $(n,)$ | Required |
| `y` | $y_1, \dots, y_n$ | Response | $n$ finite numbers; shape $(n,)$ | Required |
| `increasing` | Not applicable | Direction of the relation | `True` or `False` | `True`: never decreasing; `False`: never increasing |
| `backend` | Not applicable | Implementation that performs the calculation | `"scipy"` | `None`: `"scipy"` |
| Return value | $f_1, \dots, f_n$ | Fitted values | Unit of `y`; shape $(n,)$, in the order of the input | — |

## Mathematical formulation

The result minimizes the sum of the squared distances {footcite:p}`leeuw-2009`

$$
\sum_{i=1}^{n} (y_i - f_i)^2 \qquad \text{subject to} \quad f_i \le f_j \text{ whenever } x_i \le x_j .
$$ (isotonic-regression-definition)

For equal $x$, the condition holds in both directions, so their fitted values are equal. For a decreasing relation, the inequality for $f$ is reversed.

## Theory and mathematical reasoning

### One solution

The allowed vectors $(f_1, \dots, f_n)$ form a closed convex set: it contains its border and all points on a straight line between two of its points. The result is the point of this set that is closest to $(y_1, \dots, y_n)$, and there is exactly one {footcite:p}`guntuboyina-2018`.

### Equal values of x

Let $m_g$ observations have the same $x$, with the mean response $\bar y_g$. For their common fitted value $f_g$,

$$
\sum_{i \in g} (y_i - f_g)^2 = \sum_{i \in g} (y_i - \bar y_g)^2 + m_g (\bar y_g - f_g)^2 .
$$ (isotonic-regression-groups)

The first sum does not depend on the fit. So the method can use the means $\bar y_g$ with the weights $m_g$. A mean of many observations counts more.

### Merging neighbors

The *pool-adjacent-violators algorithm* goes through the means from left to right {footcite:p}`leeuw-2009,guntuboyina-2018`. If a value is smaller than the one before, both are replaced by their weighted mean. This is repeated until no value is smaller than the one
before. The result is a series of *blocks* with constant values, and each value is the mean of the observations in its block.

It follows that the mean of all fitted values equals the mean of `y`.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(n \log n)$, for sorting; the fit itself takes $O(n)$ |
| Auxiliary memory | $O(n)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes |

- **Exact:** the result needs no iterations and no tolerance.
- **Only the order of `x` matters:** the logarithm of a positive `x` gives the same result.
- **Range:** the fitted values lie between the smallest and the largest `y`.
- **Steps:** the result is constant within blocks and jumps between them. A true smooth curve is drawn as a staircase. The jumps are not evidence of real limits.
- **Between the observations:** the method does not determine any values there. It knows only that they lie between those of the neighbors.
- **Ends:** at the smallest and the largest `x`, the fit is pulled outwards by noise, because it has neighbors only on one side.
- **Extreme values:** a single huge `y` at the start can lift a whole block.
- **Missing values:** `NaN` and infinities raise `ValueError`.

## When, where, and why to use the method

Use it when:

- the direction of the relation is certain, for example from physics;
- the form of the curve is unknown, and you do not want to choose a smoothness.

Avoid it, or take care, when:

- the direction itself is in question. The method always returns a curve in the given direction. If the data contradict it, a large part of the result is constant;
- you need a smooth curve or slopes;
- the curve also bends in only one direction. Then [convex regression](convex_regression.md) uses more knowledge.

## Illustrations of the theory

```{figure} assets/isotonic_regression_definition.svg
:alt: Left, forty points along a rising curve with a staircase line that follows them. Right, the same kind of points along a falling curve; the staircase for a rising relation is almost a horizontal line.

Left: the fit (orange) is a staircase near the true curve (black, dashed). Right: with the wrong direction, almost everything merges into one block.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/shape_and_window_methods.py).

## Worked practical example

### Problem statement

Five plants got 3, 1, 2, 1, and 4 spoons of fertilizer and grew by 5, 1, 2, 6, and 3 cm. More fertilizer should not reduce the growth in this range. Which growth fits
each amount? The data are constructed for this example.

### Mathematical setup

Two plants got one spoon. Apply {eq}`isotonic-regression-groups`, and then merge neighbors.

### Step-by-step mathematical solution

1. The means for 1, 2, 3, and 4 spoons are $(1 + 6)/2 = 3.5$, 2, 5, and 3. Their weights are 2, 1, 1, and 1.
2. The value 2 is smaller than 3.5. The weighted mean of both is $(2 \cdot 3.5 + 2)/3 = 3$.
3. The value 3 is smaller than 5. The mean of both is $(5 + 3)/2 = 4$.
4. The values are now 3, 3, 4, 4, so nothing decreases. In the order of the plants, the result is $(4, 3, 3, 3, 4)$ cm.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import isotonic_regression

spoons = [3, 1, 2, 1, 4]
growth = [5, 1, 2, 6, 3]

fitted = isotonic_regression(spoons, growth)
print(fitted.round(6).tolist())

assert all(math.isclose(a, b) for a, b in zip(fitted, [4, 3, 3, 3, 4], strict=True))
```

### Results and example visualizations

The program prints:

```text
[4.0, 3.0, 3.0, 3.0, 4.0]
```

```{figure} assets/isotonic_regression_example.svg
:alt: Five points, spoons against centimeters. Squares mark the fitted values 3, 3, 4, and 4 for one to four spoons.

The plants (blue) and the fitted values (orange).
```

**How to read the figure.** One and two spoons share the value 3, three and four spoons the value 4. The data do not show a difference within these pairs.

## Advanced example: the effect of a dose

### Problem statement

A study gives five doses of a drug, 0, 1, 2, 5, and 10 mg, to 12, 12, 6, 6, and 4 patients. The largest dose is expensive, so few patients get it. Their mean effect is smaller than for
5 mg. Is this a reason to doubt the largest dose, and does the known direction make the estimates better?

The simple example was solved by hand. Here, the groups have very different sizes, and the study is repeated to measure the typical error. The data are simulated, so the truth is known.

### Mathematical setup

The true effect of the dose $d$ is $1 - e^{-d/2}$. Each patient deviates from it with the standard deviation 0.35. Compare the means of the groups with {eq}`isotonic-regression-definition`.

### Step-by-step mathematical solution

*Expected error of a mean.* For $m$ patients, it is $0.35 / \sqrt{m}$: 0.10 for 12 patients, 0.14 for 6, and 0.175 for 4.

*How often the order is wrong.* The true effects of 5 and 10 mg differ by only $0.993 - 0.918 = 0.075$. The difference of the two means has the standard deviation $\sqrt{0.35^2/6 + 0.35^2/4} = 0.226$. A wrong order
appears with the probability $\Phi(-0.075/0.226) = 0.37$, where $\Phi$ is the standard normal distribution function. So it says little about the drug.

*The merged value.* With the means 1.044 and 0.895, the block of both doses gets $(6 \cdot 1.044 + 4 \cdot 0.895)/10 = 0.984$.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import isotonic_regression

doses = np.array([0, 1, 2, 5, 10])
patients = np.array([12, 12, 6, 6, 4])
true = 1 - np.exp(-doses / 2)
dose = np.repeat(doses, patients)
first = np.cumsum(patients) - patients  # position of the first patient of each group


def simulate(generator):
    """Return the effect for each patient and the mean of each group."""
    effect = np.repeat(true, patients) + generator.normal(0, 0.35, size=len(dose))
    return effect, np.add.reduceat(effect, first) / patients


generator = np.random.default_rng(42)
effect, means = simulate(generator)
fitted = isotonic_regression(dose, effect)[first]
for name, values in (("true", true), ("means", means), ("fitted", fitted)):
    print(f"{name:7}", " ".join(f"{value:6.3f}" for value in values))

# Repeat the study to measure the typical error of both estimates.
squares = np.zeros((2, len(doses)))
for _ in range(2000):
    y, raw = simulate(generator)
    squares[0] += (raw - true) ** 2 / 2000
    squares[1] += (isotonic_regression(dose, y)[first] - true) ** 2 / 2000
errors = np.sqrt(squares)
for name, values in zip(("means", "fitted"), errors, strict=True):
    print(f"typical error {name:7}", " ".join(f"{value:.3f}" for value in values))
```

### Results and example visualizations

The program prints:

```text
true     0.000  0.393  0.632  0.918  0.993
means   -0.050  0.430  0.688  1.044  0.895
fitted  -0.050  0.430  0.688  0.984  0.984
typical error means   0.101 0.100 0.144 0.148 0.174
typical error fitted  0.101 0.097 0.130 0.127 0.146
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/isotonic_regression_data.svg
:alt: Forty patients as points at five doses. The means of the groups rise and fall from 5 to 10 mg. The fitted values are equal there. A dashed line shows the true curve, which rises and flattens.

The patients (gray), the means of the groups (blue), the fitted values (orange), and the true effect (black, dashed).
```

**How to read the figure.** Only the last two groups change. The common value lies closer to the mean of the larger group.

#### The typical error

```{figure} assets/isotonic_regression_advanced.svg
:alt: Pairs of bars for five doses. The fitted values have the same error as the means for dose 0, and a smaller error for the larger doses, by up to about a sixth.

Typical error (root of the mean square) in 2000 repetitions.
```

**What this means for the decision.** The smaller mean of the largest dose is no reason to doubt it: with these groups, such an order appears in more than a third of all studies. The data show no difference between 5 and 10 mg.

Knowing the direction reduces the error by up to about 16%. The gain is largest where the true curve is flat and the groups are small. For the dose 0, there is none.

**Before you use this with your own data:**

- Make sure that the direction is known. If a large dose could harm, this method would hide it.
- Do not read the equal values as proof that both doses have the same effect.
- The method gives no uncertainty. Report the sizes of the groups too.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Fitting curves with known shape or chosen smoothness](../../tutorials/tutorial-15-curves-with-known-shape.md):
  a curve that can only rise.

## References and Further Reading

De Leeuw, Hornik, and Mair describe the algorithm, weights, and three ways to treat equal `x`; Axilentra uses the one they call secondary. Guntuboyina and Sen review the theory. The calculation uses SciPy {footcite:p}`scipy-isotonic`.

```{footbibliography}
```
