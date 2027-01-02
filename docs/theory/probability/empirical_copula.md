# Empirical copula

## Overview

Two machines produce a little less than usual on some days. Do their bad days fall together? A
correlation gives one number for all days. The empirical copula answers a more precise question: how
often are both in their lowest 10% *at the same time*? You can ask the same for the lowest half, the
lowest 1%, or different parts for each variable.

The idea has two steps:

1. Replace each value by its *position* within its own column. The smallest value gets a position close
   to 0, the middle one 0.5, and the largest one a position close to 1. Units disappear, and only the
   order is left.
2. Count the rows in which all positions are low enough, and divide by the number of rows.

The input is a table with one row for each observation and one column for each variable, and the points
at which you ask. The result is one share for each point. To see what it means, compare it with the share
for variables that have nothing to do with each other. This is simply the product of the positions: for
two times 10%, it is $0.1 \cdot 0.1 = 1\%$.

A *copula* is the function that describes how variables belong together, without saying anything about
each variable alone. The word *empirical* means that it comes directly from data, without a formula that
has to fit. So the result is an estimate, with a random error. For very small positions, it depends on a
handful of rows.

You need the idea of a probability and of independent variables. The page explains everything else.
To learn about copulas step by step, with exercises, see the guide
[Vine copulas, step by step](../guides/vine_copulas.md).

