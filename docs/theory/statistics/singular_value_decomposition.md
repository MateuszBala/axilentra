# Singular value decomposition

## Overview

The singular value decomposition (SVD) splits any matrix into three simple steps:
a rotation or reflection, a stretching along perpendicular axes, and another
rotation or reflection. The amounts of stretching are the *singular values*. They
tell how strongly the matrix can enlarge or shrink a vector, and in how many
independent directions it acts.

The input is a matrix of real numbers. The result consists of the singular values
and two sets of perpendicular vectors of length 1. Many methods build on it, such
as [principal component analysis](principal_component_analysis.md).

You need the product of matrices and the length of a vector.

In Axilentra, the method identifier is `statistics.singular_value_decomposition`
and the source catalog entry is [C0659](../../IMPLEMENTATION_PROGRESS.md#c0659).
The method also covers the entry [E0284](../../IMPLEMENTATION_PROGRESS.md#e0284), the
[truncated SVD](#keeping-only-the-largest-singular-values).

## Axilentra usage

```python
from axilentra.statistics import singular_value_decomposition

result = singular_value_decomposition([[0, 2], [3, 0]])
assert result.singular_values.tolist() == [3.0, 2.0]

matrix = (result.left_vectors * result.singular_values) @ result.right_vectors.T
assert matrix.round(12).tolist() == [[0.0, 2.0], [3.0, 0.0]]
```

The full signature is `singular_value_decomposition(values, *, backend=None)`. See
the [API reference](../../api/statistics.md) for accepted types and errors. The
function is available from version 0.3.0 and is part of every installation.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $A$ | The matrix | Finite real numbers; shape $(m, n)$ with $m, n \ge 1$ | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| `result.left_vectors` | $U$, columns $u_i$ | Left singular vectors | Shape $(m, k)$ with $k = \min(m, n)$; no units | — |
| `result.singular_values` | $s_1 \ge \dots \ge s_k \ge 0$ | Singular values | Shape $(k,)$; units of $A$ | — |
| `result.right_vectors` | $V$, columns $v_i$ | Right singular vectors | Shape $(n, k)$; no units | — |

`numpy.linalg.svd` returns $V^{\mathsf T}$, with the right vectors as rows.
Axilentra returns both sets of vectors as columns.

## Mathematical formulation

The reduced singular value decomposition of $A$ is

$$
A = U \operatorname{diag}(s_1, \dots, s_k)\, V^{\mathsf T}
= \sum_{i=1}^{k} s_i\, u_i v_i^{\mathsf T},
\qquad U^{\mathsf T} U = V^{\mathsf T} V = I ,
$$ (svd-definition)

with $s_1 \ge s_2 \ge \dots \ge s_k \ge 0$ {footcite:p}`lapack-svd,numpy-svd`. In
words: the columns of $U$ are perpendicular to one another and have length 1, and
so are the columns of $V$. Multiplying by $v_i$ gives

$$
A v_i = s_i u_i .
$$ (svd-action)

The matrix turns the direction $v_i$ into the direction $u_i$ and stretches it by
$s_i$.

### Signs

If $u_i$ and $v_i$ are both replaced by $-u_i$ and $-v_i$, equation
{eq}`svd-definition` still holds. Libraries can therefore return different signs.
Axilentra uses a fixed rule: the first of the elements of $v_i$ with the largest
magnitude is positive. Elements whose magnitudes differ by less than a share of
$10^{-8}$ count as equal, so that rounding does not decide.

## Theory and mathematical reasoning

### Largest and smallest stretching

Let $x$ be a vector of length 1, and let $m \ge n$. Write $x = \sum_i a_i v_i$ with
$\sum_i a_i^2 = 1$. By {eq}`svd-action`, $A x = \sum_i a_i s_i u_i$, and because the
$u_i$ are perpendicular,

$$
\lVert A x \rVert^2 = \sum_{i=1}^{k} a_i^2 s_i^2 .
$$ (svd-stretching)

This is a weighted average of the $s_i^2$. It is largest for $x = v_1$ and smallest
for $x = v_k$. So $s_1$ is the largest possible stretching and $s_k$ the smallest.
The vectors of length 1 are mapped to an ellipse, or its counterpart in more
dimensions, with the semi-axes $s_i u_i$.

### Connection with eigenvalues

From {eq}`svd-definition` follows
$A^{\mathsf T} A = V \operatorname{diag}(s_i^2) V^{\mathsf T}$. The $v_i$ are thus
eigenvectors of $A^{\mathsf T} A$, and the $s_i^2$ its eigenvalues. This is useful
for a calculation by hand. A computer should not form $A^{\mathsf T} A$, because
squaring hides singular values below about $10^{-8} s_1$ in the rounding error.

### Rank

The number of positive singular values is the *rank* of $A$: the number of
independent directions in its rows and in its columns. Rounding turns exact zeros
into tiny numbers. In practice, count the singular values that are clearly larger
than $s_1 \max(m, n)\, \varepsilon$ with $\varepsilon \approx 2.2 \cdot 10^{-16}$.

### Keeping only the largest singular values

The *truncated SVD* consists of the first $q$ singular values and their vectors. In Python,
these are `result.left_vectors[:, :q]`, `result.singular_values[:q]`, and
`result.right_vectors[:, :q]`. The product
`(result.left_vectors[:, :q] * result.singular_values[:q]) @ result.right_vectors[:, :q].T`
is the closest matrix of rank $q$, which the
[low-rank approximation](low_rank_approximation.md) returns directly. The function always calculates all
singular values first. For huge matrices with few needed values, specialized methods are faster.

### Uniqueness

The singular values are unique. A pair $u_i, v_i$ is unique up to its common sign
if $s_i$ differs from all other singular values and is not zero. Equal singular
values allow any rotation within their common plane.

### Calculation

NumPy calls LAPACK, which first reduces $A$ to a matrix with only two nonzero
diagonals and then finds the singular values of that matrix iteratively
{footcite:p}`lapack-svd,numpy-svd`. The errors of the singular values are a small
multiple of $\varepsilon s_1$. Small singular values can thus have a large
*relative* error. The errors of a vector grow when its singular value lies close to
another one {footcite:p}`lapack-svd-errors`.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for an $m \times n$ matrix | $O(m n k)$ |
| Auxiliary memory | $O(m n)$ |
| Output | $(m + n + 1)\,k$ numbers |
| Input dimensions | Exactly 2 |
| Processes arrays in bulk | Yes |

- **Reduced form only:** the vectors that complete $U$ or $V$ to a square matrix are
  not returned.
- **Missing values and infinities:** they raise `ValueError`, because one of them
  would affect the whole result.
- **Singular value 0:** the direction of its vectors is arbitrary, but they are still
  perpendicular to the others.
- **Overflow:** if a singular value exceeds about $1.8 \cdot 10^{308}$, the function
  raises `OverflowError`.
- **No convergence:** LAPACK can fail to converge, which is very rare for finite
  values. The function then raises `axilentra.errors.ConvergenceError`.
- **Precision:** values are converted to double precision first. Integers beyond
  $2^{53}$ can be rounded in that step.
- **Execution:** the calculation runs on the CPU and needs the whole matrix in
  memory. There is no special method for sparse matrices or for only a few singular
  values.

## When, where, and why to use the method

Use the SVD when:

- you want to know how sensitive a linear system is: a large ratio $s_1/s_k$ means
  that small errors in the data can become large errors in the solution;
- you look for the rank of a table, for example to find columns that repeat the
  information of others;
- you want to describe a matrix with few numbers, by keeping only the largest $s_i$. If
  you need only the approximated matrix, use the
  [low-rank approximation](low_rank_approximation.md).

Avoid it, or take care, when:

- you want to describe the variation of observations around their mean. Use
  [principal component analysis](principal_component_analysis.md), which subtracts
  the mean;
- the columns have different units. The result depends on the units;
- the matrix is very large and you need only a few singular values. Specialized
  methods are much faster.

## Illustrations of the theory

```{figure} assets/singular_value_decomposition_definition.svg
:alt: Left, a unit circle with two perpendicular arrows v1 and v2. Right, the ellipse that the matrix makes of it, with the arrows s1 u1, about 6.7 long, and s2 u2, about 2.2 long, along its axes.

The matrix $\begin{pmatrix} 3 & 0 \\ 4 & 5 \end{pmatrix}$ maps the unit circle to an
ellipse. The right vectors become its semi-axes.
```

The figures on this page are calculated from the matrix named in them, with the
[script that draws them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/decomposition_methods.py).

## Worked practical example

### Problem statement

Two motors move the tool of a machine. If motor 1 turns at speed $x_1$ and motor 2
at speed $x_2$, the tool has the velocity

$$
y = A x, \qquad A = \begin{pmatrix} 3 & 0 \\ 4 & 5 \end{pmatrix},
$$

with $x$ in revolutions per second and $y$ in millimeters per second. The combined
speed $\sqrt{x_1^2 + x_2^2}$ is limited to 1 revolution per second. What are the
highest and the lowest speed of the tool at this limit, and how must the motors
turn? The data are constructed for this example.

### Mathematical setup

The question asks for the largest and the smallest $\lVert A x \rVert$ with
$\lVert x \rVert = 1$. By {eq}`svd-stretching`, these are $s_1$ and $s_2$, reached at
$v_1$ and $v_2$.

### Step-by-step mathematical solution

First, form

$$
A^{\mathsf T} A = \begin{pmatrix} 25 & 20 \\ 20 & 25 \end{pmatrix} .
$$

Its eigenvalues solve $(25 - \lambda)^2 = 20^2$, so $\lambda_1 = 45$ and
$\lambda_2 = 5$. The singular values are $s_1 = \sqrt{45} \approx 6.708$ and
$s_2 = \sqrt{5} \approx 2.236$.

The eigenvectors with length 1 and the signs of the rule above are
$v_1 = \frac{1}{\sqrt 2}(1, 1)$ and $v_2 = \frac{1}{\sqrt 2}(1, -1)$. Equation
{eq}`svd-action` gives the directions of the tool:

$$
u_1 = \frac{A v_1}{s_1} = \frac{1}{\sqrt{10}} \begin{pmatrix} 1 \\ 3 \end{pmatrix},
\qquad
u_2 = \frac{A v_2}{s_2} = \frac{1}{\sqrt{10}} \begin{pmatrix} 3 \\ -1 \end{pmatrix} .
$$

The tool is fastest, at 6.7 mm/s, if both motors turn equally in the same
direction. It is slowest, at 2.2 mm/s, if they turn equally in opposite directions.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.statistics import singular_value_decomposition

machine = [[3, 0], [4, 5]]

result = singular_value_decomposition(machine)
for speed, motors in zip(result.singular_values, result.right_vectors.T, strict=True):
    print(f"{speed:.3f} mm/s with motor speeds {motors.round(3)}")

# Compare with the solution above; allow a few roundings in double precision.
np.testing.assert_allclose(result.singular_values, np.sqrt([45, 5]), rtol=1e-14)
right = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
left = np.array([[1, 3], [3, -1]]) / np.sqrt(10)
np.testing.assert_allclose(result.right_vectors, right, atol=1e-14)
np.testing.assert_allclose(result.left_vectors, left, atol=1e-14)
```

The example needs only Axilentra, which installs NumPy. The project's tests run
it.

### Results and example visualizations

The program prints:

```text
6.708 mm/s with motor speeds [0.707 0.707]
2.236 mm/s with motor speeds [ 0.707 -0.707]
```

The numbers agree with the solution above.

```{figure} assets/singular_value_decomposition_example.svg
:alt: Two plots. Left, arrows for the velocity of the tool if only motor 1 turns, (3, 4), and if only motor 2 turns, (0, 5). Right, the speed of the tool against the direction of the motor speeds from 0 to 180 degrees. The curve has its maximum of 6.7 at 45 degrees and its minimum of 2.2 at 135 degrees.

The columns of the matrix as velocities of the tool (left), and its speed for all combinations of
motor speeds with length 1 (right). At an angle of 0°, only motor 1 turns, and at 90°, only motor 2.
```

The left plot shows the data of the example. Both arrows have the length 5 and point in similar
directions, so the motors support each other if they turn in the same direction. This is why the curve
on the right is highest at 45°, where both turn equally, and lowest at 135°, where they work against each
other.

## Advanced example: how many dyes are in the mixtures?

### Problem statement

A laboratory has 50 liquids, each mixed from the same unknown dyes in different amounts. For
each liquid, a device measures how much light it absorbs at 80 wavelengths. How many dyes are
there, and can the measurement noise be reduced?

The data are simulated: three dyes, amounts between 0 and 1, and noise with the standard
deviation 0.05.

The matrix of the simple example was known exactly. Here, every element has an error, so no
singular value is 0, and the reader has to decide which ones count.

### Mathematical setup

Without noise, the matrix of the measurements is a product of the amounts ($50 \times 3$) and
the spectra of the dyes ($3 \times 80$). Its rank is the number of dyes, so only three singular
values would differ from 0.

A matrix of independent normal errors with the standard deviation $\sigma$ has singular values
up to about {footcite:p}`vershynin-2011`

$$
\sigma \left( \sqrt{m} + \sqrt{n} \right) .
$$ (svd-noise-limit)

More precisely, the expected largest singular value is at most this number, and the probability that
the largest one exceeds it by more than $\sigma t$ is at most
$2 e^{-t^2/2}$, for example 2.2% for $t = 3$. The program checks the limit for the noise of this
example. Singular values clearly above it are very unlikely to come from noise alone. By {eq}`svd-definition`,
keeping only the first $r$ parts of the sum gives a matrix of the rank $r$.

### Step-by-step mathematical solution

*A small instance without noise.* Two dyes absorb at three wavelengths with $(1, 1, 0)$ and
$(0, 1, 1)$. Three liquids contain only the first, only the second, and both:

$$
A = \begin{pmatrix} 1 & 1 & 0 \\ 0 & 1 & 1 \\ 1 & 2 & 1 \end{pmatrix}, \qquad
A^{\mathsf T} A = \begin{pmatrix} 2 & 3 & 1 \\ 3 & 6 & 3 \\ 1 & 3 & 2 \end{pmatrix} .
$$

The eigenvalues of $A^{\mathsf T} A$ are 9 for $(1, 2, 1)$, 1 for $(1, 0, -1)$, and 0 for
$(1, -1, 1)$. The singular values are 3, 1, and
0. Two of them are not 0, so there are two dyes. But neither $(1, 2, 1)$ nor $(1, 0, -1)$ is the
   spectrum of a dye: the vectors are perpendicular *combinations* of the spectra, and one has a
   negative element.

*The limit for the measurements.* With $\sigma = 0.05$, $m = 50$, and $n = 80$,
{eq}`svd-noise-limit` gives $0.05 \cdot (7.07 + 8.94) = 0.80$.

### Reproduction with Python and Axilentra

```python
import math
import random

import numpy as np

from axilentra.statistics import singular_value_decomposition

generator = random.Random(10)
wavelengths = np.linspace(400, 700, 80)


def peak(center, width):
    return np.exp(-(((wavelengths - center) / width) ** 2) / 2)


dyes = np.array([peak(450, 25), peak(540, 30) + 0.4 * peak(610, 20), peak(620, 25)])
amounts = np.array([[generator.random() for _ in range(3)] for _ in range(50)])
noise = np.array([[generator.gauss(0, 0.05) for _ in wavelengths] for _ in range(50)])
exact = amounts @ dyes
spectra = exact + noise

result = singular_value_decomposition(spectra)
values = result.singular_values
limit = 0.05 * (math.sqrt(50) + math.sqrt(80))
print("largest singular values:", values[:6].round(2))
print(f"limit for noise alone: {limit:.2f}")
print("values that are exactly 0:", int((values == 0).sum()), "of", len(values))
count = int((values > limit).sum())
print("number of dyes:", count)


def rebuild(rank):
    left, right = result.left_vectors[:, :rank], result.right_vectors[:, :rank]
    return (left * values[:rank]) @ right.T


for rank in (1, 2, 3, 10, 50):
    error = np.sqrt(np.mean((rebuild(rank) - exact) ** 2))
    print(f"{rank:2} parts: typical error {error:.3f}")
print("smallest element of the second right vector:", result.right_vectors[:, 1].min().round(2))

# The limit describes the noise, and the dyes are combinations of the first three right vectors.
assert singular_value_decomposition(noise).singular_values[0] < limit
basis = result.right_vectors[:, :3]
assert np.sqrt(np.mean((dyes - dyes @ basis @ basis.T) ** 2)) < 0.03
```

### Results and example visualizations

The program prints:

```text
largest singular values: [26.37  6.95  5.17  0.77  0.72  0.7 ]
limit for noise alone: 0.80
values that are exactly 0: 0 of 50
number of dyes: 3
 1 parts: typical error 0.136
 2 parts: typical error 0.082
 3 parts: typical error 0.015
10 parts: typical error 0.032
50 parts: typical error 0.050
smallest element of the second right vector: -0.13
```

The [script that draws the figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/statistics/assets/advanced_examples.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/singular_value_decomposition_data.svg
:alt: Two plots. Left, six of the 50 measured spectra between 400 and 700 nanometers as noisy lines with humps near 450, 540, and 620. Right, all 50 spectra as a picture with one row per liquid; bright vertical bands show the same three regions with different strength in each row.

Six of the spectra, and all 50 of them as a matrix.
```

**How to read the figure.** On the left, each line is the spectrum of one liquid. Its small
irregular steps are noise. On the right, each row is one liquid, and a bright field means strong
absorption. The vertical bands show wavelengths at which many liquids absorb. Neither plot tells
reliably how many dyes there are, because their bands overlap.

#### The singular values

```{figure} assets/singular_value_decomposition_advanced.svg
:alt: Two plots. Left, the singular values on a logarithmic axis: 26.4, 7.0, and 5.2, then a jump to 0.77 followed by a slowly falling line. A dashed line marks the limit 0.80. Right, one measured spectrum as a noisy line, the version from three parts as a smooth line, and the exact spectrum, which the smooth line almost covers.

Left: all singular values and the limit for noise. Right: one spectrum before and after the
noise was reduced.
```

**How to read the figure.** On the left, look for a jump. Three values lie far above the dashed
line, and all others form one smooth sequence below it. This sequence is typical of noise. The
position of the jump is the answer. On the right, the thin line is the measurement, and the
thick one contains only three parts of the sum. The dashed line, known only in a simulation,
shows that the thick line is close to the truth.

**What this means for the laboratory.**

- There are three dyes. No singular value is 0, so counting those that are not 0 would have
  given 50.
- Three parts reduce the typical error from 0.050 to 0.015. Fewer parts remove a dye, and more
  parts bring back noise.
- The right vectors are not the spectra of the dyes. The second one has negative elements, and
  no dye absorbs a negative amount of light. The decomposition gives the *number* and the space
  of the dyes; to find each spectrum, more knowledge is necessary.

**Before you use this with your own data:**

- Estimate the noise from repeated measurements. The limit {eq}`svd-noise-limit` depends on it.
- The limit assumes errors that are independent and equally large everywhere. Draw the singular
  values, and be careful if there is no clear jump.
- A dye with a small amount in all liquids can disappear below the limit. The count is a lower
  bound.
- Two dyes whose amounts always have the same ratio count as one.
- Do not interpret single vectors as physical components without further reasons.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Summarizing many sensors](../../tutorials/tutorial-04-principal-components.md): a column that
  only repeats others, and the calculation behind the components.

## References and Further Reading

The LAPACK guide supports the definition, the calculation, and the statements on
errors. The NumPy documentation supports the reduced form and the use of LAPACK.
The notes by Vershynin prove the limit for the singular values of noise.

```{footbibliography}
```
