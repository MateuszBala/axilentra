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

- rare large or small values matter, as for losses, floods, or strengths of materials;
- you test two samples with random divisions and expect differences in the spread or in the tails.

Avoid it, or take care, when:

- the extreme values are unreliable. They have a large weight here;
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

## Advanced example: equal centers, different tails

### Problem statement

A supplier replaces a machine. The deviations from the target size have the same mean and nearly the same spread as before, but the new
machine makes a large error now and then. Which measure reacts to this?

The simple example described five parcels. Here, three measures are tested on the same 800 parts. The data are simulated: the
deviations of the old machine are normal, those of the new one follow a $t$ distribution with 3 degrees of freedom,
scaled to the same variance.

### Mathematical setup

Compute {eq}`ad-definition`, the [Cramér–von Mises criterion](cramer_von_mises_criterion.md), and the
[Kolmogorov–Smirnov distance](kolmogorov_smirnov_distance.md). Compare each with the results of 199 random divisions of
the 800 parts into two groups of 400.

### Step-by-step mathematical solution

*Where the distributions differ.* With the same variance, heavy tails need a narrower center. So the new
machine has more small deviations and more very large ones, and fewer in between. The distribution functions cross in the center.

*The weight.* At $H = 1/2$, the weight is $1/(0.5 \cdot 0.5) = 4$. At $H = 0.01$, it is $1/(0.01 \cdot 0.99) \approx 101$. The same
squared difference counts 25 times as much.

### Reproduction with Python and Axilentra

```python
import math
import random

from axilentra.statistics import (
    anderson_darling_criterion,
    cramer_von_mises_criterion,
    kolmogorov_smirnov_distance,
)

generator = random.Random(5)


def heavy_tails():
    """Draw from the t distribution with 3 degrees of freedom, scaled to the variance 1."""
    return generator.gauss(0, 1) / math.sqrt(generator.gammavariate(1.5, 2))


# Deviations from the target size in hundredths of a millimeter.
old = [generator.gauss(0, 1) for _ in range(400)]
new = [heavy_tails() for _ in range(400)]


def test(measure, repeats=199):
    """Compare a measure with its results for random divisions of the same parts."""
    observed, pooled, by_chance = measure(old, new), old + new, []
    for _ in range(repeats):
        generator.shuffle(pooled)
        by_chance.append(measure(pooled[:400], pooled[400:]))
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
print(f"beyond 3: {sum(abs(d) > 3 for d in old)} old, {sum(abs(d) > 3 for d in new)} new")
```

### Results and example visualizations

The program prints:

```text
Kolmogorov–Smirnov  0.117, by chance 0.061, share 0.005
Cramér–von Mises    0.871, by chance 0.171, share 0.015
Anderson–Darling    5.786, by chance 0.973, share 0.005
beyond 3: 2 old, 4 new
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/anderson_darling_criterion_data.svg
:alt: Left, histograms of the deviations of both machines: the new machine has a higher and narrower center. Right, the difference of the distribution functions against the share H: it is positive on one side of the center and negative on the other.

Left: deviations of both machines. Right: difference of the distribution functions, against the share of all parts.
```

**How to read the figure.** On the left, the few parts far outside are easy to miss. On the right, the difference changes its sign in the center:
the machines have the same center, but another spread around it.

#### The tests

```{figure} assets/anderson_darling_criterion_advanced.svg
:alt: Three rows, one per measure. Gray points show each measure for random divisions, divided by their mean. The observed values lie to the right of almost all gray points in each row, farthest for the Anderson-Darling criterion.

Observed values and those of 199 random divisions. Each row is divided by its mean by chance, to share one axis.
```

**What this means for the decision.** All three measures show that the machines differ. Relative to chance, the
Anderson–Darling criterion reacts most here. This is one simulated data set. It does not prove that the criterion
always wins: if the center shifts, the others can be better.

**Before you use this with your own data:**

- Choose the measure before you look at the results. Reporting the best of three gives false alarms.
- Check the extreme values first. One wrong unit gets a large weight.
- The criterion says that the samples differ, not how. Plot the distributions, or compare the
  [kurtosis](kurtosis.md).

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Choosing how to compare two samples](../../tutorials/tutorial-11-comparing-distributions.md):
  when the weight of the tails changes the decision.

## References and Further Reading

Scholz and Stephens define the criterion, its value at the largest observation, and the version with averages. The mean of 1 is
stated there and derived above.

```{footbibliography}
```
