# Z-score

## Overview

The z-score, or *standard score*, tells how many standard deviations a value lies
above or below the mean of its group. A z-score of 2 means "two standard
deviations above the mean", whether the data are temperatures, prices, or exam
points. Values from different scales become comparable.

The input is a collection of real numbers. The result has one number without
units for each input value. Replacing data by their z-scores is called
*standardization*.

You need the [arithmetic mean](arithmetic_mean.md) and the square root.

In Axilentra, the method identifier is `statistics.zscore` and the source catalog
entry is [C0763](../../IMPLEMENTATION_PROGRESS.md#c0763).

## Axilentra usage

```python
from axilentra.statistics import zscore

result = zscore([1, 1, 3, 3])
assert result.tolist() == [-1.0, -1.0, 1.0, 1.0]
```

The full signature is `zscore(values, *, axis=None, ddof=0, backend=None)`. See
the [API reference](../../api/statistics.md) for accepted types and errors. The
function is available from version 0.3.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $x_1, \dots, x_n$ | The data | $n \ge 1$ real numbers in the same units; any shape from one dimension | Required |
| `axis` | Not applicable | Array axis along which the index $i$ runs | An existing axis; negative numbers count from the last | `None`: all values form one sample |
| `ddof` | $d$ | Number subtracted from $n$ in the variance | Integer, $0 \le d < n$ | 0: describe the given values; 1: estimate the variance of a population |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| Return value | $z_1, \dots, z_n$ | Z-scores | No units; an array with the shape of `values` | — |

## Mathematical formulation

With the mean $\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i$, the standard deviation is

$$
s = \sqrt{\frac{1}{n - d} \sum_{i=1}^{n} (x_i - \bar{x})^2} ,
$$ (zscore-deviation)

and the z-score of $x_i$ is

$$
z_i = \frac{x_i - \bar{x}}{s} .
$$ (zscore-definition)

In words: subtract the mean, then divide by the standard deviation
{footcite:p}`nist-detection`. The z-scores are undefined if all values are equal,
because then $s = 0$.

The handbook uses $d = 1$. The default in Axilentra is $d = 0$. The two versions
differ by the constant factor $\sqrt{(n-1)/n}$, which is close to 1 for large $n$.

## Theory and mathematical reasoning

### Mean 0 and standard deviation 1

The deviations $x_i - \bar{x}$ add up to zero, so the z-scores do too: their mean
is 0. By {eq}`zscore-deviation`, $\sum (x_i - \bar{x})^2 = (n - d)\,s^2$. Dividing
by $s^2$ gives

$$
\sum_{i=1}^{n} z_i^2 = n - d .
$$ (zscore-squares)

The standard deviation of the z-scores, computed with the same $d$, is therefore
1.

### Independence of units

Let $y_i = a + b x_i$ with $b \ne 0$. Then $y_i - \bar{y} = b(x_i - \bar{x})$, and
the standard deviation becomes $|b|\,s$. The z-scores stay the same if $b > 0$
and change their sign if $b < 0$. Temperatures in degrees Celsius and Fahrenheit
have the same z-scores.

Standardization shifts and stretches the data. It does not change the shape of
their distribution: skewed data stay skewed, and the z-scores are normally
distributed only if the data are.

### A z-score cannot be arbitrarily large

Let one value have the z-score $t$. The others add up to $-t$. The sum of their
squares is smallest if they are all equal, namely $(n-1)\,(t/(n-1))^2 = t^2/(n-1)$.
Equation {eq}`zscore-squares` then gives $t^2 + t^2/(n-1) \le n - d$, so

$$
|t| \le \sqrt{\frac{(n - 1)(n - d)}{n}} .
$$ (zscore-bound)

For $d = 1$ this is $(n-1)/\sqrt{n}$, the limit that the NIST handbook states
{footcite:p}`nist-detection`; for $d = 0$ it is $\sqrt{n-1}$. In a group of ten
values, no z-score can exceed 3. A rule such as "flag values above 3" finds
nothing there, however extreme a value is.

### Rounding

The deviations are divided by the largest of them before they are squared. This
does not change {eq}`zscore-definition`, because the common factor cancels, but the
squares neither overflow nor vanish for very large or very small data. After the
division, the mean of the deviations is subtracted once more, which removes most
of the rounding error of $\bar{x}$. An error remains if the values are much
larger than their spread: the values 1000000.1 and 1000000.2 themselves are
already rounded.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ values | $O(n)$ |
| Auxiliary memory | $O(n)$, for the deviations |
| Input dimensions | Any number from 1 |
| Processes arrays in bulk | Yes |

- **Equal values:** all z-scores of the sample are `NaN`, without a warning. The
  second subtraction of the mean is exact for equal values, so a rounded mean
  does not hide this case. This includes a sample of one value.
- **Missing values and infinities:** one `NaN` or infinity makes all z-scores of
  its sample `NaN`. Other samples along the axis are not affected.
- **Precision:** values are converted to double precision first. Integers
  beyond $2^{53}$ can be rounded in that step.
- **Overflow:** if the sum of finite values or a deviation exceeds about
  $1.8 \cdot 10^{308}$, the function raises `OverflowError`.
- **Too few values:** empty input and $d \ge n$ raise `ValueError`.
- **Extreme values:** they change both $\bar{x}$ and $s$. One extreme value makes
  $s$ large and so hides itself and others.
- **Execution:** the calculation runs on the CPU and needs all data in memory.
  There is no streaming interface.

## When, where, and why to use the method

Use z-scores when:

- you compare values from groups with different centers or units;
- a later method is sensitive to scale, such as one based on distances between
  rows of a table. Standardize each column with `axis=0`;
- the data are roughly normal and you want a quick view of how unusual a value
  is.

Avoid them, or take care, when:

- you look for outliers in a small sample, because of {eq}`zscore-bound`, or when
  several outliers may occur. Use the
  [median absolute deviation](median_absolute_deviation.md) instead of $s$;
- the data are strongly skewed. The same z-score then means different things on
  the two sides;
- you prepare data for a model. Compute the mean and the standard deviation on
  the training data only, and apply them to new data; `zscore` always uses the
  values that it receives.

Use `ddof=0` to describe the values you have, and `ddof=1` if they are a sample
and you want the usual estimate of the population variance.

## Illustrations of the theory

```{figure} assets/zscore_bound.svg
:alt: Z-score of one value x next to nine values from 1 to 9. As x grows from 10 to 200, its z-score rises from about 1.6 and approaches but never reaches the dashed limit of 3.

The z-score of the largest of ten values when that value grows; the others are
1 to 9. It approaches the limit of 3 from {eq}`zscore-bound`, but never
exceeds it.
```

The figures on this page are calculated from the values named in them, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/spread_methods.py).

