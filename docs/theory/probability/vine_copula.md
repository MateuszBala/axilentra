# Vine copula

## Overview

Wind, waves, and the delay of a ferry belong together: a storm makes all three large. How often does this
happen, and how large is the risk of a long delay if the wind and the waves are strong? For two
variables, there are many well-known models of such a relation. For three or more, there are few, and
they treat all pairs in the same way.

A *vine copula* solves this by building a large model from small ones. It describes some pairs of
variables directly. Then it asks what is left: how are the next two variables related, *after* the
influence of the others has been removed? It continues until every pair has its own small model. A
drawing of these steps can look like a vine, which explains the name.

The input is a table with one row for each observation and one column for each variable, the points at
which you want a result, and an order of the columns. The function selects the small models and returns
them, together with the *density* at each point. The density says how crowded a place is, compared with
variables that have nothing to do with each other. There, it is 1 everywhere. A density of 3 means: such
combinations occur three times as often as without a relation.

You need the idea of a position within a variable and of a copula. The page on the [empirical
copula](empirical_copula.md) explains both from the beginning. This page explains everything else, but
briefly. If you prefer small steps with exercises, read the guide [Vine copulas, step by
step](../guides/vine_copulas.md) first.

In Axilentra, the method identifier is `probability.vine_copula` and the source catalog entry is
[C0715](../../IMPLEMENTATION_PROGRESS.md#c0715).

## Axilentra usage

The function needs the package pyvinecopulib, which the `pyvinecopulib` extra installs:

```bash
python -m pip install "axilentra[pyvinecopulib]"
```

```python
import numpy as np

from axilentra.probability import vine_copula

generator = np.random.default_rng(1)
first = generator.normal(size=300)
second = first + generator.normal(size=300)
third = second + generator.normal(size=300)
values = np.column_stack([first, second, third])

result = vine_copula(values, [[0.1, 0.1, 0.1], [0.1, 0.9, 0.1]], order=[0, 1, 2])
print("density:", result.density.round(1))
for pair in result.pairs:
    print(pair.variables, "given", pair.given, pair.family, np.round(pair.parameters, 2))
```

```text
density: [9.4 0. ]
(0, 1) given () gaussian [0.73]
(1, 2) given () gaussian [0.78]
(0, 2) given (1,) independence []
```

In words: all three values are low together about nine times as often as in unrelated data. The
combination low, high, low hardly ever occurs. The columns 0 and 1 are related, and so are 1 and 2. The
columns 0 and 2 have no relation of their own: the column 1 explains it completely.

The full signature is `vine_copula(values, points, order, *, structure="chain", criterion="bic",
backend=None)`. See the [API reference](../../api/probability.md) for accepted types and errors. The
function is available from version 0.5.0.

**Points are positions, not values.** A position is a number from 0 to 1, as on the page of the empirical
copula. Write the positions of a point in the order of the columns of `values`, and not in the order of
`order`.

**Pass all points in one call.** Each call fits the model again.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_{ij}$ | Value of the variable $j$ in the observation $i$ | At least 10 rows and 2 columns, no `NaN`. Any units | Required |
| `points` | $u = (u_1, \dots, u_d)$ | Positions at which to compute the density | Table with $d$ columns, from 0 to 1 | Required |
| `order` | Not applicable | Order of the columns in the model | Each column number from 0 once | Required |
| `structure` | Not applicable | Which pairs are described directly | `"chain"` or `"star"` | `"chain"` |
| `criterion` | BIC, AIC | Rule that selects the family of each pair | `"bic"` or `"aic"` | `"bic"` |
| `backend` | Not applicable | Implementation that performs the calculation | `"pyvinecopulib"` | `None`: the same |
| `result.density` | $c(u)$ | Density of the copula at each point | 0 or larger, or `NaN` | Not applicable |
| `result.pairs` | $c_{ab \mid D}$ | Model of each pair: columns, given columns, family, rotation, parameters | $d(d-1)/2$ entries | Not applicable |
| `result.log_likelihood` | $\ell$ | Sum of $\ln c$ over all rows of the data; larger is a better fit | `float` or `NaN` | Not applicable |
| `result.parameter_count` | $k$ | Number of parameters of all pairs | Integer | Not applicable |

The result also repeats `structure` and `order`.

## Mathematical formulation

Let $u_1, \dots, u_d$ be the positions of the variables. In the data, they are the ranks divided by $n +
1$.

**One pair.** A pair has a copula density $c_{12}(u_1, u_2)$. It is the density of the pair, divided by
the density that independent variables would have. In addition, we need the *conditional probability*

$$
h(u, v) = P(U \le u \mid V = v) ,
$$ (vine-h)

the probability that the first position is at most $u$ if the second one is exactly $v$. It answers: is
$u$ low or high, *for this* $v$?

**Three variables.** Connect 1 with 2, and 2 with 3. Then

$$
c(u_1, u_2, u_3) = c_{12}(u_1, u_2) \; c_{23}(u_2, u_3) \;
c_{13 \mid 2}\big( h(u_1, u_2) , \, h(u_3, u_2) \big) .
$$ (vine-three)

The first two factors describe the pairs directly. In the last factor, each position is replaced by the
position that it has among the observations with the same $u_2$. This removes the influence of the
variable 2, and $c_{13 \mid 2}$ describes what still relates 1 and 3.

**More variables.** For a chain of $d$ variables in the order $1, \dots, d$, the density is

$$
c(u) = \prod_{j=1}^{d-1} \prod_{i=1}^{d-j}
c_{i,\, i+j \,\mid\, i+1, \dots, i+j-1}\big( F(u_i \mid u_{i+1}, \dots, u_{i+j-1}) , \,
F(u_{i+j} \mid u_{i+1}, \dots, u_{i+j-1}) \big) ,
$$ (vine-chain)

and for a star with the centers $1, 2, \dots$

$$
c(u) = \prod_{j=1}^{d-1} \prod_{i=1}^{d-j}
c_{j,\, j+i \,\mid\, 1, \dots, j-1}\big( F(u_j \mid u_1, \dots, u_{j-1}) , \,
F(u_{j+i} \mid u_1, \dots, u_{j-1}) \big) .
$$ (vine-star)

Here, $F(a \mid b, \dots)$ is the probability of a position up to $a$ if the positions after the bar are
known. It is calculated by using $h$ several times. The number $j$ is called the *tree*: in the first
tree, nothing is given, in the second one, one variable, and so on. These are the formulas (8), (9), and
(7) of Aas, Czado, Frigessi, and Bakken, without the densities of the single variables
{footcite:p}`aas-2009`.

**Density of the data.** The result describes positions. For the density of the values in their units,
multiply it by the densities of all single variables, for example from a [kernel density
estimation](../statistics/kernel_density.md).

## Theory and mathematical reasoning

### You can choose the structure: chain or star

A chain connects each column with the next one. A star connects one main column with all others. In the
literature, these models are called *D-vine* and *C-vine*. You choose with `structure="chain"`, the
default, or `structure="star"`.

```{figure} assets/vine_copula_structure.svg
:alt: Six small drawings, each with four numbered circles for the columns 0 to 3. Upper row, chain: in the first tree, lines connect 0 with 1, 1 with 2, and 2 with 3. In the second tree, arcs connect 0 with 2, given 1, and 1 with 3, given 2. In the third tree, one arc connects 0 with 3, given 1 and 2. Lower row, star: the column 0 is in the middle. In the first tree, lines connect it with 1, 2, and 3. In the second tree, lines connect 1 with 2 and 1 with 3, given 0. In the third tree, one line connects 2 with 3, given 0 and 1.

The pairs of both structures for the order 0, 1, 2, 3. The label names the columns whose influence
has been removed.
```

Both describe every pair once. They differ in which pairs come first, and in what is removed from the
others. The argument `order` therefore has two meanings:

| | Chain | Star |
| --- | --- | --- |
| Meaning of `order` | Neighbors | Centers, one after the other |
| Pairs of tree 1 | (0, 1), (1, 2), (2, 3) | (0, 1), (0, 2), (0, 3) |
| Pairs of tree 2 | (0, 2) given 1; (1, 3) given 2 | (1, 2) given 0; (1, 3) given 0 |
| Pairs of tree 3 | (0, 3) given 1, 2 | (2, 3) given 0, 1 |
| Same model | Reversed order | Last two columns exchanged |

*An example.* We simulate two tables with four columns and 400 rows. They differ in one thing only:

- *River:* four water levels along a river. Each one depends on the previous one.
- *Sun:* the hours of sunshine, and three things that depend on them: solar power, visitors in a park,
  and sales of ice cream.

The next program describes both tables with both structures. It compares them in two ways. The *BIC*
judges the fit and adds a penalty for each parameter; **lower is better**. The next section explains it.
The last column is a test with 20,000 new rows: the average of $\ln c$, which is 0 for a model without
any relation; **higher is better**.

```python
def draw_columns(parents, count, seed):
    """Draw positions: each column depends on its parent, and high values come together."""
    low = np.random.default_rng(seed).random((count, 4))
    for column, (parent, t) in enumerate(zip(parents, [2, 1.5, 1.5], strict=True), start=1):
        known, chance = low[:, parent], low[:, column]
        powers = (chance * known ** (t + 1)) ** (-t / (t + 1)) + 1 - known**-t
        low[:, column] = powers ** (-1 / t)
    return 1 - low


tables = {
    "river": ([0, 1, 2], {"chain": [0, 1, 2, 3], "star": [2, 0, 1, 3]}),
    "sun": ([0, 0, 0], {"chain": [2, 0, 1, 3], "star": [0, 1, 2, 3]}),
}
print("table  structure  parameters     BIC  new rows")
for name, (parents, orders) in tables.items():
    rows, new = draw_columns(parents, 400, 2026), draw_columns(parents, 20_000, 1)
    for structure, order in orders.items():
        model = vine_copula(rows, new, order, structure=structure)
        bic = model.parameter_count * np.log(len(rows)) - 2 * model.log_likelihood
        score = np.log(model.density).mean()
        print(f"{name:6} {structure:9} {model.parameter_count:11} {bic:7.1f} {score:9.2f}")
```

```text
table  structure  parameters     BIC  new rows
river  chain               3  -763.5      1.06
river  star                4  -746.4      1.03
sun    chain               4  -737.6      1.03
sun    star                3  -750.9      1.06
```

For each structure, we tried all 12 different orders before and took the one with the lowest BIC. The
chain is better for the river, and the star for the sun. The reason is simple: the right structure needs
only three related pairs, all in the first tree. The wrong one needs a fourth one to repair its
description, and still fits worse. But it is not useless.

*When to choose which:*

- The columns follow each other in time or space: take the **chain**.
- One measured column influences all others: take the **star**, with this column first.
- You do not know: fit both with the same data and the same `criterion`, and compare the BIC. If
  the difference is below 2, the data do not decide. From 2 to 6, you have only a hint.
- With two or three columns, both can describe the same models. Then only the order matters.
- All pairs are related in the same way: on average, it does not matter. We simulated 200 tables with 400
  rows and four normal columns that share one common influence. The star had the lower BIC 106 times, and
  the average difference was 0.3. But for a single table, compare both: the difference was typically 2.5,
  and up to 20.

**The order matters as much as the structure.** For the river, the worst chain had a BIC of −707.8, and
was worse than the best star. A good start is to put strongly related columns next to each other. Measure
the strength, for example with {term}`Kendall's tau` from `scipy.stats.kendalltau`, and compare a few
orders. For a chain, Czado and Nagler recommend the path with the strongest neighbors, and for a star,
the center with the strongest relations to all others (page 14 {footcite:p}`czado-2022`). This is only a
start: in the advanced example, it does not find the best order.

No structure is always better. The default is only a reasonable start. And a structure is not a cause: it
says how the relations are written down, not why they exist. The chapter [Chain or
star?](../guides/vine_copulas.md#chain-or-star) of the guide explains the choice in small steps.

### You can choose the criterion: BIC or AIC

For each pair, the function tries seven families of copulas, which the next section describes. A family
with more parameters often fits a little better, also by chance. So a rule must decide whether the better
fit is worth the additional parameters. Such a rule is called an {term}`information criterion`. You can
choose between two:

- `criterion="bic"`, the default, is the *Bayesian information criterion* (BIC);
- `criterion="aic"` is the *Akaike information criterion* (AIC).

Both calculate one number for each family:

$$
\text{AIC} = 2 k - 2 \ell , \qquad \text{BIC} = k \ln n - 2 \ell .
$$ (vine-criteria)

The symbols mean:

- $\ell$ is the logarithm of the likelihood. It measures the fit: a larger $\ell$ means a better fit;
- $k$ is the number of parameters of the family;
- $n$ is the number of rows.

So a better fit makes the value smaller, and each parameter makes it larger. The family with the
**lowest** value wins. A parameter costs 2 with AIC, and $\ln n$ with BIC, for example 5.5 for 250 rows.
So BIC demands stronger evidence before it accepts a relation. AIC accepts weak evidence.

*An example* with three columns and 250 rows. In the first table, the columns are independent. In the
second one, they have no correlation, but their extreme values come together: on a wild day, everything
moves, up or down.

```python
from scipy.stats import norm, t


def draw_table(wild, count, seed):
    """Draw three columns; if wild, all three share the size of their movements."""
    generator = np.random.default_rng(seed)
    table = generator.normal(size=(count, 3))
    return table / np.sqrt(generator.chisquare(4, size=(count, 1)) / 4) if wild else table


print("table        criterion  related pairs  new rows")
for name, wild in (("independent", False), ("wild", True)):
    rows, new = draw_table(wild, 250, 0), draw_table(wild, 20_000, 100)
    positions = t.cdf(new, 4) if wild else norm.cdf(new)
    for criterion in ("bic", "aic"):
        model = vine_copula(rows, positions, [0, 1, 2], criterion=criterion)
        related = sum(pair.family != "independence" for pair in model.pairs)
        score = np.log(model.density).mean()
        print(f"{name:11} {criterion:>10} {related:11} of 3 {score:9.3f}")
```

```text
table        criterion  related pairs  new rows
independent        bic           0 of 3     0.000
independent        aic           1 of 3    -0.003
wild               bic           2 of 3     0.011
wild               aic           3 of 3     0.031
```

In the independent table, AIC invents a relation, and this makes the forecast for new rows worse than no
model at all. In the wild table, AIC finds all three relations, while BIC misses one. These are single
tables. We repeated this with 500 simulated tables of each kind and size, with three columns as above.
This is how often both criteria call *a pair* related:

| Table | Rows | BIC | AIC | Right answer |
| --- | --- | --- | --- | --- |
| Independent | 100 | 10% | 37% | Never |
| Independent | 250 | 6% | 38% | Never |
| Independent | 1,000 | 3% | 36% | Never |
| Wild | 100 | 39% | 76% | Always |
| Wild | 250 | 62% | 93% | Always |
| Wild | 1,000 | 99% | 100% | Always |

**With many columns, false relations add up.** The table is for *one* pair. But a model has many pairs,
and each one is a new chance for a mistake. We counted the false relations in independent tables with 250
rows. This is the average number for one table:

| Columns | Pairs | BIC | AIC |
| --- | --- | --- | --- |
| 3 | 3 | 0.2 | 1.1 |
| 10 | 45 | 2.9 | 16 |

We used 500 tables with 3 columns, and 100 tables with 10 columns. With 3 columns, 16% of the tables had
at least one false relation with BIC, and 77% with AIC. With 10 columns, it was 96% with BIC, and every
table with AIC. So with many columns, do not read a single weak relation as a discovery, not even with
BIC. Check it with new data.

*When to choose which:*

- You want to show **which columns are related**: take **BIC**. For a single pair, it rarely shows a
  relation that does not exist, and it becomes more reliable with more data. AIC does not.
- You must **not overlook** a weak relation or common extreme values, for example for a risk: take
  **AIC**.
- For strong relations and many rows, both usually select the same.

No criterion is always better. The default is only a reasonable start. The guide [AIC and BIC, step by
step](../guides/model_selection_criteria.md) explains both formulas step by step: why a parameter costs
2, and where $\ln n$ comes from.

### The seven families

Two pairs of variables can be related equally strongly, and still look different. A family is a formula
for one such shape, and its parameters set the strength.

```{figure} assets/vine_copula_families.svg
:alt: Six scatter plots of positions from 0 to 1, each with 1,000 points and the same strength of the relation. Normal: a band along the diagonal, a little narrower at both ends. Student t with 3 degrees of freedom: narrow tips at both ends, and single points far away in the other two corners. Clayton: a sharp tip at the lower left, widely spread at the upper right. Gumbel: a narrow tip at the upper right and a wider one at the lower left. Frank: a band with the same width everywhere, without tips. Joe: a sharp tip at the upper right, widely spread at the lower left.

Six families with the same strength (a Kendall rank correlation of 0.5).
```

| Family | Common extreme values | Parameters |
| --- | --- | --- |
| `"independence"` | None; the density is 1 everywhere | None |
| `"gaussian"` | Rare | Correlation |
| `"student"` | Both low and both high; also opposite corners | Correlation, degrees of freedom |
| `"clayton"` | Both low | One; larger is stronger |
| `"gumbel"` | Both high | One; larger is stronger |
| `"frank"` | Rare | One; the sign is the direction |
| `"joe"` | Both high | One; larger is stronger |

"Rare" has an exact meaning: if you look at more and more extreme values, they come together ever more
rarely. The others, except for independence, have {term}`tail dependence`. For the Student family, it is
stronger with fewer degrees of freedom. This family also has common extremes in the two *opposite*
corners, low with high. They are rarer if the correlation is positive. With the correlation 0, all four
corners are equally frequent: the columns have no common direction, but they are extreme together. Tables
1 and 2 of Brechmann and Schepsmeier list this property and the formulas of all families
{footcite:p}`brechmann-2013`.

Clayton, Gumbel, and Joe copulas can also be turned. `pair.rotation` is the angle. Turned by 180 degrees,
low and high change places. Turned by 90 or 270 degrees, they describe variables that move in opposite
directions. Similar shapes are hard to distinguish with few data: a Joe copula turned by 180 degrees
looks much like a Clayton copula.

### How the model is fitted

1. Replace all values by their positions. So only the order within each column matters, and not the unit.
2. For each pair of the first tree, estimate the parameters of every family, and keep the family with the
   lowest criterion.
3. Calculate the conditional probabilities {eq}`vine-h` for each row. They are the data of the next tree.
4. Repeat this for the next tree, until the last one.

Czado and Nagler describe this procedure on page 13 {footcite:p}`czado-2022`. It is fast, because it
never looks at more than two columns at once. The price: it does not find the largest possible $\ell$ of
all parameters together, and an error in the first tree continues into the next ones. This is another
reason to start with the strongest relations.

Axilentra does not contain its own fit. The package pyvinecopulib selects the families and computes the
pairs. Axilentra checks the data, walks through the trees, and marks results that are not accurate.

### The simplifying assumption

The model assumes that the relation of two variables, after removing the influence of a third one, has
the same shape for every value of this third one. In {eq}`vine-three`, $c_{13 \mid 2}$ depends on $u_2$
only through $h$. This is called the *simplifying assumption*. It is exactly true for data with a
multivariate normal or Student t-distribution, and for the Clayton copula of several variables (Stöber,
Joe, and Czado, theorems 3.1 and 4.1 {footcite:p}`stober-2013`). In other cases, it is an approximation.

It can fail badly. Suppose that a middle variable controls the relation of the other two. If it is low,
they move in opposite directions, and if it is high, in the same direction. We simulated 5,000 rows of
this kind. The position $u_2$ of the middle variable is random. The other two are normal, with a
correlation that grows evenly from −0.9 to 0.9: it is $0.9 \cdot (2 u_2 - 1)$.

| Density at | Truth | Vine copula |
| --- | --- | --- |
| (0.9, 0.95, 0.9) | 3.56 | 1.1 |
| (0.9, 0.05, 0.9) | 0.002 | 1.1 |

The model has to use one shape for all rows, so it mixes both cases. It selects `"student"` for this
pair, with a correlation close to 0 and about 3.5 degrees of freedom. So you do see a relation, but a
wrong one: "extreme together, in any direction". Nothing in the result shows that the direction depends
on the middle variable. More data do not help: with 50,000 rows, the result was the same.

*A simple check:* divide the rows into three groups, by the size of the middle variable, and compare the
relation of the other two in each group. Here, {term}`Kendall's tau` is −0.41, 0.00, and 0.42, but 0.00
for all rows together. If the groups differ that much, do not use the model.

### When you get an error or NaN

The function refuses a number that would be wrong. There are three cases.

**An error before the fit.** Some data do not allow a model:

- fewer than 10 rows, a `NaN`, or a column with a single value;
- two columns with the same or exactly the opposite order in more than three quarters of the rows. They
  carry the same information, so remove one;
- at least two columns with many equal values. "Many" means that one value fills more than 40% of the
  rows, or that the rows with a repeated smallest or largest value fill more than 30%. Such
  data create relations that do not exist. One column of this kind is allowed.

The last limit is a rule of thumb, and data just below it also suffer. In two independent columns with
1,000 rows, in which the lowest 20% of the values are equal, the function found a relation in 20% of our
simulations, and with 28% equal values in 47%. Without equal values, it was 3%.

**An error after the fit.** The package is not reliable for very strong relations. It computes wrong
numbers for large parameters of the Joe and Frank copulas. Its search also ends at 20 for Gumbel, 28 for
Clayton, and −35 for Frank, and it returns this end even if the data need a parameter beyond it. So the
function stops if a parameter is above 15 for Joe, 19.9 for Gumbel, 20 for Frank, or 27.9 for Clayton, if
it is below −34.9 for Frank, or if a correlation differs from 1 or −1 by less than 0.000001. The message
names the columns and the family. Remove one of the columns. Sometimes, another order or structure also
helps. The package chooses the family, so the message can name a Joe copula, although the data are closer
to another family. So data from a Clayton copula with a parameter above about 15 are often refused too.

**Two limits of the search without an error.** First, if a relation is even stronger, the package can
choose another family instead, usually Student t with a correlation above 0.998. In 40 samples of 2,000
rows from a Gumbel copula with the parameter 40, the density in the middle was 25 to 29 instead of 28.8.
Such columns carry nearly the same information, so use only one of them. Second, the package does not
search below 2 degrees of freedom. For data with 1 degree of freedom, it returned 2, and a correlation of
about 0.7 instead of 0.6. So a result of 2.00 means "2 or fewer", and then the model can be wrong about
common extremes.

**`NaN` at single points.** All other results stay valid. A point gets `NaN`

- if a position, or a conditional probability in the model, is closer than 0.000001 to 0 or 1. This
  includes the positions 0 and 1 themselves. So also a point gets `NaN` that the model makes almost
  impossible, such as "lowest wind, highest wave";
- if the density is sensitive to rounding. The function calculates it again with slightly moved
  conditional probabilities. If the density changes by more than about 1%, it is not reliable. This
  happens if many columns, such as 15 or 20, are strongly related even after the others are taken into
  account.

Points that resemble the data rarely get `NaN`. Random points often do if there are many columns. So for
a sum over a regular grid, use `np.nansum(density) / len(density)`. This counts `NaN` as 0. It is usually
nearly correct, because most of these points are almost impossible, but not always: close to a corner,
the true density can be large. Always report how many results are `NaN`.

`log_likelihood` is `NaN` if the sum over the data is unreliable. Then the families and the parameters
are uncertain too. Remove columns that carry similar information.

**How accurate are the other numbers?** We compared them with a calculation with many more digits. Where a
density was returned by a model that was fitted to data, it was within about 2% in every check we made,
also when we searched for the worst points on purpose, and within 0.1% if all positions were at least
0.0001 away from 0 and 1. For densities below 1, this means an error below 0.02 and 0.001. With two
columns, a density below about 1e-300 is only known to be that small. In an ordinary test with 25,000
random points, 3 to 6 columns, and moderate strength, the largest error was 0.0002%. The checks covered up
to 20 columns, but only a few models with so many. They are evidence, not a guarantee. This error concerns
only the calculation. The error of the *model*, because of few data or a wrong assumption, is usually much
larger.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(s \, n d^2 + m d^2)$ for $s$ steps of the fit |
| Input dimensions | Exactly 2 for `values` and for `points` |
| Processes arrays in bulk | Yes; one step for each pair |
| Random numbers | None: the same input gives the same result |

With 500 rows and 1,000 points, the function took 0.1 seconds for 3 columns, 0.3 for 5, 1.4 for 10, and 6
for 20 [on our computer](../../guide/performance.md#times-on-the-theory-pages).

- **Units:** they do not matter, because only the order within a column counts.
- **Number of pairs:** it grows quickly: 3 for 3 columns, 45 for 10, and 190 for 20. Each can add
  parameters, and each can show a relation that does not exist.
- **Not all vines:** other structures than chains and stars exist. This function does not offer them.
- **Time series:** the rows should be independent. Remove the influence of time first, or the model
  describes a mixture of both.
- **Execution:** the calculation runs on one thread of the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Reading the density as a probability.* It can be 9, or 1,000. Only an area has a probability.
- *Passing values in their unit*, or the positions in the order of `order`. The second mistake gives a
  wrong number without an error.
- *Counting columns from 1.* Python starts at 0. The function reports this.
- *Giving a star the order of a chain.* For a star, the first column is the center.
- *Ignoring `NaN`.* `np.nanmean` hides how many there are.
- *Trusting an extreme corner.* Ten rows in the corner do not show its shape. There, the answer comes
  mostly from the formula of the family.
- *Comparing BIC values of different rows*, or of different criteria. Use the same data and the same
  `criterion`.

## When, where, and why to use the method

Use a vine copula when:

- three or more variables are related, and the pairs behave differently;
- common extreme values matter, and a normal distribution would miss them;
- you want to see which relations remain after the influence of other variables has been removed;
- you need a smooth density, also where there are few rows.

Choose something else when:

- you only want to know how often values are low or high together. See the [empirical
  copula](empirical_copula.md), which needs no model;
- one number for each pair is enough. See the [distance correlation
  matrix](../statistics/distance_correlation_matrix.md);
- all variables are normal. Then the [covariance matrix](../statistics/covariance_matrix.md) contains
  everything, and the [graphical lasso](../statistics/graphical_lasso.md) shows which pairs are related
  after all others are taken into account;
- most columns have few different values, such as ratings;
- you have far fewer rows than you would need to check the result. The function accepts 10 rows, but this
  is not a recommendation.

## Illustrations of the theory

The first figure, in the section on the structure, shows which pairs a chain and a star describe. The
second one shows the shapes of the families.

```{figure} assets/vine_copula_given.svg
:alt: Two scatter plots with 600 rows each. Left, the positions of the variables 1 and 3: many points crowd at the lower left, and the upper left and lower right corners are almost empty. Right, the same rows after the influence of the variable 2 has been removed: the points fill the square evenly, without any direction.

Left: the positions of two variables that both depend on a third one. Right: the same two after the
influence of the third one has been removed.
```

On the left, both variables are clearly related. On the right, the position of each one among the rows
with the same third variable is shown, which is $h$ in {eq}`vine-h`. Nothing is left. So the third
variable explains the whole relation, and the function would choose `"independence"` for this pair.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/copulas.py).

## Worked practical example

### Problem statement

Three gauges measure the water level along a river, one after the other. In a drought, all levels are low
together. *How much more often than for unrelated gauges are all three close to their middle position?
And how often does the level rise from low to high along the river?*

### Mathematical setup

There are $d = 3$ variables in a chain. We assume that all three pairs have a Clayton copula with the
parameter 1. For this family, every step is a fraction. With $C = 1 / (1/u + 1/v - 1)$,

$$
c(u, v) = \frac{2 \, C^3}{(u v)^2} , \qquad h(u, v) = \frac{C^2}{v^2} .
$$ (vine-clayton)

The points are $(1/2, 1/2, 1/2)$ and $(1/4, 1/2, 3/4)$.

### Step-by-step mathematical solution

*First point, first tree.* Both pairs have the positions 1/2 and 1/2. So $C = 1/(2 + 2 - 1) = 1/3$, and

$$
c_{12} = c_{23} = \frac{2/27}{1/16} = \frac{32}{27} , \qquad h = \frac{1/9}{1/4} = \frac{4}{9} .
$$

The number $h = 4/9$ is below 1/2: with a middle level at the second gauge, a middle level at the first
one is a little below what you would expect.

*Second tree.* Now $u = v = 4/9$, so $C = 1/(9/4 + 9/4 - 1) = 2/7$, and

$$
c_{13 \mid 2} = \frac{2 \cdot 8/343}{(16/81)^2} = \frac{6561}{5488} .
$$

*Result.* The density is the product:

$$
c = \frac{32}{27} \cdot \frac{32}{27} \cdot \frac{6561}{5488} = \frac{576}{343} \approx 1.68 .
$$

*Second point.* The same steps with $(1/4, 1/2, 3/4)$ give

$$
\frac{128}{125} \cdot \frac{384}{343} \cdot \frac{39375}{78608} = \frac{138240}{240737} \approx 0.57 ,
$$

with $h(1/4, 1/2) = 4/25$ and $h(3/4, 1/2) = 36/49$. The first two factors are above 1. The last one is
not: for this second gauge, the first level is low and the third one high, which the model considers
rare.

*Answer.* Three middle levels occur 1.68 times as often as for unrelated gauges, and a rise from low to
high only 0.57 times as often.

### Reproduction with Python and Axilentra

The function estimates the model from data, so we cannot give it the parameters. Instead, we repeat the
calculation with exact fractions. Then we simulate 2,000 days of this river, and check whether the
function finds the model again.

```python
from fractions import Fraction

import numpy as np

from axilentra.probability import vine_copula


def density(u, v):
    return 2 / (1 / u + 1 / v - 1) ** 3 / (u * v) ** 2


def h(u, v):
    return 1 / (1 / u + 1 / v - 1) ** 2 / v**2


points = [[Fraction(1, 2)] * 3, [Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)]]
exact = [density(a, b) * density(b, c) * density(h(a, b), h(c, b)) for a, b, c in points]
print("exact:", *exact, "=", *(f"{float(value):.2f}" for value in exact))


def draw(chance, known):
    """Find the position u with h(u, known) = chance."""
    return 1 / (1 / (known * np.sqrt(chance)) + 1 - 1 / known)


middle, first, third = np.random.default_rng(0).random((3, 2_000))
levels = np.column_stack([draw(first, middle), middle, draw(draw(third, first), middle)])
result = vine_copula(levels, np.array(points, dtype=float), order=[0, 1, 2])
print("estimated:", result.density.round(2))
for pair in result.pairs:
    print(pair.variables, "given", pair.given, pair.family, np.round(pair.parameters, 2))

# Compare with the solution above.
assert exact == [Fraction(576, 343), Fraction(138240, 240737)]
```

### Results and example visualizations

The program prints:

```text
exact: 576/343 138240/240737 = 1.68 0.57
estimated: [1.72 0.58]
(0, 1) given () clayton [1.11]
(1, 2) given () clayton [1.06]
(0, 2) given (1,) clayton [0.95]
```

The exact fractions agree with the solution above. The function finds three Clayton copulas with
parameters close to 1, and densities close to the exact ones. The small differences come from the random
data.

```{figure} assets/vine_copula_example.svg
:alt: Two plots of the density, each with an exact and an estimated curve that lie almost on top of each other. Left, all gauges at the same position, on a logarithmic axis: the density is about 245 at 0.02, falls to 1.7 in the middle, and rises to about 7 at 0.98. Right, the first and third gauge at 0.5: the density rises from 0.04 to 1.7 at 0.55 and falls slightly to 1.5. A dotted line marks 1.

Density along two lines through the cube of positions: exact (line) and estimated from 2,000 days (dashed).
```

**How to read the figure.** On the left, all three gauges have the same position. The density is largest
for low levels: droughts come together. High levels do so too, but much less. On the right, the first and
the third gauge are in the middle, and only the second one changes. A very low second gauge hardly ever
occurs between two middle neighbors. A very high one is no surprise, because this family relates high
levels only weakly.

## Advanced example: how long is the delay of a ferry in a storm?

### Problem statement

A ferry company knows the wind speed, the wave height, and the delay of 500 days. *On a day on which the
wind and the waves are both at the position 0.95, how likely is a delay that is among the longest 5%?*
Such a wind is stronger than on 95% of all days. In these 500 days, the longest 5% are the delays of more
than 57 minutes.

Only 7 of the 500 days were close to this, with both positions between 0.93 and 0.97. So counting does
not help. A model must fill the gap. In the simple example, the order was known, and there was nothing to
compare with. Here, we have to find the order, and we compare the result with the usual normal model. The
data are simulated, so we know the truth.

### Mathematical setup

The columns are 0 for the wind in meters per second, 1 for the wave in meters, and 2 for the delay in
minutes. The three columns have three different orders. They differ in the column in the middle.

With a storm at the positions $(0.95, 0.95)$, the searched probability is the part of the density that
lies above 0.95:

$$
P(U_3 > 0.95 \mid U_1 = U_2 = 0.95) =
\frac{\int_{0.95}^{1} c(0.95, 0.95, u) \, du}{\int_{0}^{1} c(0.95, 0.95, u) \, du} .
$$ (vine-question)

Without a relation, it would be 0.05. The program replaces the integrals by sums over 2,000 points.

The normal model is a copula too: the one of a normal distribution with three variables. It has a
correlation for each pair, and no common extreme values.

### Step-by-step mathematical solution

*The truth.* Wind and wave, and wave and delay, each have a Clayton copula turned by 180 degrees: high
values come together. Their parameters are 2 and 1.5. What remains between wind and delay is a normal
copula with the correlation 0.3.

*The exact answer.* Turn all positions around, so that the storm is at 0.05. Calculate $h$ of the Clayton
copulas for the wind and for the delay, given the wave. Then the delay follows a normal distribution,
with a mean that depends on the wind. The function `true_chance` in the program does this.

*The order.* Measure the strength of the three relations with Kendall's rank correlation $\tau$. It is
the share of pairs of days that have the same order in both columns, minus the share with the opposite
order. The program prints it, and the BIC of each order.

### Reproduction with Python and Axilentra

```python
import numpy as np
from scipy.stats import kendalltau, norm

from axilentra.probability import vine_copula


def h(u, v, t):
    """Compute the conditional probability of a Clayton copula with the parameter t."""
    return (u**-t + v**-t - 1) ** (-1 / t - 1) * v ** (-t - 1)


def draw(chance, known, t):
    """Find the position u with h(u, known, t) = chance."""
    return ((chance * known ** (t + 1)) ** (-t / (t + 1)) + 1 - known**-t) ** (-1 / t)


def draw_days(count, seed):
    """Simulate wind, wave, and delay, and return them with their true positions."""
    first, second, third = np.random.default_rng(seed).random((count, 3)).T
    wave = 1 - first
    wind = draw(second, wave, 2)
    rest = norm.cdf(0.3 * norm.ppf(second) + np.sqrt(1 - 0.3**2) * norm.ppf(third))
    positions = 1 - np.column_stack([wind, wave, draw(rest, wave, 1.5)])
    wind, wave, delay = positions.T
    return np.column_stack(
        [8 * np.sqrt(-np.log(1 - wind)), np.exp(0.2 + norm.ppf(wave) / 2), -20 * np.log(1 - delay)]
    ), positions


def compute_normal_density(days, points):
    """Compute the density of the copula of a normal distribution."""
    positions = (days.argsort(axis=0).argsort(axis=0) + 1) / (len(days) + 1)
    correlation = np.corrcoef(norm.ppf(positions), rowvar=False)
    scores = norm.ppf(points)
    excess = np.linalg.inv(correlation) - np.eye(3)
    exponent = np.einsum("ij,jk,ik->i", scores, excess, scores)
    return np.exp(-exponent / 2) / np.sqrt(np.linalg.det(correlation))


def true_chance(position):
    """Compute the exact probability that the delay is above the position 0.95."""
    low = 1 - position
    wind, delay = norm.ppf(h(low, low, 2)), norm.ppf(h(0.05, low, 1.5))
    return norm.cdf((delay - 0.3 * wind) / np.sqrt(1 - 0.3**2))


days, _ = draw_days(500, 2026)
new = draw_days(20_000, 1)[1]
names = ["wind", "wave", "delay"]
for a, b in ((0, 1), (1, 2), (0, 2)):
    print(f"tau of {names[a]} and {names[b]}: {kendalltau(days[:, a], days[:, b]).statistic:.2f}")

print("order      BIC     new days")
models = {}
for order in ([0, 1, 2], [1, 0, 2], [0, 2, 1]):
    model = models[tuple(order)] = vine_copula(days, new, order)
    bic = model.parameter_count * np.log(len(days)) - 2 * model.log_likelihood
    print(order, f"{bic:7.1f} {np.log(model.density).mean():7.3f}")
print(f"normal model      {np.log(compute_normal_density(days, new)).mean():7.3f}")
for pair in models[0, 1, 2].pairs:
    parameters = np.round(pair.parameters, 2)
    print(pair.variables, "given", pair.given, pair.family, pair.rotation, parameters)

grid = (np.arange(2_000) + 0.5) / 2_000
lines = {
    position: np.column_stack([np.full((2_000, 2), position), grid]) for position in (0.95, 0.5)
}


def compute_chance(density):
    """Compute the part of the density above the position 0.95."""
    return np.nansum(density[grid > 0.95]) / np.nansum(density)


print("chance of a long delay: vine, normal, truth")
curves = {}
for position, line in lines.items():
    curves[position] = vine_copula(days, line, [0, 1, 2]).density, compute_normal_density(days, line)
    found = [compute_chance(curve) for curve in curves[position]]
    print(f"position {position}:", *(f"{chance:.3f}" for chance in (*found, true_chance(position))))

repeated = []
for seed in range(100, 130):
    other, line = draw_days(500, seed)[0], lines[0.95]
    results = vine_copula(other, line, [0, 1, 2]).density, compute_normal_density(other, line)
    repeated.append([compute_chance(curve) for curve in results])
for name, chances in zip(("vine", "normal"), np.transpose(repeated), strict=True):
    print(f"30 other tables, {name}: {chances.min():.2f} to {chances.max():.2f}")
```

### Results and example visualizations

The program prints:

```text
tau of wind and wave: 0.52
tau of wave and delay: 0.39
tau of wind and delay: 0.40
order      BIC     new days
[0, 1, 2]  -732.8   0.774
[1, 0, 2]  -727.9   0.761
[0, 2, 1]  -708.7   0.751
normal model        0.599
(0, 1) given () clayton 180 [2.12]
(1, 2) given () clayton 180 [1.27]
(0, 2) given (1,) gaussian 0 [0.3]
chance of a long delay: vine, normal, truth
position 0.95: 0.326 0.251 0.352
position 0.5: 0.004 0.017 0.002
30 other tables, vine: 0.32 to 0.39
30 other tables, normal: 0.26 to 0.30
```

The order with the wave in the middle has the lowest BIC, and it is the true one. The rank correlations
alone would suggest the wind, because its two relations are the strongest together ($0.52 + 0.40$ against
$0.52 + 0.39$). The difference is tiny, so this rule could not decide. On new days, all three orders are
better than the normal model.

The model in words: wind and wave, and wave and delay, are strong together, because the Clayton copulas
are turned by 180 degrees. For the same wave, a stronger wind still makes the delay a little longer, with
a correlation of 0.3.

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/copulas.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/vine_copula_data.svg
:alt: Two scatter plots of 500 days. Left, the delay from 0 to 108 minutes against the wind from 0 to 18 meters per second. Right, the delay against the wave height from 0.3 to 4.5 meters. In both, most days lie in a cloud at the lower left, and a thinner band leads to the upper right. The 25 longest delays are highlighted. Almost all days with very strong wind or very high waves are among them.

The 500 days. The dashed lines are the limits of the highest 5%.
```

**How to read the figure.** On ordinary days, wind and waves say little about the delay. On the right of
the dashed lines, most delays are long. The relation is strongest among the extreme values.

#### The risk in a storm

```{figure} assets/vine_copula_advanced.svg
:alt: Two plots of the density of the delay against its position. Left, for strong wind and high waves: the truth is close to 0 up to 0.6 and has a high peak of about 10 at 0.96. The vine copula follows it with a peak of about 8.4. The normal model rises slowly and reaches only about 6 at the right end. Right, for an ordinary day: all curves are low hills around 0.5, but above 0.8 the normal model is clearly above the truth, and the vine copula is close to it.

Density of the delay, if the positions of the wind and the wave are known. The chance of a long
delay is the area on the right of the dashed line.
```

**How to read the figure.** Each curve has the area 1. On the left, compare the areas on the right of the
dashed line: the normal model moves a part of the risk to shorter delays. On the right, it does the
opposite, and expects long delays on ordinary days.

**What this means for the company.**

*In a storm, about one delay in three is a very long one.* This is almost seven times the usual 5%. The
normal model says one in four.

*The normal model is wrong in both directions.* It underestimates the risk in a storm, and overestimates
it on ordinary days: 1.7% instead of 0.2%. It has a single correlation for calm and stormy days.

*The difference is not chance.* In 30 other tables with 500 days, the vine copula gave 0.32 to 0.39, and
the normal model 0.26 to 0.30. The truth is 0.352.

*The limit is an estimate too.* In the 500 days, the longest 5% begin at 57 minutes. In truth, they begin
at 59.9 minutes, and the chance 0.352 belongs to this limit. For 57 minutes, the true chance is 0.418.
The model knows only positions, so it answers the question "among the longest 5%". If you need the answer
for a fixed number of minutes, the error of the limit is added to the error of the model. With 500 days,
this limit has a typical error of 4 minutes.

*The model got help.* The data come from a vine copula with families that the function knows. Real data
do not follow any family exactly.

**Before you use this with your own data:**

- Keep some rows away from the fit, and compare the average of $\ln c$ there for several orders and for a
  simple model. Say how many points are `NaN`.
- Divide the rows by the size of the middle variable, and check the simplifying assumption.
- Compare the share of rows in a corner with the model, for example with the [empirical
  copula](empirical_copula.md).
- Days that follow each other are similar. Then 500 days contain less information than here.
- Report the order, the structure, and the criterion. Another choice gives another number: with the wind
  in the middle, the chance in a storm is 0.30.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Risks that come together](../../tutorials/tutorial-20-dependent-risks.md): three ferries that are
  late in the same storm, in the advanced notebook. It compares chain and star, and BIC and AIC.

## References and Further Reading

Czado and Nagler give a modern overview, and Aas, Czado, Frigessi, and Bakken all formulas and
algorithms. Brechmann and Schepsmeier show the work with real data, and describe the families. Stöber,
Joe, and Czado examine the simplifying assumption.

```{footbibliography}
```
