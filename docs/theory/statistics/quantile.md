# Empirical quantiles

## Overview

A quantile is a value that splits ordered data at a given share. The quantile
at 0.9 of response times is the time that about 90% of the requests did not
exceed. Quantiles at 0.25, 0.5, and 0.75 are the *quartiles*; the one at 0.5 is
the *median*. A quantile at $p$ is also called the $100p$-th *percentile*.

The input is a collection of real numbers and one or more shares, called
probabilities. The result is one number per probability, in the units of the
data. *Empirical* means that it is computed from data, not from a formula for a
distribution.

The idea is to sort the values and to read off the one at the right place. If
that place lies between two values, the method interpolates between them. You
need only sorting and linear interpolation.

In Axilentra, the method identifier is `statistics.quantile` and the source
catalog entry is [C0172](../../IMPLEMENTATION_PROGRESS.md#c0172).

## Axilentra usage

```python
from axilentra.statistics import quantile

median = quantile([1, 2, 4, 8], 0.5)
assert median == 3.0
```

The full signature is
`quantile(values, probabilities, *, axis=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The
function is available from version 0.3.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_n$ | The data | $n \ge 1$ real numbers in the same units; any shape from one dimension | Required |
| `probabilities` | $p$ | Share of the ordered data | $0 \le p \le 1$; one number or a one-dimensional sequence | Required; a sequence adds a leading axis to the result |
| `axis` | Not applicable | Array axis along which the index $i$ runs | An existing axis; negative numbers count from the last | `None`: all values form one sample |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $Q(p)$ | Quantile at $p$ | Units of $x_i$; a `float`, or an array with one quantile per remaining position | — |

## Mathematical formulation

Let $x_{(1)} \le x_{(2)} \le \dots \le x_{(n)}$ be the values in increasing order.
These are the *order statistics*. The position of the quantile at $p$ among them
is

$$
h = 1 + p\,(n - 1) .
$$ (quantile-position)

Let $k = \lfloor h \rfloor$ be the integer part of $h$ and $g = h - k$ the rest.
Then

$$
Q(p) = (1 - g)\, x_{(k)} + g\, x_{(k+1)} .
$$ (quantile-definition)

In words: go to position $h$ in the ordered data, and interpolate linearly if it
lies between two values. If $g = 0$, the quantile is $x_{(k)}$ itself, so
$x_{(n+1)}$ is never needed.

There is no single accepted rule for the interpolation
{footcite:p}`nist-percentiles`. Hyndman and Fan compared nine. Equations
{eq}`quantile-position` and {eq}`quantile-definition` are their type 7, the
default in R {footcite:p}`r-quantile` and NumPy {footcite:p}`numpy-quantile`.

## Theory and mathematical reasoning

### Why these positions

Equation {eq}`quantile-position` places the smallest value at $p = 0$ and the
largest at $p = 1$, and spaces the others evenly. The value $x_{(k)}$ is the
quantile at $p_k = (k - 1)/(n - 1)$: exactly the share of the other $n - 1$
values that come before it in the order. Between these points, $Q$ is a
straight line. It is therefore continuous and never decreases with $p$, and it
never leaves the range of the data.

For $p = 0.5$ and odd $n$, $h = (n+1)/2$ is an integer, and the median is the
middle value. For even $n$, $g = 0.5$, and it is the mean of the two middle
values.

### Changing units

Let $y_i = a + b x_i$. If $b > 0$, the order stays the same, and
{eq}`quantile-definition` gives $Q_y(p) = a + b\,Q_x(p)$. If $b < 0$, the order
is reversed: $y_{(k)} = a + b x_{(n+1-k)}$. The position $h$ from one end is
$n + 1 - h = 1 + (1 - p)(n - 1)$ from the other, so $Q_y(p) = a + b\,Q_x(1-p)$.
The median follows both kinds of change.

### Resistance to extreme values

Only the values next to position $h$ enter {eq}`quantile-definition`. If the
largest value grows without limit, the quantile does not change as long as
$k + 1 < n$. The mean, in contrast, follows every value. This is why quantiles
suit data with long tails. The protection ends near $p = 0$ and $p = 1$, where
the result depends on the extreme values themselves.

### Sample and population

For a random variable $X$, the population quantile at $p$ is a value below which
$X$ falls with probability $p$. The empirical quantile estimates it. The
estimate needs observations near the quantile: with 20 values, only the largest
one or two say anything about $p = 0.99$. The rules of Hyndman and Fan differ
mainly in how they estimate the population from small samples; they recommended
type 8 for this purpose {footcite:p}`r-quantile`. For large samples of
continuous data, neighboring order statistics are close, and so are the rules.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ values | $O(n)$ for a fixed number of probabilities |
| Auxiliary memory | $O(n)$, for a partially ordered copy |
| Input dimensions | Any number from 1 |
| Processes arrays in bulk | Yes |

The data are not fully sorted. `numpy.partition` places only the needed order
statistics; its selection algorithm takes linear time in the worst case
{footcite:p}`numpy-partition`.

- **Precision:** values are converted to double precision first. Integers
  beyond $2^{53}$ can be rounded in that step.
- **Missing values:** `NaN` is not skipped. A sample that contains `NaN` has the
  result `NaN`; other samples along the axis are not affected. Remove missing
  values first if that suits your problem.
- **Infinities:** they are ordered like other values. The median of 1, 2, and
  infinity is 2. A position between a finite value and an infinity gives that
  infinity; a position strictly between both infinities gives `NaN`.
- **Rounding:** $p$ and $p(n-1)$ are rounded. If the exact position is an
  integer, the computed one can be slightly off, which changes the result by a
  tiny share of the gap between neighbors.
- **Empty input:** raises `ValueError`. **One value:** every quantile is that
  value.
- **Large values:** the interpolation does not overflow, even between the
  largest positive and negative numbers.
- **Execution:** the calculation runs on the CPU and needs all data in memory.
  There is no streaming interface.

For finite `float64` data, the results equal those of `numpy.quantile` with its default
method, apart from data so large that the difference of two values overflows.
For data with infinities, `numpy.quantile` can return `NaN` where Axilentra
returns the quantile defined above.

## When, where, and why to use the method

Use quantiles when:

- you need a typical value for skewed data, such as incomes or waiting times:
  take the median;
- a requirement concerns a share of cases, such as "95% of the requests finish
  within 200 ms";
- you want to describe a whole distribution by a few numbers, or to compare two
  distributions.

Avoid them, or take care, when:

- the total matters. Quantiles of groups cannot be combined into the quantile of
  all data, unlike means with weights;
- $p$ is close to 0 or 1 and the sample is small. As a rule of thumb, look at
  how many values lie beyond the quantile, and do not trust it if there are only
  a few;
- you compare results from different programs. Check that they use the same
  definition.

Related methods: the [arithmetic mean](arithmetic_mean.md) as another measure
of location, and the [interquartile range](interquartile_range.md) and the
[median absolute deviation](median_absolute_deviation.md), which measure spread
with quantiles.

## Illustrations of the theory

```{figure} assets/quantile_definition.svg
:alt: A piecewise linear curve of the quantile against p for the values 1, 2, 4, 8 and 9. The values are marked at p equal to 0, 0.25, 0.5, 0.75 and 1. A dashed line shows that p equal to 0.6 gives 5.6.

The quantile function of the values 1, 2, 4, 8, and 9. The points are the order
statistics at evenly spaced probabilities. For $p = 0.6$, the position is
$h = 3.4$, so the result lies 40% of the way from 4 to 8, at 5.6.
```

The figures on this page are calculated from the values named in them, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/spread_methods.py).

## Worked practical example

### Problem statement

A web service answered eight requests in the following times, in milliseconds:

$$
12,\; 15,\; 11,\; 14,\; 90,\; 13,\; 16,\; 18
$$

What is a typical response time, and which time do about 90% of the requests not
exceed? The data are constructed for this example. One slow response makes the
mean a poor summary, so quantiles are a suitable choice.

### Mathematical setup

Here $n = 8$. The questions ask for $Q(0.5)$ and $Q(0.9)$. Sort the values:

| $k$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $x_{(k)}$ (ms) | 11 | 12 | 13 | 14 | 15 | 16 | 18 | 90 |

### Step-by-step mathematical solution

For the median, {eq}`quantile-position` gives $h = 1 + 0.5 \cdot 7 = 4.5$, so
$k = 4$ and $g = 0.5$:

$$
Q(0.5) = 0.5 \cdot 14 + 0.5 \cdot 15 = 14.5 \text{ ms} .
$$

For $p = 0.9$, $h = 1 + 0.9 \cdot 7 = 7.3$, so $k = 7$ and $g = 0.3$:

$$
Q(0.9) = 0.7 \cdot 18 + 0.3 \cdot 90 = 12.6 + 27 = 39.6 \text{ ms} .
$$

For comparison, the mean is $189 / 8 = 23.625$ ms, although seven of the eight
responses were faster than that.

A typical response takes 14.5 ms. The value for 90% needs caution: no request
took about 39.6 ms. The result is interpolated between an ordinary and a very
slow response, and a different definition would give another number. Eight
values are too few for a reliable statement about the slowest 10%.

### Reproduction with Python and Axilentra

```python
from axilentra.statistics import mean, quantile

times = [12, 15, 11, 14, 90, 13, 16, 18]

typical, slow = quantile(times, [0.5, 0.9])
average = mean(times)

print(f"median: {typical:.1f} ms")
print(f"90%:    {slow:.1f} ms")
print(f"mean:   {average:.3f} ms")

# Compare with the solution above. The probability 0.9 is rounded to binary,
# so allow a few units of the last place of a number near 90, about 1.4e-14.
assert typical == 14.5
assert abs(slow - 39.6) <= 1e-13
assert average == 23.625
```

The example needs only Axilentra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
median: 14.5 ms
90%:    39.6 ms
mean:   23.625 ms
```

The numbers agree with the solution above.

```{figure} assets/quantile_example.svg
:alt: Eight response times in increasing order, seven between 11 and 18 milliseconds and one at 90. Horizontal lines mark the median at 14.5, the mean at 23.6 and the 90 percent quantile at 39.6 milliseconds.

The ordered response times. The median lies in the middle of the ordinary
responses, the mean above all of them. The quantile at 0.9 falls into the empty
gap before the slow response.
```

## References and Further Reading

The NIST handbook supports the definition of percentiles and the statement that
several rules are in use. The R documentation defines type 7 and reports the
recommendation of Hyndman and Fan (1996); the original article was not consulted.
The NumPy entries describe software behavior only.

```{footbibliography}
```
