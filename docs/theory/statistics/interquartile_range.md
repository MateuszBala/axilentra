# Interquartile range

## Overview

The interquartile range, or *IQR*, tells how widely the middle half of the data
is spread. It is the distance between the third quartile, which about 75% of the
values do not exceed, and the first quartile, which about 25% do not exceed.

The input is a collection of real numbers. The result is one non-negative number
in the same units. It is a measure of scale: a large value means that ordinary
values differ a lot, whatever the most extreme values do.

You need the [quantile](quantile.md) and subtraction.

In Axilentra, the method identifier is `statistics.interquartile_range` and the
source catalog entry is [C0292](../../IMPLEMENTATION_PROGRESS.md#c0292).

## Axilentra usage

```python
from axilentra.statistics import interquartile_range

result = interquartile_range([1, 2, 3, 4, 100])
assert result == 2.0
```

The full signature is `interquartile_range(values, *, axis=None, backend=None)`.
See the [API reference](../../api/statistics.md) for accepted types and errors.
The function is available from version 0.3.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_n$ | The data | $n \ge 1$ real numbers in the same units; any shape from one dimension | Required |
| `axis` | Not applicable | Array axis along which the index $i$ runs | An existing axis; negative numbers count from the last | `None`: all values form one sample |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $\mathrm{IQR}$ | Interquartile range | $\mathrm{IQR} \ge 0$ in units of $x_i$; a `float`, or an array with one range per remaining position | Not scaled |

## Mathematical formulation

Let $Q(p)$ be the empirical [quantile](quantile.md) at $p$, with linear
interpolation between the ordered values. The first and third quartiles are
$Q_1 = Q(0.25)$ and $Q_3 = Q(0.75)$, and

$$
\mathrm{IQR} = Q_3 - Q_1 .
$$ (iqr-definition)

In words: the value at 75% of the ordered data minus the value at 25%
{footcite:p}`nist-scale`. With $n$ values, the quartiles are at the positions
$1 + 0.25(n-1)$ and $1 + 0.75(n-1)$ in increasing order.

Other quantile rules give other quartiles. The difference can be visible for
small samples.

## Theory and mathematical reasoning

### Shifting and scaling

If $y_i = a + b x_i$ with $b > 0$, both quartiles change to $a + b Q$, and $a$
cancels in {eq}`iqr-definition`. If $b < 0$, the quartiles also trade places. In
both cases the interquartile range of $y$ is $|b|$ times that of $x$. A shift
does not change the spread, and a change of units scales it.

### Resistance to extreme values

The largest quarter of the values can grow without limit, and the smallest
quarter can fall without limit, without moving the range far: the quartiles stay
between values of the middle part. If more than about a quarter of the values
are wrong on one side, a quartile can itself be a wrong value, and the
protection ends.

The price is that the range uses only the middle portion of the data
{footcite:p}`nist-scale`. It says nothing about the tails.

### Comparison with the standard deviation

For a normal distribution with standard deviation $\sigma$, the quartiles lie at
$0.6745\,\sigma$ on each side of the center, because a standard normal variable
falls below 0.6745 with probability 0.75. Therefore
$\mathrm{IQR} \approx 1.349\,\sigma$, and $\mathrm{IQR}/1.349$ estimates $\sigma$
for normally distributed data. For other distributions the factor differs.
Axilentra returns the plain range and does not apply the factor.

### Fences for unusual values

A box plot marks a value as a mild outlier if it lies outside the *inner fences*
$Q_1 - 1.5\,\mathrm{IQR}$ and $Q_3 + 1.5\,\mathrm{IQR}$, and as an extreme
outlier outside the *outer fences* with 3 instead of 1.5
{footcite:p}`nist-outliers`. The fences are a convention for finding values
to check. They do not prove that a value is wrong.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ values | $O(n)$ |
| Auxiliary memory | $O(n)$, for a partially ordered copy |
| Input dimensions | Any number from 1 |
| Processes arrays in bulk | Yes |

- **Precision:** values are converted to double precision first. Integers
  beyond $2^{53}$ can be rounded in that step.
- **Missing values:** `NaN` is not skipped. A sample that contains `NaN` has the
  result `NaN`; other samples along the axis are not affected. Remove missing
  values first if that suits your problem.
- **Infinities:** they are ordered like other values and do no harm outside the
  middle half. If one quartile is infinite, the result is infinite; if both are
  the same infinity, it is `NaN`.
- **Overflow:** if the range of finite values exceeds about $1.8 \cdot 10^{308}$,
  the function raises `OverflowError`.
- **Empty input:** raises `ValueError`. **One value:** the range is 0.
- **Ties:** if at least the middle half of the values are equal, the range is 0,
  although other values differ. Do not divide by it without a check.
- **Execution:** the calculation runs on the CPU and needs all data in memory.
  There is no streaming interface.

## When, where, and why to use the method

Use the interquartile range when:

- the data are skewed or contain extreme values that should not dominate the
  measure of spread;
- you report the median and want a matching measure of spread;
- you want a simple rule for values to check, as in a box plot.

Choose another measure when:

- the tails matter, as in risk analysis. The range ignores them by design;
- the data are close to normal and clean. The standard deviation uses all values
  and estimates the spread more precisely;
- up to half of the values may be wrong. The
  [median absolute deviation](median_absolute_deviation.md) tolerates more;
- many values are equal, so that the range is 0.

## Illustrations of the theory

```{figure} assets/interquartile_range_resistance.svg
:alt: Two lines for the values 1 to 7 and one further value x that grows from 8 to 40. The standard deviation rises steadily from about 2 to about 12, while the interquartile range stays at 3.5.

The interquartile range and the standard deviation of the values 1 to 7 and one
further value $x$. The range stays at 3.5 when $x$ grows, because $x$ is
always the largest value. The standard deviation follows $x$ without limit.
```

The figures on this page are calculated from the values named in them, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/spread_methods.py).

