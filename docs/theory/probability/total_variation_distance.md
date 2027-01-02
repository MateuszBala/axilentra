# Total variation distance

## Overview

Two lists of probabilities describe the same cells, for example the shares of customers who pay with
cash, by card, and by phone in two years. How much do the lists differ? The total variation distance
answers with a share: the smallest part of the probability that must move to other cells to turn one
list into the other. It is 0 for equal lists, and 1 if no cell has a positive probability in both.

This meaning makes it the easiest distance to explain. A distance of 0.15 between two years says that
at least 15 of 100 customers pay in another way, if the customers are the same.

There is a second meaning. Someone tosses a fair coin to choose one of two distributions, and
draws one value from it. You must guess from which. The distance tells how good the best guess can be. At 0 you can
only toss a coin yourself, and at 1 you are always right.

The method compares distributions whose cells are known. You need only the idea of a probability. Some
texts call it the *variational distance*. To compare two samples without cells, see the
[Kolmogorov–Smirnov distance](../statistics/kolmogorov_smirnov_distance.md).

In Axilentra, the method identifier is `probability.total_variation_distance` and the source catalog
entry is [E0374](../../IMPLEMENTATION_PROGRESS.md#e0374).

## Axilentra usage

```python
from axilentra.probability import total_variation_distance

distance = total_variation_distance([0.5, 0.3, 0.2], [0.4, 0.25, 0.35])
assert round(distance, 12) == 0.15
```

The full signature is `total_variation_distance(p, q, *, backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.6.0 and is part of every installation.

**Counts must be divided by their sum first.** The function requires that each list has the sum 1,
with a tolerance of $10^{-6}$. It never divides by the sum itself, because a wrong sum is usually a
sign of wrong data.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `p` | $p_1, \dots, p_k$ | Probabilities of the cells in the first distribution | At least one number, none negative, with the sum 1; no unit | Required |
| `q` | $q_1, \dots, q_k$ | Probabilities of the same cells, in the same order, in the second distribution | As `p`, with the same length | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $V(p, q)$ | Total variation distance | `float` from 0 to 1, no unit | Not applicable |

## Mathematical formulation

For $k$ cells, the distance is

$$
V(p, q) = \frac{1}{2} \sum_{i=1}^{k} |p_i - q_i| .
$$ (variation-definition)

In words: take the difference in every cell without its sign, add up, and halve. An equal form
compares sets of cells. Write $P(A)$ and $Q(A)$ for the probabilities that the two distributions give
to a set $A$ of cells. Then

$$
V(p, q) = \max_A |P(A) - Q(A)| .
$$ (variation-sets)

So no question of the form "does the value lie in these cells?" has answers whose probabilities differ
by more than $V$. Gibbs and Su give both forms in section 2 {footcite:p}`gibbs-2002`.

**Another version is two times larger.** Some sources omit the factor $1/2$; their distance lies
between 0 and 2. It is the [Minkowski distance](minkowski_distance.md) with the power 1. Kitsos and
Nisiotis use this version in the equation (7) {footcite:p}`kitsos-2022`, and Gibbs and Su point out
the difference. Check the definition before you compare numbers from two programs.

## Theory and mathematical reasoning

### Why both forms are equal

Let $A$ be the cells with $p_i > q_i$. In these cells, $p$ has a surplus. Both lists have the sum 1, so
the surplus inside $A$ is as large as the deficit outside. Each is half of $\sum |p_i - q_i|$, which
is $V$. Another set loses a part of the surplus or includes a deficit, so its difference is not
larger.

The same argument shows the meaning of the moved share. The surplus has to leave the cells of $A$, and
moving exactly this share into the cells with a deficit is enough. The rest is common to both lists:

$$
V = 1 - \sum_{i=1}^{k} \min(p_i, q_i) .
$$ (variation-overlap)

### The best guess

A fair coin selects one of the distributions. You see one value drawn from it, in the cell $i$. The
best rule names the distribution that gives this cell the larger probability. It is wrong with the
probability $\frac{1}{2} \min(p_i, q_i)$ for the cell $i$. Add up, and use {eq}`variation-overlap`:

$$
\text{smallest probability of an error} = \frac{1 - V}{2} .
$$ (variation-guess)

This follows from the equations (44) and (47) of Kailath {footcite:p}`kailath-1967`, if both distributions
are equally probable.

### It is a metric

The sum of absolute differences is an ordinary distance between two lists of numbers. Therefore, $V$
is 0 only for equal lists, $V(p, q) = V(q, p)$, and a detour is never shorter:
$V(p, r) \le V(p, q) + V(q, r)$.

The [Hellinger distance](hellinger_distance.md) $H$ of the same lists limits it:
$H^2 \le V \le H \sqrt{2 - H^2}$. The derivation is on the page of that method. The Hellinger distance
reacts more strongly to changes of rare cells: a change from 1% to 3% gives the same $V$ as a change
from 41% to 43%, but a larger $H$.

### Joining cells hides differences

If two cells are joined, the distance can only stay equal or become smaller, because
$|(p_1 + p_2) - (q_1 + q_2)| \le |p_1 - q_1| + |p_2 - q_2|$. A surplus in one cell and a deficit in the
other cancel.

So the result depends on the cells. For the normal distributions with the means 0 and 1 and the
standard deviations 1 and 2, the distance without any cells is 0.390. Cells of the width 1 with the
limits $\dots, -1, 0, 1, \dots$ give 0.385. Cells of the width 4 with the limits
$\dots, -4, 0, 4, \dots$ give only 0.198, and with the limits $\dots, -2, 2, 6, \dots$ 0.330. Compare
only results for the same cells.

### Two samples never agree exactly

Take two independent samples of the sizes $n$ and $m$ from the *same* distribution, and count the values
in $k$ cells. The shares differ by chance, so the distance is above 0. How large is it usually?

In large samples, the difference of the two shares of the cell $i$ has nearly a normal distribution
with the mean 0 and the variance $p_i (1 - p_i)(1/n + 1/m)$. The mean of the absolute value of such a
number is its standard deviation times $\sqrt{2 / \pi}$. Insert this in {eq}`variation-definition`:

$$
\text{mean of } V \approx \sqrt{\frac{1}{2 \pi} \left( \frac{1}{n} + \frac{1}{m} \right)}
\sum_{i=1}^{k} \sqrt{p_i (1 - p_i)} .
$$ (variation-chance)

For $k$ cells with equal probabilities, the last sum is $\sqrt{k - 1}$. This number is the *level by
chance*. For 20 equal cells and two samples of 100 values, it is 0.25: a quarter of the probability
seems to move although nothing has changed.

The level is a mean, not a limit. Without any difference, almost half of all pairs of samples can lie above
it. How far above it a distance must be depends on the number of cells. In simulations with equal cells,
chance exceeded 2.5 times the level in 5% of the cases for 2 cells, 1.3 times for 20 cells, and only 1.04
times for 1000 cells. For a limit that chance exceeds in only
5% of the cases, use a simulation as in the [tutorial](../../tutorials/tutorial-22-changes-of-shares.md).

The formula needs independent samples. It does not apply if the same people answer twice, as in the simple
example below.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $k$ cells | $O(k)$ |
| Auxiliary memory | $O(k)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes, all cells at once |

- **Calculation:** all terms of the sum are positive or 0, so no digits are lost.
- **Tolerance of the sum:** an error of the sums within the tolerance changes the result by at most
  $10^{-6}$. The function replaces a result above 1 with 1. It does not correct a result that is too
  small, so lists without a common cell can give 0.999999.
- **Rounded numbers:** data in `float32`, or shares that were written with few decimals, can miss the
  tolerance. Convert them to `float64` and divide them by their sum.
- **Tables:** the order of the cells does not matter, so flatten a two-dimensional table of
  probabilities with `numpy.ravel`.
- **Negative numbers, missing values, and infinities:** they raise `ValueError`.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Passing the cells in a different order.* The function compares the first number with the first, the
  second with the second, and so on. It cannot notice a wrong order, and it ignores the labels of a pandas
  `Series`. The method `value_counts` sorts by frequency. For two `Series`,
  `old, new = old.align(new, fill_value=0)` brings both into the same order, also if a category is missing in
  one of them.
- *Using different cells for `p` and `q`.* Join cells until both lists have the same limits. The function can
  only compare the number of cells. It cannot notice different limits.
- *Comparing with a source that omits the factor $1/2$.* Its numbers are two times larger.
- *Reading every distance above 0 as a change.* Distances near the level by chance
  {eq}`variation-chance` say nothing. How much larger a distance must be depends on the number of cells.
- *Comparing several features one by one.* They can agree separately and differ together. The advanced
  example shows this.
- *Expecting that near cells count less.* The method does not know which cells are neighbors.

## When, where, and why to use the method

Use the total variation distance when:

- you must explain the result, because it is a share of the probability;
- you want to know how well a single value can tell two distributions apart;
- you need a limit for the error of every probability when one distribution replaces another.

Avoid it, or take care, when:

- changes of rare cells matter most. Use the [Hellinger distance](hellinger_distance.md);
- you plan how many observations tell two known distributions apart. The [Bhattacharyya
  distance](bhattacharyya_distance.md) simply adds up over observations;
- the cells have an order and the size of a shift matters. Use the [Cramér
  distance](../statistics/cramer_distance.md) or the [energy distance](../statistics/energy_distance.md);
- the samples are small or the cells are many. Most of the distance is then chance.

## Illustrations of the theory

```{figure} assets/total_variation_distance_definition.svg
:alt: Two plots. Left, two normal curves with the means 0 and 1. The area under both is shaded and is 0.617 of the whole area of one curve. Right, the mean distance of two samples without any real difference, against the size of the samples, for 5, 20, and 100 equal cells. All three curves fall with the size. More cells give a larger distance. Simulated points lie near the curves of the formula, except for 100 cells and small samples, where they lie below.

Left: the shaded common part of two distributions is $1 - V$. Right: the level by chance for two
samples of equal size. The lines show the formula, and the points the mean of 400 simulated pairs.
```

On the left, the common part is 0.617, so $V = 0.383$. This is the exact value for two normal
distributions whose means differ by one standard deviation. On the right, the level by chance falls
slowly: four times more data only halve it. The formula needs several values in each cell. With 100
cells and 50 values, it is too large.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/probability_distances.py).

## Worked practical example

### Problem statement

A café asked the same 100 customers in two years how they pay. In the first year, 50 used cash, 30 a
card, and 20 a phone. In the second year, the numbers are 40, 25, and 35. How many customers changed
their way of paying, at least? The data are constructed for this example.

### Mathematical setup

The ways of paying are the $k = 3$ cells. Divide the counts by 100:

$$
p = (0.50, 0.30, 0.20) , \qquad q = (0.40, 0.25, 0.35) .
$$

The moved share is the total variation distance, so it answers the question directly.

### Step-by-step mathematical solution

*Differences.* $p - q = (0.10, 0.05, -0.15)$. Their sum is 0, as it must be.

*Distance.* By {eq}`variation-definition`,

$$
V = \frac{1}{2} (0.10 + 0.05 + 0.15) = 0.15 .
$$

*Check with the common part.* By {eq}`variation-overlap`,
$V = 1 - (0.40 + 0.25 + 0.20) = 1 - 0.85 = 0.15$.

*Check with a set of cells.* Cash and card together have the probability 0.80 in the first year and
0.65 in the second. The difference is 0.15, the largest of all sets.

At least 15 of the 100 customers changed: 10 from cash and 5 from card, all to the phone. More may have
changed, because changes in opposite directions cancel.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import total_variation_distance

first_year = np.array([50, 30, 20]) / 100
second_year = np.array([40, 25, 35]) / 100
distance = total_variation_distance(first_year, second_year)
print(f"moved share: {distance:.2f}")

# Compare with the solution above, and with the common part.
np.testing.assert_allclose(distance, 3 / 20, rtol=1e-14)
np.testing.assert_allclose(1 - np.minimum(first_year, second_year).sum(), distance, rtol=1e-14)
```

### Results and example visualizations

The program prints:

```text
moved share: 0.15
```

The number agrees with the solution above.

```{figure} assets/total_variation_distance_example.svg
:alt: Two bar charts. Left, the shares of cash, card, and phone. The first year has 50%, 30%, and 20%, the second year 40%, 25%, and 35%. Right, the change of each share: cash minus 0.10, card minus 0.05, and phone plus 0.15.

Left: the data. Right: the change in each cell. The bars above 0 add up to the distance, and so do the
bars below 0.
```

**How to read the figure.** On the left, compare the two bars of each way of paying. On the right, the
single bar above 0 is the share that arrived at the phone, 0.15. The two bars below 0 show where it came
from.

## Advanced example: which machine made this part?

### Problem statement

Two machines make the same part, in equal numbers. Two sensors judge each part: is its edge smooth or
rough, and is its color light or dark? A report compares the machines sensor by sensor, finds no
difference, and proposes to remove the sensors. *Can the sensors tell which machine made a part?*

The simple example had one feature and exact shares. Here, there are two features and samples with
chance. The trap is to judge each feature on its own.

The data are simulated, so the answer is known. The first machine makes smooth parts light and rough
parts dark in most cases. In the second machine, both features are independent.

### Mathematical setup

Count 2000 parts of each machine in a table with the edge in the rows and the color in the columns. The
true tables are

$$
P = \begin{pmatrix} 0.4 & 0.1 \\ 0.1 & 0.4 \end{pmatrix} , \qquad
Q = \begin{pmatrix} 0.25 & 0.25 \\ 0.25 & 0.25 \end{pmatrix} .
$$

Calculate three distances from the samples: for the edge (the sums of the rows), for the color (the
sums of the columns), and for both together, with the four cells of the table. Compare each one with its
level by chance {eq}`variation-chance`. Then apply the best rule to 100 000 new parts and count its
errors.

### Step-by-step mathematical solution

*One feature.* All row sums and column sums of $P$ and $Q$ are 0.5. The true distance is 0 for the edge
and 0 for the color. Each sensor alone is as good as tossing a coin.

*Both features.* Every cell differs by 0.15, so

$$
V = \frac{1}{2} (0.15 + 0.15 + 0.15 + 0.15) = 0.30 .
$$

By {eq}`variation-guess`, the best rule is wrong for $(1 - 0.30)/2 = 35\%$ of the parts, instead of 50%.
The rule names the first machine for smooth light parts and rough dark parts.

*Level by chance.* With $1/n + 1/m = 1/1000$, it is $\sqrt{1 / (2000 \pi)} = 0.0126$ for two equal cells,
and $\sqrt{3}$ times as much, 0.0219, for four.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import total_variation_distance

first_machine = np.array([[0.4, 0.1], [0.1, 0.4]])  # rows: smooth, rough; columns: light, dark
second_machine = np.full((2, 2), 0.25)

generator = np.random.default_rng(0)
first = generator.multinomial(2000, first_machine.ravel()).reshape(2, 2)
second = generator.multinomial(2000, second_machine.ravel()).reshape(2, 2)


def compare(one, other):
    """Return the distance and its level by chance for two lists of counts."""
    p, q = one / one.sum(), other / other.sum()
    shares = (one + other) / (one + other).sum()
    spread = np.sqrt(shares * (1 - shares)).sum()
    level = np.sqrt((1 / one.sum() + 1 / other.sum()) / (2 * np.pi)) * spread
    return total_variation_distance(p, q), level


print("feature  distance  level by chance")
for name, one, other in (
    ("edge", first.sum(axis=1), second.sum(axis=1)),
    ("color", first.sum(axis=0), second.sum(axis=0)),
    ("both", first.ravel(), second.ravel()),
):
    print("{:7}  {:8.3f}  {:15.3f}".format(name, *compare(one, other)))

# The best rule names the machine with the larger share in the cell of the part.
names_first = first > second
new_first = generator.multinomial(50_000, first_machine.ravel()).reshape(2, 2)
new_second = generator.multinomial(50_000, second_machine.ravel()).reshape(2, 2)
errors = new_first[~names_first].sum() + new_second[names_first].sum()
print(f"errors for new parts: {errors / 100_000:.1%}")

# The true distance agrees with the calculation by hand.
exact = total_variation_distance(first_machine.ravel(), second_machine.ravel())
np.testing.assert_allclose(exact, 0.3, rtol=1e-14)
```

### Results and example visualizations

The program prints:

```text
feature  distance  level by chance
edge        0.014            0.013
color       0.011            0.013
both        0.308            0.021
errors for new parts: 34.8%
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/probability_distances.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/total_variation_distance_data.svg
:alt: Two tables with colored cells. In the first machine, smooth light parts and rough dark parts each have about 40%, and the two other cells about 10%. In the second machine, all four cells have about 25%.

Shares of 2000 parts of each machine.
```

**How to read the figure.** Darker cells contain more parts. Add up a row or a column: in both machines,
every sum is near 50%. Only the cells themselves differ.

#### The distances and the level by chance

```{figure} assets/total_variation_distance_advanced.svg
:alt: A bar chart with the distance and the level by chance for the edge, the color, and both together. For the edge and the color, both bars are near 0.01. For both features together, the distance is 0.31 and the level by chance 0.02.

The distance of each feature, next to the distance that chance alone usually gives.
```

**How to read the figure.** For a single feature, the distance is as small as chance makes it. For both
features together, it is far above this level.

**What this means for the factory.**

- The report compared the sensors one by one and missed the difference. It lies in the *relation*
  between the edge and the color.
- Keep both sensors, because each one is useless without the other.
- The sensors help, but they do not identify a machine reliably. About one of three guesses is still
  wrong, and no other rule for these two features can do better.

**Before you use this with your own data:**

- Compare the features together, with one cell for each combination. Equal single shares do not show
  that two distributions are equal.
- The number of combinations grows fast, and the level by chance grows with it. Ten features with two
  values already give 1024 cells.
- On average, a distance from samples is too large, above all if the true distance is small. Judge a rule
  with new data, as in this example.
- The error {eq}`variation-guess` assumes that both machines make equally many parts.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Comparing changes of shares](../../tutorials/tutorial-22-changes-of-shares.md): which part of the sales
  moved to other products, and how large the distance is by chance alone.

## References and Further Reading

Gibbs and Su define the distance in section 2 (page 7 of the manuscript) and compare it with other
distances. Cha lists it as half of the sum of absolute differences, equations (5) and (13)
{footcite:p}`cha-2007`. Kitsos and Nisiotis use the version without the factor $1/2$. Kailath relates it
to the probability of an error. The effect of joined cells and the level by chance are derived on this
page.

```{footbibliography}
```
