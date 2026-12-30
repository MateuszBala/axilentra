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
- you want to approximate a matrix with few numbers, by keeping only the terms of
  {eq}`svd-definition` with the largest $s_i$.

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
:alt: Speed of the tool against the direction of the motor speeds from 0 to 180 degrees. The curve has its maximum of 6.7 at 45 degrees and its minimum of 2.2 at 135 degrees.

Speed of the tool for all combinations of motor speeds with length 1. At an angle
of 0°, only motor 1 turns, and at 90°, only motor 2.
```

## References and Further Reading

The LAPACK guide supports the definition, the calculation, and the statements on
errors. The NumPy documentation supports the reduced form and the use of LAPACK.

```{footbibliography}
```
