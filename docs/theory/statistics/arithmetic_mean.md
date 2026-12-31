# Arithmetic mean

## Overview

The arithmetic mean, often called the *average*, describes a set of numbers by
one central value. It is the value each item would have if the total were
shared equally: three people with 1, 2, and 6 coins have 9 coins together,
which is 3 coins each.

The input is a collection of real numbers. The result is one real number in
the same units. It is a measure of location: it says where the data are, not
how widely they are spread.

You need only addition, division, and the summation sign
$\sum_{i=1}^{n} x_i = x_1 + x_2 + \dots + x_n$. The sections on statistical
interpretation also use the expected value and variance of a random variable.

In Axilentra, the method identifier is `statistics.mean` and the source catalog
entry is [E0273](../../IMPLEMENTATION_PROGRESS.md#e0273).

## Axilentra usage

```python
from axilentra.statistics import mean

result = mean([1, 2, 6])
assert result == 3.0
```

The full signature is `mean(values, *, axis=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The
function is available from version 0.2.0.

The default backend is `"native"`. Both backends are part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_n$ | Numbers to average | $n \ge 1$ real numbers in the same units; any shape with the `"numpy"` backend, one dimension with `"native"` | Required |
| `axis` | Not applicable | Array axis along which the index $i$ runs | An existing axis; negative numbers count from the last | `None`: all values form one sample |
| `backend` | Not applicable | Implementation that performs the calculation | `"native"` or `"numpy"` | `None`: `"native"` |
| Return value | $\bar{x}$ | Arithmetic mean | Units of $x_i$; a `float`, or an array with one mean per remaining position | — |

The symbol $n$ is the number of averaged values. It is not an argument: the
function counts the values. All values have equal weight.

## Mathematical formulation

For real numbers $x_1, \dots, x_n$ with $n \ge 1$, the arithmetic mean is

$$
\bar{x} = \frac{1}{n} \sum_{i=1}^{n} x_i .
$$ (mean-definition)

In words: add all values, then divide by how many there are
{footcite:p}`nist-handbook`. The mean of no values is undefined, because it would
require division by zero.

For a matrix with entries $x_{ij}$, $m$ rows, and $n$ columns, averaging along
axis 0 gives one mean per column, and along axis 1 one mean per row:

$$
\bar{x}_{\cdot j} = \frac{1}{m} \sum_{i=1}^{m} x_{ij},
\qquad
\bar{x}_{i \cdot} = \frac{1}{n} \sum_{j=1}^{n} x_{ij} .
$$

A dot marks the index that was averaged.

## Theory and mathematical reasoning

### Deviations balance

The deviations $x_i - \bar{x}$ always add up to zero. By
{eq}`mean-definition`, $\sum x_i = n\bar{x}$, so

$$
\sum_{i=1}^{n} (x_i - \bar{x}) = n\bar{x} - n\bar{x} = 0 .
$$

If equal weights are placed at the values on a number line, the mean is the
point where the line balances.

### The mean minimizes squared deviations

Suppose one number $c$ must represent all values, and the cost of a poor
choice is the sum of squared deviations $S(c) = \sum (x_i - c)^2$. Write
$x_i - c = (x_i - \bar{x}) + (\bar{x} - c)$ and expand the square:

$$
S(c) = \sum_{i=1}^{n} (x_i - \bar{x})^2
     + 2(\bar{x} - c) \sum_{i=1}^{n} (x_i - \bar{x})
     + n(\bar{x} - c)^2 .
$$

The middle term is zero because the deviations balance. The first term does
not depend on $c$, and the last is smallest, namely zero, only for
$c = \bar{x}$. The mean is therefore the unique least-squares center. This also
explains its sensitivity to extreme values: a deviation twice as large costs
four times as much.

### Shifting, scaling, and combining

Substituting $a + b x_i$ into {eq}`mean-definition` gives the mean
$a + b\bar{x}$, so a change of units changes the mean in the same way as the
data. Means of separate groups of sizes $n_1$ and $n_2$ combine with weights:

$$
\bar{x} = \frac{n_1 \bar{x}_1 + n_2 \bar{x}_2}{n_1 + n_2} .
$$

The plain average of two group means is correct only if the groups have equal
size.

### Sample and population

The mean of data is a calculation, not an estimate, and needs no assumptions.
Assumptions matter when it is used to learn about an unknown population mean
$\mu$. Let $X_1, \dots, X_n$ be random variables, each with expected value
$\mu$. Because expectation is linear,

$$
\operatorname{E}[\bar{X}] = \frac{1}{n} \sum_{i=1}^{n} \operatorname{E}[X_i] = \mu .
$$

The sample mean is thus *unbiased*. If the variables are also uncorrelated and
have the same finite variance $\sigma^2$, variances add, and

$$
\operatorname{Var}(\bar{X}) = \frac{1}{n^2} \sum_{i=1}^{n} \operatorname{Var}(X_i)
= \frac{\sigma^2}{n} .
$$

Four times as many observations halve the standard deviation of the mean. This
fails for positively correlated data, such as closely spaced measurements of a
slowly changing quantity: then more data help less. Neither formula removes a
systematic error that all observations share.

### Rounding

Computers round. In IEEE 754 double precision, one addition or division gives
the exact result times $1 + \delta$ with $|\delta| \le u = 2^{-53}$, unless it
overflows or a quotient is subnormal. If no value takes part in more than $k$
rounded additions, the computed sum is $\sum x_i (1 + \theta_i)$, where each
$1 + \theta_i$ is a product of at most $k$ such factors. To first order in $u$,

$$
\left| \text{computed sum} - \sum_{i=1}^{n} x_i \right|
\le k u \sum_{i=1}^{n} |x_i| .
$$ (sum-error)

Adding the values one after another gives $k = n - 1$. Adding them in pairs, then
adding the pair sums in pairs, and so on, gives $k = \log_2 n$ when $n$ is a
power of two {footcite:p}`higham1993` (equations 2.6 and 3.6).

The bound depends on the sum of *magnitudes*. Dividing it by the size of the sum
shows that the relative error is at most about $kuR$, where

$$
R = \frac{\sum_{i=1}^{n} |x_i|}{\left| \sum_{i=1}^{n} x_i \right|} .
$$

$R$ is the condition number of summation {footcite:p}`higham1993` (section 2). It is
1 if all values have the same sign. If large positive and negative values
cancel, $R$ is large, and a small relative error is not guaranteed. The two backends deal with this differently:

- `"native"` uses Python's `math.fsum`, which avoids loss of precision by
  tracking several partial sums {footcite:p}`python-math`. The idea is that a
  sum of floating-point numbers can be stored exactly as a list of numbers
  whose digits do not overlap; adding one more number to such a list is again
  exact {footcite:p}`shewchuk1997` (Theorem 10). Only the final sum and the
  division are rounded.
- `"numpy"` uses `numpy.sum` with double-precision accumulation. NumPy often
  adds in pairs of partial sums {footcite:p}`numpy-sum`. Then $k$ grows like
  $\log_2 n$ rather than $n$. Its documentation limits this improvement to
  sums along the fast axis in memory; along other axes, $k$ can be close to
  $n$.

## Properties, computational characteristics, and limitations

| Property | `"native"` | `"numpy"` |
| --- | --- | --- |
| Time for $n$ values | $O(n)$ | $O(n)$ |
| Auxiliary memory | $O(1)$ | $O(1)$ for NumPy arrays; $O(n)$ to convert other input |
| Input dimensions | 1 | Any number from 1 |
| Processes arrays in bulk | No; each element becomes a Python object | Yes |
| Effect of rounding | Independent of $n$ and of cancellation | Bounded by {eq}`sum-error` |

The time bounds hold in the worst case for values of at most 64 bits. The
memory bounds exclude the output and assume that the result is finite. The
`"native"` list of partial sums stays short because double precision has a
limited exponent range.

- **Precision:** values are converted to double precision first. Integers
  beyond $2^{53}$ can be rounded in that step. `float32` data are not
  accumulated in `float32`, unlike in NumPy by default
  {footcite:p}`numpy-mean`.
- **Missing values:** `NaN` is not skipped. One `NaN` makes the mean `NaN`.
  Remove missing values first if that suits your problem.
- **Infinities:** one kind of infinity gives that infinity; both give `NaN`.
- **Overflow:** if a sum of finite values exceeds about $1.8 \cdot 10^{308}$,
  the function raises `OverflowError`, even if the mean itself would fit.
  Rescale the data in that case.
- **Empty input:** raises `ValueError`.
- **One value:** the mean is that value, and says nothing about variability.
- **Extreme values:** changing one value by $d$ changes the mean by $d/n$, with
  no upper limit. Extreme values in the tails distort the mean
  {footcite:p}`nist-handbook`.
- **Execution:** both backends run on the CPU and need all data in memory.
  There is no streaming interface.

The exact mean always lies between the smallest and largest value, but it need
not be a possible observation: the mean of 1 and 2 children is 1.5. Rounding can
move a computed mean slightly outside this range: `mean([0.1, 0.1, 0.1])` returns
0.10000000000000002.

## When, where, and why to use the method

Use the mean when:

- the total matters, because $n\bar{x}$ recovers it: average cost, consumption,
  or rainfall;
- you repeat a measurement and the errors are random and roughly symmetric. For
  normally distributed data, the mean is an optimal estimator of location
  {footcite:p}`nist-handbook`;
- a later step needs least-squares behavior, such as centering data before
  computing a variance.

Avoid it, or report another measure as well, when:

- the data contain gross errors or a long tail, such as incomes. The median
  or a [trimmed mean](trimmed_mean.md) describes a typical value better. For the Cauchy distribution, the sample
  mean is useless as a typical value {footcite:p}`nist-handbook`;
- values have different importance or precision. Use a weighted mean;
- values are growth factors or ratios that multiply. Use a geometric mean;
- values are codes, ranks, or angles. The mean of the directions 359° and 1° is
  180° by this formula, although both point almost to 0°;
- the data have several separate groups. One center can fall where no data are.

Of these alternatives, Axilentra provides the median, as the
[quantile](quantile.md) at 0.5. Before you use the mean, plot the data or compare
the mean with the median. A large difference is a
sign of asymmetry or extreme values.

To choose a backend, start with the default. Select `"numpy"` for large NumPy
arrays, several dimensions, or means along an axis. Keep `"native"` when large
values nearly cancel and the small remainder matters.

## Illustrations of the theory

```{figure} assets/arithmetic_mean_properties.svg
:alt: Two charts. Left, a parabola of the sum of squared deviations with its minimum of 14 at c equal to 3. Right, the mean of 1, 2 and x rises in a straight line from 3 to 11 as x grows from 6 to 30, while the median stays at 2.

Left: for the values 1, 2, and 6, the sum of squared deviations $S(c)$ is
smallest at the mean, 3. Right: when the third value grows, the mean follows it
without limit, but the median does not move.
```

The curves are calculated from the values named in the figure. The
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/arithmetic_mean.py)
uses `axilentra.statistics.mean`.

## Worked practical example

### Problem statement

A laboratory checks a scale with a reference mass of 100 g. Eight readings, in
grams, are:

$$
100.02,\; 99.98,\; 100.05,\; 100.01,\; 99.97,\; 100.03,\; 100.00,\; 100.02
$$

What does the scale show on average, and by how much does that differ from the
reference? The data are constructed for this example. We assume that the
readings vary at random around one value and contain no gross errors, so the
mean is a suitable summary.

### Mathematical setup

Here $n = 8$ and $x_i$ is reading number $i$ in grams. The question asks for
$\bar{x}$ and for the difference $\bar{x} - 100$. No preprocessing is needed.

### Step-by-step mathematical solution

Add the readings one at a time. All steps are exact in decimal arithmetic:

| $i$ | $x_i$ (g) | Sum so far (g) | $x_i - \bar{x}$ (g) |
| --- | --- | --- | --- |
| 1 | 100.02 | 100.02 | 0.01 |
| 2 | 99.98 | 200.00 | −0.03 |
| 3 | 100.05 | 300.05 | 0.04 |
| 4 | 100.01 | 400.06 | 0.00 |
| 5 | 99.97 | 500.03 | −0.04 |
| 6 | 100.03 | 600.06 | 0.02 |
| 7 | 100.00 | 700.06 | −0.01 |
| 8 | 100.02 | 800.08 | 0.01 |

Divide the total by the number of readings, as in {eq}`mean-definition`:

$$
\bar{x} = \frac{800.08}{8} = 100.01 \text{ g} .
$$

The last column checks the result: the deviations add up to
$0.01 - 0.03 + 0.04 + 0.00 - 0.04 + 0.02 - 0.01 + 0.01 = 0$, as they must.

The difference from the reference is $100.01 - 100 = 0.01$ g. On average, the
scale shows 0.01 g too much. This is smaller than the spread of single
readings, which runs from 99.97 g to 100.05 g. Whether the difference is
systematic or due to chance needs an uncertainty analysis, which the mean alone
does not provide.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import mean

readings = [100.02, 99.98, 100.05, 100.01, 99.97, 100.03, 100.00, 100.02]

average = mean(readings, backend="native")
offset = average - 100
deviations = [reading - average for reading in readings]

print(f"mean:   {average:.2f} g")
print(f"offset: {offset:.2f} g")
print(f"sum of deviations: {abs(math.fsum(deviations)):.2f} g")

# Compare with the solution above. Decimal readings are rounded to binary, so
# allow a few units of the last place of a number near 100, about 1.4e-14.
assert math.isclose(average, 100.01, rel_tol=0, abs_tol=1e-13)
assert math.isclose(offset, 0.01, rel_tol=0, abs_tol=1e-13)
```

The example needs only Axilentra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
mean:   100.01 g
offset: 0.01 g
sum of deviations: 0.00 g
```

The numbers agree with the solution above.

```{figure} assets/arithmetic_mean_example.svg
:alt: Eight readings between 99.97 and 100.05 grams plotted by number. A horizontal line marks their mean at 100.01 grams, just above a dotted line at the 100 gram reference. Vertical lines join each reading to the mean.

The eight readings and their mean. The vertical lines are the deviations; those
above and below the mean balance. The mean lies slightly above the reference
mass.
```

**How to read the figure.** Each point is one reading, and the solid line is their mean. The vertical
lines are the deviations. Those above the line are together as long as those below it, which is what
defines the mean. The dotted line is the reference. The mean lies above it by less than most single
readings differ from the mean, so eight readings do not show clearly that the scale is wrong.

## Advanced example: did the new schedule make deliveries faster?

### Problem statement

A delivery company introduced a new schedule. Before the change, 1000 deliveries took 29.6
minutes on average. After it, 1000 deliveries took 38.4 minutes. Did the schedule make
deliveries slower?

The deliveries went to three regions: the city, the suburbs, and the country. The data are
simulated, so the answer is known: the schedule made every delivery 3 minutes faster. At the
same time, more orders came from the country, where distances are long.

Unlike the simple example, the data consist of groups, and the overall mean answers a different
question than the one asked.

### Mathematical setup

Let region $g$ have $n_g$ of the $n$ deliveries, with the mean $\bar{x}_g$. Its share is
$w_g = n_g / n$. Grouping the sum in {eq}`mean-definition` by region gives

$$
\bar{x} = \sum_g w_g\, \bar{x}_g .
$$ (mean-groups)

The overall mean therefore changes if the times change *or* if the shares change. To see the
effect of the times alone, keep the shares of the first period:

$$
\bar{x}_{\text{same mix}} = \sum_g w_g^{\text{before}}\, \bar{x}_g^{\text{after}} .
$$ (mean-same-mix)

For independent deliveries, the standard error of a difference between two means is
$\sqrt{s_1^2 / n_1 + s_2^2 / n_2}$, where $s_1^2$ and $s_2^2$ are the variances of the single
times.

### Step-by-step mathematical solution

*A small instance.* Take ten deliveries per period and two regions:

| | City | Country | Overall mean |
| --- | --- | --- | --- |
| Before | 8 deliveries, 20 minutes | 2 deliveries, 60 minutes | $(8 \cdot 20 + 2 \cdot 60)/10 = 28$ |
| After | 4 deliveries, 18 minutes | 6 deliveries, 58 minutes | $(4 \cdot 18 + 6 \cdot 58)/10 = 42$ |

Both regions became 2 minutes faster, but the overall mean rose by 14 minutes. With the old
shares, the mean after the change is $0.8 \cdot 18 + 0.2 \cdot 58 = 26$, which is 2 minutes less
than before. This reversal is known as Simpson's paradox.

*The three regions.* The shares changed from 60%, 25%, and 15% to 25%, 35%, and 40%. With the
usual times of 20, 35, and 60 minutes, this alone raises the mean from 29.75 to 41.25 minutes.
The schedule lowers it by 3. So about 38.25 minutes are expected after the change, close to the
observed 38.4.

### Reproduction with Python and Axilentra

```python
import random

import numpy as np

from axilentra.statistics import mean

generator = random.Random(3)
regions = ["city", "suburbs", "country"]
usual_minutes = [20, 35, 60]
deliveries = {}
for period, counts, change in [("before", [600, 250, 150], 0), ("after", [250, 350, 400], -3)]:
    deliveries[period] = {
        region: np.array([generator.gauss(usual + change, 6) for _ in range(count)])
        for region, usual, count in zip(regions, usual_minutes, counts)
    }

region_means, shares = {}, {}
for period, groups in deliveries.items():
    everything = np.concatenate(list(groups.values()))
    region_means[period] = np.array([mean(times) for times in groups.values()])
    shares[period] = np.array([len(times) for times in groups.values()]) / len(everything)
    # The overall mean is the mean of the regions, weighted with their shares.
    assert np.isclose(mean(everything), shares[period] @ region_means[period])
    print(f"{period:6} overall {mean(everything):.1f}, regions {region_means[period].round(1)}")

same_mix = shares["before"] @ region_means["after"]
print(f"after, with the shares of before: {same_mix:.1f}")

errors = [
    np.sqrt(np.var(old, ddof=1) / len(old) + np.var(new, ddof=1) / len(new))
    for old, new in zip(deliveries["before"].values(), deliveries["after"].values())
]
print("change per region:", (region_means["after"] - region_means["before"]).round(1))
print("standard errors:  ", np.round(errors, 1))
```

### Results and example visualizations

The program prints:

```text
before overall 29.6, regions [19.5 35.5 59.9]
after  overall 38.4, regions [16.8 32.5 57.2]
after, with the shares of before: 26.8
change per region: [-2.8 -3.  -2.7]
standard errors:   [0.5 0.5 0.6]
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/arithmetic_mean_data.svg
:alt: Two plots. Left, histograms of 1000 delivery times before and 1000 after the change. After the change, more times lie around 57 minutes and fewer around 18. Right, bars with the number of deliveries per region. The city falls from 600 to 250, the suburbs rise from 250 to 350, and the country from 150 to 400.

All 2000 delivery times, and the number of deliveries per region.
```

**How to read the figure.** On the left, the height of a line shows how many deliveries took
that long. Each period has three humps, one per region. Two things change at once: all humps
move slightly to the left, because deliveries became faster, and the right hump grows. On the
right, compare the two bars of each region: the mix of orders shifted from the city to the
country.

#### The means

```{figure} assets/arithmetic_mean_advanced.svg
:alt: Lines join the mean before and after the change for each region and for all deliveries. The three regions fall by about 3 minutes each. The line for all deliveries rises from 29.6 to 38.4 minutes. A dotted line for the same mix of regions falls to 26.8.

Means before and after the change. The dotted line uses the shares of the regions before the
change.
```

**How to read the figure.** Each line leads from the mean before the change to the mean after
it. A falling line means faster deliveries. All three regions fall, but the thick line of all
deliveries rises. The dotted line shows the overall mean if the mix had stayed the same.

**What this means for the company.** The schedule works: deliveries are about 3 minutes faster
in every region, and each change is about five times its standard error. The higher overall mean
is also correct, but it describes the new mix of orders. It would matter for planning the number
of drivers, not for judging the schedule.

**Before you use this with your own data:**

- Ask which groups the data contain and whether their shares differ between the means that you
  compare.
- State which question a mean answers. "How long does a delivery take now?" and "Did the
  schedule help?" need different means here.
- The mean for the same mix depends on the chosen shares. Name them.
- Groups explain only what they contain. If the weather had changed too, the regions would not
  show it.
- The standard errors assume independent values. Deliveries during the same traffic jam are not.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Averaging measurements](../../tutorials/tutorial-01-arithmetic-mean.md): the mean along an axis,
  with weights, and with both backends.

## References and Further Reading

The NIST handbook supports the definition and the statistical guidance. Higham's
article supports the rounding bounds, and Shewchuk's the exact representation of
sums. The Python and NumPy
entries describe software behavior only.

```{footbibliography}
```
