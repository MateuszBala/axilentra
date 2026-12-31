# Lepski's selection

## Overview

An average over a wide window has little noise, but it blurs changes. A narrow window shows changes, but it is noisy. Lepski's method chooses the window separately for each place: it widens the window as long as the results of all windows so far agree
with each other.

The input is a list of estimates of the same quantity, from the narrowest to the widest window, with their standard errors, which describe how much an estimate varies by chance. The result is the position of the chosen one. The method works with averages, local lines, and any other
estimates with known standard errors.

In Axilentra, the method identifier is `statistics.lepski_selection`. The source catalog entry is
[E0276](../../IMPLEMENTATION_PROGRESS.md#e0276).

## Axilentra usage

```python
from axilentra.statistics import lepski_selection

assert lepski_selection([0, 5, 9], [4, 2, 1], threshold=1) == 1
```

The full signature is `lepski_selection(estimates, standard_errors, threshold, *, axis=0, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `estimates` | $\hat f_0, \dots, \hat f_{k-1}$ | Estimates from the narrowest to the widest window | $k \ge 1$ finite numbers along `axis` | Required |
| `standard_errors` | $s_0, \dots, s_{k-1}$ | Standard error of each estimate | Finite, not negative; unit and shape of `estimates` | Required |
| `threshold` | $\Gamma$ | Half length of the intervals, in standard errors | $0 < \Gamma < \infty$ | Required; larger: wider windows |
| `axis` | Not applicable | Axis of the windows | Integer | `0` |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $\hat\imath$ | Position of the chosen window, from 0 | Integer, or an array without `axis` | — |

## Mathematical formulation

Give each estimate the interval

$$
D_i = [\hat f_i - \Gamma s_i , \; \hat f_i + \Gamma s_i] .
$$ (lepski-selection-interval)

The result is the largest position $i$ for which all intervals up to it have a common point {footcite:p}`katkovnik-1999`:

$$
\hat\imath = \max \{ i : D_0 \cap D_1 \cap \dots \cap D_i \ne \emptyset \} .
$$ (lepski-selection-definition)

This rule is called the *intersection of confidence intervals*. Intervals that only touch have a common point; in double precision, rounding decides such cases.

## Theory and mathematical reasoning

### Why disagreement shows a blurred change

A narrow window has a small *bias*, which is the systematic error due to blurring, and a large standard error. With a wider window, the noise falls and the bias grows. As long as the bias is small compared with the noise, the estimates differ only by chance, and their intervals usually overlap, unless $\Gamma$ is small. When a wide window
includes a change, its estimate leaves the range allowed by the narrower ones.

This needs narrow windows with a small bias. If even the narrowest window includes the change, all estimates can be wrong in a similar way. They then agree, and the method notices nothing.

### The same rule with pairs

Intervals on a line have a common point if and only if each pair of them has one. So position $i$ is allowed if and only if, for all $j < k \le i$,

$$
|\hat f_j - \hat f_k| \le \Gamma (s_j + s_k) .
$$ (lepski-selection-pairs)

The first disagreement ends the search, even if a still wider window agrees again.

### Other variants need other thresholds

Lepski, Mammen, and Spokoiny compare a window only with the narrower ones and use other limits for the differences {footcite:p}`lepski-1997`. Their search also does not stop at the first disagreement. A common short form replaces the right side of {eq}`lepski-selection-pairs` by $\Gamma s_j$, where $j$ is the narrower window. With the same $\Gamma$, this short form never chooses a wider window than the
rule here. So do not copy a threshold from another variant.

### What the threshold means

The standard deviation of $\hat f_j - \hat f_k$ is at most $s_j + s_k$, whatever the dependence between both estimates. The limits are therefore cautious for one pair. But there are many pairs, and the statement does not cover the bias. $\Gamma$ is not the quantile of a test.

Katkovnik uses 4.4 and 3 in examples. With thresholds chosen from the data, values from 0.8 to 1.5 were best there {footcite:p}`katkovnik-1999`. This is why the function has no default value.

## Properties, computational characteristics, and limitations

For $N$ numbers in `estimates`:

| Property | Value |
| --- | --- |
| Time | $O(N)$ |
| Auxiliary memory | $O(N)$ |
| Input dimensions | 1 or more; each line along `axis` is a separate problem |
| Processes arrays in bulk | Yes |

- **Always a result:** the narrowest window is always allowed.
- **Directly at a jump:** windows on both sides contain both levels, so the estimates are wrong but agree. The chosen window can be very wide there. Separate windows on the left and on the right avoid this; the advanced tutorial shows how.
- **Threshold:** a larger one never chooses a narrower window.
- **Units:** multiplying the estimates and the standard errors by the same positive number, or adding a constant to the estimates, changes nothing apart from rounding.
- **Order:** the function cannot detect a reversed order. The result would then have no meaning.
- **Standard errors:** give the error of each *estimate*, not of a single observation. If they are too small, the windows become too narrow.
- **After the choice:** the error of the chosen estimate can be larger than its $s_i$, above all for a narrow window, because the data also decided about the window.
- **Missing values:** `NaN` and infinities raise `ValueError`.

## When, where, and why to use the method

Use it when:

- the smoothness changes from place to place, for example a signal with jumps and calm parts;
- you can calculate the standard error of each estimate.

Avoid it, or take care, when:

- the signal changes at a similar speed everywhere. One window is then simpler and can be clearly better. Choose it by [prediction errors](local_polynomial_bandwidth.md), which needs neither standard errors nor a threshold;
- the size of the noise is unknown or changes, and you cannot estimate it;
- neighboring observations have positively related errors. The usual formula $\sigma/\sqrt{n}$ is then too small.

## Illustrations of the theory

```{figure} assets/lepski_selection_definition.svg
:alt: Vertical intervals for eight windows from narrow to wide. The first five overlap in a gray band; the fifth, the chosen one, is marked in another color. The sixth lies just above the band.

Intervals of averages over growing windows near a jump. The gray band is the common part up to the chosen window. The next interval does not reach it.
```

The figures on this page are calculated from constructed or simulated values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/shape_and_window_methods.py).

## Worked practical example

### Problem statement

The temperature of a machine is estimated by averages over 1, 4, and 16 seconds. The estimates are 0, 5, and 3 degrees above normal, with the standard errors 4, 2, and 1. Which one should be used with the threshold 1? What changes if the last estimate is 9? The data are constructed for this
example.

### Mathematical setup

Calculate the intervals {eq}`lepski-selection-interval` and their common part.

### Step-by-step mathematical solution

1. The intervals are $[-4, 4]$, $[3, 7]$, and $[2, 4]$.
2. The first two have the common part $[3, 4]$. The third contains it, so all three agree. The result is the position 2, the window of 16 seconds.
3. With the last estimate 9, the third interval is $[8, 10]$. It has no point in $[3, 4]$. The result is the position 1, the window of 4 seconds.

### Reproduction with Python and Axilentra

```python
from axilentra.statistics import lepski_selection

seconds = [1, 4, 16]
errors = [4, 2, 1]

for estimates in ([0, 5, 3], [0, 5, 9]):
    position = lepski_selection(estimates, errors, 1)
    print(f"{estimates}: window of {seconds[position]} s, estimate {estimates[position]}")
```

### Results and example visualizations

The program prints:

```text
[0, 5, 3]: window of 16 s, estimate 3
[0, 5, 9]: window of 4 s, estimate 5
```

```{figure} assets/lepski_selection_example.svg
:alt: Two plots with three vertical intervals each. A gray band from 3 to 4 is the common part of the first two. On the left, the third interval contains the band; on the right, it lies above.

The intervals for both cases. The gray band is the common part of the first two, and the orange interval belongs to the chosen window.
```

**How to read the figure.** Go from left to right as long as the intervals still have a common part.

## Advanced example: a signal with a jump

### Problem statement

A sensor measures a flow 400 times. The flow jumps at the time 150 and starts to rise slowly at 250. The mean of the neighbors reduces the noise, but how many neighbors should be used, and which threshold?

The simple example had one place. Here, the window is chosen at 400 places at once, the result is compared with fixed windows, and a way to find the threshold is shown. The data are simulated, so the true flow is known.

### Mathematical setup

The noise has the known standard deviation $\sigma = 0.5$. Around each time, average 1, 2, 4, …, 64 neighbors on each side. A mean of $n$ measurements has the standard error $\sigma / \sqrt{n}$. Apply {eq}`lepski-selection-definition` at each time.

### Step-by-step mathematical solution

*In a calm part.* The mean of $2 \cdot 32 + 1 = 65$ measurements has the standard error $0.5/\sqrt{65} = 0.06$.

*Near the jump.* Two times before the jump, the window with 8 neighbors on each side covers 17 measurements, and 7 of them come after the jump of size 2. Its bias is $2 \cdot 7/17 = 0.82$, much more than its standard error 0.12. Only windows with 1 neighbor on each side are free of bias.

*Choosing the threshold without the truth.* Simulate pure noise with the same windows. The widest window is then right everywhere. A small threshold rarely chooses it, and a large one hides changes. As a starting point, take the smallest threshold that chooses it at about 80 to 90% of the places. This range works in the examples here; it is not a general rule.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import lepski_selection

count, noise = 400, 0.5
time = np.arange(count)
true = np.where(time < 150, 1.0, 3.0) + 0.02 * np.maximum(time - 250, 0)
neighbors = np.array([1, 2, 4, 8, 16, 32, 64])  # on each side


def average(values):
    """Return the mean and its standard error for each window and each time."""
    total = np.concatenate(([0], np.cumsum(values)))
    first = np.maximum(time - neighbors[:, np.newaxis], 0)
    stop = np.minimum(time + neighbors[:, np.newaxis] + 1, count)
    return (total[stop] - total[first]) / (stop - first), noise / np.sqrt(stop - first)


generator = np.random.default_rng(3)
flow = true + generator.normal(0, noise, size=count)
estimates, errors = average(flow)
selected = lepski_selection(estimates, errors, 1.5)
smooth = estimates[selected, time]
for moment in (100, 148, 200, 350):
    chosen = neighbors[selected[moment]]
    print(f"time {moment}: {chosen:2} neighbors, {smooth[moment]:.2f}, true {true[moment]:.2f}")

# Repeat the measurement to compare fixed windows with several thresholds.
thresholds = [0.5, 1, 1.5, 2, 3]
fixed = np.zeros(len(neighbors))
adaptive = np.zeros(len(thresholds))
widest = np.zeros(len(thresholds))
for _ in range(200):
    pure = generator.normal(0, noise, size=count)
    estimates, errors = average(true + pure)
    fixed += np.mean((estimates - true) ** 2, axis=1) / 200
    averages, _ = average(pure)
    for k, threshold in enumerate(thresholds):
        best = estimates[lepski_selection(estimates, errors, threshold), time]
        adaptive[k] += np.mean((best - true) ** 2) / 200
        positions = lepski_selection(averages, errors, threshold)
        widest[k] += np.mean(positions == len(neighbors) - 1) / 200
for window, value in zip(neighbors, np.sqrt(fixed), strict=True):
    print(f"always {window:2} neighbors: typical error {value:.3f}")
for threshold, value, share in zip(thresholds, np.sqrt(adaptive), widest, strict=True):
    print(f"threshold {threshold:<3}: typical error {value:.3f}, pure noise: widest {share:.0%}")
```

### Results and example visualizations

The program prints:

```text
time 100: 32 neighbors, 1.03, true 1.00
time 148:  8 neighbors, 1.77, true 1.00
time 200: 32 neighbors, 3.02, true 3.00
time 350: 32 neighbors, 4.99, true 5.00
always  1 neighbors: typical error 0.292
always  2 neighbors: typical error 0.233
always  4 neighbors: typical error 0.188
always  8 neighbors: typical error 0.171
always 16 neighbors: typical error 0.189
always 32 neighbors: typical error 0.249
always 64 neighbors: typical error 0.372
threshold 0.5: typical error 0.255, pure noise: widest 5%
threshold 1  : typical error 0.164, pure noise: widest 49%
threshold 1.5: typical error 0.146, pure noise: widest 84%
threshold 2  : typical error 0.170, pure noise: widest 96%
threshold 3  : typical error 0.240, pure noise: widest 100%
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/lepski_selection_data.svg
:alt: Top, 400 noisy points with a jump and a later rise; the estimate follows both. Bottom, the number of neighbors: large in calm parts, falling to two to eight near the jump, with a narrow peak of 64 directly at the jump.

Top: the measurements (gray), the estimate with the threshold 1.5 (orange), and the true flow (black, dashed). Bottom: the chosen number of neighbors.
```

**How to read the figure.** Far from the jump, the windows are wide and the estimate is calm. A few steps away from the jump, they are narrower. Directly at the jump, they are the widest again. This is a failure, not a calm place: even the narrowest window contains both levels, so all means are wrong in a similar way and agree. The jump is blurred there.

#### Thresholds and fixed windows

```{figure} assets/lepski_selection_advanced.svg
:alt: Typical error against the threshold, a curve with its lowest point at 1.5. A horizontal line marks the best fixed window; the curve is below it for the thresholds 1, 1.5, and about 2.

Typical error in 200 repetitions. The dashed line belongs to the best fixed window, with 8 neighbors.
```

**What this means for the decision.** Use the method with a threshold of about 1.5. The typical error is about 15% smaller than with the best fixed window. A window chosen by [prediction errors](local_polynomial_bandwidth.md) comes close to that one without the truth.

The method is not perfect. At the time 148, it chose too many neighbors, and the estimate is 0.8 too high: a moderate disagreement is still accepted. With the threshold 3, the method is worse than several fixed windows.

With pure noise, the threshold 1.5 chooses the widest window at 84% of the places, and 1 only at about half. This can be calculated without the truth. It gives a starting point, but not the best value.

**Before you use this with your own data:**

- Estimate the noise first, for example from a calm part.
- Simulate pure noise with your own windows to find a threshold. Try smaller and larger ones and look at the chosen windows.
- Compare the result with one fixed window in a simulation with a signal similar to yours. If the signal changes everywhere, the fixed window can win, whatever the threshold.
- Check the places with sudden changes of the window. The estimate can jump there without a jump of the signal.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Fitting curves with known shape or chosen smoothness](../../tutorials/tutorial-15-curves-with-known-shape.md):
  a window that adapts to jumps.

## References and Further Reading

Katkovnik describes the rule used here and compares thresholds; he took it from work of Goldenshluger and Nemirovski, which was not checked for this page. Lepski, Mammen, and Spokoiny describe a related rule and prove its properties. The relations between the variants are derived for this page.

```{footbibliography}
```
