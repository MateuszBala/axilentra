# Hellinger distance

## Overview

Two lists of probabilities describe the same cells, for example the shares of small, medium, and
large cups that a café sells in two years. How much do the lists differ? The Hellinger distance
answers with one number between 0 and 1. It is 0 for equal lists, and 1 if no cell has a positive
probability in both.

The idea is to compare the *square roots* of the probabilities. A change from 1% to 3% then counts
more than a change from 41% to 43%. This is useful, because for a rare event it is a much bigger
change. At the same time, cells with the probability 0 are no problem, while some other measures
become infinite there.

The method compares distributions whose cells are known. You need only the idea of a probability. To
compare two samples without cells, see the [Kolmogorov–Smirnov
distance](../statistics/kolmogorov_smirnov_distance.md) and the [energy
distance](../statistics/energy_distance.md).

In Axilentra, the method identifier is `probability.hellinger_distance` and the source catalog
entry is [C0258](../../IMPLEMENTATION_PROGRESS.md#c0258).

## Axilentra usage

```python
from axilentra.probability import hellinger_distance

distance = hellinger_distance([0.36, 0.64], [0.64, 0.36])
assert round(distance, 12) == 0.2
```

The full signature is `hellinger_distance(p, q, *, backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0 and is part of every installation.

**Counts must be divided by their sum first.** The function requires that each list has the sum 1,
with a tolerance of $10^{-6}$. It never divides by the sum itself, because a wrong sum is usually a
sign of wrong data:

```python
import numpy as np

counts = np.array([18, 32])
shares = counts / counts.sum()
assert round(hellinger_distance(shares, [0.64, 0.36]), 12) == 0.2
```

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `p` | $p_1, \dots, p_k$ | Probabilities of the cells in the first distribution | At least one number, none negative, with the sum 1; no unit | Required |
| `q` | $q_1, \dots, q_k$ | Probabilities of the same cells, in the same order, in the second distribution | As `p`, with the same length | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $H(p, q)$ | Hellinger distance | `float` from 0 to 1, no unit | Not applicable |

## Mathematical formulation

For $k$ cells, the distance is

$$
H(p, q) = \sqrt{ \frac{1}{2} \sum_{i=1}^{k} \left( \sqrt{p_i} - \sqrt{q_i} \right)^2 } .
$$ (hellinger-definition)

In words: take the square root of every probability, subtract, square, add up, halve, and take the
root. An equal form uses the *Bhattacharyya coefficient* $B$, which measures how much the
distributions overlap:

$$
B(p, q) = \sum_{i=1}^{k} \sqrt{p_i q_i} , \qquad H^2 = 1 - B .
$$ (hellinger-overlap)

The negative logarithm of the coefficient is the [Bhattacharyya distance](bhattacharyya_distance.md). On that
page, the letter $B$ stands for the distance.

To see that both forms agree, multiply out the square:
$\frac{1}{2} \sum (p_i + q_i - 2\sqrt{p_i q_i}) = \frac{1}{2}(1 + 1 - 2B)$.

This form with the factor $1/2$ and the range from 0 to 1 is given by Kitsos and Nisiotis, equations
(14) and (15) {footcite:p}`kitsos-2022`.

**Another version is $\sqrt{2}$ times larger.** Gibbs and Su omit the factor $1/2$. Their distance
$d_H = \sqrt{2}\, H$ lies between 0 and $\sqrt{2}$. They also point out that some authors use the
name for the square $d_H^2$ {footcite:p}`gibbs-2002`. Check the definition before you compare numbers
from two programs.

## Theory and mathematical reasoning

### A distance between two points

Write the roots as coordinates: the list $p$ becomes the point
$(\sqrt{p_1}, \dots, \sqrt{p_k}) / \sqrt{2}$. By {eq}`hellinger-definition`, $H$ is the ordinary
distance of two such points. It therefore has the three properties of a distance:

- it is 0 only for equal lists;
- $H(p, q) = H(q, p)$;
- a detour is never shorter: $H(p, r) \le H(p, q) + H(q, r)$.

The square $H^2$ does not have the third property.

### Relation to the moved share

The [total variation distance](total_variation_distance.md) $V = \frac{1}{2} \sum |p_i - q_i|$ is the share of the probability
that must move to other cells to turn $p$ into $q$. It is easier to explain than $H$, and each one
limits the other:

$$
H^2 \le V \le H \sqrt{2 - H^2} .
$$ (hellinger-bounds)

*Left side.* Each term satisfies
$|p_i - q_i| = |\sqrt{p_i} - \sqrt{q_i}|\,(\sqrt{p_i} + \sqrt{q_i}) \ge (\sqrt{p_i} - \sqrt{q_i})^2$.
Add up and halve.

*Right side.* The same product, with the Cauchy–Schwarz inequality for sums, gives

$$
V \le \frac{1}{2} \sqrt{\sum (\sqrt{p_i} - \sqrt{q_i})^2}\, \sqrt{\sum (\sqrt{p_i} + \sqrt{q_i})^2}
= \frac{1}{2} \sqrt{2 H^2}\, \sqrt{2 + 2B} = H \sqrt{2 - H^2} .
$$

For example, $H = 0.1$ means that between 1% and 14% of the probability has moved. Gibbs and Su give
a slightly weaker form in the equation (8) {footcite:p}`gibbs-2002`.

### Joining cells hides differences

If two cells are joined, the distance can only stay equal or become smaller. The reason is that the
overlap can only grow:
$\sqrt{p_1 q_1} + \sqrt{p_2 q_2} \le \sqrt{(p_1 + p_2)(q_1 + q_2)}$, which is again the
Cauchy–Schwarz inequality.

So the result depends on the width of the cells. For the normal distributions with the means 0 and 1
and the standard deviations 1 and 2, the distance without any cells is 0.386. Cells of the width 1
with the limits $\dots, -1, 0, 1, \dots$ give 0.375. Cells of the width 4 with the limits
$\dots, -4, 0, 4, \dots$ give only 0.225. The position of the cells matters, too: with the limits
$\dots, -2, 2, 6, \dots$, the same width gives 0.326.

The exact value comes from the formula for two normal distributions with the means $\mu_1, \mu_2$
and the standard deviations $\sigma_1, \sigma_2$, equation (20) of Kitsos and Nisiotis
{footcite:p}`kitsos-2022`:

$$
H^2 = 1 - \sqrt{\frac{2 \sigma_1 \sigma_2}{\sigma_1^2 + \sigma_2^2}}\;
\exp\!\left( -\frac{(\mu_1 - \mu_2)^2}{4 (\sigma_1^2 + \sigma_2^2)} \right) .
$$ (hellinger-normal)

### Two samples never agree exactly

Take two samples of the sizes $n$ and $m$ from the *same* distribution, and count the values in $k$
cells. The shares differ by chance, so the distance is above 0. How large is it usually?

For small differences, $\sqrt{\hat{p}_i} - \sqrt{\hat{q}_i} \approx (\hat{p}_i - \hat{q}_i) / (2
\sqrt{p_i})$, where the hat marks a share in a sample. The mean of $(\hat{p}_i - \hat{q}_i)^2$ is $p_i
(1 - p_i) (1/n + 1/m)$. Insert this in {eq}`hellinger-definition`, and use $\sum (1 - p_i) = k - 1$:

$$
\text{mean of } H^2 \approx \frac{k - 1}{8} \left( \frac{1}{n} + \frac{1}{m} \right) .
$$ (hellinger-chance)

The square root of this number is the *level by chance*. For 20 cells and two samples of 1000 values,
it is 0.069. In a simulation, the mean of $H^2$ was 0.00476, and the formula gives 0.00475. The
formula needs several values in each cell. With only 5 values per cell, it gives 0.048, and the
simulation 0.054.

A distance near this level says nothing about a real difference. The advanced example shows that
this level depends strongly on the sizes of the samples.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $k$ cells | $O(k)$ |
| Auxiliary memory | $O(k)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes, all cells at once |

- **Calculation:** the function computes $\sqrt{p_i} - \sqrt{q_i}$ as
  $(p_i - q_i) / (\sqrt{p_i} + \sqrt{q_i})$. The simple way over $1 - B$ loses its digits for similar
  lists. For $(0.3, 0.7)$ and a list that differs from it by $10^{-8}$, the distance is
  $7.7 \cdot 10^{-9}$. The way over $1 - B$ is wrong by 93%, and the function is correct to all digits.
- **Tolerance of the sum:** if one sum is $1 + \delta$, the result changes by at most about
  $0.35\, \delta$, which is less than $10^{-6}$. If both sums are wrong in opposite directions, by
  twice as much.
- **Rounded numbers:** data in `float32`, or shares that were written with six decimals, can miss the
  tolerance although they are meant to have the sum 1. Convert them to `float64` and divide them by
  their sum.
- **Tables:** the order of the cells does not matter, so flatten a two-dimensional table of
  probabilities with `numpy.ravel`. The function does not accept a table, because it could also mean
  several distributions.
- **Negative numbers, missing values, and infinities:** they raise `ValueError`.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Passing counts.* The function raises `ValueError`. Divide by the sum.
- *Passing densities.* The height of a density is not a probability. Multiply it by the width of the
  cell, and then divide by the sum.
- *Reading every distance above 0 as a change.* Compare it with {eq}`hellinger-chance` first.
- *Different cells.* Both samples must be counted with the same limits.
- *Expecting that near cells count less.* The method does not know which cells are neighbors.
  From $(1, 0, 0)$, the lists $(0, 1, 0)$ and $(0, 0, 1)$ both have the distance 1.

## When, where, and why to use the method

Use the Hellinger distance when:

- the data are shares of categories, or a histogram with fixed cells;
- some cells can be empty;
- you want a number with a fixed range, for example to compare many pairs of distributions;
- you watch incoming data and want to notice a change of their distribution.

Avoid it, or take care, when:

- the cells have an order and the size of a shift matters, for example for amounts of money. Use the
  [Cramér distance](../statistics/cramer_distance.md) or the [energy
  distance](../statistics/energy_distance.md);
- you have samples and no natural cells. The [Kolmogorov–Smirnov
  distance](../statistics/kolmogorov_smirnov_distance.md) does not need them;
- the samples are small. Most of the distance is then chance.

## Illustrations of the theory

```{figure} assets/hellinger_distance_definition.svg
:alt: Two plots. Left, the distance between two normal distributions against the difference of their means. It starts at 0, is 0.34 for one standard deviation and 0.82 for three, and approaches 1. Right, the moved share against the Hellinger distance for 1500 random pairs of distributions. All points lie between a lower curve, the square of the distance, and an upper curve.

Left: distance of two normal distributions with the standard deviation 1. Right: random pairs of
distributions with 2 to 5 cells, and both limits from the theory.
```

On the left, the distance grows almost in proportion to a small shift and then levels off near 1. It
can therefore not tell a large shift from a very large one. On the right, all pairs lie between the
limits {eq}`hellinger-bounds`. The width of the band shows that $H$ and the moved share are related,
but one does not determine the other.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py).

## Worked practical example

### Problem statement

Last year, a café sold 4 of 9 cups in the size small, 4 of 9 in medium, and 1 of 9 in large. This
year, the branch in the north sells 1, 4, and 4 of 9. The branch in the south sells only small cups.
Which branch has moved further from last year? The data are constructed for this example.

### Mathematical setup

The sizes are the $k = 3$ cells. The list $p$ is last year, and each branch gives a list $q$:

$$
p = \left( \tfrac{4}{9}, \tfrac{4}{9}, \tfrac{1}{9} \right) , \qquad
q_{\text{north}} = \left( \tfrac{1}{9}, \tfrac{4}{9}, \tfrac{4}{9} \right) , \qquad
q_{\text{south}} = (1, 0, 0) .
$$

All three have the sum 1.

### Step-by-step mathematical solution

*Roots.* They are $\left( \frac{2}{3}, \frac{2}{3}, \frac{1}{3} \right)$ for last year,
$\left( \frac{1}{3}, \frac{2}{3}, \frac{2}{3} \right)$ for the north, and $(1, 0, 0)$ for the south.

*North.* Subtract the roots, square, and add up:

$$
H^2 = \frac{1}{2} \left( \frac{1}{9} + 0 + \frac{1}{9} \right) = \frac{1}{9} , \qquad H = \frac{1}{3} .
$$

*South.* In the same way,

$$
H^2 = \frac{1}{2} \left( \frac{1}{9} + \frac{4}{9} + \frac{1}{9} \right) = \frac{1}{3} , \qquad
H = \sqrt{\frac{1}{3}} \approx 0.5774 .
$$

*Check with the overlap.* By {eq}`hellinger-overlap`, the north has
$B = \frac{2}{9} + \frac{4}{9} + \frac{2}{9} = \frac{8}{9}$, so $H^2 = \frac{1}{9}$. The south has
$B = \frac{2}{3}$, so $H^2 = \frac{1}{3}$.

The south has moved further. The empty cells are no obstacle.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import hellinger_distance

last_year = np.array([4, 4, 1]) / 9
north = np.array([1, 4, 4]) / 9
south = np.array([9, 0, 0]) / 9
distances = [hellinger_distance(last_year, now) for now in (north, south)]
print("north and south:", np.round(distances, 4).tolist())

# Compare with the solution above, written with exact numbers.
np.testing.assert_allclose(distances, [1 / 3, np.sqrt(1 / 3)], rtol=1e-15)
```

### Results and example visualizations

The program prints:

```text
north and south: [0.3333, 0.5774]
```

The numbers agree with the solution above.

```{figure} assets/hellinger_distance_example.svg
:alt: Two bar charts. Left, the shares of the sizes small, medium, and large. Last year has 44%, 44%, and 11%, the north 11%, 44%, and 44%, and the south 100% small. Right, the contribution of each size to the squared distance: for the north, small and large each add 0.056; for the south, small adds 0.056, medium 0.222, and large 0.056.

Left: the data. Right: what each size adds to the squared distance.
```

**How to read the figure.** On the left, compare the three bars of each size. On the right, the bars
of a branch add up to $H^2$. In the north, medium cups add nothing, because their share did not
change. In the south, most of the distance comes from the medium cups that are no longer sold.

## Advanced example: did the parcels change, or is it chance?

### Problem statement

A courier planned its vans from the weights of 5000 parcels. Two new weeks have arrived. The holiday
week has only 200 parcels, a normal week has 5000. *Have the weights changed in one of them, so that
the plan must be checked?*

The simple example compared exact shares. Here, the shares come from samples and contain chance. The
trap is to look only at the distances, because the week with the larger distance is not the one that
changed.

The data are simulated, so the answer is known: in the holiday week nothing changed, and in the
normal week every parcel is 80 g heavier. The weights have a normal distribution with the mean 2 kg
and the standard deviation 0.5 kg.

### Mathematical setup

Weights have no natural cells. Choose ten, with limits such that each contains a tenth of the first
5000 parcels. No cell of the first sample is then empty. Use the same limits for the new weeks.

For each week, calculate two things:

1. The level by chance from {eq}`hellinger-chance`, with $k = 10$.
2. How often chance alone gives a distance as large as the one found. Assume that both weeks have the
   same shares, estimate them from all parcels together, and draw both histograms many times.

### Step-by-step mathematical solution

*A small instance.* Take two cells with the shares $(0.5, 0.5)$ and $(0.4, 0.6)$:

$$
H^2 = 1 - \sqrt{0.5 \cdot 0.4} - \sqrt{0.5 \cdot 0.6} = 1 - 0.44721 - 0.54772 = 0.00507 , \qquad H = 0.0712 .
$$

*Level by chance.* With $n = 5000$ parcels in the plan,

$$
\begin{aligned}
\text{holiday week, } m = 200: &\quad \sqrt{\tfrac{9}{8} \left( \tfrac{1}{5000} + \tfrac{1}{200} \right)} = 0.076 , \\
\text{normal week, } m = 5000: &\quad \sqrt{\tfrac{9}{8} \left( \tfrac{1}{5000} + \tfrac{1}{5000} \right)} = 0.021 .
\end{aligned}
$$

*Expected change.* A shift of 80 g is $0.16$ standard deviations. By {eq}`hellinger-normal`, it gives
$H = \sqrt{1 - e^{-0.16^2 / 8}} = 0.057$ without cells. This is below the level by chance of the
holiday week, but far above that of the normal week. With 200 parcels, such a shift would usually not
be noticed: in 1500 simulated weeks, chance could be excluded at the limit of 5% in only 26% of them.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import hellinger_distance

# The small instance: compare with the calculation by hand.
small = hellinger_distance([0.5, 0.5], [0.4, 0.6])
print(f"small instance: {small:.4f}")

generator = np.random.default_rng(4)
reference = generator.normal(2.0, 0.5, 5000)  # weights in kilograms
weeks = {
    "holiday week": generator.normal(2.0, 0.5, 200),  # nothing changed
    "normal week": generator.normal(2.08, 0.5, 5000),  # every parcel is 80 g heavier
}

# Ten cells, each with a tenth of the reference parcels. The outer cells have no limit.
limits = np.quantile(reference, np.arange(1, 10) / 10)


def count(weights):
    """Count the parcels in each cell."""
    return np.bincount(np.searchsorted(limits, weights), minlength=10)


def distance(first, second):
    """Divide the counts by their sums and compare them."""
    return hellinger_distance(first / first.sum(), second / second.sum())


old = count(reference)
results = {}
print("week           parcels  distance  level by chance  as large by chance")
for name, weights in weeks.items():
    new = count(weights)
    found = distance(old, new)
    level = np.sqrt(9 / 8 * (1 / old.sum() + 1 / new.sum()))
    # Draw both histograms from the same shares, to see what chance alone does.
    shares = (old + new) / (old + new).sum()
    chance = [
        distance(generator.multinomial(old.sum(), shares), generator.multinomial(new.sum(), shares))
        for _ in range(2000)
    ]
    results[name] = new, found, chance
    print(
        f"{name:13}  {new.sum():7}  {found:8.3f}  {level:15.3f}  "
        f"{np.mean(np.array(chance) >= found):18.1%}"
    )
```

### Results and example visualizations

The program prints:

```text
small instance: 0.0712
week           parcels  distance  level by chance  as large by chance
holiday week       200     0.063            0.076               74.1%
normal week       5000     0.056            0.021                0.0%
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/hellinger_distance_data.svg
:alt: Two bar charts with the shares of the ten weight cells. The plan has 10% in each cell. The holiday week varies irregularly around 10%, between about 7% and 14%. The normal week rises, not quite evenly, from about 8% in the lightest cell to 13% in the heaviest one.

Shares of the parcels in ten cells, from light to heavy. The dashed line is the plan.
```

**How to read the figure.** Each bar is the share of the parcels in a cell. In the holiday week, the
bars jump up and down without a pattern, as expected for few parcels. In the normal week, they
rise from left to right: there are fewer light and more heavy parcels.

#### The distances and the level by chance

```{figure} assets/hellinger_distance_advanced.svg
:alt: Two histograms of the distances that chance alone gives. For the holiday week, nearly all lie between 0.03 and 0.12, and the distance found, 0.063, is among them. For the normal week, they lie between 0.01 and 0.04, and the distance found, 0.056, is far to the right of all of them.

Distances of 2000 simulated pairs of histograms without any change, and the distance found.
```

**How to read the figure.** The bars show which distances occur if nothing has changed. The vertical
line is the distance found. A line inside the bars means that chance can explain it.

**What this means for the courier.**

- The holiday week has the larger distance, and still no sign of a change. Chance alone gives at
  least this distance in about three of four cases.
- The normal week has a smaller distance, but chance practically never gives it. The weights have
  changed, and the plan must be checked.
- The distance does not say *what* changed. For this, look at the shares: the parcels became heavier.
- "No sign of a change" is not "no change". The holiday week is too small to show a shift of 80 g
  reliably.

**Before you use this with your own data:**

- Use the same cells for all samples, and fix them before you look at the new data.
- Compare each distance with its own level by chance. One fixed limit for samples of different sizes
  gives false alarms for the small ones.
- If you check every week, some weeks will look unusual by chance. With a limit of 5%, this happens
  in about one of 20 weeks without a change.
- Decide separately whether a change matters. In very large samples, even tiny shifts are above the
  level by chance.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Combining several models](../../tutorials/tutorial-17-combining-models.md): how much the
  prediction of the best curve differs from that of all curves, in the advanced notebook.

## References and Further Reading

Gibbs and Su define the version without the factor $1/2$ in section 2 (pages 4 and 5 of the
manuscript), with the rule for independent quantities, and compare it with other distances. Kitsos and
Nisiotis give the version used here and the formula for normal distributions. Note that their Theorem
1 (page 71) is printed without the square root; the formula shortly before it is correct. The
inequalities and the level by chance are derived on this page.

```{footbibliography}
```
