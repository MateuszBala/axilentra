# Rolling median absolute deviation

## Overview

This method measures how much a series varies near each time. It moves a window over the series and computes the
[median absolute deviation](median_absolute_deviation.md) (MAD) of the values in it. A few spikes hardly change the result, unlike a rolling
standard deviation.

The input is a series, or a table with one series per column. The result is a shorter series in the same unit: one value per full window.

In Axilentra, the method identifier is `statistics.rolling_median_absolute_deviation`. The source catalog entry is
[C0575](../../IMPLEMENTATION_PROGRESS.md#c0575).

## Axilentra usage

```python
from axilentra.statistics import rolling_median_absolute_deviation

assert rolling_median_absolute_deviation([1, 2, 4, 9], 3).tolist() == [1.0, 2.0]
```

The full signature is `rolling_median_absolute_deviation(values, window, *, axis=0, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_0, \dots, x_{n-1}$ | Series in the order of time | $n \ge 1$ numbers, or an array with series along `axis` | Required |
| `window` | $w$ | Number of consecutive values per window | Integer, $1 \le w \le n$ | Required |
| `axis` | Not applicable | Direction of time in an array | Integer | `0`: each column of a table is a series |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $D_0, \dots, D_{n-w}$ | MAD of each window | $D_k \ge 0$, unit of the data; the length of `axis` is $n - w + 1$ | — |

## Mathematical formulation

For the window that starts at $k = 0, \dots, n - w$, let {footcite:p}`pearson-2016`

$$
m_k = \operatorname{med}(x_k, \dots, x_{k+w-1}), \qquad
D_k = \operatorname{med}\big( |x_k - m_k|, \dots, |x_{k+w-1} - m_k| \big) .
$$ (rolling-definition)

The median of an even number of values is the mean of the two middle ones. The source uses only windows with an odd length and multiplies the result by
1.4826. Axilentra does not scale it, so $D_k$ equals `median_absolute_deviation` of the window.

## Theory and mathematical reasoning

### Which time a result belongs to

Only full windows give a result, so no value is invented at the ends. You choose the time of $D_k$:

- *Backward window:* time $k + w - 1$. The result uses no later values. Choose this for monitoring and forecasts.
- *Centered window:* time $k + (w - 1)/2$, for an odd $w$. Choose this to describe a finished series.

### When the result is zero

Let $h = \lfloor w/2 \rfloor + 1$. **For finite values, $D_k = 0$ exactly if at least $h$ values of the window are equal.**

*If $h$ values equal $c$,* they cover both middle places of the ordered window, so $m_k = c$. Then $h$ distances are 0, and so is their median.

*If $D_k = 0$,* the distances have no negative values, so the $h$ smallest ones must be 0. These values equal $m_k$.

This happens often for counts and rounded data. Check for zeros before you divide by $D_k$.

### Resistance to spikes

As long as at most $\lfloor (w-1)/2 \rfloor$ values of a window are wrong, more than half are correct. The median and the middle distance then stay
within limits given by the correct values, however large the errors are.

### Small windows are too small on average

For normally distributed data and large windows, $1.4826\, D_k$ estimates the standard deviation $\sigma$. For small windows, it is
too small. Its mean in simulations, divided by $\sigma$:

| $w$ | 5 | 7 | 11 | 21 | 51 | 101 |
| --- | --- | --- | --- | --- | --- | --- |
| Mean of $1.4826\, D_k / \sigma$ | 0.82 | 0.88 | 0.93 | 0.96 | 0.98 | 0.99 |

### A trend counts as variation

For $x_t = bt$ without noise and $w = 4j + 1$, the distances from the middle are $|b|$ times $0, 1, 1, \dots, 2j, 2j$. Their median is
$|b|\, j \approx |b|\, w / 4$. Remove a strong trend first, or use a short window.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | $O(nw)$ |
| Auxiliary memory | $O(n + w)$; the windows are processed in blocks |
| Input dimensions | 1 or more |
| Processes arrays in bulk | Yes |

- **Missing values:** a `NaN` gives `NaN` for the windows that contain it, at most $w$ of them.
- **Infinities:** they count as infinitely distant. The result is `NaN` if the median of the window is infinite.
- **Dependence:** neighboring results share $w - 1$ values, so they are not independent.
- **Time steps:** the window counts observations, not hours. For unequal steps, these are different.

A common shortcut is another method: `(x - x.rolling(w).median()).abs().rolling(w).median()` in pandas compares each value with the median of *its
own* window, not with the common median $m_k$.

## When, where, and why to use the method

Use it when:

- the noise level changes in time;
- single spikes must be found, and the threshold must follow the noise.

Avoid it, or take care, when:

- most values are equal, because the result is then 0;
- the window is not much shorter than the time in which the noise changes.

## Illustrations of the theory

```{figure} assets/rolling_median_absolute_deviation_definition.svg
:alt: Left, a short series with one window marked in gray, its median as a line, and arrows for the distances from the median. Right, the scaled result against the length of the window: it rises from 0.67 for 3 values towards 1.

Left: distances from the median in one window. Right: mean of the scaled result for normally distributed data with the standard
deviation 1, from 20,000 simulated windows per length.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/robust_methods.py).

