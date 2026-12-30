# Kernel mean embedding

## Overview

The kernel mean embedding describes a sample by similarities: at each point, it is the mean similarity between the
point and all observations. Two samples can be compared by the difference of these functions.

The input is a sample of one or several variables, the points at which the embedding is computed, and the bandwidth, which decides
what counts as similar. The result is one number between 0 and 1 per point.

You need the [arithmetic mean](arithmetic_mean.md). The [kernel density](kernel_density.md) is closely related.

In Axilentra, the method identifier is `statistics.kernel_mean_embedding`. The source catalog entry is
[C0305](../../IMPLEMENTATION_PROGRESS.md#c0305).

## Axilentra usage

```python
from axilentra.statistics import kernel_mean_embedding

result = kernel_mean_embedding([2, 2, 2], [2, 100], bandwidth=1.0)
assert result.tolist() == [1.0, 0.0]
```

The full signature is `kernel_mean_embedding(values, points, bandwidth, *, kernel="gaussian", backend=None)`. See the
[API reference](../../api/statistics.md) for accepted types and errors. The function is available
from version 0.4.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_n$ | Sample | $n \ge 1$ observations of $d$ variables; shape $(n,)$ for $d = 1$ or $(n, d)$ | Required |
| `points` | $t$ | Points at which the embedding is computed | $k$ points; shape $(k,)$ or $(k, d)$, like `values` | Required |
| `bandwidth` | $\sigma$ | Width of the kernel | Positive number in the unit of the values | Required |
| `kernel` | $k(x, t)$ | Similarity of two points | `"gaussian"` or `"laplacian"` | `"gaussian"` |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $\hat\mu(t)$ | Embedding at each point | $k$ numbers from 0 to 1 | — |

## Mathematical formulation

For observations $x_1, \dots, x_n$ and a kernel $k$, the embedding is the function

$$
\hat\mu(t) = \frac1n \sum_{i=1}^{n} k(x_i, t)
$$ (kme-definition)

{footcite:p}`muandet-2017`. Axilentra offers two kernels:

$$
\text{Gaussian: } k(x, t) = \exp\!\left( -\frac{\sum_l (x_l - t_l)^2}{2\sigma^2} \right), \qquad
\text{Laplacian: } k(x, t) = \exp\!\left( -\frac{\sum_l |x_l - t_l|}{\sigma} \right) .
$$ (kme-kernels)

The Laplacian kernel adds the absolute differences of the coordinates. It does not use the Euclidean distance. Some sources
multiply by a parameter instead of dividing by a width; check the formula before you compare numbers.

## Theory and mathematical reasoning

### Why a mean of functions

The source describes $\hat\mu$ as the mean of the functions $k(x_i, \cdot)$ in a space of functions with an inner product. In this
space, the value of a function at $t$ is its inner product with $k(t, \cdot)$. So evaluating the mean at $t$ gives
{eq}`kme-definition`. For a finite number of points, no knowledge of this space is needed.

### Different distributions have different embeddings

Both kernels are *characteristic*: two distributions with the same embedding function are equal
{footcite:p}`muandet-2017,sriperumbudur-2010`. This does not hold for every similarity. With the product $x \cdot t$, for example, only the
means would be compared. The statement is about the complete function, not about its values at a few points.

### Comparing two samples

The squared distance of two embeddings in this space needs only means of the kernel over pairs:

$$
\| \hat\mu_x - \hat\mu_y \|^2 = \overline{k(x, x')} + \overline{k(y, y')} - 2\, \overline{k(x, y)} .
$$ (kme-distance)

This is the squared *maximum mean discrepancy*, in the version that includes the pairs of an observation with
itself {footcite:p}`muandet-2017`. Each mean is the mean of an embedding at the observations. Axilentra has no
function for it yet; the advanced example shows the three calls.

### Relation to the kernel density

For the Gaussian kernel and one variable, $\hat\mu(t) = \sqrt{2\pi}\,\sigma \cdot$ the kernel density with the same width. For
[`kernel_density`](kernel_density.md), this is `bandwidth_factor` $= \sigma / s$, with the standard deviation $s$ of the sample (divisor
$n - 1$). The embedding is not a
density: it does not integrate to 1, and its values are similarities.

### Choice of the bandwidth

- If $\sigma$ is much smaller than the distances of the observations, each one is similar only to itself.
- If $\sigma$ is much larger, everything is similar to everything, and all embeddings are close to 1.

A common starting point is the median distance between observations. The source warns that it can be a poor choice. It
is not a default here, because each sample would get another bandwidth, and the embeddings could not be compared.

## Properties, computational characteristics, and limitations

For $n$ observations, $k$ points, and $d$ variables:

| Property | Value |
| --- | --- |
| Time | $O(nkd)$ |
| Auxiliary memory | $O((n + k) d)$ |
| Input dimensions | 1 or 2 |
| Processes arrays in bulk | Yes |

- **Missing values and infinities:** in `values`, all results are `NaN`. In a point, only its own result is.
- **Precision:** the absolute error is about $10^{-15}$. Similarities below about $10^{-308}$ lose digits and become 0.
- **Noise:** for independent observations, the standard deviation of a value is at most $1/(2\sqrt{n})$, because the
  similarities lie between 0 and 1.
- **Units:** all variables share the bandwidth. Scale variables with different units first.

## When, where, and why to use the method

Use the embedding when:

- you compare samples of one or several variables and can say which distance counts as similar;
- a method needs a sample as a function, for example to compare it with others.

Avoid it, or take care, when:

- you want probabilities. Use the [kernel density](kernel_density.md);
- there is no reason for a bandwidth. The [energy distance](energy_distance.md) needs none.

## Illustrations of the theory

```{figure} assets/kernel_mean_embedding_definition.svg
:alt: Left, the Gaussian and the Laplacian kernel around 0: a bell and a peak. Right, the embedding of the values 0, 1, and 3 as the mean of three bells.

Left: both kernels with the bandwidth 1. Right: the embedding (blue) is the mean of the kernels of all observations
(gray).
```

The figures on this page are calculated from constructed values, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/comparison_methods.py).

