# Kernel density estimation

## Overview

Kernel density estimation (KDE) draws a smooth curve that shows where values are
frequent. It places a small bell curve, the *kernel*, on every observation and
averages them. Unlike a histogram, the result has no jumps and does not depend on
where the bins begin. It depends on the width of the kernels, the *bandwidth*.

The input is a sample of real numbers, or a table with several variables, and the
points at which the curve is needed. The result is the estimated probability density
at these points.

You need the [covariance matrix](covariance_matrix.md) for several variables; for
one variable, the standard deviation is enough.

In Axilentra, the method identifier is `statistics.kernel_density`. The source
catalog entries are [C0303](../../IMPLEMENTATION_PROGRESS.md#c0303) and its alias
[C0301](../../IMPLEMENTATION_PROGRESS.md#c0301).

## Axilentra usage

The function needs SciPy, which the `scipy` extra installs:

```bash
python -m pip install "axilentra[scipy]"
```

```python
from axilentra.statistics import kernel_density

density = kernel_density([1, 2, 4], points=[1, 3])
assert density.round(4).tolist() == [0.1917, 0.1842]
```

The full signature is
`kernel_density(values, points, *, bandwidth_factor=None, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function
is available from version 0.3.0.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_n$ | Observations of $d$ variables | Finite real numbers; shape $(n,)$ for $d = 1$ or $(n, d)$ | Required |
| `points` | $x$ | Points at which the density is computed | Finite real numbers; shape $(m,)$ or $(m, d)$, like `values` | Required |
| `bandwidth_factor` | $b$ | Width of the kernels relative to the spread of the data | $b > 0$, no units | `None`: Scott's rule, $n^{-1/(d+4)}$ |
| `backend` | Not applicable | Implementation that performs the calculation | `"scipy"` | `None`: `"scipy"` |
| Return value | $\hat{f}(x)$ | Estimated density | Shape $(m,)$; the inverse of the product of the units of all variables | — |

The bandwidth is given as a factor and not in the units of the data. For one variable
with the standard deviation $s$ (divisor $n - 1$), the kernel has the standard
deviation $h = b\,s$. For a chosen $h$, pass `h / s`.

## Mathematical formulation

For one variable, the estimate is

$$
\hat{f}(x) = \frac{1}{n h} \sum_{i=1}^{n} \varphi\!\left(\frac{x - x_i}{h}\right),
\qquad \varphi(u) = \frac{1}{\sqrt{2\pi}}\, e^{-u^2/2}, \qquad h = b\,s .
$$ (kde-definition)

This is the definition of the NIST Dataplot manual for the Gaussian kernel
{footcite:p}`nist-kde`. For $d$ variables with the covariance matrix $S$, the kernel
is a normal density with the covariance matrix $H = b^2 S$:

$$
\hat{f}(x) = \frac{1}{n \sqrt{(2\pi)^d \det H}} \sum_{i=1}^{n}
\exp\!\left(-\tfrac{1}{2} (x - x_i)^{\mathsf T} H^{-1} (x - x_i)\right) .
$$ (kde-several)

This choice of $H$ and Scott's rule for $b$ are those of SciPy
{footcite:p}`scipy-gaussian-kde`.

## Theory and mathematical reasoning

### The estimate is a density

Each kernel is a normal density: it is positive and its integral is 1. The average of
$n$ such functions is also positive with the integral 1. The mean of $\hat{f}$ is the
mean of the data. Its variance is larger than that of the data, because every kernel
adds the variance $h^2$.

### What the density means

The value $\hat{f}(x)$ is not a probability. The probability of a value between $a$ and
$c$ is the area below the curve between them. For a short interval of the length
$\Delta$ around $x$, it is about $\hat{f}(x)\,\Delta$. A density can be larger than 1.

### Width of the kernels

If $h$ is small, each observation gets its own peak and the curve shows random details.
If $h$ is large, the curve is smooth, but real details vanish. The expected errors of
both kinds shrink together only if $h$ becomes smaller as $n$ grows, but slowly.
Scott's rule $b = n^{-1/(d+4)}$ does this. It suits data with one peak. For several
separate peaks, $s$ measures the distance between the peaks and not their width, so
the rule smooths too much. SciPy's documentation gives the same warning
{footcite:p}`scipy-gaussian-kde`.

### Units

Let $y = a + c\,x$ with $c \ne 0$. The factor $b$ stays the same, $h$ becomes
$|c|\,h$, and the density becomes $\hat{f}(x)/|c|$. The shape of the curve does not
depend on the units. For several variables, the same holds for every invertible linear map, with its determinant instead of $c$.
Axilentra uses this: it replaces the variables by uncorrelated combinations with the variance 1 before it calls
SciPy, and corrects the result. So very large and very small values and strongly related variables work.

### Several variables

For every additional variable, the data become sparser. Many more observations are
needed for the same accuracy. In practice, the method is useful for up to about three
variables.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ observations, $m$ points, $d$ variables | $O(n m d + n d^2)$ |
| Auxiliary memory | $O((n + m)\,d)$ |
| Input dimensions | 1 or 2 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** they raise `ValueError`, in the values and in the
  points.
- **Data without spread:** if a variable is constant, if it is a linear combination of
  others, or if there are not more observations than variables, $H$ has no inverse
  and the function raises `ValueError`. This includes variables that are dependent up to a part of about
  $10^{-10}$ of their spread.
- **Limits of the data:** the curve also extends to impossible values, for example
  negative times, and is too low just inside such a limit.
- **Far points:** the density is exactly 0 where it is below the smallest number in double
  precision, about $5 \cdot 10^{-324}$, measured in units in which the data have the variance 1.
- **Overflow:** if the data are so close together that a density exceeds about
  $1.8 \cdot 10^{308}$, the function raises `OverflowError`.
- **Kernel and weights:** only the Gaussian kernel is available. Weights are not
  supported.
- **Cost:** every point is compared with every observation. Choose only as many points
  as you need.
- **Execution:** the calculation runs on the CPU.

## When, where, and why to use the method

Use kernel density estimation when:

- you want to see the shape of a distribution without assuming a formula;
- you compare the shapes of several samples of different sizes in one plot;
- you need an estimated density at certain points.

Avoid it, or take care, when:

- you need only a few numbers, such as the median. Use [quantiles](quantile.md);
- the values are counts or categories. Use a bar chart;
- the values have a hard limit with many observations near it;
- conclusions depend on small peaks. Try several bandwidths, and trust only what
  remains visible.

## Illustrations of the theory

```{figure} assets/kernel_density_definition.svg
:alt: Three small dashed bell curves centered at the observations 1, 2 and 4, and their solid sum, which has a high peak near 1.5 and a lower one near 4.

The estimate for the observations 1, 2, and 4 with $b = 0.5$. Each dashed kernel has
the area 1/3; the solid curve is their sum.
```

The figures on this page are calculated from the values named in them, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/distribution_methods.py).

## Worked practical example

### Problem statement

Four deliveries arrived at 8, 8, 14, and 14 o'clock. How does the estimated density at
11 o'clock compare with that at 8 o'clock, with Scott's rule and with kernels of one
hour? The data are constructed for this example.

### Mathematical setup

There are $n = 4$ observations of $d = 1$ variable. The points are 8 and 11. Both are
computed with {eq}`kde-definition` for two values of $h$.

### Step-by-step mathematical solution

The mean is 11 and all deviations are ±3, so
$s = \sqrt{4 \cdot 9 / 3} = \sqrt{12} \approx 3.464$ hours.

**Scott's rule.** With $b = 4^{-1/5} \approx 0.758$, the width is $h \approx 2.625$
hours. Two observations lie at the distance 0 from 8 o'clock and two at the distance
6. All four lie at the distance 3 from 11 o'clock:

$$
\hat{f}(8) = \frac{\varphi(0) + \varphi(2.285)}{2 \cdot 2.625} \approx 0.082, \qquad
\hat{f}(11) = \frac{\varphi(1.143)}{2.625} \approx 0.079 .
$$

**One hour.** For $h = 1$, the factor is $b = 1/\sqrt{12} \approx 0.289$, and

$$
\hat{f}(8) = \frac{\varphi(0) + \varphi(6)}{2} \approx 0.199, \qquad
\hat{f}(11) = \varphi(3) \approx 0.004 .
$$

Scott's rule claims that deliveries at 11 o'clock are nearly as frequent as at 8. The
narrow kernels show two separate groups. The data have two peaks, so the rule smooths
too much. Four observations are too few to decide in general which picture is right.

### Reproduction with Python and Axilentra

```python
import math

import numpy as np

from axilentra.statistics import kernel_density

arrivals = [8, 8, 14, 14]
hours = [8, 11]

scott = kernel_density(arrivals, hours)
narrow = kernel_density(arrivals, hours, bandwidth_factor=1 / math.sqrt(12))
print("Scott's rule:", scott.round(3))
print("one hour:    ", narrow.round(3))


# Compare with the solution above; allow a few roundings in double precision.
def bell(u):
    return math.exp(-(u**2) / 2) / math.sqrt(2 * math.pi)


h = 4 ** (-1 / 5) * math.sqrt(12)
by_hand = [(bell(0) + bell(6 / h)) / (2 * h), bell(3 / h) / h]
np.testing.assert_allclose(scott, by_hand, rtol=1e-13)
np.testing.assert_allclose(narrow, [(bell(0) + bell(6)) / 2, bell(3)], rtol=1e-13)
```

The example needs the `scipy` extra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
Scott's rule: [0.082 0.079]
one hour:     [0.199 0.004]
```

The numbers agree with the solution above.

```{figure} assets/kernel_density_example.svg
:alt: Density of the arrival times from 0 to 22 o'clock. With Scott's rule, one broad hump covers both groups. With kernels of one hour, there are two separate peaks at 8 and 14 o'clock and almost nothing at 11.

Both estimates. The marks on the axis show the four deliveries.
```

**How to read the figure.** The marks on the axis are the data: two deliveries at each of two times. A
high curve means that deliveries near this time are likely, and the area under each curve is 1. The
dashed curve uses Scott's rule and the solid one kernels of one hour. Look at 11 o'clock, where nothing was
delivered: the wide kernels fill the gap, and the narrow ones leave it empty.

## Advanced example: waiting times that cannot be negative

### Problem statement

A hospital recorded the waiting times of 400 patients. How are they distributed, and how likely
are very short waits? The default estimate says that the density falls towards 0 minutes, as if
short waits were rare. It also gives a density for negative times.

The data are simulated from an exponential distribution with a mean of 12 minutes. Its density
is highest at 0.

In the simple example, the question was the bandwidth. Here, there is a second problem: the data
have a limit that the method does not know.

### Mathematical setup

Near 0, a kernel spreads part of its probability to negative times, where it is lost. Mirror the
data: estimate the density of $x_1, \dots, x_n, -x_1, \dots, -x_n$, and double it for $x \ge 0$.
What a kernel loses on the left comes back from its mirror image:

$$
\hat{f}_{\text{mirrored}}(x) = \hat{f}(x) + \hat{f}(-x), \qquad x \ge 0 .
$$ (kde-mirrored)

*Bandwidth.* Split the data into five parts. For each factor, estimate the density from four
parts, and compute the mean logarithm of the density at the observations of the fifth part. A
good density makes the left-out observations likely. Choose the factor with the largest mean.

`bandwidth_factor` is relative to the standard deviation of the data it receives. The mirrored
data have a larger one, so the program converts the factor.

### Step-by-step mathematical solution

*The loss at the limit.* For one kernel centered at $x_i = 0$, half of its area lies at negative
times. In general, the share $\Phi(-x_i/h)$ of a kernel is lost. For exponential data with the
mean $\lambda = 12$, the average loss is, for small $h$,

$$
\int_0^\infty \frac{1}{\lambda} e^{-x/\lambda}\, \Phi(-x/h)\, dx \approx \frac{h}{\lambda \sqrt{2 \pi}} .
$$

Scott's rule gives $b = 400^{-1/5} = 0.30$ and $h \approx 0.30 \cdot 12 = 3.6$ minutes. The loss
is about $0.30 \cdot 0.399 = 12\%$ of all patients.

*The density at 0.* Without mirroring, only the half of the neighborhood that contains data
contributes, so the estimate is less than half of the true $1/12 = 0.083$. Mirroring doubles it.
The result is still too low, because the mirrored curve is flat at 0, while the true density
falls from there.

### Reproduction with Python and Axilentra

```python
import random

import numpy as np

from axilentra.statistics import kernel_density

generator = random.Random(16)
waiting = np.array([generator.expovariate(1 / 12) for _ in range(400)])
part = np.arange(400) % 5


def mirrored_density(values, points, factor=None):
    """Estimate the density of values that cannot be negative."""
    both = np.concatenate([values, -values])
    # The factor is relative to the deviation, which is larger for the mirrored data.
    scale = values.std(ddof=1) / both.std(ddof=1)
    density = 2 * kernel_density(both, points, bandwidth_factor=factor * scale)
    return np.where(points >= 0, density, 0)


factors = [0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8]
scores = [
    np.mean(
        [
            np.log(mirrored_density(waiting[part != k], waiting[part == k], factor)).mean()
            for k in range(5)
        ]
    )
    for factor in factors
]
best = factors[int(np.argmax(scores))]
print("best factor:", best, " Scott's rule:", round(400 ** (-1 / 5), 2))

grid = np.linspace(-20, 80, 1001)
curves = {
    "default": kernel_density(waiting, grid),
    "mirrored": mirrored_density(waiting, grid, best),
}
exact = np.where(grid >= 0, np.exp(-grid / 12) / 12, 0)
for name, curve in curves.items():
    impossible = curve[grid < 0].sum() * 0.1
    print(
        f"{name:9} at 0 minutes {curve[200]:.3f}, at 12 minutes {curve[320]:.3f}, "
        f"share of negative times {impossible:.1%}"
    )
print(f"exact     at 0 minutes {exact[200]:.3f}, at 12 minutes {exact[320]:.3f}")
```

### Results and example visualizations

The program prints:

```text
best factor: 0.4  Scott's rule: 0.3
default   at 0 minutes 0.037, at 12 minutes 0.029, share of negative times 11.5%
mirrored  at 0 minutes 0.068, at 12 minutes 0.031, share of negative times 0.0%
exact     at 0 minutes 0.083, at 12 minutes 0.031
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/kernel_density_data.svg
:alt: Histogram of the 400 waiting times in intervals of two minutes. The bars are highest at the left edge, 75 patients in the first, and fall towards the right, with single patients beyond 50 minutes.

The 400 waiting times. The marks below the axis show the single patients.
```

**How to read the figure.** The height of a bar shows how many patients waited that long. The
bars end abruptly at 0, and the first ones are the highest. Any density that falls towards 0
contradicts this plot.

#### The densities

```{figure} assets/kernel_density_advanced.svg
:alt: Two plots. Left, the exact density falls from 0.083 at 0 minutes. The default estimate is 0.037 at 0, has its maximum near 4 minutes, and extends to minus 10 minutes. The mirrored estimate starts at 0.068 and follows the exact density closely from about 5 minutes. Right, the mean logarithm of the density for left-out patients against the factor, with a maximum at 0.4 and a flat top between 0.3 and 0.6.

Left: both estimates and the exact density. Right: choice of the bandwidth factor.
```

**How to read the figure.** On the left, look at the region around 0. The default curve
continues into impossible times and bends down where the exact one is highest. Beyond about 10
minutes, all curves agree. On the right, the highest point marks the best factor. The top is
flat, so factors from 0.3 to 0.6 are almost equally good.

**What this means for the hospital.** Short waits are the most frequent ones. The default
estimate hides this and assigns 11.5% of the patients to negative times. The mirrored estimate
assigns none, and its value at 0 is 0.068 instead of 0.037. The exact value, 0.083, is not
reached: statements about the first two minutes remain uncertain. Away from the limit, the
default estimate is good enough.

**Before you use this with your own data:**

- Ask whether your variable has a limit, such as 0 for times and amounts, or 0 and 1 for shares.
  Compute the density beyond it, as in the program.
- Mirroring helps if the density is not 0 at the limit. It suits a flat density best.
- For positive data that spread over several orders of magnitude, estimate the density of the
  logarithms instead, and divide it by $x$ to convert it back.
- Choose the bandwidth with left-out data or by comparing several curves. Scott's rule assumes
  data with one peak.
- Compare the curve with a histogram. If they disagree at an edge, trust the histogram.

## Tutorials

These tutorials use the method in practice, each with a simple and an advanced notebook:

- [Describing a distribution](../../tutorials/tutorial-05-shape-of-a-distribution.md): the density
  of skewed data, and the choice of the bandwidth.
- [Sums of waiting times](../../tutorials/tutorial-16-sums-of-waiting-times.md): data with two
  groups, compared with a Gauss–Hermite series.

## References and Further Reading

The NIST Dataplot manual supports the definition for one variable. The SciPy
documentation supports the form for several variables, Scott's rule, and the warning
about several peaks.

```{footbibliography}
```
