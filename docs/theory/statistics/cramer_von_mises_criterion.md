# Cramér–von Mises criterion

## Overview

The two-sample Cramér–von Mises criterion averages the squared difference of two distribution functions over all
observations. It depends only on the order of the values, and it is the statistic of a well-known test
of whether two samples come from the same distribution.

The input is two samples of one variable, which can have different sizes. The result is one number,
at least 0, without a unit. **It is not a distance:** it grows with the sizes of the samples.

You need the idea of a distribution function, explained on the page of the
[Kolmogorov–Smirnov distance](kolmogorov_smirnov_distance.md).

In Axilentra, the method identifier is `statistics.cramer_von_mises_criterion`. The source catalog entry
is [E0369](../../IMPLEMENTATION_PROGRESS.md#e0369).

## Axilentra usage

```python
from axilentra.statistics import cramer_von_mises_criterion

assert cramer_von_mises_criterion([0, 0], [1, 1]) == 0.5
```

The full signature is `cramer_von_mises_criterion(x, y, *, backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `x` | $x_1, \dots, x_n$ | First sample | $n \ge 1$ numbers; shape $(n,)$ | Required |
| `y` | $y_1, \dots, y_m$ | Second sample | $m \ge 1$ numbers in the same unit; shape $(m,)$ | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $T$ | Criterion | $0 \le T < nm/(n + m)$; no unit | — |

## Mathematical formulation

Let $F(t)$ be the share of the values $x_1, \dots, x_n$ that are at most $t$, and $G(t)$ the same share
for $y_1, \dots, y_m$. These are the empirical distribution functions of the samples. Let $H$ be the distribution function of
both samples together, with $N = n + m$ values. The criterion is

$$
T = \frac{nm}{N} \int \big( F(t) - G(t) \big)^2 \, dH(t)
= \frac{nm}{N^2} \left( \sum_{i=1}^{n} \big( F(x_i) - G(x_i) \big)^2 + \sum_{j=1}^{m} \big( F(y_j) - G(y_j) \big)^2 \right) .
$$ (cvm-definition)

The second form is the one of Xiao, Gordon, and Yakovlev {footcite:p}`xiao-2007`. In words: take the squared difference at
each observation, average it, and multiply it by $nm/N$.

## Theory and mathematical reasoning

### The difference to the Cramér distance

The [Cramér distance](cramer_distance.md) integrates the same squared difference over $dt$, the unit of the data. Here,
$dH$ gives each observation the same weight, however far it is from the next one. So the criterion depends only on
the order of the values: the logarithm of both samples has the same criterion. The price is the dependence on
$H$. Other samples have another reference, so results of different comparisons do not share a scale.

### Typical size without a difference

Assume that all divisions of the $N$ values into the two samples are equally likely and that no values are
equal. The mean of the criterion is then

$$
\operatorname{E} T = \frac{N + 1}{6N} \approx \frac16 .
$$ (cvm-mean)

*Proof.* Let $D_k = nm (F - G)$ at the value number $k$ in ascending order, and let $A_k$ be the number of values from the
first sample up to there. Then $D_k = N A_k - nk$. The count $A_k$ has a hypergeometric distribution with the mean
$nk/N$ and the variance $k (N - k) \, nm / (N^2 (N - 1))$. So $\operatorname{E} D_k^2 = nm \, k(N - k)/(N - 1)$. Insert this
into $T = \sum_k D_k^2 / (nm N^2)$ and use $\sum_k k(N - k) = N(N^2 - 1)/6$.

### Growth with the samples

If the distributions differ, the integral approaches a fixed positive number, and the factor $nm/N$ keeps growing.
Dividing the criterion by $nm/N$ removes most of this growth. The result still depends on the ratio of the
sample sizes, because $H$ mixes both distributions with the weights $n/N$ and $m/N$.

### Equal values

The source assumes that no values are equal. Axilentra applies the integral in {eq}`cvm-definition` also to repeated
values. The criterion is then exactly 0 if all values have the same shares in both samples. But the
difference counts only at the upper end of each step, so **the direction of the scale matters**:

| `x` | `y` | Criterion | After changing all signs |
| --- | --- | --- | --- |
| 0, 0 | 0, 1 | $3/16$ | $1/16$ |

SciPy uses average ranks for equal values {footcite:p}`scipy-cramervonmises`. This does not depend on the
direction, but gives $1/15$ for `[0, 0]` and `[0, 0, 0]`, whose distributions are equal. Without equal values, both
results agree.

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
- **Range:** $T < nm/N$, because the squared difference is at most 1, and 0 at the largest value.
- **Not a test:** the function returns no p-value.

## When, where, and why to use the method

Use the criterion when:

- you test whether two samples come from the same distribution, with random divisions;
- differences over a wide range matter more than one large gap.

Avoid it, or take care, when:

- you compare results of samples with different sizes;
- the data have many equal values, such as grades from 1 to 5, and the direction of the scale is arbitrary;
- you need a distance. Use the [Kolmogorov–Smirnov](kolmogorov_smirnov_distance.md) or the
  [Cramér distance](cramer_distance.md).

## Illustrations of the theory

```{figure} assets/cramer_von_mises_criterion_definition.svg
:alt: Two plots of the squared difference of two distribution functions for the same samples with one far value. Left, against the value: the bar up to the far value is very wide. Right, against the rank of the observations: all bars have the same width.

The same squared differences with two kinds of width. Left: the width in the unit of the data, as for the
Cramér distance. Right: the same width for each observation, as for the criterion.
```

The figures on this page are calculated from constructed values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/comparison_methods.py).

## Worked practical example

### Problem statement

Three parcels of carrier A arrived after 1, 2, and 4 days, and two parcels of carrier B after 2 and 3 days. How large is the
criterion? The data are constructed for this example.

### Mathematical setup

Here $n = 3$, $m = 2$, and $N = 5$, so $nm/N^2 = 6/25$. The value 2 occurs twice, so it counts twice.

### Step-by-step mathematical solution

| Days | Count | $F - G$ | Count × square |
| --- | --- | --- | --- |
| 1 | 1 | $1/3$ | $4/36$ |
| 2 | 2 | $2/3 - 1/2 = 1/6$ | $2/36$ |
| 3 | 1 | $2/3 - 1 = -1/3$ | $4/36$ |
| 4 | 1 | $0$ | $0$ |

$$
T = \frac{6}{25} \cdot \frac{10}{36} = \frac{1}{15} \approx 0.067 .
$$

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import cramer_von_mises_criterion

carrier_a, carrier_b = [1, 2, 4], [2, 3]

criterion = cramer_von_mises_criterion(carrier_a, carrier_b)
print(f"criterion: {criterion:.4f}")

assert math.isclose(criterion, 1 / 15)
```

### Results and example visualizations

The program prints:

```text
criterion: 0.0667
```

```{figure} assets/cramer_von_mises_criterion_example.svg
:alt: Bars of the squared difference for the five observations 1, 2, 2, 3, and 4 days, with the heights one ninth, one thirty-sixth, one thirty-sixth, one ninth, and zero.

Squared difference of the shares at each of the five observations.
```

**How to read the figure.** Each observation has one bar of the same width. The criterion is the mean height,
$10/36/5 = 1/18$, times $nm/N = 6/5$.

## Advanced example: comparing studies of different sizes

### Problem statement

Four laboratories compare the same two materials. The laboratories measure 50, 200, 800, and 3200 samples of each material.
Whose result shows the largest difference between the materials?

The simple example had one comparison. Here, results with different sample sizes are compared. The data are simulated:
the strengths differ by 0.3 standard deviations in all laboratories. To see the typical result instead of one random one, each
study is repeated 40 times.

### Mathematical setup

Compute {eq}`cvm-definition` for each study, and divide it by $nm/N = n/2$. For comparison, repeat the studies with two
samples of the *same* material.

### Step-by-step mathematical solution

*The expected value.* The materials do not change, so for large samples the integral in {eq}`cvm-definition` is the
same number $\theta$ in all laboratories. The criterion is about

$$
T \approx \tfrac{n}{2} \, \theta + \text{a part from chance that does not grow like } n .
$$

Numerical integration for a shift by 0.3 gives $\theta = 0.0082$. Without a difference, $\theta = 0$, and by {eq}`cvm-mean` the mean is
about $1/6$ for every size.

### Reproduction with Python and Axilentra

```python
import random

from axilentra.statistics import cramer_von_mises_criterion

generator = random.Random(6)


def measure(count, mean):
    return [generator.gauss(mean, 1) for _ in range(count)]


sizes, repeats = [50, 200, 800, 3200], 40
different, same = {}, {}
for n in sizes:
    different[n] = [
        cramer_von_mises_criterion(measure(n, 0), measure(n, 0.3)) for _ in range(repeats)
    ]
    same[n] = [cramer_von_mises_criterion(measure(n, 0), measure(n, 0)) for _ in range(repeats)]
    mean, chance = sum(different[n]) / repeats, sum(same[n]) / repeats
    print(f"n = {n:4}: mean {mean:6.3f}, divided by n/2 {mean / (n / 2):.4f}, same {chance:.3f}")
```

### Results and example visualizations

The program prints:

```text
n =   50: mean  0.284, divided by n/2 0.0114, same 0.158
n =  200: mean  1.051, divided by n/2 0.0105, same 0.152
n =  800: mean  3.771, divided by n/2 0.0094, same 0.182
n = 3200: mean 13.858, divided by n/2 0.0087, same 0.161
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/cramer_von_mises_criterion_data.svg
:alt: Densities of the strengths of both materials, two bell curves of the same width, shifted by 0.3 standard deviations. They overlap almost completely.

Distributions from which all laboratories draw their samples.
```

**How to read the figure.** The materials differ a little, by the same amount in every laboratory. Any difference between
the results comes from the sizes of the samples and from chance.

#### The results

```{figure} assets/cramer_von_mises_criterion_advanced.svg
:alt: Two plots against the sample size on logarithmic axes. Left, the criterion: points for different materials rise from about 0.3 to about 14, points for the same material stay around 0.17. Right, the criterion divided by n over 2: the points for different materials approach a constant near 0.008, those for the same material fall.

Left: criterion of each study. Right: the same results divided by $n/2$. The lines connect the means.
```

**What this means for the decision.** The criterion of the largest laboratory is many times that of the smallest one, but
all laboratories compare the same two materials. The criterion measures the *evidence* for a difference, not its size. After the
division by $n/2$, the results approach $\theta = 0.0082$. For small samples, chance still adds to the result.

**Before you use this with your own data:**

- For the size of a difference, report a distance or the shift itself.
- To judge the evidence, compare with random divisions of the same data, as on the page of the
  [Kolmogorov–Smirnov distance](kolmogorov_smirnov_distance.md).
- Check for equal values. If there are many, change the signs and compare the results.

## Tutorials

This tutorial compares the methods in practice, with a simple and an advanced notebook:

- [Choosing how to compare two samples](../../tutorials/tutorial-11-comparing-distributions.md):
  the criterion in a test with random divisions.

## References and Further Reading

Xiao, Gordon, and Yakovlev give the formula for two samples. The SciPy documentation describes the version with
ranks. The mean and the range are derived above.

```{footbibliography}
```