## Worked practical example

### Problem statement

A machine needs 2, 4, 3, 30, 5, 6, and 8 seconds for seven parts. The value 30 is a recording error. How much do the times vary from
part to part? The data are constructed for this example.

### Mathematical setup

Use windows of $w = 3$ parts, so that one error per window is harmless, and apply {eq}`rolling-definition`.

### Step-by-step mathematical solution

| Window | Median $m_k$ | Distances | $D_k$ |
| --- | --- | --- | --- |
| 2, 4, 3 | 3 | 1, 1, 0 | 1 |
| 4, 3, 30 | 4 | 0, 1, 26 | 1 |
| 3, 30, 5 | 5 | 2, 25, 0 | 2 |
| 30, 5, 6 | 6 | 24, 1, 0 | 1 |
| 5, 6, 8 | 6 | 1, 0, 2 | 1 |

### Reproduction with Python and Axilentra

```python
from statistics import pstdev

from axilentra.statistics import rolling_median_absolute_deviation

seconds = [2, 4, 3, 30, 5, 6, 8]

deviations = rolling_median_absolute_deviation(seconds, 3)
spreads = [pstdev(seconds[k : k + 3]) for k in range(5)]
print("rolling MAD:       ", deviations.tolist())
print("standard deviation:", [round(value, 1) for value in spreads])

assert deviations.tolist() == [1, 1, 2, 1, 1]
```

### Results and example visualizations

The program prints:

```text
rolling MAD:        [1.0, 1.0, 2.0, 1.0, 1.0]
standard deviation: [0.8, 12.5, 12.3, 11.6, 1.2]
```

```{figure} assets/rolling_median_absolute_deviation_example.svg
:alt: Two bars per window. The rolling MAD stays at 1 or 2 seconds, the standard deviation jumps above 11 seconds in the three windows with the error.

Both measures for the five windows. The error lies in the three windows in the middle.
```

**How to read the figure.** The error enters three windows. The standard deviation shows the error, the rolling MAD the usual variation.

## Advanced example: finding spikes while the noise changes

### Problem statement

A vibration sensor records 600 values. After 300 values, the machine runs faster, and the noise becomes four times as large. Ten spikes are hidden in the
series. Which window finds them without false alarms?

The simple example only measured the variation. Here, it sets a threshold, and the window must be chosen. The data are simulated, so the
places of the spikes are known.

### Mathematical setup

Use centered windows with $w = 5$, 11, 51, and 301 values. Report the value $x_t$ if

$$
|x_t - m_k| > 4 \cdot 1.4826\, D_k , \qquad k = t - (w - 1)/2 .
$$

Compare this with one threshold for the whole series.

### Step-by-step mathematical solution

