# Anderson–Darling criterion

## Overview

The two-sample Anderson–Darling criterion averages the squared difference of two distribution functions, like the
[Cramér–von Mises criterion](cramer_von_mises_criterion.md), but gives differences in the tails more weight. It is
the statistic of a test of whether two samples come from the same distribution.

The input is two samples of one variable, which can have different sizes. The result is one number,
at least 0, without a unit. **It is not a distance:** it grows with the sizes of the samples.

You need the idea of a distribution function, explained on the page of the
[Kolmogorov–Smirnov distance](kolmogorov_smirnov_distance.md).

In Axilentra, the method identifier is `statistics.anderson_darling_criterion`. The source catalog entry
is [E0370](../../IMPLEMENTATION_PROGRESS.md#e0370). It is not the one-sample test for a normal distribution, which often has the
same name.

## Axilentra usage

```python
from axilentra.statistics import anderson_darling_criterion

assert anderson_darling_criterion([0], [1]) == 1.0
```

The full signature is `anderson_darling_criterion(x, y, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_1, \dots, x_n$ | First sample | $n \ge 1$ numbers; shape $(n,)$ | Required |
| `y` | $y_1, \dots, y_m$ | Second sample | $m \ge 1$ numbers in the same unit; shape $(m,)$ | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $A^2$ | Criterion | $A^2 \ge 0$; no unit | — |

## Mathematical formulation

Let $F(t)$ be the share of the values $x_1, \dots, x_n$ that are at most $t$, and $G(t)$ the same share
for $y_1, \dots, y_m$. These are the empirical distribution functions of the samples. Let $H$ be the distribution function of
both samples together, with $N = n + m$ values. The criterion is

$$
A^2 = \frac{nm}{N} \int \frac{\big( F(t) - G(t) \big)^2}{H(t) \, \big( 1 - H(t) \big)} \, dH(t)
$$ (ad-definition)

{footcite:p}`scholz-1987`. At the largest value, $H = 1$ and the fraction is $0/0$. The source defines it as 0 there.

For samples, let $z_1 < \dots < z_K$ be the different values, let $c_k$ be the number of observations equal to $z_k$, and
$B_k$ the number of observations up to $z_k$. The integral is then the sum

$$
A^2 = \frac{nm}{N^2} \sum_{k=1}^{K-1} c_k \, \frac{\big( F(z_k) - G(z_k) \big)^2}{(B_k/N)\,(1 - B_k/N)} .
$$ (ad-sum)

## Theory and mathematical reasoning

### Why this weight

Without a difference between the distributions, $F - G$ is 0 on average, but it scatters. The scatter is
largest in the middle and small in the tails: its variance is proportional to $H(1 - H)$. Dividing by this weight
makes the same squared difference count more where chance rarely produces one.

This follows from the variance on the page of the
[Cramér–von Mises criterion](cramer_von_mises_criterion.md). Without equal values, $B_k = k$, and
$\operatorname{E}(F - G)^2 = k(N - k) / (nm(N - 1))$. Insert this into {eq}`ad-sum`: each of the $N - 1$ terms has
the mean $1/(N - 1)$. So all places contribute the same on average, and

$$
\operatorname{E} A^2 = 1 .
$$

### Growth with the samples

If the distributions differ, the factor $nm/N$ makes the criterion grow with the samples, as for the
Cramér–von Mises criterion. Do not compare results of samples with other sizes.

### Equal values

{eq}`ad-sum` applies the definition directly. The criterion is exactly 0 if all values have the same shares in
both samples. But the difference counts only at the upper end of each step, so with equal values, the
direction of the scale matters: `[0, 0]` and `[0, 1]` give 1, and after changing all signs $1/3$.

The source also describes a version with averages of the limits from both sides of a step. It gives other numbers even without equal
values. `scipy.stats.anderson_ksamp` uses that version by default, and it returns a standardized
statistic {footcite:p}`scipy-anderson-ksamp`. Its numbers therefore differ from those of Axilentra.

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
- **Precision:** the relative error is a few roundings. Integers beyond $2^{53}$ can become equal when they are
  converted to double precision.
- **Only the order matters:** the same increasing function of both samples does not change the result, unless
  rounding makes values equal.
- **Not a test:** the function returns no p-value.

## When, where, and why to use the method

Use the criterion when:

- the *shares* of large or small values matter, such as the share of parts outside a tolerance;
- you test two samples with random divisions and expect differences in the spread or in the tails.

Avoid it, or take care, when:

- it matters *how large* the extreme values are. The criterion does not see this. Use the
  [Cramér distance](cramer_distance.md) or compare high [quantiles](quantile.md);
- you need a distance, or compare samples with other sizes;
- the data have many equal values, and the direction of the scale is arbitrary.

## Illustrations of the theory

```{figure} assets/anderson_darling_criterion_definition.svg
:alt: Two plots against the share H from 0 to 1. Left, the weight 1/(H(1-H)), which is 4 in the middle and grows without limit at both ends. Right, the mean squared difference by chance: an arch without the weight and a constant line with it.

Left: weight of a squared difference. Right: what chance contributes on average at each place, without the weight
(arch) and with it (flat).
```

The figures on this page are calculated from constructed values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/comparison_methods.py).

## Worked practical example

### Problem statement

Three parcels of carrier A arrived after 1, 2, and 4 days, and two parcels of carrier B after 2 and 3 days. How large is the
criterion, and which days contribute most? The data are constructed for this example.

### Mathematical setup

Here $n = 3$, $m = 2$, $N = 5$, and $nm/N^2 = 6/25$. The value 2 occurs twice. The largest value, 4, is left out.

### Step-by-step mathematical solution

| Days | $c_k$ | $B_k/N$ | $F - G$ | Term of {eq}`ad-sum` |
| --- | --- | --- | --- | --- |
| 1 | 1 | $1/5$ | $1/3$ | $\tfrac{6}{25} \cdot \tfrac19 \big/ \tfrac{4}{25} = \tfrac16$ |
| 2 | 2 | $3/5$ | $1/6$ | $\tfrac{6}{25} \cdot \tfrac{2}{36} \big/ \tfrac{6}{25} = \tfrac1{18}$ |
| 3 | 1 | $4/5$ | $-1/3$ | $\tfrac{6}{25} \cdot \tfrac19 \big/ \tfrac{4}{25} = \tfrac16$ |

$$
A^2 = \tfrac16 + \tfrac1{18} + \tfrac16 = \tfrac{7}{18} \approx 0.389 .
$$

The first and the third day contribute most. The value is below 1, the mean without a difference.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import anderson_darling_criterion

carrier_a, carrier_b = [1, 2, 4], [2, 3]

criterion = anderson_darling_criterion(carrier_a, carrier_b)
print(f"criterion: {criterion:.4f}")

assert math.isclose(criterion, 7 / 18)
```

### Results and example visualizations

The program prints:

```text
criterion: 0.3889
```

```{figure} assets/anderson_darling_criterion_example.svg
:alt: Bars for the days 1, 2, and 3. The terms of the criterion are one sixth, one eighteenth, and one sixth.

Contribution of each day to the criterion.
```

**How to read the figure.** The bars add up to the criterion. The second day counts twice, because two parcels arrived then, but its difference is
small.

## Advanced example: only the large errors grow

### Problem statement

A supplier replaces a machine. Small deviations from the target size are as common as before. But when a deviation
exceeds 0.01 mm, the part beyond this limit is twice as large as before. Which measure notices this?

The simple example described five parcels. Here, three measures are tested on the same 2000 parts. The data are simulated, so the
change is known.

### Mathematical setup

Compute {eq}`ad-definition`, the [Cramér–von Mises criterion](cramer_von_mises_criterion.md), and the
[Kolmogorov–Smirnov distance](kolmogorov_smirnov_distance.md). Compare each with the results of 199 random divisions of
the 2000 parts into two groups of 1000.

### Step-by-step mathematical solution

*Where the distributions differ.* The deviations of the old machine follow a normal distribution with the standard deviation 1, in
hundredths of a millimeter. Between $-1$ and 1, both distribution functions are equal. For $t < -1$, the difference has the same size as at $-t$ and the opposite sign. For $t > 1$, a deviation of the new machine
is at most $t$ if it was at most $1 + (t - 1)/2$ before:

$$
F(t) - G(t) = \Phi(t) - \Phi\big( \tfrac{1 + t}{2} \big) ,
$$

where $\Phi$ is the distribution function of the standard normal distribution. At $t = 2$, this is $0.977 - 0.933 = 0.044$. The largest gap is only
about 0.045.

*The weight.* At $t = 2$, the share of all parts is $H = (0.977 + 0.933)/2 = 0.955$, and the weight is
$1/(0.955 \cdot 0.045) \approx 23$. In the center, it is $1/(0.5 \cdot 0.5) = 4$. So the same squared difference counts almost six times
as much in this tail.

### Reproduction with Python and Axilentra

```python
import random

from axilentra.statistics import (
    anderson_darling_criterion,
    cramer_von_mises_criterion,
    kolmogorov_smirnov_distance,
)

generator = random.Random(15)


def stretch(deviation):
    """Double the part of a deviation beyond 1."""
    excess = max(abs(deviation) - 1, 0)
    return deviation + excess if deviation > 0 else deviation - excess


# Deviations from the target size in hundredths of a millimeter.
old = [generator.gauss(0, 1) for _ in range(1000)]
new = [stretch(generator.gauss(0, 1)) for _ in range(1000)]


def test(measure, repeats=199):
    """Compare a measure with its results for random divisions of the same parts."""
    observed, pooled, by_chance = measure(old, new), old + new, []
    for _ in range(repeats):
        generator.shuffle(pooled)
        by_chance.append(measure(pooled[:1000], pooled[1000:]))
    share = (1 + sum(value >= observed for value in by_chance)) / (repeats + 1)
    return observed, by_chance, share


results = {
    "Kolmogorov–Smirnov": test(kolmogorov_smirnov_distance),
    "Cramér–von Mises": test(cramer_von_mises_criterion),
    "Anderson–Darling": test(anderson_darling_criterion),
}
for name, (observed, by_chance, share) in results.items():
    chance = sum(by_chance) / len(by_chance)
    print(f"{name:18}  {observed:.3f}, by chance {chance:.3f}, share {share:.3f}")
```

### Results and example visualizations

The program prints:

```text
Kolmogorov–Smirnov  0.058, by chance 0.038, share 0.090
Cramér–von Mises    0.259, by chance 0.189, share 0.240
Anderson–Darling    4.646, by chance 1.023, share 0.010
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/anderson_darling_criterion_data.svg
:alt: Left, histograms of the deviations of both machines: they agree in the center, and the new machine has more parts far outside on both sides. Right, the difference of the distribution functions against the share H: it is negative near the left end, small in the middle, and positive near the right end.

Left: deviations of both machines. Right: difference of the distribution functions, against the share of all parts.
```

**How to read the figure.** On the left, the outlines agree in the center. On the right, the largest differences are close to
both ends, where $H(1 - H)$ is small. The differences in the middle come from chance.

#### The tests

```{figure} assets/anderson_darling_criterion_advanced.svg
:alt: Three rows, one per measure. Gray points show each measure for random divisions, divided by their mean. The observed values of the first two measures lie among the gray points, that of the Anderson-Darling criterion lies to the right of almost all of them.

Observed values and those of 199 random divisions. Each row is divided by its mean by chance, to share one axis. Compare each
diamond only with the points of its own row.
```

**What this means for the decision.** The Anderson–Darling criterion reports a change that chance hardly explains. With the other two
measures, nobody would become suspicious. Their results are not wrong: the distributions are equal in the center, and there these
measures look.

One data set proves little, so the example was repeated with 60 different random numbers, and typical ones were chosen for this page. The share was at
most 0.05 in 58 cases for the Anderson–Darling criterion, in 16 for the Kolmogorov–Smirnov distance, and in 9 for the Cramér–von Mises
criterion. For a shift of the center, the order can be different.

**Before you use this with your own data:**

- Choose the measure before you look at the results. Reporting the best of three gives false alarms.
- The criterion sees only the order of the values. If a few of the largest values become ten times as large, it does not change. Compare high
  [quantiles](quantile.md) or use the [Cramér distance](cramer_distance.md) for this.
- The criterion says that the samples differ, not how. Plot the distributions, or compare the
  [kurtosis](kurtosis.md).

## Tutorials

This tutorial compares the methods in practice, with a simple and an advanced notebook:

- [Choosing how to compare two samples](../../tutorials/tutorial-11-comparing-distributions.md):
  when the weight of the tails changes the decision.

## References and Further Reading

Scholz and Stephens define the criterion, its value at the largest observation, and the version with averages. The mean of 1 is
stated there and derived above.

```{footbibliography}
```
