# Convex regression

## Overview

Convex regression fits a curve whose slope never decreases, such as a valley or a curve that rises faster and faster. Use it if you know this shape but no formula: the cost per piece first falls and then rises,
the energy use of a car grows faster and faster with its speed.

The input is pairs of numbers. The result is one fitted value per observation. There is nothing to tune. For the opposite shape, such as a hill or a saturation, use `convex=False`.

In Axilentra, the method identifier is `statistics.convex_regression`. The source catalog entry is
[E0274](../../IMPLEMENTATION_PROGRESS.md#e0274).

## Axilentra usage

```python
from axilentra.statistics import convex_regression

assert convex_regression([0, 1, 2], [0, 3, 0]).round(9).tolist() == [1, 1, 1]
```

The full signature is `convex_regression(x, y, *, convex=True, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0. It needs the `scipy` extra: `pip install "axilentra[scipy]"`.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_1, \dots, x_n$ | Explanatory variable | $n \ge 1$ finite numbers in any order; shape $(n,)$ | Required |
| `y` | $y_1, \dots, y_n$ | Response | $n$ finite numbers; shape $(n,)$ | Required |
| `convex` | Not applicable | Direction of the bend | `True` or `False` | `True`: the slope never decreases; `False`: it never increases |
| `backend` | Not applicable | Implementation that performs the calculation | `"scipy"` | `None`: `"scipy"` |
| Return value | $f_1, \dots, f_n$ | Fitted values | Unit of `y`; shape $(n,)$, in the order of the input | — |

## Mathematical formulation

Let $t_1 < \dots < t_m$ be the different values of `x`, $w_k$ the number of observations at $t_k$, and $\bar y_k$ their mean response. The result minimizes the following sum. The source {footcite:p}`guntuboyina-2018` has different $x$ and no weights; the weights follow from {eq}`isotonic-regression-groups`.

$$
\sum_{k=1}^{m} w_k (\bar y_k - f_k)^2 \qquad \text{subject to} \quad
\frac{f_2 - f_1}{t_2 - t_1} \le \dots \le \frac{f_m - f_{m-1}}{t_m - t_{m-1}} .
$$ (convex-regression-definition)

Observations with equal `x` get the same value. As for [isotonic regression](isotonic_regression.md), using their means with these weights gives the same result as using all observations.

A concave fit reverses the inequalities. It equals the negative convex fit of $-y$.

## Theory and mathematical reasoning

### One solution, but only at the observations

There is exactly one solution $f_1, \dots, f_m$ {footcite:p}`groeneboom-2001`. Between the observations, several convex curves can pass through these points. Straight lines between them are one of them.

### Conditions of the minimum

Let $r_k = w_k (\bar y_k - f_k)$ be the weighted residuals. A convex $f$ is the solution if and only if {footcite:p}`groeneboom-2001`

$$
\sum_{k=1}^{m} r_k = 0 , \qquad
S_j = \sum_{k < j} r_k (t_j - t_k) \le 0 \text{ for every } j ,
$$ (convex-regression-conditions)

and $S_j = 0$ for $j = m$ and for every $j$ at which the slope changes. The source states this without weights; the version here follows from the same argument. You can use the conditions to check a result by hand.

### How the result is found

The solution is a broken line that bends only at a few observations, the *knots*. If the knots are known, their values follow from a system of linear equations with only three diagonals. The method starts with a straight line. Then it repeats two steps:

1. Between two neighboring knots, add the point where the residuals ask most for a bend.
2. Solve the equations. If the line bends in the wrong direction at some knots, remove them and solve again.

If removing them all at once does not reduce the error, the method moves only until the first wrong bend vanishes, removes this knot, and continues. So every step reduces the error, and no set of knots appears twice without rounding.

### How the result is checked

The residuals also give an upper limit of what could still be gained. Scale `y` so that its distances from the median are at most 1. The function accepts the result only if the sum of squares exceeds the smallest possible one by at most $2 \cdot 10^{-11} n$, or $2 \cdot 10^{-13} n^{1.5}$ if this is larger.
Otherwise it raises `ConvergenceError`. The root mean square distance from the exact result is then at most about $5 \cdot 10^{-6}$ for $n \le 10\,000$.

This limit is cautious. In more than 20&nbsp;000 random problems, among them many with almost equal `x`, no result was rejected, and the errors compared with exact calculations were below $10^{-12}$.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(n \log n)$ for sorting, and $O(n)$ for each solution of the equations; their number depends on the data |
| Auxiliary memory | $O(n)$, plus the knots of all steps |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes, within each step |

- **Speed:** 10 000 noisy observations took about 0.03 seconds, 100 000 about one second in one measurement on a laptop. The time grows with the number of steps. If a long part of a large sample bends in the wrong direction, it can be much longer: a wave with 100 000 points took half a minute, and a single jump more than a minute.
- **What is kept:** convex data are returned unchanged. The sums of $y_i$ and of $x_i y_i$ are the same for the data and the fit. Adding a straight line to `y` adds it to the result.
- **Ends:** at the smallest and the largest `x`, the result is less certain, because a steep slope costs nothing there.
- **Range:** unlike isotonic regression, the fit can be larger than every `y`. For the largest numbers of double precision, this can raise `OverflowError`.
- **Knots:** their positions change with the noise. They are not points at which something happens.
- **Almost equal `x`:** values such as `0.3` and `0.1 + 0.2` are different, and the curve can jump between them. If such differences have no meaning, round `x` first.
- **Extreme values:** a single huge `y` moves the curve around it.
- **Missing values:** `NaN` and infinities raise `ValueError`.

## When, where, and why to use the method

Use it when:

- you know that the curve bends in only one direction;
- you look for the lowest point of a noisy curve without assuming a parabola.

Avoid it, or take care, when:

- the curve bends in both directions, such as an S-shape. Then the result is wrong in one part;
- you need values outside the observed range. Do not extend the line;
- only the direction is known. Then use [isotonic regression](isotonic_regression.md). If neither is known, use a [local fit with a chosen bandwidth](local_polynomial_bandwidth.md).

## Illustrations of the theory

```{figure} assets/convex_regression_definition.svg
:alt: Left, forty points around a valley with a broken line of a few segments near the true curve. Right, points around a hill; the convex fit is a straight line, the concave one follows the hill.

Left: the fit (orange) is a broken line near the true curve (black, dashed). Right: with the wrong shape, only a straight line remains; `convex=False` (blue) follows the data.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/shape_and_window_methods.py).