*False alarms.* If the scale is estimated exactly, a normal value exceeds 4 standard deviations with the probability 0.00006, so 600 values give about 0.04 false alarms. A window
of 5 values often gives a much smaller scale than $\sigma$, so more false alarms are expected.

*Long windows.* A window of 301 values gives only $600 - 301 + 1 = 300$ results. The first and the last 150 values cannot be checked. Around the change, it
mixes both noise levels.

*One threshold.* The MAD of the whole series lies between both noise levels: too small for the loud part and too large for the quiet one.

### Reproduction with Python and Axilentra

```python
import random

import numpy as np

from axilentra.statistics import (
    median_absolute_deviation,
    quantile,
    rolling_median_absolute_deviation,
)

generator = random.Random(3)

# The noise has the standard deviation 1, and then 4. Spikes are 8 times as large.
noise = np.repeat([1.0, 4.0], 300)
series = noise * [generator.gauss(0, 1) for _ in range(600)]
spikes = np.array([40, 90, 150, 210, 260, 350, 420, 480, 520, 570])
series[spikes] += 8 * noise[spikes]


def report(name, found):
    hits = np.isin(found, spikes).sum()
    print(f"{name:12}  found {hits:2} of 10, false alarms {len(found) - hits}")


scales, found = {}, {}
for window in (5, 11, 51, 301):
    parts = np.lib.stride_tricks.sliding_window_view(series, window)
    centers = quantile(parts, 0.5, axis=1)
    scales[window] = 1.4826 * rolling_median_absolute_deviation(series, window)
    times = np.arange(len(centers)) + (window - 1) // 2
    found[window] = times[np.abs(series[times] - centers) > 4 * scales[window]]
    report(f"window {window}", found[window])

distance = np.abs(series - quantile(series, 0.5))
report("whole series", np.flatnonzero(distance > 4 * 1.4826 * median_absolute_deviation(series)))
```

### Results and example visualizations

The program prints:

```text
window 5      found  8 of 10, false alarms 14
window 11     found 10 of 10, false alarms 10
window 51     found 10 of 10, false alarms 0
window 301    found  5 of 10, false alarms 2
whole series  found 10 of 10, false alarms 18
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/rolling_median_absolute_deviation_data.svg
:alt: A series of 600 values. The first half varies little, the second half about four times as much. Ten orange points mark the spikes, five in each half.

The series with the ten true spikes. A spike of the first half has the size of ordinary noise in the second one.
```

**How to read the figure.** Compare the spikes of the first half with the ordinary values of the second one. No single threshold fits both.

#### The noise level

```{figure} assets/rolling_median_absolute_deviation_advanced.svg
:alt: Scaled rolling MAD against time for the windows 5, 51, and 301, with the true noise level as a step. The window 5 jumps up and down. The window 51 follows the step within about 50 values. The window 301 rises slowly and is missing at both ends.

Estimated noise level for three windows, and the true one (black).
```

**What this means for the decision.** Use the window of 51 values: it finds all spikes without a false alarm. Short windows
estimate the noise level badly in both directions. If it is much too small, ordinary values are reported. If it is too large, spikes are missed, here two of
ten. The window of 301 values misses the spikes near both ends and mixes the
noise levels. The threshold for the whole series finds the spikes here, but it gives 18 false alarms, because it is too low for the loud
part.

This is one simulated series. Other spikes or noise levels can favor another window, but both dangers remain.

**Before you use this with your own data:**

- Choose the window much longer than a spike and much shorter than the time in which the noise changes.
- Use backward windows if you must decide at once. After a sudden increase of the noise, they give false alarms until the window
  has adapted.
- Decide what to do with the values at the ends that have no centered window.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Describing data with errors and changing conditions](../../tutorials/tutorial-12-robust-and-local-summaries.md):
  how to follow a changing noise level.

## References and Further Reading

Pearson, Neuvo, Astola, and Gabbouj define the median and the MAD of a moving window for the Hampel filter, which replaces spikes by the
median. They also state the condition for a zero result for windows with an odd length.

```{footbibliography}
```
