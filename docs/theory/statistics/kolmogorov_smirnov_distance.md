# Kolmogorov–Smirnov distance

## Overview

The Kolmogorov–Smirnov distance is the largest difference between two distribution functions. It
answers a simple question: for which limit do the shares of the values up to this limit differ most, and by how
much?

The input is two samples of one variable, which can have different sizes. The result is one number
between 0 and 1, without a unit.

You need to know what a share of observations is. The [quantiles](quantile.md) are the inverse
view of the same distribution functions.

In Axilentra, the method identifier is `statistics.kolmogorov_smirnov_distance`. The source catalog
entry is [E0366](../../IMPLEMENTATION_PROGRESS.md#e0366).

## Axilentra usage

```python
from axilentra.statistics import kolmogorov_smirnov_distance

assert kolmogorov_smirnov_distance([1, 2], [2, 3]) == 0.5
```

The full signature is `kolmogorov_smirnov_distance(x, y, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_1, \dots, x_n$ | First sample | $n \ge 1$ numbers; shape $(n,)$ | Required |
| `y` | $y_1, \dots, y_m$ | Second sample | $m \ge 1$ numbers in the same unit; shape $(m,)$ | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $\Delta$ | Kolmogorov–Smirnov distance | $0 \le \Delta \le 1$; no unit | — |

## Mathematical formulation

Let $F(t)$ be the share of the values $x_1, \dots, x_n$ that are at most $t$, and $G(t)$ the same share
for $y_1, \dots, y_m$. These are the empirical distribution functions of the samples. The distance is

$$
\Delta = \sup_t |F(t) - G(t)| ,
$$ (ks-definition)

the largest vertical gap between the two functions {footcite:p}`klesov-2013`. The source calls it the
uniform distance.

## Theory and mathematical reasoning

### Only the observed values matter

Between two neighboring values of both samples together, neither function changes. So it is enough to
compare them at each observed value. At a value that occurs several times, count all its copies
first. Otherwise, a difference would appear that no limit $t$ has.

Axilentra counts with whole numbers: $nm \, (F - G)$ is an integer. Only the final division rounds.

### Only the order matters

If the same increasing function is applied to both samples, such as the logarithm, each limit moves,
but the shares do not change. The distance stays the same. The price is that it cannot tell *how far*
apart the values are. Samples that do not overlap always have the distance 1.

### How large is large?

Samples from the same distribution also have a positive distance, and a larger one for small
samples. The number alone therefore says nothing about chance. Divide all observations at random into
two groups of the same sizes, many times, and see how often the distance is as large as the original
one. The advanced example does this.

## Properties, computational characteristics, and limitations

Let $N = n + m$ be the number of all observations.

| Property | Value |
| --- | --- |
| Time | $O(N \log N)$, for sorting |
| Auxiliary memory | $O(N)$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes |

- **Missing values:** the result is `NaN`.
- **Infinite values:** they count as the smallest or the largest values.
- **Precision:** the result is the correctly rounded quotient if $nm < 2^{53}$. Integers beyond
  $2^{53}$ can become equal when they are converted to double precision.
- **Metric:** the distance is symmetric, meets the triangle inequality, and is 0 only for equal shares
  of all values.
- **Tails:** both functions are close to 0 or to 1 in the tails, so differences there are small.
- **Not a test:** the function returns no p-value.

## When, where, and why to use the method

Use the distance when:

- you want one number that is easy to explain: "at most 12 percentage points";
- the unit is arbitrary, or only the order of the values has a meaning.

Avoid it, or take care, when:

- the size of a shift matters. Use the [Cramér distance](cramer_distance.md);
- the values of one sample are rounded. The distance can be large although each value changed only a
  little. Use the [Lévy distance](levy_distance.md);
- the tails matter. Use the [Anderson–Darling criterion](anderson_darling_criterion.md).

## Illustrations of the theory

```{figure} assets/kolmogorov_smirnov_distance_definition.svg
:alt: Two plots of pairs of distribution functions with a vertical line at the largest gap. Left, a shift by one standard deviation, with the gap 0.38 in the middle. Right, the same center but three times the spread, with two gaps of 0.24, one on each side of the center.

Left: a shifted normal distribution. The largest gap is halfway between the centers. Right: the same
center, but three times the spread. The functions cross in the center, and there is a largest gap on
each side.
```

The figures on this page are calculated from constructed values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/comparison_methods.py).

## Worked practical example

### Problem statement

Three parcels of carrier A arrived after 1, 2, and 4 days. Two parcels of carrier B arrived after 2
and 3 days. For which number of days do the shares of delivered parcels differ most? The data are constructed for
this example.

### Mathematical setup

Here $n = 3$ and $m = 2$. Evaluate $F$ and $G$ at each observed number of days, and apply
{eq}`ks-definition`.

### Step-by-step mathematical solution

| Days $t$ | $F(t)$, carrier A | $G(t)$, carrier B | $F(t) - G(t)$ |
| --- | --- | --- | --- |
| 1 | $1/3$ | $0$ | $1/3$ |
| 2 | $2/3$ | $1/2$ | $1/6$ |
| 3 | $2/3$ | $1$ | $-1/3$ |
| 4 | $1$ | $1$ | $0$ |

The largest magnitude is $\Delta = 1/3$, after one day and after three days. The value 2 occurs in both
samples. Both steps are counted before the functions are compared.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import kolmogorov_smirnov_distance

carrier_a, carrier_b = [1, 2, 4], [2, 3]

distance = kolmogorov_smirnov_distance(carrier_a, carrier_b)
print(f"distance: {distance:.4f}")

assert math.isclose(distance, 1 / 3)
```

### Results and example visualizations

The program prints:

```text
distance: 0.3333
```

```{figure} assets/kolmogorov_smirnov_distance_example.svg
:alt: Step functions of both carriers from 0 to 5 days. Vertical lines mark the gap of one third between 1 and 2 days, where carrier A is higher, and between 3 and 4 days, where carrier B is higher.

Shares of the delivered parcels. The vertical lines show the two largest gaps.
```

**How to read the figure.** Choose a number of days and compare the heights of the two lines. After one day,
carrier A has delivered a third of its parcels and carrier B none. After three days, carrier B is ahead by a
third. The distance reports the size of the gap, but not who is ahead or when.

## Advanced example: the smaller distance is the stronger evidence

### Problem statement

A company tests a new delivery route. In a pilot, 15 deliveries on each route are measured. Later, 2000
deliveries on each route are measured. Which of the two comparisons shows that the routes differ?

The simple example only described the data. Here, the question is whether a distance is more than chance. The data are simulated,
so the truth is known: the pilot was drawn from equal distributions, and in the full study the new
route takes 0.3 minutes longer.

### Mathematical setup

Compute {eq}`ks-definition` for both studies. If the routes do not differ, the assignment of the deliveries
to the routes means nothing. So divide all deliveries of a study at random 199 times. The share of
distances that are at least as large as the observed one, including itself, tells how unusual it is.

### Step-by-step mathematical solution

*Why small samples have large distances.* With 15 deliveries per route, $F$ and $G$ move in steps of
$1/15 = 0.067$. The gap 0.467 of the pilot needs only seven deliveries more on one side. With 2000 deliveries,
the same gap needs 933.

*How chance shrinks.* The standard deviation of a share of $n$ observations is at most $1/(2\sqrt{n})$. From 15 to 2000
observations, it shrinks by the factor $\sqrt{2000/15} \approx 12$.

### Reproduction with Python and Axilentra

```python
import random

from axilentra.statistics import kolmogorov_smirnov_distance

generator = random.Random(3)


def measure(count, mean):
    return [generator.gauss(mean, 2) for _ in range(count)]


def test(x, y, repeats=199):
    """Compare the distance with those of random divisions of the same values."""
    observed = kolmogorov_smirnov_distance(x, y)
    pooled, by_chance = x + y, []
    for _ in range(repeats):
        generator.shuffle(pooled)
        by_chance.append(kolmogorov_smirnov_distance(pooled[: len(x)], pooled[len(x) :]))
    share = (1 + sum(value >= observed for value in by_chance)) / (repeats + 1)
    return observed, by_chance, share


# Durations in minutes of the old and the new route.
studies = {
    "pilot, 15 each": (measure(15, 20), measure(15, 20)),
    "full, 2000 each": (measure(2000, 20), measure(2000, 20.3)),
}
results = {name: test(old, new) for name, (old, new) in studies.items()}
for name, (observed, by_chance, share) in results.items():
    chance = sum(by_chance) / len(by_chance)
    print(f"{name:15}  distance {observed:.3f}, by chance {chance:.3f}, share {share:.3f}")
```

### Results and example visualizations

The program prints:

```text
pilot, 15 each   distance 0.467, by chance 0.279, share 0.055
full, 2000 each  distance 0.069, by chance 0.028, share 0.005
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/kolmogorov_smirnov_distance_data.svg
:alt: Two plots of distribution functions of durations. Left, 15 deliveries per route: rough steps with a wide gap in the middle. Right, 2000 deliveries per route: two smooth lines that lie close together.

Shares of the deliveries that took at most the given time.
```

**How to read the figure.** On the left, the lines are far apart, but each step is one delivery. On the right,
the lines almost touch, and one of them is almost always a little lower.

#### The tests

```{figure} assets/kolmogorov_smirnov_distance_advanced.svg
:alt: Two rows. For the pilot, gray points of random divisions spread from 0.13 to 0.67, and the observed distance 0.47 is larger than almost all of them. For the full study, the gray points lie below 0.06, and the observed distance 0.07 is to the right of all of them.

Observed distances and those of 199 random divisions.
```

**What this means for the decision.** The full study shows a difference: no random division reaches its
distance. The pilot has a distance almost seven times as large, but 10 of the 199 random divisions
reach it as well. This is weak evidence, and here the routes were in fact equal. Whether 0.3 minutes
matter is another question, which no distance answers.

**Before you use this with your own data:**

- Never compare distances of samples with different sizes directly.
- Random divisions assume independent observations.
- With many observations, tiny differences become visible. Look at the size of the shift too.

## Tutorials

This tutorial compares the methods in practice, with a simple and an advanced notebook:

- [Choosing how to compare two samples](../../tutorials/tutorial-11-comparing-distributions.md):
  how to choose between the distances, and what each of them overlooks.

## References and Further Reading

Klesov and Steinebach define the distance between two distribution functions. The properties for samples follow
from the definition, as shown above.

```{footbibliography}
```