## Worked practical example

### Problem statement

A machine was tested at the speeds 0, 1, 3, and 4 and lost 0, 3, 0, and 2 units of energy. Theory says that the loss is convex in the speed. Which losses fit? The data are constructed for this example.

### Mathematical setup

Guess the knots, solve the equations, and check the conditions {eq}`convex-regression-conditions`. All weights are 1.

### Step-by-step mathematical solution

1. The value 3 at the speed 1 is too high for a convex curve, so there is no knot. Assume one knot at the speed 3.
2. The line is then $f(t) = a + b\,t + c \max(t - 3, 0)$. Least squares gives $a = 9/7$, $b = -3/14$, and $c = 11/7$.
3. The fitted values are $f = (9/7, 15/14, 9/14, 2)$. The slopes $-3/14$, $-3/14$, and $19/14$ do not decrease.
4. The residuals are $r = (-9/7, 27/14, -9/14, 0)$. Their sum is 0.
5. $S_2 = -9/7 \le 0$. At the knot, $S_3 = -3 \cdot 9/7 + 2 \cdot 27/14 = 0$. At the end, $S_4 = -4 \cdot 9/7 + 3 \cdot 27/14 - 9/14 = 0$. All conditions hold, so this is the solution.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import convex_regression

speed = np.array([0, 1, 3, 4])
loss = np.array([0, 3, 0, 2])

fitted = convex_regression(speed, loss)
print("fitted:", fitted.round(4).tolist())
print("slopes:", (np.diff(fitted) / np.diff(speed)).round(4).tolist())

assert np.allclose(fitted, [9 / 7, 15 / 14, 9 / 14, 2])
```

### Results and example visualizations

The program prints:

```text
fitted: [1.2857, 1.0714, 0.6429, 2.0]
slopes: [-0.2143, -0.2143, 1.3571]
```

```{figure} assets/convex_regression_example.svg
:alt: Four points and a broken line. The line falls slightly from speed 0 to 3 and then rises steeply to the last point.

