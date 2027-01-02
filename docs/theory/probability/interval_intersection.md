# Interval intersection

## Overview

Several sources give a range for the same quantity: three witnesses say when a car passed, or three
laboratories report the content of a metal. Which values agree with all of them? The intersection is the
range that belongs to every given interval. It starts at the largest lower end and stops at the smallest
upper end. If the first lies above the second, no value agrees with all sources.

The input is a list of lower ends and a list of upper ends. The result is one interval. An impossible
combination is marked by `NaN` ("not a number") at both ends, and not by an error as in [interval
probability expectation](interval_probability_expectation.md), because a table can contain many quantities
and one contradiction must not stop the others.

The calculation is very simple. The difficult part is what the result means. If each interval contains
the true value with a probability of 95%, the intersection contains it with a *smaller* probability. And
a narrow intersection is often a sign of disagreement, not of precision. The theory section explains
both.

You need the idea of an interval. For the statistical part, you need to know what a confidence interval
is; the page explains it briefly.

In Axilentra, the method identifier is `probability.interval_intersection` and the source catalog entry
is [E0144](../../IMPLEMENTATION_PROGRESS.md#e0144).

## Axilentra usage

```python
from axilentra.probability import interval_intersection

common = interval_intersection(lower=[1, 2, 0], upper=[5, 6, 4])
assert (common.lower, common.upper) == (2.0, 4.0)
```

The full signature is `interval_intersection(lower, upper, *, axis=0, backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0 and is part of every installation.

**Many quantities at once.** In a table, each row is a source and each column a quantity. If it is the
other way round, use `axis=1`. An empty intersection in one column does not stop the others:

```python
import numpy as np

table = interval_intersection([[0, 0], [1, 5]], [[2, 4], [3, 6]])
assert np.isnan(table.lower).tolist() == [False, True]
assert (table.lower[0], table.upper[0]) == (1.0, 2.0)
```

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `lower` | $l_1, \dots, l_K$ | Lower ends of the $K$ intervals | At least one dimension. Minus infinity means "no lower limit". `NaN` marks an empty or unknown interval | Required |
| `upper` | $u_1, \dots, u_K$ | Upper ends | The same shape as `lower`, with $l_k \le u_k$. Plus infinity means "no upper limit" | Required |
| `axis` | Not applicable | Direction in which the intervals of one quantity follow each other | Integer; negative values count from the end | `0`: one column for each quantity |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| `result.lower` | $L$ | Lower end of the intersection, or `NaN` | `float`, or an array without `axis`; unit of the data | Not applicable |
| `result.upper` | $U$ | Upper end of the intersection, or `NaN` | As `result.lower` | Not applicable |

## Mathematical formulation

All intervals are *closed*: their ends belong to them. With

$$
L = \max_{k} l_k , \qquad U = \min_{k} u_k ,
$$ (interval-ends)

the intersection is

$$
\bigcap_{k=1}^{K} [l_k, u_k] = \begin{cases} [L, U] & \text{for } L \le U , \\ \text{empty} & \text{for } L > U . \end{cases}
$$ (interval-definition)

In words: a number $x$ belongs to all intervals if it is at least as large as every lower end and at
most as large as every upper end. The first condition is $x \ge L$, and the second is $x \le U$. This is
already the complete proof.

Two intervals that only touch, such as $[0, 1]$ and $[1, 2]$, have the common number 1, so the result is
$[1, 1]$.

## Theory and mathematical reasoning

### How sure is the result?

A *confidence interval* with the level 95% comes from a procedure that contains the true value in 95% of
all repetitions of the experiment. Let the interval $k$ miss the true value with a probability of at
most $\alpha_k$.

The intersection contains the true value only if *every* interval does. It misses the value as soon as a
single interval misses it. The probability that at least one of several events happens is at most the
sum of their probabilities. So

$$
\text{probability that the intersection contains the true value} \ge 1 - \sum_{k=1}^{K} \alpha_k .
$$ (interval-bonferroni)

This *Bonferroni inequality* holds also if the intervals are related, for example if two laboratories
use the same sample. Gasparin and Ramdas give it for equal levels and note that it says little for a
large $K$ {footcite:p}`gasparin-2024`.

If the intervals are independent, the probability is the product of the single ones. In both cases, it
is not above the level of the weakest interval. For intervals with the level 95%:

| Intervals $K$ | Guaranteed at least | Exactly, if independent | Intersection empty |
| --- | --- | --- | --- |
| 1 | 95% | 95% | never |
| 2 | 90% | 90.3% | 0.6% |
| 3 | 85% | 85.7% | 1.5% |
| 5 | 75% | 77.4% | 4.4% |
| 10 | 50% | 59.9% | 14.6% |

The last column holds for independent measurements with a normal distribution and the same known
standard error. An empty intersection can therefore occur although no source made a mistake. Its
probability is at most $\sum \alpha_k$, by the same argument as above: if all intervals contained the
true value, the intersection could not be empty.

### How to reach a chosen level

Use wider intervals from the start. If each of the $K$ intervals has the level $1 - \alpha / K$, then
{eq}`interval-bonferroni` guarantees $1 - \alpha$ for the intersection. For three intervals and 95%,
each one needs the level 98.33%. For a normal distribution, this means 2.39 instead of 1.96 standard
errors on each side.

### Why a narrow intersection is not a precise result

Intervals of a fixed width give a narrow intersection only if they are shifted against each other, so
that they barely overlap. But then at least one of them is probably far from the truth. A wide
intersection arises if all sources agree. So, in this situation, a *wide* result is more trustworthy
than a narrow one, which is the opposite of what most readers expect. The advanced example shows it with
numbers.

Morey and others describe the general mistake, reading the width of a confidence interval as precision,
as the "precision fallacy". They also discuss empty intervals (page 116): some authors read them as a
sign that the model does not fit, but an empty interval does not mean a very precise result
{footcite:p}`morey-2016`.

### Order, repetition, and missing information

The order of the intervals does not matter, and a repeated interval changes nothing. You can intersect
in steps: first two intervals, then the result with the third one. An empty result, with `NaN` at both
ends, stays empty in the next steps.

A source without any information is the interval from minus infinity to plus infinity. It also changes
nothing. Do not use `NaN` for it, because `NaN` means "empty or unknown" and makes the result `NaN`.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | Proportional to the number of intervals |
| Auxiliary memory | Proportional to the number of intervals |
| Input dimensions | 1 or more |
| Processes arrays in bulk | Yes, all quantities at once |

- **Rounding:** the function only compares numbers, so it adds no rounding error, except for integers
  above $2^{53}$, which `float` cannot hold exactly. But the ends themselves can be rounded. The
  intervals $[0, 0.3]$ and $[0.1 + 0.2, 1]$ should touch, but the result is `NaN`, because in double
  precision `0.1 + 0.2` is slightly larger than `0.3`. The function has no tolerance, as a suitable one
  depends on the data. If needed, widen the intervals first.
- **Swapped ends:** if a lower end exceeds its upper end, the function raises `ValueError` for the whole
  call. Otherwise, swapped columns would look like sources that disagree.
- **Intervals without a number:** a lower end of plus infinity, or an upper end of minus infinity,
  raises `ValueError`.
- **`NaN`:** one `NaN` makes both ends of the result for this quantity `NaN`. Other quantities are not
  affected.
- **One interval:** the result is the interval itself. Without any interval, the function raises
  `ValueError`.
- **One wrong source:** it is enough to empty the intersection or to move it away from the truth. The
  method is not robust.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *"All intervals have 95%, so the intersection has 95%."* See the table above.
- *"The intersection is narrow, so we know the value precisely."* It is often the opposite.
- *"The intersection is empty, so one source made a mistake."* It can be chance. For 10 correct
  procedures with the level 95%, it happens in about 15% of the cases.
- *Passing the intervals as pairs.* For $[14, 18]$ and $[16, 20]$, the call
  `interval_intersection([14, 18], [16, 20])` is wrong. The function reads the intervals $[14, 16]$ and
  $[18, 20]$ and returns `NaN`. Pass all lower ends first, then all upper ends:
  `interval_intersection([14, 16], [18, 20])` gives $[16, 18]$.
- *Forgetting `axis=1`.* If each row of the tables is a quantity and each column a source, the default
  compares different quantities. The result is often `NaN`. Check that the result has one entry for each
  quantity.
- *Reading `NaN` as disagreement without a check.* Both mistakes above look exactly like sources that
  contradict each other, and the function cannot notice them.
- *Intervals for different quantities*, such as the mean of a group and a single member. Their
  intersection has no meaning.

## When, where, and why to use the method

Use the intersection when:

- the limits are certain, such as physical limits, technical tolerances, or time windows. The result is
  then certain, too;
- you need a range that agrees with all sources, and you want to notice if there is none;
- the intervals may be related, and a simple guarantee is enough. Widen them first.

Avoid it, or take care, when:

- you have independent measurements of the same quantity with known standard errors. Their weighted
  mean, with weights proportional to 1 divided by the squared standard error, is better: its interval
  keeps the level and never becomes empty. The advanced example compares both;
- there are many sources. The guarantee {eq}`interval-bonferroni` becomes weak, or the intervals very
  wide;
- some sources may be wrong. Gasparin and Ramdas describe a vote instead: keep the values that more than
  half of the intervals contain {footcite:p}`gasparin-2024`. Axilentra does not contain this method.

## Illustrations of the theory

```{figure} assets/interval_intersection_definition.svg
:alt: Two plots. Left, three pairs of intervals. In the first, they overlap from 1 to 2. In the second, they touch at 1. In the third, there is a gap between them, and the intersection is empty. Right, the probability of containing the true value against the number of intervals from 1 to 10. For intervals with 95%, it falls to 60% if they are independent, and the guarantee falls to 50%. For widened intervals, it stays at 95%.

Left: overlapping, touching, and separate intervals. Right: how sure the intersection is.
```

On the left, the thick bar is the intersection. On the right, the lines for intervals with 95% fall with
every additional source. The line for widened intervals stays just above 95%.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py).

## Worked practical example

### Problem statement

Three witnesses remember when a car passed, in minutes after noon. The first says between 1 and 5, the
second between 2 and 6, and the third between 0 and 4. When can the car have passed, if all are right? A
fourth witness says between 5 and 7. Does this fit? The numbers are constructed for this example.

### Mathematical setup

There are $K = 3$ intervals with $l = (1, 2, 0)$ and $u = (5, 6, 4)$.

### Step-by-step mathematical solution

*Three witnesses.* By {eq}`interval-ends`,

$$
L = \max(1, 2, 0) = 2 , \qquad U = \min(5, 6, 4) = 4 .
$$

Because $2 \le 4$, the car passed between 2 and 4 minutes after noon. The start comes from the second
witness and the end from the third.

*Four witnesses.* Now $L = \max(1, 2, 0, 5) = 5$ and $U = \min(5, 6, 4, 7) = 4$. Because $5 > 4$, no
time agrees with all four. At least one witness is wrong, but the calculation does not say which one.

### Reproduction with Python and Axilentra

```python
from axilentra.probability import interval_intersection

common = interval_intersection([1, 2, 0], [5, 6, 4])
print("all three:", common)
print("a fourth witness:", interval_intersection([1, 2, 0, 5], [5, 6, 4, 7]))

# Compare with the solution above.
assert (common.lower, common.upper) == (2, 4)
```

### Results and example visualizations

The program prints:

```text
all three: Interval(lower=2.0, upper=4.0)
a fourth witness: Interval(lower=nan, upper=nan)
```

The numbers agree with the solution above.

```{figure} assets/interval_intersection_example.svg
:alt: Four horizontal bars for the witnesses: 1 to 5, 2 to 6, 0 to 4, and 5 to 7 minutes. A shaded area from 2 to 4 is covered by the first three bars. The fourth bar starts at 5, to the right of the area.

The data are the four statements. The shaded area is the intersection of the first three.
```

**How to read the figure.** Move a vertical line from left to right. Between 2 and 4, it crosses the
bars of the first three witnesses. There is no place where it crosses all four: the fourth bar begins
only after the third has ended.

## Advanced example: three laboratories measure the same alloy

### Problem statement

Three laboratories measure the copper content of each alloy and report intervals with the level 95%. An
engineer uses the intersection as the final result and writes "95%" next to it. *Is this correct? And
can the results with a very narrow intersection be trusted most?*

In the simple example, the limits were taken as certain. Here, each interval can miss the truth. The
trap is that a narrow result looks good.

The data are simulated: 100,000 alloys, independent laboratories without offsets, and errors with a
normal distribution. All numbers are in units of the standard error, and the true value is set to 0.

### Mathematical setup

A laboratory with the result $x$ reports $[x - z, x + z]$. For the level 95%, $z = 1.96$. Compare this
with widened intervals: for $K = 3$ and the level $1 - 0.05 / 3$, $z = 2.394$.

With the results $x_1, x_2, x_3$, the intersection is $[\max x - z, \min x + z]$. If it is not empty,
its width is

$$
2z - (\max x - \min x) .
$$ (interval-width)

So the width shows only how well the laboratories agree. The more they differ, the narrower the
intersection.

### Step-by-step mathematical solution

*A small instance.* Take two alloys with the true value 0 and three results each:

| Results | Largest minus smallest | Intersection with $z = 1.96$ | Width | Contains 0 |
| --- | --- | --- | --- | --- |
| $-0.5, 0.2, 0.6$ | 1.1 | $[-1.36, 1.46]$ | 2.82 | Yes |
| $-1.1, 0.4, 2.3$ | 3.4 | $[0.34, 0.86]$ | 0.52 | No |

The second alloy has the narrow result, and it is wrong: the third laboratory was unlucky and cut off
the truth.

*Expected level.* The laboratories are independent, so the intersection contains the truth with the
probability $0.95^3 = 85.7\%$. For the widened intervals, it is $(1 - 0.05/3)^3 = 95.1\%$.

### Reproduction with Python and Axilentra

```python
from statistics import NormalDist

import numpy as np

from axilentra.probability import interval_intersection

laboratories, alloys = 3, 100_000
generator = np.random.default_rng(5)
# Errors in units of the known standard error; the true value of every alloy is 0.
measured = generator.normal(size=(laboratories, alloys))


def describe(name, level):
    half = NormalDist().inv_cdf((1 + level) / 2)
    common = interval_intersection(measured - half, measured + half)
    empty = np.isnan(common.lower)
    covered = (common.lower <= 0) & (common.upper >= 0)
    width = common.upper - common.lower
    print(
        f"{name:12} {level:7.2%}  {covered.mean():14.1%}  {empty.mean():5.2%}  "
        f"{np.nanmean(width):10.2f}"
    )
    return common, covered, width


print("intervals      level  contain truth  empty  mean width")
common, covered, width = describe("as reported", 0.95)
describe("widened", 1 - 0.05 / laboratories)

print("width of the intersection   share   contain truth")
for low, high in ((0, 0.5), (0.5, 1), (1, 2), (2, 3), (3, 4)):
    chosen = (width >= low) & (width < high)
    print(f"{low:4} to {high:3}  {chosen.mean():20.1%}  {covered[chosen].mean():14.1%}")

half = 1.96 / np.sqrt(laboratories)
mean = measured.mean(axis=0)
covered_by_mean = np.mean(np.abs(mean) <= half)
print(f"interval around the mean: width {2 * half:.2f}, contains truth {covered_by_mean:.1%}")
```

### Results and example visualizations

The program prints:

```text
intervals      level  contain truth  empty  mean width
as reported   95.00%           85.9%  1.52%        2.27
widened       98.33%           95.1%  0.21%        3.10
width of the intersection   share   contain truth
   0 to 0.5                  2.6%           17.7%
 0.5 to   1                  5.5%           45.8%
   1 to   2                 26.6%           79.0%
   2 to   3                 43.1%           95.9%
   3 to   4                 20.6%           99.4%
interval around the mean: width 2.26, contains truth 95.0%
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/interval_intersection_data.svg
:alt: The intervals of three laboratories for the first 24 alloys, drawn as thin vertical lines around the true value 0, with the intersection as a thick bar. The bars have very different heights. Most of them contain 0. The bars of the alloys 17 and 24 are short and miss 0, and the alloy 23 has no bar.

The first 24 of the 100,000 alloys. Thin lines: the three intervals. Thick bars: the intersections.
```

**How to read the figure.** All thin lines have the same length. Where the three lines of an alloy are
at nearly the same height, the thick bar is long. Where they are shifted, it is short. The dashed line
is the truth, and a bar should cross it. The bars of the alloys 17 and 24 are short and miss it. For the
alloy 23, the intersection is empty.

#### Width and truth

```{figure} assets/interval_intersection_advanced.svg
:alt: Two bar charts. Left, the share of intersections that contain the true value for five classes of their width: 18% for a width below 0.5, 46% from 0.5 to 1, 79% from 1 to 2, 96% from 2 to 3, and 99% from 3 to 4. Right, the share that contains the true value for the reported intervals, 86%, the widened ones, 95%, and the interval around the mean, 95%.

Left: the narrower the intersection, the less often it is right. Right: three ways to combine the
laboratories.
```

**How to read the figure.** The dashed line marks 95%. On the left, compare the bars from the narrowest
class to the widest. If the width did not matter, all bars would have the same height.

**What this means for the engineer.**

- "95%" is wrong. The intersection contains the truth in only 86% of the cases.
- The narrowest results are the worst. Below a width of 0.5, four of five are wrong. They should be
  measured again, not trusted most.
- In 1.5% of the cases, the intersection is empty, although no laboratory made a mistake.
- Widened intervals keep the promise, but the result is 3.10 wide on average.
- The interval around the mean of the three results is best here: it has the width 2.26 and contains the
  truth in 95% of the cases. It requires independent laboratories without offsets.

**Before you use this with your own data:**

- Ask what the intervals mean: certain limits, or limits with a probability?
- Decide the level of the final result first, and ask for intervals with the level $1 - \alpha / K$.
- Look at narrow and empty results separately. They show that the sources disagree.
- If the sources are independent and have known standard errors, use a weighted mean instead.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Combining several models](../../tutorials/tutorial-17-combining-models.md): the temperatures on which
  three weather services agree, and a day without any.

## References and Further Reading

Gasparin and Ramdas discuss the intersection and its guarantee on page 3 of the preprint, and then other
ways to merge related intervals. Morey and others explain in detail what the width of a confidence
interval does not say. The formula for the ends follows directly from the definition of an interval.

```{footbibliography}
```