## Worked practical example

### Problem statement

A commuter recorded the travel time to work on nine days, in minutes:

$$
31,\; 28,\; 35,\; 30,\; 33,\; 29,\; 32,\; 34,\; 75
$$

How much does an ordinary trip vary, and is the trip of 75 minutes unusual? The
data are constructed for this example. The one long trip would dominate the
standard deviation, so the interquartile range is a suitable measure.

### Mathematical setup

Here $n = 9$. The questions ask for $\mathrm{IQR}$ and for the inner fences.
Sort the values:

| $k$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $x_{(k)}$ (min) | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 75 |

### Step-by-step mathematical solution

The quartiles are at the positions $1 + 0.25 \cdot 8 = 3$ and
$1 + 0.75 \cdot 8 = 7$. Both are integers, so no interpolation is needed:

$$
Q_1 = x_{(3)} = 30, \qquad Q_3 = x_{(7)} = 34 .
$$

By {eq}`iqr-definition`, $\mathrm{IQR} = 34 - 30 = 4$ minutes. The inner fences
are

$$
30 - 1.5 \cdot 4 = 24, \qquad 34 + 1.5 \cdot 4 = 40 .
$$

The middle half of the trips differ by only 4 minutes. The trip of 75 minutes
lies far above the upper fence of 40, and also above the outer fence of
$34 + 3 \cdot 4 = 46$. It deserves an explanation, such as an accident on the
road. It is not a reason to delete the record.

### Reproduction with Python and Axilentra

```python
from axilentra.statistics import interquartile_range, quantile

times = [31, 28, 35, 30, 33, 29, 32, 34, 75]

spread = interquartile_range(times)
first, third = quantile(times, [0.25, 0.75])
lower, upper = first - 1.5 * spread, third + 1.5 * spread
unusual = [time for time in times if not lower <= time <= upper]

print(f"interquartile range: {spread:.0f} min")
print(f"fences: {lower:.0f} to {upper:.0f} min")
print("unusual trips:", unusual)

# All numbers are small integers or halves, so the results are exact.
assert (spread, lower, upper) == (4, 24, 40)
assert unusual == [75]
```

The example needs only Axilentra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
interquartile range: 4 min
fences: 24 to 40 min
unusual trips: [75]
```

The numbers agree with the solution above.

```{figure} assets/interquartile_range_example.svg
:alt: Nine travel times on a horizontal axis. Eight lie between 28 and 35 minutes and one at 75. A shaded band marks the middle half from 30 to 34 minutes, and dashed lines mark the fences at 24 and 40 minutes.

The nine trips. The shaded band is the interquartile range, and the dashed
lines are the inner fences. Only the trip of 75 minutes lies outside.
```

## References and Further Reading

The NIST handbook supports the definition and the fences. The relation to the
standard deviation follows from the quantiles of the normal distribution.

```{footbibliography}
```
