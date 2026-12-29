# Median absolute deviation

## Overview

The median absolute deviation, or *MAD*, tells how far a typical value lies from
the center of the data. It takes the median as the center, measures the distance
of every value from it, and returns the median of these distances.

The input is a collection of real numbers. The result is one non-negative number
in the same units. It is a measure of scale that stays useful even if almost
half of the values are wrong.

You need the median, which is the [quantile](quantile.md) at 0.5, and the
absolute value.

The abbreviation MAD is also used for the *mean* absolute deviation, which is a
different measure. This page and the function concern the median of the
distances from the median.

In Axilentra, the method identifier is `statistics.median_absolute_deviation`
and the source catalog entry is
[C0351](../../IMPLEMENTATION_PROGRESS.md#c0351).

## Axilentra usage

```python
from axilentra.statistics import median_absolute_deviation

result = median_absolute_deviation([1, 2, 3, 4, 100])
assert result == 1.0
```

The full signature is
`median_absolute_deviation(values, *, axis=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The
function is available from version 0.3.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_n$ | The data | $n \ge 1$ real numbers in the same units; any shape from one dimension | Required |
| `axis` | Not applicable | Array axis along which the index $i$ runs | An existing axis; negative numbers count from the last | `None`: all values form one sample |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $\mathrm{MAD}$ | Median absolute deviation | $\mathrm{MAD} \ge 0$ in units of $x_i$; a `float`, or an array with one deviation per remaining position | Not scaled |

## Mathematical formulation

Let $\operatorname{med}$ be the median: the middle one of the ordered values, or
the mean of the two middle ones if their number is even. With the center
$m = \operatorname{med}(x_1, \dots, x_n)$,

$$
\mathrm{MAD} = \operatorname{med}\bigl(|x_1 - m|, \dots, |x_n - m|\bigr) .
$$ (mad-definition)

In words: find the median, compute the distance of every value from it, and take
the median of the distances {footcite:p}`nist-scale`.

## Theory and mathematical reasoning

### Half of the data lie within one MAD

At least half of the distances are at most their median. Therefore at least half
of the values lie in the interval from $m - \mathrm{MAD}$ to
$m + \mathrm{MAD}$. For symmetric data, this interval is also the middle half
between the quartiles, and $\mathrm{MAD}$ is half of the
[interquartile range](interquartile_range.md). For skewed data the two differ,
because the interval is always symmetric around the median.

### Shifting and scaling

If $y_i = a + b x_i$, the median becomes $a + bm$, and every distance becomes
$|b|\,|x_i - m|$. The deviation of $y$ is therefore $|b|\,\mathrm{MAD}$. A shift
has no effect, and a change of units scales the result.

### Resistance to extreme values

Suppose fewer than half of the values are replaced by arbitrary numbers. More
than half are still correct, so the median cannot leave the range of the
correct values, and more than half of the distances stay bounded. The median of
the distances is then bounded too. No measure of spread that treats a shift and
a change of units correctly can do better: once half of the values are wrong,
the data no longer show which half to trust. The standard deviation, in
contrast, can be made arbitrarily large by one value.

### Comparison with the standard deviation

For a normal distribution with standard deviation $\sigma$, half of the
probability lies within $0.6745\,\sigma$ of the center. Therefore
$\mathrm{MAD} \approx 0.6745\,\sigma$, and $1.4826 \cdot \mathrm{MAD}$ estimates
$\sigma$, since $1/0.6745 \approx 1.4826$. The factor holds only for normally
distributed data. Axilentra returns the plain deviation and does not apply it.

The same factor appears in the *modified z-score* of a value,
$0.6745\,(x_i - m)/\mathrm{MAD}$. Iglewicz and Hoaglin suggest checking values
whose modified z-score exceeds 3.5 in magnitude {footcite:p}`nist-detection`.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ values | $O(n)$ |
| Auxiliary memory | $O(n)$, for the distances and partially ordered copies |
| Input dimensions | Any number from 1 |
| Processes arrays in bulk | Yes |

- **Precision:** values are converted to double precision first. Integers
  beyond $2^{53}$ can be rounded in that step.
- **Missing values:** `NaN` is not skipped. A sample that contains `NaN` has the
  result `NaN`; other samples along the axis are not affected. Remove missing
  values first if that suits your problem.
- **Infinities:** they count as infinitely distant values. The deviation of 1, 2,
  and infinity is 1. If the median itself is infinite, the result is `NaN`.
- **Overflow:** finite values cannot overflow, because the deviation is at most
  half of the distance between the smallest and the largest value.
- **Empty input:** raises `ValueError`. **One value:** the deviation is 0.
- **Ties:** if more than half of the values are equal, the deviation is 0,
  although other values differ. Do not divide by it without a check.
- **Execution:** the calculation runs on the CPU and needs all data in memory.
  There is no streaming interface.

## When, where, and why to use the method

Use the median absolute deviation when:

- the data may contain gross errors, and you need a scale that they do not
  distort, for example to find these errors;
- you report the median and want a matching measure of spread.

Choose another measure when:

- the data are clean and close to normal. The standard deviation uses the data
  more efficiently, so it varies less from sample to sample;
- the data are strongly skewed. One symmetric distance cannot describe two
  different sides; report the quartiles instead;
- many values are equal, as in rounded or counted data, so that the deviation
  is 0.

## Illustrations of the theory

```{figure} assets/median_absolute_deviation_resistance.svg
:alt: Spread of eleven values against the number of values replaced by 1000. The median absolute deviation stays between 3 and 5 for up to five replaced values and jumps to 0 when six are replaced. The standard deviation jumps from about 3 to 286 with the first replaced value and grows to about 497.

The values 0 to 10, of which more and more are replaced by 1000, starting with
the largest. The standard deviation is useless after the first replacement. The
median absolute deviation stays at the scale of the correct values for up to
five wrong values out of eleven. With six, the wrong values are the majority:
the median is 1000 and the deviation is 0.
```

The figures on this page are calculated from the values named in them, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/spread_methods.py).

## Worked practical example

### Problem statement

A sensor measured a constant voltage seven times, in volts:

$$
10.1,\; 9.9,\; 10.0,\; 10.2,\; 9.8,\; 10.0,\; 15.0
$$

How much do the readings vary, and is the last one a likely error? The data are
constructed for this example. A single wrong reading would inflate the standard
deviation and so hide itself; the median absolute deviation avoids this.

### Mathematical setup

Here $n = 7$. The questions ask for $\mathrm{MAD}$ and for the modified z-scores
$0.6745\,(x_i - m)/\mathrm{MAD}$. We assume that correct readings are roughly
normally distributed.

### Step-by-step mathematical solution

The ordered readings are 9.8, 9.9, 10.0, 10.0, 10.1, 10.2, 15.0. The fourth is
the median, $m = 10.0$ V. The distances from it are:

| $x_i$ (V) | 10.1 | 9.9 | 10.0 | 10.2 | 9.8 | 10.0 | 15.0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $\lvert x_i - m \rvert$ (V) | 0.1 | 0.1 | 0.0 | 0.2 | 0.2 | 0.0 | 5.0 |

In order, the distances are 0.0, 0.0, 0.1, 0.1, 0.2, 0.2, 5.0. The fourth gives
$\mathrm{MAD} = 0.1$ V by {eq}`mad-definition`. An estimate of the standard
deviation of the correct readings is $1.4826 \cdot 0.1 \approx 0.15$ V.

The modified z-score of the last reading is

$$
\frac{0.6745 \cdot 5.0}{0.1} = 33.725 ,
$$

far above 3.5. The next largest magnitude is $0.6745 \cdot 0.2 / 0.1 = 1.349$.
The reading of 15.0 V is a likely error and should be checked. The other
readings vary by about 0.1 V.

### Reproduction with Python and Axilentra

```python
from axilentra.statistics import median_absolute_deviation, quantile

readings = [10.1, 9.9, 10.0, 10.2, 9.8, 10.0, 15.0]

center = quantile(readings, 0.5)
spread = median_absolute_deviation(readings)
scores = [0.6745 * (reading - center) / spread for reading in readings]

print(f"median: {center:.1f} V")
print(f"median absolute deviation: {spread:.1f} V")
print("to check:", [x for x, score in zip(readings, scores) if abs(score) > 3.5])

# Compare with the solution above. Decimal readings are rounded to binary with
# an error of at most 9e-16 near 10; dividing by 0.1 magnifies it.
assert center == 10.0
assert abs(spread - 0.1) <= 4e-15
assert abs(scores[-1] - 33.725) <= 33.725 * 4e-14
```

The example needs only Axilentra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
median: 10.0 V
median absolute deviation: 0.1 V
to check: [15.0]
```

The numbers agree with the solution above.

```{figure} assets/median_absolute_deviation_example.svg
:alt: Seven voltage readings by number. Six lie between 9.8 and 10.2 volts, inside a narrow shaded band around the median of 10 volts. The seventh lies at 15 volts, far above the band.

The seven readings. The shaded band covers modified z-scores up to 3.5, which is
about 0.52 V on each side of the median. Only the last reading lies outside.
```

## References and Further Reading

The NIST handbook supports the definition and the modified z-score, and reports
the suggestion of Iglewicz and Hoaglin; their original work was not consulted.

```{footbibliography}
```