The measurements (blue) and the fitted values, joined by straight lines (orange).
```

**How to read the figure.** The line has one bend, at the speed 3. The first three points share one straight line, because their own bend would go in the wrong direction.

## Advanced example: the cheapest batch size

### Problem statement

A factory knows the cost per piece for 60 batches of 100 to 1000 pieces. Small batches are expensive because of the setup, large ones because of storage. Which size is the cheapest, and how reliable is the answer?

The simple example was solved by hand. Here, the lowest point of the curve is wanted, and the measurements are repeated to see how much it varies. The data are simulated, so the truth is known.

### Mathematical setup

For the size $s$ in hundreds of pieces, the true cost is $4/s + 0.3 s$. Its second derivative $8/s^3$ is positive, so it is convex. The measured costs deviate with the standard deviation 0.15. Fit {eq}`convex-regression-definition` and take the size with the smallest fitted
value.

### Step-by-step mathematical solution

*The true answer.* The derivative $-4/s^2 + 0.3$ vanishes at $s = \sqrt{4/0.3} = 3.65$. The cost there is $2\sqrt{4 \cdot 0.3} = 2.19$.

*Why the size is hard to find.* Near the minimum, the cost at the distance $u$ is higher by about $\tfrac12 \cdot \tfrac{8}{3.65^3} u^2 = 0.082\, u^2$. A size that is wrong by a whole unit costs only about 0.06 to 0.11 more, less than the deviation of a single measurement.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import convex_regression

generator = np.random.default_rng(42)
size = np.sort(1 + 9 * generator.random(60) ** 2)  # hundreds of pieces
true = 4 / size + 0.3 * size
cost = true + generator.normal(0, 0.15, size=60)
fitted = convex_regression(size, cost)

for name, values in (("data", cost), ("fitted", fitted)):
    error = np.sqrt(np.mean((values - true) ** 2))
    print(f"{name:7} typical error {error:.3f}, cheapest size {size[values.argmin()]:.1f}")
near = size[fitted <= fitted.min() + 0.05]
print(f"fitted cost at most 0.05 above the lowest: sizes from {near[0]:.1f} to {near[-1]:.1f}")

# Repeat the measurements at the same sizes.
found = {"data": [], "fitted": []}
losses = {"data": [], "fitted": []}
squares = np.zeros(60)
for _ in range(500):
    y = true + generator.normal(0, 0.15, size=60)
    fit = convex_regression(size, y)
    squares += (fit - true) ** 2 / 500
    for name, values in (("data", y), ("fitted", fit)):
        found[name].append(size[values.argmin()])
        losses[name].append(true[values.argmin()] - true.min())
for name in found:
    low, high = np.percentile(found[name], [5, 95])
    extra = np.mean(losses[name])
    print(f"{name:7} 90% of the answers from {low:.1f} to {high:.1f}, extra cost {extra:.3f}")
errors = np.sqrt(squares)
print(f"typical error of the fit: first {errors[0]:.3f}, middle {errors[30]:.3f}, last {errors[-1]:.3f}")
```

### Results and example visualizations

The program prints:

```text
data    typical error 0.116, cheapest size 2.9
fitted  typical error 0.049, cheapest size 2.8
fitted cost at most 0.05 above the lowest: sizes from 2.7 to 5.2
data    90% of the answers from 2.7 to 5.4, extra cost 0.061
fitted  90% of the answers from 2.7 to 4.7, extra cost 0.029
typical error of the fit: first 0.125, middle 0.064, last 0.121
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/convex_regression_data.svg
:alt: Sixty points of cost against batch size. They fall steeply up to size 3 and then rise slowly. The fitted broken line stays close to the dashed true curve.

The measured costs (blue), the fit (orange), and the true cost (black, dashed).
```

**How to read the figure.** The valley is flat: between about 3 and 4.5, the true cost is at most 0.05 above the lowest.

#### The cheapest size in repeated measurements

```{figure} assets/convex_regression_advanced.svg
:alt: Two histograms of the cheapest size. Both have bars mainly near 3 and 4, on both sides of the true answer. The one for the data is wider, with answers up to 6.

The size with the smallest value in 500 repetitions, for the data and for the fit. The dashed line marks the true answer. Only measured sizes can be answers, and none was measured close to it.
```

**What this means for the decision.** The fit has its lowest point at 280 pieces, but its cost is at most 0.05 higher for all sizes from about 270 to 520 pieces. Any of them is a reasonable choice. The factory decides which extra cost it accepts.

The fit reduces the error of the costs to less than half. The extra cost of its answer is on average 0.03, half as much as with the cheapest single
measurement.

The exact size remains uncertain, because the valley is flat. This matters little: near the lowest point, the sizes cost almost the same.

**Before you use this with your own data:**

- Make sure that the shape is known. The method shows a valley even if there is none.
- Do not report the lowest point as an exact number. Give the range in which the cost is almost the same, as above.
- If the lowest point lies at or near an end of the data, they do not show that the curve rises again.
- Do not trust the first and the last values. In this example, their typical error is about twice that in the middle.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Fitting curves with known shape or chosen smoothness](../../tutorials/tutorial-15-curves-with-known-shape.md):
  a curve that bends in one direction, and its lowest point.

## References and Further Reading

Groeneboom, Jongbloed, and Wellner prove that the solution is unique and state the conditions of the minimum. Guntuboyina and Sen review this and related methods. The solver and the limit of the error are derived for Axilentra; the equations are solved with a Cholesky factorization from SciPy {footcite:p}`scipy-cho-solve-banded`, and a second turn corrects the rounding errors.

```{footbibliography}
```
