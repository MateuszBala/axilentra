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
$m + \mathrm{MAD}$. For a symmetric distribution, this interval is also
the middle half between the quartiles, and $\mathrm{MAD}$ is half of the
[interquartile range](interquartile_range.md). For a small symmetric sample this holds only approximately,
because the quartiles are interpolated: $-3, -1, 1, 3$ has the $\mathrm{MAD}$ 2 and the interquartile range 3. For skewed data the two differ,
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
  is 0;
- the spread changes along a series. Use the [rolling
  version](rolling_median_absolute_deviation.md).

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

**How to read the figure.** Each point is one reading. The band around the median is narrow, because its
width comes from the typical distance and not from the largest one. Compare the distance of each point
from the band with the width of the band: six readings are close to it, and the seventh is many
widths away. This is what makes it suspicious, not its value of 15 volts.

## Advanced example: faulty readings in a daily cycle

### Problem statement

A weather station stores the temperature every hour for 30 days. Eight of the 720 readings are
faulty: 6 °C too high during the night or early morning, or 6 °C too low during the day. Which
rule finds them?

The data are simulated. The temperature follows a daily cycle between 7 and 23 °C, with random
deviations of 0.8 °C.

In the simple example, all readings measured the same voltage. Here, the usual value depends on
the hour, and every faulty reading is a value that is normal at another time of the day.

### Mathematical setup

The score of a reading $x$ is its distance from the median in robust standard deviations,
$|x - \operatorname{median}| / (1.4826 \cdot \mathrm{MAD})$. Readings with a score above 3.5 are
marked. The question is which readings the median and the MAD should describe:

1. all 720 readings together;
2. the 30 readings of the same hour, one median and one MAD per column of the table;
3. a mixture: one median per hour, but one MAD of all 720 differences from these medians. This
   is suitable if the random deviations are equally large at every hour.

### Step-by-step mathematical solution

*One reading.* At 3 o'clock, the usual temperature is 7 °C. A faulty reading there shows 13 °C.

- For all readings, the median is about 15 °C, and the robust deviation is 8 °C because it
  contains the whole daily cycle. The score is $2 / 8 = 0.25$: the faulty reading looks
  completely normal.
- For the hour, the median is about 7 °C and the deviation 0.8 °C. The score is $6 / 0.8 = 7.5$.

*False alarms.* A normal value exceeds 3.5 standard deviations with a probability of 0.05%. For
712 correct readings, this is 0.3 false alarms on average. But 30 readings per hour determine
the MAD only roughly: in this example, it corresponds to a deviation between 0.4 and 1.3 °C
instead of 0.8. Where it is too small, correct readings are marked. With one spread from all 720
differences, this problem disappears.

### Reproduction with Python and Axilentra

```python
import math
import random

import numpy as np

from axilentra.statistics import median_absolute_deviation, quantile

generator = random.Random(4)
hours = np.arange(24)
cycle = 15 - 8 * np.cos(2 * math.pi * (hours - 3) / 24)
readings = np.array([[value + generator.gauss(0, 0.8) for value in cycle] for _ in range(30)])
faults = [(2, 14), (5, 3), (9, 20), (13, 15), (17, 4), (21, 9), (24, 13), (28, 2)]
for number, (day, hour) in enumerate(faults):
    readings[day, hour] += 6 if hour < 12 else -6
wrong = np.zeros(readings.shape, dtype=bool)
wrong[tuple(zip(*faults))] = True


def score(values, axis=None):
    """Return the distance from the median in robust standard deviations."""
    center = quantile(values, 0.5, axis=axis)
    return np.abs(values - center) / (1.4826 * median_absolute_deviation(values, axis=axis))


whole, by_hour = score(readings), score(readings, axis=0)
for name, scores in [("one median for all", whole), ("one median per hour", by_hour)]:
    marked = scores > 3.5
    print(
        f"{name:20} found {marked[wrong].sum()} of 8, marked {marked[~wrong].sum()} of 712 correct"
    )
print("robust deviation, all hours:", round(1.4826 * median_absolute_deviation(readings), 1))
per_hour = 1.4826 * median_absolute_deviation(readings, axis=0)
print(f"robust deviation per hour:   {per_hour.min():.1f} to {per_hour.max():.1f}")

# Pool the hours: the noise is the same, so 720 residuals give a more stable spread.
residuals = readings - quantile(readings, 0.5, axis=0)
pooled = np.abs(residuals) / (1.4826 * median_absolute_deviation(residuals)) > 3.5
print(
    f"{'one spread for all':20} found {pooled[wrong].sum()} of 8, "
    f"marked {pooled[~wrong].sum()} of 712 correct"
)
```

### Results and example visualizations

The program prints:

```text
one median for all   found 0 of 8, marked 0 of 712 correct
one median per hour  found 8 of 8, marked 3 of 712 correct
robust deviation, all hours: 8.0
robust deviation per hour:   0.4 to 1.3
one spread for all   found 8 of 8, marked 1 of 712 correct
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/median_absolute_deviation_data.svg
:alt: Temperature against time for 30 days. A regular daily cycle between about 6 and 25 degrees. Eight crosses mark faulty readings. All of them lie between the lowest and the highest temperature of the cycle.

All 720 readings. The crosses mark the faulty ones; in a real case, they are unknown.
```

**How to read the figure.** Every wave is one day. Look at the height of the crosses: none of
them is unusually high or low for the whole month. They are unusual only for their time of the
day.

#### The scores

```{figure} assets/median_absolute_deviation_advanced.svg
:alt: Two plots of the scores of all readings against the hour of the day. Left, with one median for all readings, all scores lie below 1.3 and most of the faulty ones are among the smallest. Right, with one median per hour, the faulty readings have scores of about 6 to 10 and almost all others lie below the limit 3.5.

Scores for one median of all readings (left), and for one median per hour with one spread
(right).
```

**How to read the figure.** Each point is one reading, and the dashed line is the limit. On the
left, the scores follow the daily cycle: the rule measures how far the hour is from the average
temperature. The crosses lie in the middle of the others. On the right, the cycle is gone, and
the crosses are far above the limit.

**What this means for the station.**

- One rule for all readings finds nothing. The MAD is not to blame: it resists the faults, but
  it correctly reports the large variation of a day.
- One median per hour finds all eight faults. With a separate MAD per hour, three correct
  readings are marked as well; with a common one, only one.
- The method did not change between the attempts. What changed is the group to which a reading
  is compared.

**Before you use this with your own data:**

- Compare each value with values that should be similar. Remove a known cycle or trend first.
- Make sure that each group has enough values. The MAD of 30 values is uncertain, that of 5 is
  hardly usable.
- Use one spread for all groups only if a plot shows that they vary equally.
- Over 30 days, the season hardly matters. For a year, one median per hour would no longer
  describe the usual value.
- If the clock of the station is wrong, many readings at the wrong hour are marked. Look for
  patterns before you blame single readings.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Finding unusual readings](../../tutorials/tutorial-02-unusual-readings.md): a rule that extreme
  values hardly influence.

## References and Further Reading

The NIST handbook supports the definition and the modified z-score, and reports
the suggestion of Iglewicz and Hoaglin; their original work was not consulted.

```{footbibliography}
```
