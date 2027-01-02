# Bhattacharyya distance

## Overview

Two lists of probabilities describe the same cells, for example the shares of good and faulty parts of
two machines. How little do the lists overlap? The Bhattacharyya distance is 0 for equal lists and
grows without a limit. It is infinite if no cell has a positive probability in both.

Its main advantage is that it *adds up*. If one observation has the distance $B$, then $n$ independent
observations have the distance $nB$. This gives a quick and safe plan for the question: how many
observations do I need to recognize from which of two *known* distributions they come?

It has one important disadvantage. In spite of its name, it is **not a metric**: the direct way from
one distribution to another can be longer than a way through a third one. Use the [Hellinger
distance](hellinger_distance.md), which is based on the same sum, if you need a metric.

You need the idea of a probability and of the natural logarithm. In Axilentra, the method identifier is
`probability.bhattacharyya_distance` and the source catalog entry is
[E0375](../../IMPLEMENTATION_PROGRESS.md#e0375).

## Axilentra usage

```python
import math

from axilentra.probability import bhattacharyya_distance

distance = bhattacharyya_distance([0.36, 0.64], [0.64, 0.36])
assert math.isclose(distance, math.log(25 / 24), rel_tol=1e-14)
assert bhattacharyya_distance([1, 0], [0, 1]) == math.inf
```

The full signature is `bhattacharyya_distance(p, q, *, backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.6.0 and is part of every installation.

**Counts must be divided by their sum first.** The function requires that each list has the sum 1,
with a tolerance of $10^{-6}$. A larger difference raises `ValueError`, because a wrong sum is usually a
sign of wrong data.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `p` | $p_1, \dots, p_k$ | Probabilities of the cells in the first distribution | At least one number, none negative, with the sum 1; no unit | Required |
| `q` | $q_1, \dots, q_k$ | Probabilities of the same cells, in the same order, in the second distribution | As `p`, with the same length | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $B(p, q)$ | Bhattacharyya distance, with the natural logarithm | `float` from 0 to infinity, no unit | Not applicable |

## Mathematical formulation

The *Bhattacharyya coefficient* $C$ measures how much the distributions overlap:

$$
C(p, q) = \sum_{i=1}^{k} \sqrt{p_i q_i} .
$$ (bhattacharyya-coefficient)

It is 1 for equal lists and 0 for lists without a common cell. The distance is its negative natural
logarithm:

$$
B(p, q) = -\ln C(p, q) .
$$ (bhattacharyya-definition)

In words: multiply the two probabilities of each cell, take the root, add up, and take the logarithm
without its minus sign. This is the definition of Kailath, equations (7) and (8), and (58)
for cells {footcite:p}`kailath-1967`. Cha lists it as equation (33), but the text there wrongly gives a range
from 0 to 1 {footcite:p}`cha-2007`.

**Take care with names.** The page of the [Hellinger distance](hellinger_distance.md) writes $B$ for the
coefficient. Here, $B$ is the distance and $C$ the coefficient. Before you compare numbers with another
program, check which of the two it returns: for equal lists, the distance is 0 and the coefficient is 1.

## Theory and mathematical reasoning

### Relation to the Hellinger distance

The Hellinger distance $H$ satisfies $H^2 = 1 - C$. Therefore

$$
B = -\ln(1 - H^2) , \qquad H = \sqrt{1 - e^{-B}} .
$$ (bhattacharyya-hellinger)

Both distances put pairs of distributions in the same order. For close distributions, $B \approx H^2$.
For distant ones, $H$ approaches 1, while $B$ continues to grow.

### Why it is not a metric

Write the roots $\sqrt{p_1}, \dots, \sqrt{p_k}$ as the coordinates of a point. The squares have the sum
1, so the point lies on a sphere with the radius 1. The coefficient {eq}`bhattacharyya-coefficient` is
the cosine of the angle $\theta$ between two such points.

Go from $p$ to $q$ through the middle of the arc. Each half has the angle $\theta / 2$. By the formula
for the double angle, and because $\cos^2(\theta/2) < 1$,

$$
\cos\theta = 2 \cos^2(\theta/2) - 1 < \cos^2(\theta/2) ,
\qquad \text{so} \qquad -\ln \cos\theta > -2 \ln \cos(\theta/2) .
$$ (bhattacharyya-detour)

The left side is the direct distance, and the right side the way through the middle. For two different
lists, this detour is *always* shorter. For small angles, $B \approx \theta^2 / 2$: half the angle gives a quarter of the
distance, and two quarters are only one half. Kailath names three normal distributions as another
example on page 53.

### Independent observations add up

Two independent features have the probabilities $p_i r_j$ and $q_i s_j$. Their coefficient is a product:

$$
\sum_{i, j} \sqrt{p_i r_j q_i s_j} = \sum_i \sqrt{p_i q_i} \, \sum_j \sqrt{r_j s_j} .
$$

The logarithm turns the product into a sum. For $n$ independent observations of the same kind,

$$
B_n = n B .
$$ (bhattacharyya-sum)

### How many observations are enough?

A fair coin selects one of the distributions, and you see $n$ independent values from it. Both
distributions are known. If you must estimate them from samples, you need more observations. The best rule
is wrong with the probability $(1 - V)/2$, where $V$ is the [total variation
distance](total_variation_distance.md) of the $n$ values together. The limits
$H^2 \le V \le H\sqrt{2 - H^2}$ and $H^2 = 1 - C^n$ give

$$
\frac{1}{2} \left( 1 - \sqrt{1 - C^{2n}} \right) \le \text{probability of an error} \le \frac{1}{2} C^n
= \frac{1}{2} e^{-nB} .
$$ (bhattacharyya-error)

Kailath gives these limits in the equation (49). To keep the error at or below $\varepsilon$, it is
therefore enough to take

$$
n \ge \frac{\ln \left( 1 / (2 \varepsilon) \right)}{B} .
$$ (bhattacharyya-plan)

This plan is safe, but it usually asks for more than necessary. Apart from rounding up to at least one observation, it is exact if every cell either has the same
probability in both lists or is empty in one of them. The advanced example shows a typical difference.

### Joining cells hides differences

If two cells are joined, $C$ can only grow, because
$\sqrt{p_1 q_1} + \sqrt{p_2 q_2} \le \sqrt{(p_1 + p_2)(q_1 + q_2)}$. The distance can only stay equal or
become smaller. Compare only results for the same cells.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $k$ cells | $O(k)$ |
| Auxiliary memory | $O(k)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes, all cells at once |

- **Calculation:** the function computes $\ln(1 + H^2 / C)$, with the differences of the roots in
  $H^2$. This equals {eq}`bhattacharyya-definition`, because $H^2 + C = 1$. The simple way over
  $-\ln C$ loses its digits for close lists and can even give a negative number.
- **Tolerance of the sum:** the formula divides the overlap by the mean of both sums. If all numbers of a list
  are too large or too small by the same factor, within the tolerance, the result changes by less than
  $10^{-12}$. Equal lists give exactly 0. An error in a single cell can change the result more, above all in a
  cell that should be empty.
- **Infinite result:** the result is infinite only if no cell has a positive probability in both lists.
  There is no warning. The largest finite result is about 744.
- **Negative numbers, missing values, and infinities in the input:** they raise `ValueError`.
- **Tables:** flatten a two-dimensional table of probabilities with `numpy.ravel`.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Passing the cells in a different order.* The function compares the first number with the first, the
  second with the second, and so on. It cannot notice a wrong order, and it ignores the labels of a pandas
  `Series`. The method `value_counts` sorts by frequency. For two `Series`,
  `old, new = old.align(new, fill_value=0)` brings both into the same order, also if a category is missing in
  one of them.
- *Using different cells for `p` and `q`.* Join cells until both lists have the same limits. The function can
  only compare the number of cells. It cannot notice different limits.
- *Using it where a metric is necessary,* for example in a search that skips candidates with the rule
  that a detour is never shorter.
- *Averaging distances.* One infinite distance makes the mean infinite. Use the Hellinger distance.
- *Reading the limit {eq}`bhattacharyya-error` as the exact error.* It is only an upper limit.
- *Multiplying by $n$ for dependent observations.* The sum {eq}`bhattacharyya-sum` needs independence.

## When, where, and why to use the method

Use the Bhattacharyya distance when:

- you plan how many independent observations tell two known distributions apart;
- you combine several independent features, and want to see how much each one contributes;
- you select features or signals that separate two classes well.

Avoid it, or take care, when:

- you need a metric, or a number with a fixed range. Use the [Hellinger
  distance](hellinger_distance.md);
- you must explain the number to others. The [total variation distance](total_variation_distance.md) is
  a share of the probability;
- many cells are empty by chance in small samples.

## Illustrations of the theory

```{figure} assets/bhattacharyya_distance_definition.svg
:alt: Two plots. Left, an arc of a circle with three points for the lists (0.36, 0.64), (0.5, 0.5), and (0.64, 0.36). Lines from the center show the angle of 16.3 degrees between the outer points and its half. Right, the Bhattacharyya and the squared Hellinger distance against the angle from 0 to 90 degrees. Both start at 0 and agree for small angles. The squared Hellinger distance ends at 1, and the Bhattacharyya distance grows without a limit.

Left: three lists of two probabilities as points on a circle, with the roots as coordinates. Right:
both distances against the angle between two points.
```

On the left, the middle list lies exactly halfway between the others. On the right, the curve of $B$
bends upward everywhere. Half the angle therefore gives less than half of the distance, and this is why
a detour is shorter.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/probability_distances.py).

## Worked practical example

### Problem statement

In a shop, 36% of the customers paid by phone in the first year, 50% in the second, and 64% in the
third. A report adds up the distances of the two steps and claims that the sum cannot be smaller than
the distance between the first and the third year. *Is this true for the Bhattacharyya distance?* The
data are constructed for this example.

### Mathematical setup

There are $k = 2$ cells: by phone and in another way. The lists are

$$
p = (0.36, 0.64) , \qquad s = (0.5, 0.5) , \qquad q = (0.64, 0.36) .
$$

Compare $B(p, q)$ with $B(p, s) + B(s, q)$, and do the same with the Hellinger distance.

### Step-by-step mathematical solution

*Roots.* They are $(0.6, 0.8)$ for $p$, $(1, 1)/\sqrt{2}$ for $s$, and $(0.8, 0.6)$ for $q$.

*Direct way.* $C(p, q) = 0.6 \cdot 0.8 + 0.8 \cdot 0.6 = 0.96$, so
$B(p, q) = -\ln 0.96 = \ln \frac{25}{24} \approx 0.0408$.

*Two steps.* $C(p, s) = (0.6 + 0.8) / \sqrt{2} = 1.4 / \sqrt{2} \approx 0.98995$, and $C(s, q)$ is the
same. Each step has the distance $-\ln(1.4 / \sqrt{2}) = \frac{1}{2} \ln \frac{50}{49}$. Both together
have $\ln \frac{50}{49} \approx 0.0202$.

*Hellinger distance.* With $H = \sqrt{1 - C}$, the direct way is $\sqrt{0.04} = 0.2$, and both steps
together are $2 \sqrt{1 - 0.98995} \approx 0.2005$.

The claim is wrong for the Bhattacharyya distance: the two steps add up to only half of the direct way.
It is true for the Hellinger distance, which is a metric.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import bhattacharyya_distance, hellinger_distance

years = np.array([[0.36, 0.64], [0.50, 0.50], [0.64, 0.36]])
ways = {}
for name, distance in (
    ("Bhattacharyya", bhattacharyya_distance),
    ("Hellinger", hellinger_distance),
):
    direct = distance(years[0], years[2])
    steps = distance(years[0], years[1]) + distance(years[1], years[2])
    ways[name] = direct, steps
    print(f"{name:13}  direct {direct:.4f}  two steps {steps:.4f}")

# Compare with the solution above, written with exact numbers.
np.testing.assert_allclose(ways["Bhattacharyya"], np.log([25 / 24, 50 / 49]), rtol=1e-13)
np.testing.assert_allclose(
    ways["Hellinger"], [0.2, 2 * np.sqrt(1 - 1.4 / np.sqrt(2))], rtol=1e-13
)
```

### Results and example visualizations

The program prints:

```text
Bhattacharyya  direct 0.0408  two steps 0.0202
Hellinger      direct 0.2000  two steps 0.2005
```

The numbers agree with the solution above.

```{figure} assets/bhattacharyya_distance_example.svg
:alt: Three bar charts. Left, the shares of customers who pay by phone, 36%, 50%, and 64% in three years. Middle, the Bhattacharyya distance: 0.041 for the direct way and 0.020 for two steps. Right, the Hellinger distance: 0.200 for the direct way and 0.2005 for two steps.

Left: the data. Middle and right: the direct way from the first to the third year, and the sum of both
steps.
```

**How to read the figure.** Compare the two bars in each plot of distances. For the Bhattacharyya
distance, the two steps are half as long as the direct way. For the Hellinger distance, they are a
little longer.

## Advanced example: how many parts must we inspect?

### Problem statement

A box of parts has lost its label. It comes from one of two machines, each equally likely. Of the parts
from the first machine, 80% fit without an adjustment, and from the second only 50%. *How many parts
must we inspect, so that we name the wrong machine in at most 5% of the cases?*

The simple example compared three known lists. Here, we make a decision from many observations. The trap
is to read the answer of the Bhattacharyya distance as the smallest possible number.

### Mathematical setup

One part has $k = 2$ cells, with $p = (0.8, 0.2)$ and $q = (0.5, 0.5)$. The results of the parts are
independent, and the box is so large that taking parts does not change the shares.

Calculate the number of parts in two ways:

1. **The plan** {eq}`bhattacharyya-plan` with $\varepsilon = 0.05$. It needs only $B$.
2. **The exact error.** Only the *number* of fitting parts matters: all orders with the same number have
   the same ratio of their two probabilities, so joining them loses nothing. This number has a binomial
   distribution. The error is $(1 - V)/2$ with the total variation distance $V$ of both binomial
   distributions.

### Step-by-step mathematical solution

*One part.* The coefficient is

$$
C = \sqrt{0.8 \cdot 0.5} + \sqrt{0.2 \cdot 0.5} = 0.63246 + 0.31623 = 0.94868 , \qquad
B = -\ln 0.94868 = 0.05268 .
$$

*Plan.* $\ln(1 / 0.1) / B = 2.30259 / 0.05268 = 43.7$, so 44 parts are enough.

*Exact error for one part.* $V = \frac{1}{2}(0.3 + 0.3) = 0.3$, and the error is $0.7 / 2 = 0.35$. The
limits {eq}`bhattacharyya-error` are $\frac{1}{2}(1 - \sqrt{1 - 0.9}) = 0.342$ and $0.474$.

For more parts, the program repeats this with the binomial distributions, and looks for the first
number of parts with an error of at most 5%.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.probability import bhattacharyya_distance, total_variation_distance


def fitting_parts(count, share):
    """Return the probabilities of 0, 1, ..., count fitting parts."""
    return np.array(
        [math.comb(count, k) * share**k * (1 - share) ** (count - k) for k in range(count + 1)]
    )


one_part = bhattacharyya_distance([0.8, 0.2], [0.5, 0.5])
plan = math.ceil(math.log(1 / (2 * 0.05)) / one_part)
print(f"distance of one part: {one_part:.5f}, plan: {plan} parts")

counts = np.arange(1, 51)
exact = np.array(
    [(1 - total_variation_distance(fitting_parts(n, 0.8), fitting_parts(n, 0.5))) / 2 for n in counts]
)
upper = np.exp(-counts * one_part) / 2
lower = (1 - np.sqrt(1 - 4 * upper**2)) / 2
enough = int(counts[exact <= 0.05][0])
print(f"exact: {enough} parts")

print("parts  lower limit  exact error  upper limit")
for n in (1, 10, enough, plan):
    print(f"{n:5}  {lower[n - 1]:11.3f}  {exact[n - 1]:11.3f}  {upper[n - 1]:11.3f}")

# The distances of independent parts add up, and the exact error lies between the limits.
together = bhattacharyya_distance(fitting_parts(plan, 0.8), fitting_parts(plan, 0.5))
np.testing.assert_allclose(together, plan * one_part, rtol=1e-12)
assert (lower <= exact).all() and (exact <= upper).all()
```

### Results and example visualizations

The program prints:

```text
distance of one part: 0.05268, plan: 44 parts
exact: 26 parts
parts  lower limit  exact error  upper limit
    1        0.342        0.350        0.474
   10        0.096        0.146        0.295
   26        0.016        0.049        0.127
   44        0.002        0.016        0.049
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/probability_distances.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/bhattacharyya_distance_data.svg
:alt: Two bar charts with the probabilities of the number of fitting parts for both machines. With 5 parts, the bars of the machines overlap widely. With 26 parts, the second machine has its peak at 13 and the first at 21, and they share only a small region around 17.

Number of fitting parts for each machine, for 5 and for 26 inspected parts.
```

**How to read the figure.** Each bar is the probability of a number of fitting parts. Where bars of both
colors are high, the machines are easily confused. With more parts, the two groups move apart.

#### The error and its limits

```{figure} assets/bhattacharyya_distance_advanced.svg
:alt: Three falling curves against the number of inspected parts, on a logarithmic scale. The exact error lies between the lower and the upper limit. It reaches the line at 5% at 26 parts, and the upper limit reaches it at 44 parts.

Exact probability of naming the wrong machine, and both limits. The dashed line marks 5%.
```

**How to read the figure.** The plan follows the upper curve, which crosses 5% at 44 parts. The exact
error crosses it earlier, at 26 parts.

**What this means for the factory.**

- Inspecting 44 parts is safe, and this number needs only one short calculation.
- If each inspection is expensive, calculate the exact error. Then 26 parts are enough.
- With 44 parts, the error is not 5% but below 2%.

**Before you use this with your own data:**

- Check that the observations are independent. Parts that were made one after the other often share the
  same fault, and then $nB$ promises too much.
- The shares 80% and 50% are assumed to be known. If they come from small samples, the real error can be
  larger.
- The error applies to two machines that are equally likely.
- A distance of zero means that no number of observations is enough.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Comparing changes of shares](../../tutorials/tutorial-22-changes-of-shares.md): a shop that sells a new
  product, and the number of patients needed to tell two known distributions apart.

## References and Further Reading

Kailath defines the distance and the coefficient, names the example against the metric on page 53, gives the
angle just before equation (41), and the limits of the error in equation (49). Equation (58) is
the version for cells. Equation (50) is printed without a factor 2, so it is not used here. Kitsos and Nisiotis give the relation to the Hellinger distance on page 72
{footcite:p}`kitsos-2022`.

```{footbibliography}
```