## Worked practical example

### Problem statement

Five students took two exams:

| Student | A | B | C | D | E |
| --- | --- | --- | --- | --- | --- |
| Mathematics (points) | 50 | 60 | 70 | 90 | 80 |
| Physics (points) | 60 | 62 | 64 | 66 | 68 |

Student E has 80 points in mathematics and 68 in physics. In which exam did E do
better, compared with the group? The data are constructed for this example. The
exams have different averages and spreads, so points cannot be compared directly,
but z-scores can.

### Mathematical setup

Each exam is one sample with $n = 5$. The five students are the whole group of
interest, so $d = 0$. The question asks for $z_5$ in both exams.

### Step-by-step mathematical solution

The means are $350/5 = 70$ and $320/5 = 64$. The squared deviations are:

| Student | A | B | C | D | E | Sum |
| --- | --- | --- | --- | --- | --- | --- |
| Mathematics | 400 | 100 | 0 | 400 | 100 | 1000 |
| Physics | 16 | 4 | 0 | 4 | 16 | 40 |

By {eq}`zscore-deviation`, $s = \sqrt{1000/5} = \sqrt{200} \approx 14.142$ for
mathematics and $s = \sqrt{40/5} = \sqrt{8} \approx 2.828$ for physics. The
z-scores of student E are

$$
\frac{80 - 70}{\sqrt{200}} = \frac{1}{\sqrt{2}} \approx 0.707,
\qquad
\frac{68 - 64}{\sqrt{8}} = \sqrt{2} \approx 1.414 .
$$

Student E did better in physics, compared with the group, although the number of
points is smaller. The physics results lie close together, so 4 points above the
mean are much there. This compares positions in the group; it does not say that E
knows more physics than mathematics.

### Reproduction with Python and Axilentra

```python
import math

from axilentra.statistics import zscore

points = [[50, 60], [60, 62], [70, 64], [90, 66], [80, 68]]

scores = zscore(points, axis=0)
mathematics, physics = scores[-1]

print(f"mathematics: {mathematics:.3f}")
print(f"physics:     {physics:.3f}")

# Compare with the solution above; allow a few roundings in double precision.
assert math.isclose(mathematics, 1 / math.sqrt(2), rel_tol=1e-15)
assert math.isclose(physics, math.sqrt(2), rel_tol=1e-15)
```

The example needs only Axilentra. The project's tests run it.

### Results and example visualizations

The program prints:

```text
mathematics: 0.707
physics:     1.414
```

The numbers agree with the solution above.

```{figure} assets/zscore_example.svg
:alt: Two charts of the results of five students in mathematics and physics. Left, points: mathematics spreads from 50 to 90 and physics from 60 to 68. Right, z-scores: both exams spread from about minus 1.4 to 1.4, and student E is highest in physics.

The same results as points and as z-scores. Student E is marked. After
standardization, both exams have the same center and spread, and E stands out in
physics.
```

## References and Further Reading

The NIST handbook supports the definition with $d = 1$ and the limit of the
z-score.

```{footbibliography}
```