## Worked practical example

### Problem statement

A shop has customers at the kilometers 0, 1, and 3 of a road. How similar is a location at kilometer 1 to the customers on average, if
the similarity halves with one kilometer? The data are constructed for this example.

### Mathematical setup

The Gaussian kernel with $\sigma = 1/\sqrt{2 \ln 2} \approx 0.849$ km is $k(x, t) = 2^{-(x - t)^2}$. The Laplacian kernel with
$\sigma = 1/\ln 2 \approx 1.443$ km is $k(x, t) = 2^{-|x - t|}$. Both give $1/2$ for a distance of 1 km. Apply {eq}`kme-definition`.

### Step-by-step mathematical solution

| Customer | Distance to 1 km | Gaussian | Laplacian |
| --- | --- | --- | --- |
| 0 km | 1 km | $1/2$ | $1/2$ |
| 1 km | 0 km | $1$ | $1$ |
| 3 km | 2 km | $1/16$ | $1/4$ |
| Mean | — | $25/48 \approx 0.521$ | $7/12 \approx 0.583$ |

The kernels agree at 0 and 1 km. The far customer counts less with the Gaussian kernel.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import kernel_mean_embedding

customers = [0, 1, 3]  # Kilometers.

(gaussian,) = kernel_mean_embedding(customers, [1], 1 / math.sqrt(2 * math.log(2)))
(laplacian,) = kernel_mean_embedding(customers, [1], 1 / math.log(2), kernel="laplacian")
print(f"Gaussian: {gaussian:.4f}, Laplacian: {laplacian:.4f}")

assert math.isclose(gaussian, 25 / 48)
assert math.isclose(laplacian, 7 / 12)
```

### Results and example visualizations

The program prints:

```text
Gaussian: 0.5208, Laplacian: 0.5833
```

```{figure} assets/kernel_mean_embedding_example.svg
:alt: Embeddings of the customers along the road from -2 to 5 kilometers for both kernels, with the customers marked at 0, 1, and 3. At 1 kilometer, the Gaussian embedding is 0.52 and the Laplacian one 0.58.

Mean similarity of each location to the customers.
```

**How to read the figure.** The curves are highest where many customers are close. The points at kilometer 1 are the results of the table. The
Laplacian curve has a corner at each customer.

## Advanced example: the bandwidth decides what is seen

### Problem statement

Two filling lines have the same mean and the same spread of their errors. One line has a single typical error of 0, the other one switches
between two settings. Can the embeddings tell the lines apart, and for which bandwidth?

The simple example evaluated one point. Here, two samples are compared through their complete embeddings, with
three bandwidths. The data are simulated, with 150 fillings per line.

### Mathematical setup

Compute {eq}`kme-distance` for $\sigma = 0.01$, $0.5$, and $100$ ml. Compare each result with those of 199 random divisions of all
300 fillings.

### Step-by-step mathematical solution

*Expected values at 0 for $\sigma = 0.5$.* For a normal distribution with the mean $a$ and the variance $s^2$, the mean similarity to 0 is
$\frac{\sigma}{\sqrt{\sigma^2 + s^2}} \exp\big( -\frac{a^2}{2(\sigma^2 + s^2)} \big)$.

- Single setting, $a = 0$, $s^2 = 1$: $0.5/\sqrt{1.25} = 0.447$.
- Two settings, $a = \pm 0.9$, $s^2 = 0.19$: $0.5/\sqrt{0.44} \cdot e^{-0.81/0.88} = 0.754 \cdot 0.398 = 0.300$.

*For $\sigma = 100$.* All distances are tiny compared with $\sigma$. The similarities are about $1 - (x - t)^2/20000$. In {eq}`kme-distance`, the
spread then cancels, and about $(\bar{x} - \bar{y})^2/\sigma^2$ remains. Only the means count, and they are equal except for chance.

### Reproduction with Python and Axilentra

```python
import random