In Axilentra, the method identifier is `probability.empirical_copula`. It covers the source catalog
entries [C0170](../../IMPLEMENTATION_PROGRESS.md#c0170) and
[C0096](../../IMPLEMENTATION_PROGRESS.md#c0096).

## Axilentra usage

```python
from axilentra.probability import empirical_copula

# Width and length in cm
leaves = [[4.9, 9.9], [4.4, 8.5], [5.1, 9.6], [4.3, 8.8], [4.7, 9.1]]
assert empirical_copula(leaves, [[0.5, 0.5]]).tolist() == [0.6]
```

In words: 60% of the leaves are in the lower half of the widths *and* in the lower half of the lengths.
The middle leaf belongs to the lower half here.

The full signature is `empirical_copula(values, points, *, backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0 and is part of every installation.

**Points are positions, not values.** The point `[0.5, 0.5]` means "the lower half of both". It does not
mean 0.5 cm. Always give a table, also for a single point: `[[0.5, 0.5]]`. A number above 1 raises an
error. But a value in its unit that happens to lie between 0 and 1, such as 0.4 mm, gives a wrong answer
without a warning.

**Leave out a variable** by giving it the position 1. Every row fulfills this condition.

**Both high instead of both low.** The function counts low values. To ask how often both are in their
*highest* 10%, change the sign of all values. Then the highest ones become the lowest ones:

```python
import numpy as np

leaves = np.array(leaves)
low, high = (empirical_copula(table, [[0.4, 0.4]])[0] for table in (leaves, -leaves))
print(f"both in the lowest 40%: {low:.0%}, both in the highest 40%: {high:.0%}")
```

```text
both in the lowest 40%: 40%, both in the highest 40%: 40%
```

Two of the five leaves are small in both directions, and two are large in both.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_{ij}$ | Value of the variable $j$ in the observation $i$ | Table with $n \ge 1$ rows and $d \ge 2$ columns. Any units | Required |
| `points` | $u = (u_1, \dots, u_d)$ | Positions at which to ask | Table with one point per row and $d$ columns, from 0 to 1 | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Result | $C_n(u)$ | Share of the rows that are at most this high in all variables | Array with one number from 0 to 1 for each point | Not applicable |

One variable alone raises `ValueError`, because there is nothing to compare. If `values` contains `NaN`,
all results are `NaN`: without this value, the order of its column is unknown. Infinite values are
allowed. They are the largest or the smallest ones.

## Mathematical formulation

Let $R_{ij}$ be the *rank* of the value $x_{ij}$ in its column: 1 for the smallest value and $n$ for the
largest one. Equal values get the average of their ranks. The position is

$$
\hat u_{ij} = \frac{R_{ij}}{n + 1} ,
$$ (ec-position)

and the empirical copula is the share of the rows with low positions in all columns:

$$
C_n(u) = \frac{1}{n} \, \#\left\{ i : \hat u_{i1} \le u_1 , \dots , \hat u_{id} \le u_d \right\} .
$$ (ec-definition)

The sign $\#$ means "number of". This is the equation (2) of Kojadinovic and Yan
{footcite:p}`kojadinovic-2010`. Kojadinovic, Segers, and Yan use the same definition
{footcite:p}`kojadinovic-2011`. The sources call the positions *pseudo-observations*.

## Theory and mathematical reasoning

### Two questions instead of one

A table with two variables contains two kinds of information:

- How does each variable behave alone? For example, widths lie between 4.3 and 5.1 cm.
- How do the variables belong together? For example, wide leaves are usually long.

The positions remove the first kind and keep the second one. Measure the width in inches, or take its
logarithm: the order of the leaves stays the same, and so do all positions and the result. This is why
you can compare the relation of wind and waves with the relation of two prices.

### Sklar's theorem

Does this separation always work? Sklar's theorem says yes. Let $F_1(x)$ be the probability that the
first variable is at most $x$, and $F_2(y)$ the same for the second one. Then there is a function $C$,
the copula, with

$$
P(X \le x , \; Y \le y) = C\big( F_1(x) , \, F_2(y) \big) .
$$ (ec-sklar)

If the variables are continuous, there is only one such function. For variables with equal values, such
as ratings, there is still one, but it is not unique any more. Kojadinovic and Yan state the continuous
case in their equation (1) {footcite:p}`kojadinovic-2010`, and Czado and Nagler discuss both cases
{footcite:p}`czado-2022`.

*An example.* On 40% of the days, it is colder than 10 °C. On 30% of the days, it is windy. Can you say
how often it is cold *and* windy? No. This needs the third part of the information, the copula. If
$C(0.4, 0.3) = 0.2$, the answer is 20% of the days. If cold and wind had nothing to do with each other,
it would be $0.4 \cdot 0.3 = 12\%$.

*The same with data.* Ask how many leaves are at most 4.7 cm wide and at most 9.1 cm long. Three of five
leaves are narrow enough, and three of five are short enough. So the shares are $3/5$ and $3/5$. To get a
point for the function, multiply them by $n/(n + 1) = 5/6$, which gives $1/2$ for both. And $C_5(1/2,
1/2) = 3/5$ is exactly the share of the leaves that fulfill both conditions: the second, the fourth, and
the fifth one. This always works, also with equal values:

$$
\frac{\#\{ i : x_{i1} \le x , \; x_{i2} \le y \}}{n}
= C_n\!\left( \frac{n}{n + 1} \, \hat F_1(x) , \; \frac{n}{n + 1} \, \hat F_2(y) \right) ,
$$ (ec-data-sklar)

where $\hat F_1(x)$ is the share of the values in the first column that are at most $x$, and $\hat
F_2(y)$ the same for the second column. The reason is simple. Let $k$ values be at most $x$. Their ranks
are at most $k$, and all other ranks are above $k$. So the condition $x_{i1} \le x$ means the same as
$\hat u_{i1} \le k/(n + 1)$.

### Why the ranks are divided by n + 1

If you divide by $n$, the largest value gets the position 1, but the smallest one gets $1/n$ and not 0.
That is not fair to both ends. With $n + 1$, five values lie at $1/6, 2/6, \dots, 5/6$. They have the
same distance from both ends, and the middle one is at exactly $1/2$. If you change the sign of the data,
each position $\hat u$ becomes $1 - \hat u$. There is also a practical reason: many formulas for copulas
cannot be calculated at exactly 0 or 1.

Some authors divide by $n$, for example Kiriliouk, Segers, and Tsukahara in their equation (2)
{footcite:p}`kiriliouk-2021`. For five leaves, this changes $C_5(1/2, 1/2)$ from $3/5$ to $2/5$, because
the middle leaf gets the position $3/5$. Without equal values, the difference is at most $d/n$, so it
matters only for small tables. If you compare results with another program, find out which rule it uses.

### How to read the result: three reference cases

A single number such as 0.07 says little. Compare it with three cases. For two variables:

| Relation | $C(u_1, u_2)$ | At (0.5, 0.5) | At (0.1, 0.1) |
| --- | --- | --- | --- |
| Always in the same order | $\min(u_1, u_2)$ | 0.5 | 0.1 |
| Independent | $u_1 u_2$ | 0.25 | 0.01 |
| Always in the opposite order | $\max(u_1 + u_2 - 1, 0)$ | 0 | 0 |

*Same order:* if a row is low enough in the variable with the stricter limit, it is also low enough in
the other one. *Opposite order:* the lowest 10% of one variable are the highest 10% of the other one, so
no row is in both. *Independent:* of the 10% of the rows that are low in the first variable, 10% are also
low in the second one.

Every copula lies between the first and the last case. To see this, call the share of low rows $u_1$ for
the first variable and $u_2$ for the second. The common part cannot be larger than the smaller one of
them. And both parts must fit into the whole table, so their overlap is at least $u_1 + u_2 - 1$.

Divide the result by $u_1$ to get a useful second number. $C(0.1, 0.1) / 0.1$ answers the question: *if*
the first variable is in its lowest 10%, how often is the second one too? For independent variables, this
is 10%.

### One correlation, many copulas

Two pairs of variables can have the same correlation and still behave differently. In one pair, the
lowest values occur together. In the other pair, the highest ones do. Such a pair is easy to make: change
the sign of all values. The correlation stays, and low and high values change places. The advanced
example uses two such pairs. Their true correlation of the ranks is the same, but the bad days of one
pair fall together almost three times as often.

### Equal values

Equal values get the average of their ranks. For example, the values 7, 7, 9 get the ranks 1.5, 1.5, and
3, and the positions 0.375, 0.375, and 0.75.

The sources define this differently, or not at all. They assume continuous variables, for which equal
values do not occur. Read literally, their formulas give all equal values the *largest* rank of the
group. For the four rows (1, 1), (1, 2), (2, 1), and (2, 2), the positions are 0.3 and 0.7 in Axilentra,
and would be 0.4 and 0.8 with the largest ranks. At the point (0.35, 0.35), the result is $1/4$ in
Axilentra and would be 0. Both rules agree at the points of {eq}`ec-data-sklar`, and only these points
are fixed by the data.

Many equal values make the result coarse. A whole group is counted or not:

```python
generator = np.random.default_rng(2)
common = generator.normal(size=(1000, 1))
ratings = np.digitize(common + generator.normal(size=(1000, 2)), [-0.7, 0, 0.7, 1.4]) + 1
lowest = np.mean(ratings == 1, axis=0)
print(f"share of the rating 1: {lowest[0]:.1%} and {lowest[1]:.1%}")
for position in (0.1, 0.2, 0.3):
    alone, both = empirical_copula(ratings, [[position, 1], [position, position]])
    print(f"position {position}: first rating alone {alone:.1%}, both {both:.1%}")
```

```text
share of the rating 1: 33.0% and 31.2%
position 0.1: first rating alone 0.0%, both 0.0%
position 0.2: first rating alone 33.0%, both 16.7%
position 0.3: first rating alone 33.0%, both 16.7%
```

In this table, two people rate 1,000 products from 1 to 5. The numbers after "first rating alone" should
be close to 10%, 20%, and 30%. But the products with the rating 1 all have the same position, in the
middle of their group. Below it, nothing is counted, and above it, all of them are. So the question
"lowest 10%" has no good answer here. Ask about complete groups instead: if $k$ rows have at most this
rating, use the position $k/(n + 1)$, as in {eq}`ec-data-sklar`.

Be careful with *tests* that are built on the empirical copula. They assume that there are no equal
values. Kojadinovic and Yan show data for which average ranks change the conclusion of such a test, and
they break ties at random instead (pages 9 and 12) {footcite:p}`kojadinovic-2010`. Axilentra does not do
this, because the same data would then give another result each time.

### The result is an estimate

Another sample gives another result. We measured how much, with at least 20,000 simulated tables for each
size and two independent variables. The table shows the standard deviation of the result at (0.5, 0.5):

| Rows | 25 | 100 | 400 | 1,600 |
| --- | --- | --- | --- | --- |
| Measured | 0.0507 | 0.0251 | 0.0125 | 0.0062 |
| $0.25/\sqrt{n - 1}$ | 0.0510 | 0.0251 | 0.0125 | 0.0063 |

Four times the data halve the error. This holds in general: if the rows are independent of each other,
and under a weak condition on the copula, the error decreases like $1/\sqrt{n}$ (theorem 2.2 of
Kiriliouk, Segers, and Tsukahara {footcite:p}`kiriliouk-2021`).

*Where the formula comes from.* Let $k$ and $l$ rows be low enough in the two columns. For independent
variables, the common rows are like a random draw: you draw $l$ of $n$ rows, and $k$ of them are marked.
The number of marked rows in the draw has the *hypergeometric distribution*. Dividing its variance by
$n^2$ gives

$$
\operatorname{Var}\big( C_n(u) \big) = \frac{k \, l \, (n - k)(n - l)}{n^4 \, (n - 1)} .
$$ (ec-variance)

For $k = l = n/2$, this is $\frac{1}{16 \, (n - 1)}$, and its root is $0.25/\sqrt{n - 1}$.

**Small positions need many rows.** The next table is for two strongly related variables, a Clayton
copula with the parameter 2. Its true values are known. It shows 2,000 simulated tables with 1,000 rows
each:

| Position in both | 0.5 | 0.1 | 0.05 | 0.01 |
| --- | --- | --- | --- | --- |
| True value | 0.378 | 0.0709 | 0.0354 | 0.0071 |
| Standard deviation of the result | 0.0070 | 0.0036 | 0.0026 | 0.0012 |
| Divided by the true value | 1.8% | 5.0% | 7.4% | 17% |

At 0.01, only about 7 of the 1,000 rows count. In 95% of the tables, it was between 4 and 9 rows, by
chance alone. For independent variables, it is worse: you expect 0.1 rows, and the result is 0 in 90% of
all tables. So a 0 does not show that the values never occur together. And for the lowest 0.01%, a table
with 1,000 rows always gives 0, because the smallest position is 1/1001.

### It is a probability, and not quite a copula

$C_n(u)$ is the probability of a whole corner, from 0 up to $u$. It is not a {term}`density`. A large
number does not mean that many rows lie *near* $u$.

It is also a staircase: constant almost everywhere, with jumps at the positions of the data. A true
copula has no jumps, and for one variable alone it must give back the position: $C(u, 1) = u$. The
empirical copula gives a staircase instead. Without equal values, it differs from $u$ by at most $1/(n +
1)$. So, strictly speaking, it is not a copula, as Kiriliouk, Segers, and Tsukahara note after their
equation (3) {footcite:p}`kiriliouk-2021`. In practice, this matters only for small tables and for equal
values.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(d \, n \log n + m \, n \, d)$ for $m$ points |
| Auxiliary memory | $O(n d + m d)$ |
| Input dimensions | Exactly 2 for `values` and for `points` |
| Processes arrays in bulk | Yes |

10,000 rows and 10,000 points with two variables took about 0.12 seconds [on our
computer](../../guide/performance.md#times-on-the-theory-pages).

- **Only the order matters:** any strictly increasing transformation of a column changes nothing, as long
  as the rounding of numbers does not make different values equal.
- **Ends:** if one position is 0, the result is 0. If all are 1, it is 1.
- **Order of rows:** it does not matter. Give the positions of a point in the order of the columns.
- **Many variables:** the corner becomes empty quickly. For 5 independent variables, the share of rows
  that are in the lowest 10% of all of them is 0.00001.
- **Rows that depend on each other:** for a time series, the error is usually larger than the tables
  above say, because neighboring days are similar. The copula also says nothing about the order in time.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Passing values in their unit instead of positions.* See the explanation at the top.
- *Calculating a limit.* Computers round decimal numbers. So `1 - 0.9` is slightly less than 0.1, and a
  row at exactly 0.1 is missed. Write `0.1` instead. For the same reason, calculate a position directly
  from the rank, such as `15 / 23`. The longer way from the share, `15 / 22 * 22 / 23`, loses a row:

```python
nine = np.column_stack([np.arange(9), np.arange(9)])  # the lowest row has the position 1/10
print(1 - 0.9, empirical_copula(nine, [[0.1, 1], [1 - 0.9, 1]]).round(3))
more = np.column_stack([np.arange(22), np.arange(22)])
print(22 * empirical_copula(more, [[15 / 23, 1], [15 / 22 * 22 / 23, 1]]))
```

```text
0.09999999999999998 [0.111 0.   ]
[15. 14.]
```

- *Comparing with 0 instead of the product.* A result of 1% at (0.1, 0.1) is what independent variables
  give.
- *Reading the result as a density.* It never falls when a position grows.
- *Concluding too much from the extreme corner.* Count the rows: multiply the result by $n$.
- *Treating a relation as a cause.* Two machines can have bad days together because of the weather.
- *Ignoring changes over time.* If both variables grow over the years, low values come together only
  because they are old.

## When, where, and why to use the method

Use the empirical copula when:

- you want to know how often several variables are low, or high, at the same time;
- the variables have different units or unusual distributions, and only their relation is of interest;
- you want to check a model of the relation against the data, without assuming another model.

Choose something else when:

- one number for the strength of the relation is enough. See the [distance
  correlation](../statistics/distance_correlation.md), or the [distance correlation
  matrix](../statistics/distance_correlation_matrix.md) for many variables;
- you need a smooth curve that shows where values are frequent. See [kernel density
  estimation](../statistics/kernel_density.md);
- you ask about events that are rarer than the data can show. A fitted model can continue beyond the
  data, but then the answer comes from its assumptions. See the [vine copula](vine_copula.md);
- you want to predict one variable from the other. See the [conditional
  quantile](../statistics/conditional_quantile.md);
- you want the distribution of each variable alone. The positions contain nothing about it.

## Illustrations of the theory

```{figure} assets/empirical_copula_definition.svg
:alt: Two scatter plots with the same 300 rows. Left, the values in their units: the first variable from 0 to about 17 and the second from about 20 to 715, with most points crowded at the lower left. Right, the positions from 0 to 1 on both axes. The points spread evenly along each axis and form a band that is narrow near the lower left corner. A square up to 0.3 in both directions is shaded and contains 68 highlighted points. On the left, the same points form a small heap in the corner.

The same 300 rows. Left: values in two different units. Right: their positions. The shaded corner is the question
"both in the lowest 30%".
```

On the left, the axes and the long tails hide the relation. On the right, each variable is spread evenly,
and the relation becomes visible. The empirical copula counts the points in the corner.

```{figure} assets/empirical_copula_limits.svg
:alt: Two plots of the share of rows that are low in both variables against the position from 0 to 1. Left, three staircases for 50 rows with the smooth curves behind them: always the same order, a straight diagonal; independent, a curve through 0.25 at 0.5; opposite order, 0 up to 0.5 and then a steep line to 1. Right, 30 gray staircases for 30 tables with 50 independent rows. They scatter around the curve of the product, at the position 0.5 between 0.2 and 0.3.

Results at points with equal positions, for tables with 50 rows. Left: the three reference cases. Right: 30 tables with
independent variables, and the product.
```

On the right, nothing but chance makes the difference between the gray curves. Before you explain a
distance from the product, compare it with this spread.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/copulas.py).

## Worked practical example

### Problem statement

A student measures the width and the length of five leaves. *How often are both in the lower half at the
same time, and is this more than for two unrelated measurements?* The leaves are invented. The numbers
are the first two columns of a numerical example of Aas, Czado, Frigessi, and Bakken, in which they have
no unit {footcite:p}`aas-2009`.

### Mathematical setup

There are $n = 5$ rows and $d = 2$ columns. The question is $C_5(1/2, 1/2)$.

### Step-by-step mathematical solution

*Ranks and positions.* Sort each column. The widths are 4.3, 4.4, 4.7, 4.9, and 5.1. So 4.9 has the rank
4, and its position is $4/6$.

| Leaf | Width | Length | Width rank | Length rank | Positions | Both low? |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 4.9 | 9.9 | 4 | 5 | 4/6, 5/6 | No |
| 2 | 4.4 | 8.5 | 2 | 1 | 2/6, 1/6 | Yes |
| 3 | 5.1 | 9.6 | 5 | 4 | 5/6, 4/6 | No |
| 4 | 4.3 | 8.8 | 1 | 2 | 1/6, 2/6 | Yes |
| 5 | 4.7 | 9.1 | 3 | 3 | 3/6, 3/6 | Yes |

*Count.* "Both low" means that both positions are at most 1/2. Three of five leaves fulfill this, so
$C_5(1/2, 1/2) = 3/5$.

*Compare.* Leaf 5 is exactly in the middle, so three of five widths and three of five lengths are in the
lower half. For unrelated measurements, you expect $3/5 \cdot 3/5 = 9/25 = 0.36$. The largest possible
value is $3/5$. So the leaves reach the upper limit: here, the narrower half is also the shorter half.

*Another point.* At $(1/5, 1/5)$, only the rank 1 counts, because $1/6 \le 1/5 < 2/6$. The narrowest leaf
is number 4, and the shortest one is number 2. No leaf is both, so the result is 0.

*How sure is this?* Not very. By {eq}`ec-variance` with $k = l = 3$, the standard deviation for unrelated
measurements is $\sqrt{3 \cdot 3 \cdot 2 \cdot 2 / (5^4 \cdot 4)} = 0.12$. And the probability that the
three narrowest leaves are also the three shortest ones by chance is 1 in 10, because there are 10 ways
to choose three of five leaves.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import empirical_copula

leaves = np.array([[4.9, 9.9], [4.4, 8.5], [5.1, 9.6], [4.3, 8.8], [4.7, 9.1]])
points = [[1 / 2, 1 / 2], [1 / 2, 1], [1, 1 / 2], [1 / 5, 1 / 5]]
both, width, length, smallest = empirical_copula(leaves, points)
print(f"both in the lower half: {both}")
print(f"width alone: {width}, length alone: {length}, product: {width * length:.2f}")
print(f"both in the lowest fifth: {smallest}")

inches = leaves / [2.54, 2.54]
print("same result in inches:", np.array_equal(empirical_copula(inches, points)[0], both))

# Compare with the solution above.
assert [both, width, length, smallest] == [3 / 5, 3 / 5, 3 / 5, 0]
```

### Results and example visualizations

The program prints:

```text
both in the lower half: 0.6
width alone: 0.6, length alone: 0.6, product: 0.36
both in the lowest fifth: 0.0
same result in inches: True
```

The numbers agree with the solution above.

```{figure} assets/empirical_copula_example.svg
:alt: Left, the positions of the five leaves, each with its number. Leaves 2, 4, and 5 lie in the shaded square up to one half, leaf 5 exactly at its corner. Leaves 1 and 3 lie at the upper right. Right, the whole empirical copula as a map of 36 cells with steps at the multiples of one sixth. The cells at the left and the lower edge contain 0. The numbers grow from 0 near the lower left corner to 1 at the upper right, in steps of 0.2. The cell that starts at one half in both directions contains 0.6.

Left: the positions and the question. Right: the result for every point.
```

**How to read the figure.** On the right, all points within one cell give the same result. A cell
includes its left and its lower edge. So the point (1/2, 1/2) belongs to the cell with 0.6.

## Advanced example: which two wind farms fail together?

### Problem statement

A town buys power from the wind farm North and wants a second one as a reserve. South and East are
available. The town knows the daily energy of all three for 1,000 days. *Which second farm is less often
weak on the days on which North is weak?* "Weak" means: among the lowest 10% of its own days.

In the simple example, there were five rows and one question. Here, the trap is the usual shortcut: to
choose the farm with the smaller correlation. The data are simulated, so we know the truth.

### Mathematical setup

The rows are $n = 1000$ days, and the three columns are the energies in megawatt-hours. The farms have
different sizes, so values cannot be compared, but positions can. The questions are

$$
C_{\text{North, South}}(t, t) \quad \text{and} \quad C_{\text{North, East}}(t, t)
\quad \text{for } t = 0.5, \; 0.1, \; 0.05, \; 0.01 .
$$

Multiplied by 1,000, this is a number of days. For independent farms, it is $1000 \, t^2$.

### Step-by-step mathematical solution

*The simulated relation.* North and South follow a *Clayton copula* with the parameter 2,

$$
C(u, v) = \left( u^{-2} + v^{-2} - 1 \right)^{-1/2} .
$$ (ec-clayton)

It relates low values more strongly than high ones. North and East follow the same copula with low and
high exchanged. So both pairs have the same true correlation of the ranks, 0.68.

*True values.* For South, put $u = v = 0.1$ into {eq}`ec-clayton`: $(100 + 100 - 1)^{-1/2} = 0.0709$,
which is 71 of 1,000 days. For East, a day is weak for both if the exchanged values are both above 0.9.
Of all days, 10% are above 0.9 in the first variable and 10% in the second, so

$$
\begin{aligned}
P(U > 0.9 , \; V > 0.9) &= 1 - 0.9 - 0.9 + C(0.9, 0.9) \\
&= -0.8 + \left( 2 \cdot 0.9^{-2} - 1 \right)^{-1/2} = 0.0250 ,
\end{aligned}
$$

or 25 days. Independent farms would have 10 such days.

*Random error.* The program repeats the whole study 1,000 times with new days. The range that contains
95% of the results shows what a single study can say.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import empirical_copula


def draw_partner(first, chance):
    """Draw the second position of a Clayton copula with the parameter 2."""
    return ((chance ** (-2 / 3) - 1) / first**2 + 1) ** -0.5


def draw_days(generator, count=1_000):
    """Simulate the daily energy of North, South, and East."""
    north, one, two = generator.random((3, count))
    south = draw_partner(north, one)
    east = 1 - draw_partner(1 - north, two)
    return np.column_stack([800 * north**0.8, 300 * south**0.6, 450 * east**0.7])


positions = np.array([0.5, 0.1, 0.05, 0.01])
ones = np.ones(len(positions))
points = {
    "South": np.column_stack([positions, positions, ones]),
    "East": np.column_stack([positions, ones, positions]),
}

days = draw_days(np.random.default_rng(10))
ranks = days.argsort(axis=0).argsort(axis=0)
correlation = np.corrcoef(ranks, rowvar=False)[0]
print(f"correlation of the ranks with North: South {correlation[1]:.2f}, East {correlation[2]:.2f}")

generator = np.random.default_rng(11)
repeated = [draw_days(generator) for _ in range(1_000)]
results, ranges = {}, {}
print("days on which both are weak, of 1,000")
print("farm   position  independent  found  95% of the repetitions")
for farm, asked in points.items():
    results[farm] = len(days) * empirical_copula(days, asked)
    all_results = [len(days) * empirical_copula(table, asked) for table in repeated]
    ranges[farm] = np.quantile(all_results, [0.025, 0.975], axis=0)
    for position, found, low, high in zip(positions, results[farm], *ranges[farm], strict=True):
        independent = len(days) * position**2
        print(f"{farm:5} {position:9} {independent:12.1f} {found:6.0f}  {low:8.0f} to {high:.0f}")
```

### Results and example visualizations

The program prints:

```text
correlation of the ranks with North: South 0.66, East 0.70
days on which both are weak, of 1,000
farm   position  independent  found  95% of the repetitions
South       0.5        250.0    377       364 to 392
South       0.1         10.0     69        64 to 78
South      0.05          2.5     36        30 to 40
South      0.01          0.1      7         5 to 9
East        0.5        250.0    380       363 to 391
East        0.1         10.0     25        17 to 32
East       0.05          2.5      9         3 to 11
East       0.01          0.1      0         0 to 2
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/copulas.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/empirical_copula_data.svg
:alt: Two scatter plots of 1,000 days. Left, North from 0 to 800 and South from 0 to 300 megawatt-hours: the points form a narrow tip at the lower left and spread widely at the upper right. 69 days lie below both limits. Right, North and East from 0 to 450: the points spread widely at the lower left and form a narrow tip at the upper right. 25 days lie below both limits.

Daily energy of North with South, and of North with East. The dashed lines are the limits of the lowest 10%.
```

**How to read the figure.** Look at the lower left corner. North and South form a narrow tip there: if
North is weak, South is too. North and East are spread widely in this corner, and form a tip at the upper
right instead.

#### Weak days of both farms

```{figure} assets/empirical_copula_advanced.svg
:alt: Number of days with both farms weak against the limit for weak days, on logarithmic axes. All curves rise to the right. For the lowest 50%, both pairs have about 380 days. To the left they separate. North and South: 69, 36, and 7 days for 10%, 5%, and 1%. North and East: 25 and 9 days for 10% and 5%, and no point for 1%. A dotted line for independent farms lies below both, from 250 to 0.1 days.

Days on which both farms are weak. Points: the study of the town. Lines: the truth. Bars: the range of 95% of the
repeated studies.
```

**How to read the figure.** Both axes are logarithmic. At the position 0.5, the two pairs are equal. The
further left you go, the more they differ. But the bars also become longer: at 0.01, a result for East
can be 0 by chance, which has no place on this axis.

**What this means for the town.**

*Take East as the reserve.* If you look only at the correlation, you would choose South: 0.66 is smaller
than 0.70. But on the 100 weakest days of North, South is weak on 69 and East only on 25. For the lowest
half of all days, there is hardly a difference: 377 and 380. One correlation for all days cannot show
where the relation is strong.

*The difference is not chance.* The ranges for 10% do not overlap: 64 to 78 days against 17 to 32. The
difference between the two correlations is chance: the true values are equal.

*East is not independent either.* Independent farms would share 10 weak days. So East is a better
reserve, and not a perfect one.

*The lowest 1% is uncertain.* The result 0 for East does not mean "never". The true value is 0.3 days of
1,000, or about one day in nine years.

**Before you use this with your own data:**

- Count the rows behind each result. With fewer than about 10, treat it as a hint.
- You cannot repeat your study 1,000 times. But you can divide the data, for example into years, and
  compare the results.
- Neighboring days are similar in real data, and seasons repeat. Both make the error larger than here.
- Choose the limit, such as 10%, before you look at the results. Otherwise, chance will offer you an
  impressive one.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Risks that come together](../../tutorials/tutorial-20-dependent-risks.md): wind and waves that are
  extreme on the same day in the simple notebook, and a check of a model in the advanced one.

## References and Further Reading

Kojadinovic and Yan introduce copulas with real data and explain tests for independence. Czado and Nagler
explain copulas for many variables, and the common extreme values of two variables. Kiriliouk, Segers,
and Tsukahara describe a smooth version of the empirical copula, and how to judge its error by
resampling.

```{footbibliography}
```
