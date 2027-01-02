# Minkowski distance

## Overview

Two lists of probabilities describe the same cells, for example the shares of waiting times from 0 to 1
minute, from 1 to 5 minutes, and so on, in two months. How much do the lists differ? The Minkowski
distance takes the difference in every cell, raises it to a power $r$, adds up, and takes the root. It is
0 for equal lists.

The power decides what counts. With the power 1, all differences add up. With the power 2, large
differences get more weight. With an infinite power, only the largest difference remains.

The method can also use the widths of the cells. It then compares *densities*: the probability for each
minute, kilogram, or other unit. This matters, because a wide cell collects more probability than a
narrow one. For every power except 1, the widths can change the result.

Other names are *Lr distance* and *Lp distance*. The powers 1, 2, and infinity are also known as the city
block, Euclidean, and Chebyshev distance. You need the idea of a probability and of a power with its root.

In Axilentra, the method identifier is `probability.minkowski_distance` and the source catalog entry is
[E0376](../../IMPLEMENTATION_PROGRESS.md#e0376).

## Axilentra usage

```python
import math

from axilentra.probability import minkowski_distance

p, q = [0.5, 0.5], [0.25, 0.75]
assert minkowski_distance(p, q, 1) == 0.5
assert minkowski_distance(p, q, math.inf) == 0.25
assert round(minkowski_distance(p, q, 2, widths=[1, 4]), 6) == 0.279508
```

The full signature is `minkowski_distance(p, q, power, *, widths=None, backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.6.0 and is part of every installation.

**Always give probabilities, also with `widths`.** The function requires that each list has the sum 1,
with a tolerance of $10^{-6}$, and divides by the widths itself. Divide counts by their sum first. If you
have densities, multiply them by the widths of the cells.

**Use `numpy.diff` for the widths.** If `limits` contains the limits of the cells in increasing order, the
widths are `numpy.diff(limits)`. They need one number for each cell, also if all cells are equally wide.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `p` | $p_1, \dots, p_k$ | Probabilities of the cells in the first distribution | At least one number, none negative, with the sum 1; no unit | Required |
| `q` | $q_1, \dots, q_k$ | Probabilities of the same cells, in the same order, in the second distribution | As `p`, with the same length | Required |
| `power` | $r$ | How strongly large differences count | Number from 1 to infinity, including `math.inf` | Required |
| `widths` | $w_1, \dots, w_k$ | Width of each cell, in the order of `p` | Positive finite numbers, with the length of `p`, in any unit | `None`: compare the probabilities, as if all widths were 1 |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $L_r(p, q)$ | Minkowski distance | `float`, at least 0. Without `widths`, no unit. With widths in the unit $u$, the unit is $u^{1/r - 1}$ | Not applicable |

## Mathematical formulation

**Without widths,** the distance of two lists with $k$ cells is

$$
L_r(p, q) = \left( \sum_{i=1}^{k} |p_i - q_i|^r \right)^{1/r} , \qquad
L_\infty(p, q) = \max_i |p_i - q_i| .
$$ (minkowski-shares)

In words: take the differences without their signs, raise them to the power $r$, add up, and take the
root. For an infinite power, take the largest difference. Cha gives both forms in the equations (3) and
(4) {footcite:p}`cha-2007`.

**With widths,** the function compares the heights of the densities. A cell with the probability $p_i$ and
the width $w_i$ has the height $p_i / w_i$:

$$
L_r(p, q) = \left( \sum_{i=1}^{k} w_i \left| \frac{p_i}{w_i} - \frac{q_i}{w_i} \right|^r \right)^{1/r} ,
\qquad
L_\infty(p, q) = \max_i \left| \frac{p_i}{w_i} - \frac{q_i}{w_i} \right| .
$$ (minkowski-densities)

This is the distance of two densities $f$ and $g$ that are constant inside each cell. In general, for a
way $\mu$ to measure sizes, such as length,

$$
L_r(f, g) = \left( \int |f - g|^r \, d\mu \right)^{1/r} .
$$ (minkowski-integral)

Nielsen gives this definition in the equation (3) for finite powers from 1 {footcite:p}`nielsen-2019`. He
assumes that the whole space has the size 1. The formula also works for other sizes, such as the lengths
of the cells. Equation {eq}`minkowski-densities` is derived here by inserting the heights of the cells.

## Theory and mathematical reasoning

### How to choose the power

Two shops sell six products. In the last year, both had the shares
$(0.30, 0.30, 0.20, 0.15, 0.05, 0)$. In the first shop, one large part moved: 0.10 went from the second
product to the first. In the second shop, there were several smaller moves: four shares changed by 0.06
each. Equation {eq}`minkowski-shares` gives $0.10 \cdot 2^{1/r}$ for the first shop and
$0.06 \cdot 4^{1/r}$ for the second:

| Power | First shop | Second shop | Question that it answers |
| --- | --- | --- | --- |
| 1 | 0.200 | **0.240** | How much changed in total? |
| 2 | **0.141** | 0.120 | How much changed, if large changes count more? |
| infinity | **0.100** | 0.060 | How large is the largest change of one cell? |

So the power can decide which shop changed more. Choose it from your question, before you see the results.

Without widths, a higher power never gives a larger result. The result is at most $2^{1/r}$, because
$|p_i - q_i|^r \le \max(p_i, q_i)^r \le p_i + q_i$, and all $p_i + q_i$ add up to 2.

### The power 1 is the total variation distance

For $r = 1$, the widths in {eq}`minkowski-densities` cancel, and

$$
L_1(p, q) = \sum_{i=1}^{k} |p_i - q_i| = 2 V(p, q) ,
$$ (minkowski-variation)

where $V$ is the [total variation distance](total_variation_distance.md). Nielsen gives this relation in
the equation (4).

### Why the power must be at least 1

For a fixed power from 1 and fixed widths, $L_r$ is a metric: it is 0 only for equal lists, both directions
have the same distance, and a detour is never shorter. The last property is Minkowski's inequality, which
gave the distance its name. Nielsen states it as Theorem 1 for finite powers and a space of the size 1. If
all widths are multiplied by a constant, $L_r$ is only multiplied by another constant, so the size does not
matter. For the infinite power, the property follows from $|a + b| \le |a| + |b|$ in each cell.

Below 1, a detour can be shorter. Take $r = 1/2$ and the lists

$$
p = \left( \tfrac{1}{2}, 0, \tfrac{1}{2}, 0 \right) , \qquad
s = \left( 0, \tfrac{1}{2}, \tfrac{1}{2}, 0 \right) , \qquad
q = \left( 0, \tfrac{1}{2}, 0, \tfrac{1}{2} \right) .
$$

The direct way from $p$ to $q$ has four differences of $\frac{1}{2}$ and gives
$(4 \sqrt{1/2})^2 = 8$. Each step over $s$ has two such differences and gives $(2 \sqrt{1/2})^2 = 2$, so the
detour has only the length 4. The function therefore raises `ValueError` for a power below 1.

### The result depends on the cells

**Splitting.** Split every cell into $c$ equal parts, each with the same share of the probability. Nothing
about the distributions has changed. Without widths, each difference $d$ becomes $c$ differences of $d/c$:

$$
\left( c \cdot \left( \frac{|d|}{c} \right)^r \right)^{1/r} = c^{1/r - 1} \, |d| .
$$ (minkowski-splitting)

For $r = 2$ and $c = 100$, the distance is 10 times smaller. With widths, it stays the same. So without
widths, compare only results for the same cells.

**Units.** Multiply all widths by $c$, for example by 60 to go from hours to minutes. The result is also
multiplied by $c^{1/r - 1}$. For $r = 2$, minutes give $1/\sqrt{60} \approx 0.13$ times the result of hours.
Always state the unit of the widths.

**Joining.** With widths, joining neighboring cells never makes the distance larger. The reason is that the
height of the joined cell is a mean of the two heights, and the power $r$ of a mean is at most the mean of
the powers. Without widths, both is possible. For $r = 2$, joining the first two of the differences
$(0.25, 0.25, -0.5)$ raises the distance from 0.61 to 0.71, while joining $(0.25, -0.25)$ gives 0.

**The power 1 depends on the cells, too.** The widths have no influence then, but joined cells still hide
differences. For the normal distributions with the means 0 and 1 and the standard deviations 1 and 2, cells
of the width 1 with the limits $\dots, -1, 0, 1, \dots$ give $L_1 = 0.771$. Cells of the width 4 with the
limits $\dots, -4, 0, 4, \dots$ give only 0.395.

**Fine cells approach the integral.** With widths, the result approaches {eq}`minkowski-integral` if the
cells become narrow and the probabilities are exact. Without widths, it approaches 0 for every $r > 1$.

This holds if both distributions have densities. Suppose that a single value, such as a waiting
time of exactly 0, has different probabilities in the two distributions. Then the result without widths does
not approach 0, and for every $r > 1$ the result with widths grows without a limit. The integral itself can also be infinite, if a density has no upper limit.

### Samples add chance

The shares $\hat{p}_i$ and $\hat{q}_i$ from two independent samples of the sizes $n$ and $m$ differ from the
true probabilities. For $r = 2$, the effect has a simple formula. The mean of the square of a random number
is the square of its mean plus its variance. Here, the difference $\hat{p}_i - \hat{q}_i$ has the mean
$p_i - q_i$ and the variance $p_i (1 - p_i)/n + q_i (1 - q_i)/m$. Divide by the width and add up:

$$
\text{mean of } L_2(\hat{p}, \hat{q})^2 = L_2(p, q)^2 +
\sum_{i=1}^{k} \frac{1}{w_i} \left( \frac{p_i (1 - p_i)}{n} + \frac{q_i (1 - q_i)}{m} \right) .
$$ (minkowski-chance)

The last sum is the *part of chance*. It also exists if both distributions are equal. Narrow cells have
small $w_i$, so this part grows without a limit. The advanced example shows the consequence.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $k$ cells | $O(k)$ |
| Auxiliary memory | $O(k)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes, all cells at once |

- **Calculation:** the function divides all terms by the largest one before it raises them to the power.
  High powers therefore work. For the lists $(0.5, 0.5)$ and $(0.25, 0.75)$ with the power 600, the simple
  calculation gives 0, because $0.25^{600}$ is too small for a `float`. The correct result is 0.2503.
- **Tolerance of the sum:** the function does not correct an error of the sums. Without widths, such an
  error within the tolerance changes the result by at most $2 \cdot 10^{-6}$. The power 1 can therefore give
  2.000002 instead of 2. Divide the lists by their sums in `float64` to avoid this.
- **Extreme widths:** the result raises `OverflowError` if it is too large for a `float`. This needs a width
  near $10^{-308}$.
- **Wrong widths:** zero, negative, missing, and infinite widths raise `ValueError`. Time differences such as
  `timedelta64` raise `TypeError`. Convert them to numbers, for example to minutes.
- **Tables:** flatten a two-dimensional table of probabilities with `numpy.ravel`, and the widths in the same
  way. The width of a cell is then its area.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Passing the cells in a different order.* The function compares the first number with the first, the
  second with the second, and so on. It cannot notice a wrong order, and it ignores the labels of a pandas
  `Series`. The method `value_counts` sorts by frequency. For two `Series`,
  `old, new = old.align(new, fill_value=0)` brings both into the same order, also if a category is missing in
  one of them.
- *Using different cells for `p` and `q`.* The widths do not correct this. Join cells until both lists have the
  same limits. The function can only compare the number of cells.
- *Comparing results for different cells without `widths`.* More cells give a smaller distance, even if
  nothing else has changed, see {eq}`minkowski-splitting`.
- *Passing densities as `p` and `q`.* The function divides by the widths itself. Densities usually do not
  have the sum 1, and then raise `ValueError`.
- *Passing the limits of the cells as `widths`.* All limits together are one more than the cells, so the
  function refuses them. But it cannot notice a list with only the upper limits. Add the lowest limit and use
  `numpy.diff`: `numpy.diff([0, 1, 5])` gives `[1, 4]`.
- *Comparing a result in minutes with one in hours.*
- *Giving a width to a cell without an end,* such as "more than 60 minutes". Its density is not defined.
  Choose a finite limit, or leave out `widths`.
- *Comparing with another program without checking the power 1.* Some sources halve it, see
  {eq}`minkowski-variation`.

## When, where, and why to use the method

Use the Minkowski distance when:

- you compare histograms or densities of a quantity, and large differences of the height count more;
- you need the largest change of a single cell, with the power infinity;
- you need a metric and want to choose how strongly large differences count.

Use `widths` if the cells are ranges of a quantity, such as time or weight. Leave them out for categories,
such as products, which have no width.

Avoid it, or take care, when:

- you need a number between 0 and 1 that does not depend on a unit. Use the [total variation
  distance](total_variation_distance.md) or the [Hellinger distance](hellinger_distance.md);
- changes of rare cells matter most. The Hellinger distance reacts more strongly to them;
- the size of a shift matters. The method does not know which cells are neighbors. Use the [Cramér
  distance](../statistics/cramer_distance.md) or the [energy
  distance](../statistics/energy_distance.md);
- the data are small samples in many narrow cells. Most of the distance is then chance.

## Illustrations of the theory

```{figure} assets/minkowski_distance_definition.svg
:alt: Two plots. Left, the distance against the power from 1 to 10 for two shops. Both curves fall. The shop with several smaller moves starts higher, at 0.24, the curves cross near the power 1.4, and the shop with one large move stays above, at 0.107 against 0.069 for the power 10. Right, the distance relative to the original cells if each cell is split into up to 100 parts, on logarithmic scales. With widths, and for the power 1, it stays at 1. Without widths, it falls to 0.1 for the power 2 and to 0.01 for an infinite power.

Left: two shops with the same shares in the last year, for different powers. Right: the effect of
splitting each cell into equal parts. The line for the power 1 lies under the line with widths.
```

On the left, the curves cross: for a low power, the shop with many small moves has changed more, and for a
high power the shop with one large move. On the right, the distributions are always the same. Only the cells
change, and without widths, this alone can make the distance 100 times smaller.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/probability_distances.py).

## Worked practical example

### Problem statement

Two post offices sort their items into light and heavy ones. The letter office uses the cells from 0 to 0.5 kg
and from 0.5 to 1 kg. The parcel office uses the cells from 0 to 1 kg and from 1 to 5 kg. In both offices,
50% of the items were light in May and 25% in June. *Did both offices change by the same amount?* The data
are constructed for this example.

### Mathematical setup

There are $k = 2$ cells, and the lists are the same in both offices:

$$
p = \left( \tfrac{1}{2}, \tfrac{1}{2} \right) , \qquad q = \left( \tfrac{1}{4}, \tfrac{3}{4} \right) .
$$

Only the widths differ: $w = (0.5, 0.5)$ kg for letters and $w = (1, 4)$ kg for parcels. Calculate $L_1$, $L_2$,
and $L_\infty$ without widths, and then with the widths of each office.

### Step-by-step mathematical solution

*Without widths.* Both differences are $\frac{1}{4}$. By {eq}`minkowski-shares`,

$$
L_1 = \frac{1}{4} + \frac{1}{4} = \frac{1}{2} , \qquad
L_2 = \sqrt{\frac{1}{16} + \frac{1}{16}} = \sqrt{\frac{1}{8}} \approx 0.3536 , \qquad
L_\infty = \frac{1}{4} .
$$

*Letters.* The heights are $(1, 1)$ in May and $\left( \frac{1}{2}, \frac{3}{2} \right)$ in June, each for 1 kg.
Both differences are $\frac{1}{2}$. By {eq}`minkowski-densities`,

$$
L_2 = \sqrt{\frac{1}{2} \cdot \frac{1}{4} + \frac{1}{2} \cdot \frac{1}{4}} = \frac{1}{2} , \qquad
L_\infty = \frac{1}{2} .
$$

*Parcels.* The heights are $\left( \frac{1}{2}, \frac{1}{8} \right)$ in May and
$\left( \frac{1}{4}, \frac{3}{16} \right)$ in June. The differences are $\frac{1}{4}$ and $\frac{1}{16}$:

$$
L_2 = \sqrt{1 \cdot \frac{1}{16} + 4 \cdot \frac{1}{256}} = \sqrt{\frac{5}{64}} \approx 0.2795 , \qquad
L_\infty = \frac{1}{4} .
$$

*The power 1.* In both offices, the widths cancel and $L_1 = \frac{1}{2}$.

The same share of the items moved in both offices, one quarter, which is half of $L_1$. But the density changed
more for the letters, because there the change is concentrated in a narrow range of weights.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.probability import minkowski_distance

may, june = np.array([0.50, 0.50]), np.array([0.25, 0.75])
limits = {"letters": np.array([0, 0.5, 1]), "parcels": np.array([0, 1, 5])}  # kilograms

results = {"no widths": [minkowski_distance(may, june, r) for r in (1, 2, math.inf)]}
for office, edges in limits.items():
    widths = np.diff(edges)
    results[office] = [minkowski_distance(may, june, r, widths=widths) for r in (1, 2, math.inf)]

print("           power 1  power 2  infinite")
for name, (first, second, largest) in results.items():
    print(f"{name:9}  {first:7.4f}  {second:7.4f}  {largest:8.4f}")

# Compare with the solution above, written with exact numbers.
exact = [[1 / 2, math.sqrt(1 / 8), 1 / 4], [1 / 2, 1 / 2, 1 / 2], [1 / 2, math.sqrt(5 / 64), 1 / 4]]
np.testing.assert_allclose(list(results.values()), exact, rtol=1e-14)
```

### Results and example visualizations

The program prints:

```text
           power 1  power 2  infinite
no widths   0.5000   0.3536    0.2500
letters     0.5000   0.5000    0.5000
parcels     0.5000   0.2795    0.2500
```

The numbers agree with the solution above.

```{figure} assets/minkowski_distance_example.svg
:alt: Two histograms with the density of the weight in May and June. Left, letters from 0 to 1 kilogram in two equal cells. The density is 1 in both cells in May, and 0.5 and 1.5 in June. Right, parcels from 0 to 5 kilograms. The narrow cell up to 1 kilogram falls from 0.5 to 0.25, and the wide cell rises from 0.125 to 0.1875.

Density of the weights in both offices. The area of each step is the probability of its cell.
```

**How to read the figure.** The *area* under a step is the probability, and its height is the density. In both
offices, the same area moves from the left cell to the right one. For the parcels, it is spread over 4 kg, so
the height of the right cell changes little.

## Advanced example: does a finer histogram hide the change?

### Problem statement

A city office has new counters. It recorded 5000 service times before the change and 5000 after it. Three
departments compare the same records with the power 2, but with different cells. Cells of 1 minute give the
distance 0.268, cells of 0.1 minutes give 0.098, and cells of 0.01 minutes give 0.036. *Do finer histograms show
that almost nothing has changed? And which cells should the office use?*

The simple example had fixed cells and exact shares. Here, the cells must be chosen, and the shares come from
samples. There are two traps. The first is to compare results for different cells without widths. The second is
to believe that, with widths, narrower cells are always better.

The data are simulated, so the answer is known: the times have exponential distributions with the mean 2
minutes before the change and 1 minute after it.

### Mathematical setup

For cells of the width $w$ from 0 to 40 minutes, calculate four numbers with $r = 2$:

1. the distance of the samples without widths, as the departments did;
2. the distance of the samples with widths;
3. the distance of the *true* probabilities with the same widths;
4. the root of the part of chance in {eq}`minkowski-chance`, with the shares of the samples in place of the
   unknown probabilities.

An exponential distribution with the mean $a$ gives the cell from $x$ to $x + w$ the probability
$e^{-x/a} - e^{-(x + w)/a}$.

### Step-by-step mathematical solution

*Without any cells.* The densities are $f(x) = e^{-x}$ and $g(x) = \frac{1}{2} e^{-x/2}$. By
{eq}`minkowski-integral`,

$$
L_2^2 = \int_0^\infty \left( e^{-x} - \tfrac{1}{2} e^{-x/2} \right)^2 dx
= \frac{1}{2} - \frac{2}{3} + \frac{1}{4} = \frac{1}{12} , \qquad
L_2 = \frac{1}{\sqrt{12}} \approx 0.2887 .
$$

*Cells of 1 minute.* The first cell has the probabilities $1 - e^{-1} = 0.632$ and $1 - e^{-1/2} = 0.393$, with
the difference 0.239. The next differences are $-0.006$, $-0.059$, and $-0.056$. The squares of all differences
add up to 0.0667, so $L_2 = 0.258$. The width is 1, so the result with widths is the same. It is smaller than
0.2887, because wide cells hide a part of the difference.

*Part of chance.* If the cells are narrow, all $p_i (1 - p_i)$ together are almost 1, and the same is true for
$q$. With $n = m = 5000$, the part of chance is then about $\frac{2}{5000\, w}$. For $w = 0.01$, this is 0.04,
and its root is 0.2. This is not much less than the distance itself.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import minkowski_distance

generator = np.random.default_rng(0)
before = generator.exponential(2, 5000)  # minutes
after = generator.exponential(1, 5000)


def sample_shares(times, limits):
    """Return the share of the times in each cell."""
    return np.histogram(times, limits)[0] / len(times)


def true_shares(mean, limits):
    """Return the exact probability of each cell."""
    return -np.diff(np.exp(-limits / mean))


cells = [2, 1, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01]
rows = []
print("width  no widths  with widths  true value  chance")
for width in cells:
    limits = np.linspace(0, 40, round(40 / width) + 1)
    widths = np.diff(limits)
    p, q = sample_shares(before, limits), sample_shares(after, limits)
    exact = true_shares(2, limits), true_shares(1, limits)
    rows.append(
        (
            minkowski_distance(p, q, 2),
            minkowski_distance(p, q, 2, widths=widths),
            minkowski_distance(*exact, 2, widths=widths),
            np.sqrt(((p * (1 - p) + q * (1 - q)) / 5000 / widths).sum()),
        )
    )
    print("{:5}  {:9.3f}  {:11.3f}  {:10.3f}  {:6.3f}".format(width, *rows[-1]))

# The true value approaches the integral, and the formula describes the effect of chance.
distances = np.array(rows)
np.testing.assert_allclose(distances[-1, 2], 1 / np.sqrt(12), rtol=1e-4)
predicted = np.hypot(distances[:, 2], distances[:, 3])
np.testing.assert_allclose(distances[:, 1], predicted, rtol=0.1)
```

### Results and example visualizations

The program prints:

```text
width  no widths  with widths  true value  chance
    2      0.287        0.203       0.191   0.009
    1      0.268        0.268       0.258   0.016
  0.5      0.209        0.296       0.281   0.025
  0.2      0.136        0.303       0.287   0.043
  0.1      0.098        0.310       0.288   0.062
 0.05      0.070        0.314       0.289   0.089
 0.02      0.047        0.333       0.289   0.141
 0.01      0.036        0.364       0.289   0.200
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/probability_distances.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/minkowski_distance_data.svg
:alt: Two histograms with the density of the service times up to 8 minutes, before and after the change, together with the smooth true curves. Left, cells of 0.5 minutes follow the curves closely. Right, cells of 0.05 minutes jump up and down around the curves.

Density of the service times before and after the change, in cells of 0.5 and of 0.05 minutes. The thin lines
are the true densities. The times above 8 minutes, about 1% of all, are not shown.
```

**How to read the figure.** After the change, short times are more frequent and long times are rarer. On the left,
the steps follow the true curves. On the right, the cells are ten times narrower and contain few values, so the
steps jump.

#### The distance for different cells

```{figure} assets/minkowski_distance_advanced.svg
:alt: The distance against the width of the cells from 2 down to 0.01 minutes, on a logarithmic axis. Without widths, the distance falls from about 0.29 to 0.036. The true value with widths rises from 0.19 and reaches the dashed line at 0.289. The distance of the samples with widths stays a little above it at first, and rises to 0.36 for the narrowest cells. The root of the part of chance rises from about 0.01 to 0.2.

Distance of the same records for different cells. Narrow cells are on the right. The dashed line is the exact
distance without cells.
```

**How to read the figure.** Go from left to right, to narrower cells. The curve without widths falls, although the
records are always the same. The curves with widths first approach the dashed line. Then the samples leave it,
because chance takes over. Even for wide cells, the samples lie a little above the true value. This is the
ordinary error of one pair of samples; another pair can lie below it.

**What this means for the office.**

- The falling distances of the departments say nothing about the counters. They come only from the number of
  cells. With widths, no result suggests that the change disappears.
- Very narrow cells are wrong in the other direction. With cells of 0.01 minutes, the distance is about a quarter too
  large.
- Cells from 0.1 to 0.5 minutes are a good choice here. They are narrow enough to show the shape, and the part of
  chance is small.
- The distance does not say *what* changed. The histogram does: the times became shorter.

**Before you use this with your own data:**

- Use the same cells for both samples, pass their widths, and state the unit. In hours, these distances would be
  $\sqrt{60} \approx 7.7$ times larger.
- Try two or three widths of the cells. If the result changes a lot, compare it with the part of chance.
- Do not choose the cells that give the distance you hoped for.
- Extend the cells so that they contain all values. Otherwise, the sum is not 1.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Comparing changes of shares](../../tutorials/tutorial-22-changes-of-shares.md): the choice of the power,
  and two clinics whose reports have cells of different widths.

## References and Further Reading

Nielsen defines the distance for densities in equation (3), relates the power 1 to the total variation distance in
equation (4), and states Minkowski's inequality as Theorem 1. The numbers refer to the [free
preprint](https://arxiv.org/abs/1901.03732). Cha gives the version for cells in Table 1, and the infinite power as
its limit. The version with widths, the effect of the cells, and the part of chance are derived on this page.

```{footbibliography}
```