from axilentra.statistics import kernel_mean_embedding

generator = random.Random(8)

# Errors in milliliters. Both distributions have the mean 0 and the variance 1.
single = [generator.gauss(0, 1) for _ in range(150)]
switching = [generator.choice([-0.9, 0.9]) + generator.gauss(0, 0.19**0.5) for _ in range(150)]


def squared_distance(x, y, bandwidth):
    within = sum(kernel_mean_embedding(z, z, bandwidth).mean() for z in (x, y))
    return float(within - 2 * kernel_mean_embedding(x, y, bandwidth).mean())


def test(bandwidth, repeats=199):
    """Compare the distance with those of random divisions of the same fillings."""
    observed = squared_distance(single, switching, bandwidth)
    pooled, by_chance = single + switching, []
    for _ in range(repeats):
        generator.shuffle(pooled)
        by_chance.append(squared_distance(pooled[:150], pooled[150:], bandwidth))
    share = (1 + sum(value >= observed for value in by_chance)) / (repeats + 1)
    return observed, by_chance, share


results = {bandwidth: test(bandwidth) for bandwidth in (0.01, 0.5, 100)}
for bandwidth, (observed, _, share) in results.items():
    at_zero = [kernel_mean_embedding(z, [0.0], bandwidth)[0] for z in (single, switching)]
    print(
        f"bandwidth {bandwidth:<4}  at 0: {at_zero[0]:.5f} and {at_zero[1]:.5f}, "
        f"squared distance {observed:.1e}, share {share:.3f}"
    )
```

### Results and example visualizations

The program prints:

```text
bandwidth 0.01  at 0: 0.00845 and 0.00657, squared distance 1.5e-02, share 0.080
bandwidth 0.5   at 0: 0.45420 and 0.27905, squared distance 5.9e-02, share 0.005
bandwidth 100   at 0: 0.99995 and 0.99995, squared distance 4.8e-07, share 0.560
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/kernel_mean_embedding_data.svg
:alt: Two histograms of errors from -3 to 3 milliliters. The first line has one peak at 0, the second line two peaks near -0.9 and 0.9.

Errors of both lines.
```

**How to read the figure.** Both histograms have the same center and the same spread, but the second one has a gap where the first one
is highest. The mean and the standard deviation cannot show this.

#### The embeddings

```{figure} assets/kernel_mean_embedding_advanced.svg
:alt: Three plots of both embeddings against the error, for the bandwidths 0.01, 0.5, and 100. With 0.01, both are dense spikes. With 0.5, one has a single maximum and the other one two maxima. With 100, both are equal to 1 and coincide.

Embeddings of both lines for three bandwidths. The vertical axes differ.
```

**What this means for the decision.** With 0.5 ml, the embeddings differ clearly, and no random division reaches the
distance. With 0.01 ml, almost every filling is similar only to itself, and the difference is hard to tell from chance. With
100 ml, the difference disappears. The bandwidth should be about as large as the structure that matters, here the 0.9 ml between a setting and the
center.

**Before you use this with your own data:**

- Choose the bandwidth from the question, before you see the results. Trying many and reporting the best one gives
  false alarms.
- Use the same bandwidth and the same kernel for all samples that you compare.
- {eq}`kme-distance` is positive also for equal distributions. Always compare it with random divisions.

## Tutorials

This tutorial compares the methods in practice, with a simple and an advanced notebook:

- [Choosing how to compare two samples](../../tutorials/tutorial-11-comparing-distributions.md):
  the choice of a bandwidth for a real question, in the advanced
  notebook.

## References and Further Reading

Muandet and others define the embedding and its estimate, and discuss the bandwidth. Sriperumbudur and others prove for
which kernels different distributions have different embeddings.

```{footbibliography}
```
