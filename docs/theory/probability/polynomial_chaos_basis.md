# Polynomial chaos basis

## Overview

A calculation has uncertain inputs: a load, a temperature, a length. How uncertain is its result, and
which input causes most of the uncertainty? One way is to replace the calculation by a sum of simple
polynomials of the inputs. If the polynomials match the distributions of the inputs, the mean and the
variance of the result can be read directly from the coefficients. This is a *polynomial chaos
expansion*. The word "chaos" is a historical name. It has nothing to do with chaotic motion.

This function computes the polynomials. The input is a table of points, with one row per point and one
column per input, and the largest degree. The result contains the values of all polynomials at all
points, and a table with their degrees. The coefficients are then found by an ordinary least-squares
fit, which is not part of the function.

You need the ideas of a polynomial, a mean, and a variance. The method assumes that the inputs are
*independent* and have either a standard normal distribution or a uniform one from $-1$ to 1. Other
inputs must be converted first.

In Axilentra, the method identifier is `probability.polynomial_chaos_basis` and the source catalog entry
is [C0485](../../IMPLEMENTATION_PROGRESS.md#c0485).

## Axilentra usage

```python
from axilentra.probability import polynomial_chaos_basis

basis = polynomial_chaos_basis([[2, 3]], 2)
assert basis.values.round(4).tolist() == [[1.0, 2.0, 3.0, 2.1213, 6.0, 5.6569]]
assert basis.degrees.tolist() == [[0, 0], [1, 0], [0, 1], [2, 0], [1, 1], [0, 2]]
```

This is one point of two variables. The full signature is
`polynomial_chaos_basis(points, degree, *, polynomials="hermite", backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0 and is part of every installation.

The row `[1, 1]` of `degrees` says that the fifth column of `values` is the product of both variables. A
flat list of three numbers means **three points of one variable**, not one point of three variables.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `points` | $x$ | Points at which the polynomials are computed | Finite numbers, shape $(n,)$ for one variable or $(n, M)$ for $M$ variables. For `"legendre"`, from $-1$ to 1; no unit | Required |
| `degree` | $p$ | Largest total degree | Integer, $p \ge 0$ | Required; a higher degree follows more complicated shapes, but needs many more points |
| `polynomials` | Not applicable | Family of the polynomials | `"hermite"` for standard normal variables, `"legendre"` for uniform variables from $-1$ to 1 | `"hermite"`; the same for all variables |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| `result.values` | $\Psi_\alpha(x)$ | Value of each polynomial at each point | `float64` array of shape $(n, P)$ | Not applicable |
| `result.degrees` | $\alpha$ | Degree of each polynomial in each variable | Integer array of shape $(P, M)$, in the order of the columns of `values` | Not applicable |

## Mathematical formulation

**One variable.** The polynomials $\psi_0, \psi_1, \psi_2, \dots$ have the degrees 0, 1, 2, and so on:

| `polynomials` | Distribution of $x$ | $\psi_k(x)$ | $\psi_1$ | $\psi_2$ |
| --- | --- | --- | --- | --- |
| `"hermite"` | Normal, mean 0, variance 1 | $He_k(x) / \sqrt{k!}$ | $x$ | $(x^2 - 1) / \sqrt{2}$ |
| `"legendre"` | Uniform from $-1$ to 1 | $\sqrt{2k + 1}\; P_k(x)$ | $\sqrt{3}\, x$ | $\sqrt{5}\, (3x^2 - 1) / 2$ |

Here $He_k$ are the *Hermite polynomials*, with $He_0 = 1$, $He_1 = x$, and
$He_{k+1} = x He_k - k He_{k-1}$. The *Legendre polynomials* have $P_0 = 1$, $P_1 = x$, and
$(k+1) P_{k+1} = (2k+1)\, x P_k - k P_{k-1}$.

**Several variables.** Multiply one polynomial for each variable. The list $\alpha = (\alpha_1, \dots,
\alpha_M)$ contains the degrees. Keep all products whose degrees add up to at most $p$:

$$
\Psi_\alpha(x) = \prod_{j=1}^{M} \psi_{\alpha_j}(x_j) , \qquad \alpha_1 + \dots + \alpha_M \le p .
$$ (chaos-product)

Their number is

$$
P = \binom{M + p}{p} = \frac{(M + p)!}{M!\, p!} .
$$ (chaos-count)

**Order.** The columns are sorted by the total degree. Within one total degree, higher degrees of the
first variable come first. The column 0 is always the constant 1.

**Expansion.** A result $Y$ that depends on the inputs $X$ is written as

$$
Y \approx \sum_{\alpha} c_\alpha \Psi_\alpha(X) .
$$ (chaos-expansion)

Sudret gives the families in Table 1, the products in the equation (10), the number of polynomials in
(19), and the same order in Table 2 {footcite:p}`sudret-2015`. Xiu and Karniadakis list which family
belongs to which distribution in Table 4.1 {footcite:p}`xiu-2002`.

**Two kinds of Hermite polynomials.** The appendix of Xiu and Karniadakis uses the other kind, which
belongs to the weight $e^{-x^2}$. It must not be used directly with a standard normal variable. The page
on the [Gauss–Hermite series](gauss_hermite_series.md) explains the relation.

## Theory and mathematical reasoning

### Polynomials like perpendicular directions

Write $E$ for the mean over the distribution of the inputs. The polynomials are *orthonormal*:

$$
E[\Psi_\alpha(X)\, \Psi_\beta(X)] = \begin{cases} 1 & \text{for } \alpha = \beta , \\ 0 & \text{otherwise.} \end{cases}
$$ (chaos-orthonormal)

For example, take the Hermite polynomials $\psi_1 = x$ and $\psi_2 = (x^2 - 1)/\sqrt{2}$. A standard
normal variable has $E[X] = E[X^3] = 0$, $E[X^2] = 1$, and $E[X^4] = 3$. So
$E[\psi_1 \psi_2] = (E[X^3] - E[X])/\sqrt{2} = 0$, and $E[\psi_2^2] = (3 - 2 + 1)/2 = 1$.

For several *independent* variables, the mean of a product is the product of the means, so the property
carries over to {eq}`chaos-product`.

### Mean and variance from the coefficients

Take the mean of {eq}`chaos-expansion`. All polynomials except the constant one have the mean 0: choose
$\beta = 0$ in {eq}`chaos-orthonormal`. Then subtract $c_0$, square the rest, and take the mean again.
All products of different polynomials vanish, and

$$
E[Y] = c_0 , \qquad \text{variance of } Y = \sum_{\alpha \ne 0} c_\alpha^2 .
$$ (chaos-moments)

This is the main benefit. Once the coefficients are known, no simulation is needed. The numbers are
those of the sum, and they are close to those of $Y$ only if the sum is close to $Y$. Sudret gives them
in the equations (49) and (50) {footcite:p}`sudret-2015`.

### Which input matters

Each squared coefficient is a part of the variance, and `degrees` tells which inputs belong to it. Add
up the parts in which the input $j$ appears:

$$
T_j = \frac{\sum_{\alpha_j > 0} c_\alpha^2}{\sum_{\alpha \ne 0} c_\alpha^2} .
$$ (chaos-shares)

This is the *total Sobol index* of the input $j$, equation (77) of Sudret {footcite:p}`sudret-2015`. A
value near 0 means that the input hardly matters. A product of two inputs counts for both, so the shares
can add up to more than 1.

A large total share does **not** say how much variance disappears if only this input is fixed. For this
question, add up only the parts in which the input appears *alone*. The parts that it shares with other
inputs can remain, or even grow, depending on the value at which it is fixed.

### Finding the coefficients

For known values $y$ of the calculation at $n$ points, solve a least-squares problem:

```python
import numpy as np

generator = np.random.default_rng(0)
points = generator.normal(size=(50, 2))
y = np.exp(0.1 * points[:, 0]) + points[:, 1]
basis = polynomial_chaos_basis(points, 3)
coefficients = np.linalg.lstsq(basis.values, y, rcond=None)[0]
assert abs(coefficients[0] - np.exp(0.005)) < 1e-5  # the exact mean
```

There must be clearly more points than polynomials. The advanced example shows what happens otherwise.

Ordinary powers $1, x, x^2, \dots$ describe the same curves, but they are harder to calculate with,
because high powers look alike. The *condition number* says how strongly errors can grow in a
least-squares fit, and 1 is ideal. For 2000 random uniform points and the degree 15, it was 1.2 for the
Legendre polynomials and 230,000 for the powers.

### Converting other inputs

- **Normal** with the mean $m$ and the standard deviation $s$: use $x = (\text{value} - m) / s$.
- **Uniform** from $a$ to $b$: use $x = 2 \cdot ((\text{value} - a) / (b - a)) - 1$. In this order,
  rounding does not move a value between $a$ and $b$ outside $-1$ to 1.
- **Normal and uniform inputs together:** the function uses one family for all variables. Convert all
  inputs to the same distribution first. Sudret describes such conversions in section 3.3.1
  {footcite:p}`sudret-2015`.
- **Dependent inputs:** the formulas for the mean, the variance, and the shares do not hold.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time for $n$ points, $M$ variables, and $P$ polynomials | $O(nMP)$ |
| Memory | $O((n + M) P)$ |
| Input dimensions | 1 or 2 |
| Processes arrays in bulk | Yes, all points at once, with loops over the degrees and the variables |

The number of polynomials grows quickly:

| Variables $M$ | Degree $p$ | Polynomials $P$ |
| --- | --- | --- |
| 2 | 2 | 6 |
| 3 | 4 | 35 |
| 3 | 10 | 286 |
| 10 | 4 | 1,001 |
| 20 | 4 | 10,626 |
| 50 | 5 | 3,478,761 |

- **Memory:** the last case needs about 33 GB for 1000 points: 27.8 GB for the values, 1.4 GB for the
  degrees, and 3.5 GB for the final check of the values. The function calculates the size first and raises
  `MemoryError` if the memory cannot be reserved. Some systems promise more memory than they have, so check
  large cases with {eq}`chaos-count` yourself.
- **Calculation:** the function uses a recursion for the normalized Hermite polynomials, $\psi_{k+1} =
  (x \psi_k - \sqrt{k}\, \psi_{k-1}) / \sqrt{k+1}$. Dividing $He_k$ by $\sqrt{k!}$ at the end would fail
  for high degrees, because $171!$ is already too large for double precision.
- **Points outside $-1$ to 1:** for `"legendre"`, they raise `ValueError`. The polynomials grow very
  fast there: $\psi_{10}$ is 4.6 at 1 and 91 at 1.1.
- **Overflow:** a value that is too large for double precision raises `OverflowError`.
- **No points:** the function returns an empty array with $P$ columns, and the table of degrees. This is
  a simple way to look at the columns.
- **Missing values and infinities:** they raise `ValueError`.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Inputs that were not converted.* For a normal input with the mean 3 and the standard deviation 2, the
  first polynomial has the mean 3 and the variance 4 instead of 0 and 1. The function cannot notice
  this, and {eq}`chaos-moments` gives wrong results.
- *The wrong family.* With `"hermite"` for a uniform input from $-1$ to 1, the second polynomial has the
  mean $-0.47$ instead of 0.
- *As many polynomials as points.* The fit is then perfect at the used points and can be useless between
  them.
- *Guessing the order of the columns.* Use `degrees`.

## When, where, and why to use the method

Use the polynomials when:

- a calculation takes long, and only a few hundred runs are possible;
- there are few inputs, they are independent, and their distributions are known;
- the result changes smoothly with the inputs;
- you want the mean, the variance, and the share of each input.

Avoid them, or take care, when:

- the result jumps or has sharp bends. Polynomials then need very high degrees;
- there are many inputs. Sudret names about 10 as the number from which the size grows dramatically
  {footcite:p}`sudret-2015`;
- the calculation is fast. A plain simulation with many random inputs is simpler and has fewer
  assumptions;
- the inputs are related.

Sudret uses the method for the safety of structures in the ground, and names degrees from 3 to 5 as
typical {footcite:p}`sudret-2015`. Xiu and Karniadakis use it for differential equations with random
inputs {footcite:p}`xiu-2002`.

## Illustrations of the theory

```{figure} assets/polynomial_chaos_basis_definition.svg
:alt: Two plots with the polynomials of the degrees 0 to 3. Left, the normalized Hermite polynomials from minus 3 to 3 over a gray bell curve. Right, the normalized Legendre polynomials from minus 1 to 1 over a gray rectangle. A polynomial of the degree k crosses the axis k times. At 1, the Legendre polynomials have the values 1, 1.7, 2.2, and 2.6.

The first polynomials of both families. The gray area shows the distribution to which they belong. Its
height is not to scale.
```

Each polynomial of the degree $k$ crosses the axis $k$ times. For each degree above 0, positive and
negative parts balance each other if they are weighted with the gray distribution. This is why the means
of these polynomials are 0.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py).

## Worked practical example

### Problem statement

Two parts of a machine have random deviations $U_1$ and $U_2$, in units of their standard deviation.
They are independent and have a normal distribution. The loss is the square of their sum, $Y = (U_1 +
U_2)^2$. What are the mean and the variance of the loss, and how much do the parts matter? The formula
is constructed for this example.

### Mathematical setup

There are $M = 2$ standard normal variables, so use the Hermite family. $Y$ is a polynomial of the
degree 2, so $p = 2$ is enough. By {eq}`chaos-count`, there are $P = \binom{4}{2} = 6$ polynomials:

$$
1 , \quad U_1 , \quad U_2 , \quad \tfrac{U_1^2 - 1}{\sqrt{2}} , \quad U_1 U_2 , \quad \tfrac{U_2^2 - 1}{\sqrt{2}} .
$$

### Step-by-step mathematical solution

*Rewrite the loss.* Multiply out, and express each square by the polynomials,
$U^2 = 1 + \sqrt{2} \cdot \frac{U^2 - 1}{\sqrt{2}}$:

$$
Y = U_1^2 + 2 U_1 U_2 + U_2^2
= 2 + \sqrt{2} \cdot \tfrac{U_1^2 - 1}{\sqrt{2}} + 2 \cdot U_1 U_2 + \sqrt{2} \cdot \tfrac{U_2^2 - 1}{\sqrt{2}} .
$$

The coefficients are $(2, 0, 0, \sqrt{2}, 2, \sqrt{2})$.

*Mean and variance.* By {eq}`chaos-moments`, the mean is 2, and the variance is $2 + 4 + 2 = 8$.

*Check without the method.* The sum $U_1 + U_2$ has a normal distribution with the variance 2. So $Y$ is
2 times the square of a standard normal variable. This square has the mean 1 and the variance 2, which
gives the mean $2 \cdot 1 = 2$ and the variance $4 \cdot 2 = 8$.

*Shares.* By {eq}`chaos-shares`, each part appears in $2 + 4 = 6$ of the variance 8, which is 75%. Half
of the variance belongs to the product, that is, to both parts together.

*From values to coefficients.* A program does not know the formula, only values. Six suitable points are
enough for six coefficients here, because $Y$ is exactly a polynomial of the degree 2. The six points of
the program are chosen by hand.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import polynomial_chaos_basis

points = np.array([[0, 0], [1, 0], [0, 1], [-1, 0], [0, -1], [1, 1]])
values = points.sum(axis=1) ** 2
basis = polynomial_chaos_basis(points, 2)
coefficients = np.linalg.solve(basis.values, values)
for degrees, coefficient in zip(basis.degrees.tolist(), coefficients, strict=True):
    print(f"degrees {degrees}: {abs(coefficient):.4f}")
print(f"mean {coefficients[0]:.4f}, variance {(coefficients[1:] ** 2).sum():.4f}")

# Compare with the solution above.
root = np.sqrt(2)
np.testing.assert_allclose(coefficients, [2, 0, 0, root, 2, root], atol=1e-13)
```

### Results and example visualizations

The program prints:

```text
degrees [0, 0]: 2.0000
degrees [1, 0]: 0.0000
degrees [0, 1]: 0.0000
degrees [2, 0]: 1.4142
degrees [1, 1]: 2.0000
degrees [0, 2]: 1.4142
mean 2.0000, variance 8.0000
```

The numbers agree with the solution above.

```{figure} assets/polynomial_chaos_basis_example.svg
:alt: Two plots. Left, a map of the loss for both deviations with the six points. The loss is 0 along the falling diagonal and grows towards the upper right and the lower left corner. Right, the parts of the variance: 2 for the square of the first part, 4 for the product, and 2 for the square of the second part. The parts of the degree 1 are 0.

Left: the data, six points on a map of the loss. Right: the squared coefficients, which add up to the
variance 8.
```

**How to read the figure.** On the left, dark colors mean a large loss. Along the falling diagonal, the
deviations cancel. On the right, each bar is a part of the variance. The largest one belongs to both
parts together: the loss depends on whether the deviations have the same sign.

## Advanced example: which setting causes the variation?

### Problem statement

The quality of a product depends on three settings, each known only within a range. A computer model
calculates the result, but every run takes an hour, so only 300 runs are possible. *How much does the
result vary, which setting should be controlled better, and which degree can be trusted?*

In the simple example, the degree was known, and the fit was exact. Here, the model is no polynomial,
and the degree must be chosen. The trap is the error at the used points: it falls to almost 0 for a
degree that is much too high.

For the test, the model is a known formula, the *Ishigami function*, which is often used to test such
methods {footcite:p}`sfu-ishigami`:

$$
Y = \sin X_1 + 7 \sin^2 X_2 + 0.1\, X_3^4 \sin X_1 ,
$$

where the settings $X_1, X_2, X_3$ are independent and uniform from $-\pi$ to $\pi$.

### Mathematical setup

The settings are uniform, so use the Legendre family. Convert them by $x_j = X_j / \pi$, which lies
between $-1$ and 1. Fit the coefficients for the degrees 4, 6, 8, and 10. Judge each fit twice: at the
used points, and at 4000 other points. In practice, a few runs must be kept aside for this.

### Step-by-step mathematical solution

*A small instance.* For one variable, take $Y = x^2$ with $x$ uniform from $-1$ to 1. Since $\psi_2 =
\sqrt{5}\,(3x^2 - 1)/2$, we have $x^2 = \frac{1}{3} + \frac{2}{3\sqrt{5}} \psi_2$. So the mean is
$\frac{1}{3}$ and the variance $\frac{4}{45}$. The direct calculation agrees: $E[x^4] - E[x^2]^2 =
\frac{1}{5} - \frac{1}{9} = \frac{4}{45}$.

*Exact values for the model.* They are possible here, because the formula is known. Group it as
$Y = (1 + 0.1 X_3^4) \sin X_1 + 7 \sin^2 X_2$.

- $E[\sin X_1] = 0$ and $E[\sin^2 X_2] = \frac{1}{2}$, so the mean is $\frac{7}{2}$.
- The mean of $X_3^4$ is $\frac{\pi^4}{5}$. The setting 1 alone gives
  $\frac{1}{2} \left( 1 + 0.1 \cdot \frac{\pi^4}{5} \right)^2 = 4.346$.
- The setting 2 alone gives the variance of $7 \sin^2 X_2$, which is
  $49 \left( \frac{3}{8} - \frac{1}{4} \right) = \frac{49}{8} = 6.125$.
- The settings 1 and 3 together give
  $\frac{1}{2} \cdot 0.01 \left( \frac{\pi^8}{9} - \frac{\pi^8}{25} \right) = 3.374$.

The variance is the sum, 13.845. The total shares are $\frac{4.346 + 3.374}{13.845} = 0.558$ for the
setting 1, $\frac{6.125}{13.845} = 0.442$ for 2, and $\frac{3.374}{13.845} = 0.244$ for 3.

*Fixing one setting.* On average, this removes only the part that the setting causes alone: 4.346 for
the setting 1, 6.125 for 2, and 0 for 3. For a fixed value $x_1$ of the setting 1, the setting 3 still
causes the variance $\sin^2 x_1 \cdot 0.01 \left( \frac{\pi^8}{9} - \frac{\pi^8}{25} \right) = 6.747
\sin^2 x_1$. This is between 0 and 6.747, with the mean 3.374.

*Sizes.* By {eq}`chaos-count`, the degrees 4, 6, 8, and 10 have 35, 84, 165, and 286 polynomials.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import polynomial_chaos_basis

generator = np.random.default_rng(1)


def model(x):
    """Compute the result for settings between -pi and pi."""
    return np.sin(x[:, 0]) + 7 * np.sin(x[:, 1]) ** 2 + 0.1 * x[:, 2] ** 4 * np.sin(x[:, 0])


def expand(count, degree):
    """Fit the coefficients and describe the result."""
    points = generator.uniform(-1, 1, (count, 3))
    basis = polynomial_chaos_basis(points, degree, polynomials="legendre")
    values = model(np.pi * points)
    coefficients = np.linalg.lstsq(basis.values, values, rcond=None)[0]
    squares = coefficients[1:] ** 2
    used = basis.degrees[1:] > 0  # which variables appear in each polynomial
    shares = squares @ used / squares.sum()
    old = np.mean((basis.values @ coefficients - values) ** 2)
    new = polynomial_chaos_basis(test, degree, polynomials="legendre").values @ coefficients
    return coefficients[0], squares.sum(), shares, old, np.mean((new - model(np.pi * test)) ** 2)


test = generator.uniform(-1, 1, (4000, 3))
runs = {}
print("runs  degree  polynomials   mean  variance  shares of the inputs   error: used    new")
for count, degree in ((300, 4), (300, 6), (300, 8), (300, 10), (1000, 8), (1000, 10)):
    mean, variance, shares, old, new = runs[count, degree] = expand(count, degree)
    columns = polynomial_chaos_basis(np.zeros((0, 3)), degree).degrees.shape[0]
    print(
        f"{count:4}  {degree:6}  {columns:11}  {mean:5.2f}  {variance:8.2f}  "
        f"{shares.round(3)!s:21}  {old:11.1e} {new:.1e}"
    )

# Exact values from the calculation by hand.
first = (1 + 0.1 * np.pi**4 / 5) ** 2 / 2
second = 49 / 8
both = 0.01 * np.pi**8 * (1 / 18 - 1 / 50)
total = first + second + both
exact = np.array([first + both, second, both]) / total
print(f"exact {3.5:28.2f}  {total:8.2f}  {exact.round(3)}")
```

### Results and example visualizations

The program prints:

```text
runs  degree  polynomials   mean  variance  shares of the inputs   error: used    new
 300       4           35   3.32     11.27  [0.589 0.412 0.177]        2.6e+00 4.2e+00
 300       6           84   3.51     13.46  [0.553 0.454 0.246]        1.3e-01 5.2e-01
 300       8          165   3.49     14.07  [0.56  0.442 0.246]        8.2e-04 5.8e-02
 300      10          286   3.55     13.93  [0.549 0.479 0.251]        1.1e-07 7.7e-01
1000       8          165   3.50     13.85  [0.557 0.443 0.244]        3.2e-03 8.2e-03
1000      10          286   3.50     13.84  [0.558 0.442 0.244]        1.3e-05 1.2e-04
exact                         3.50     13.84  [0.558 0.442 0.244]
```

The last two columns are mean square errors at the used and at the new points. The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/model_weights.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/polynomial_chaos_basis_data.svg
:alt: Three scatter plots of the result against each setting for 300 runs. Against the setting 1, the points follow one period of a sine wave with a wide spread. Against the setting 2, they form two hills with peaks near minus half pi and half pi. Against the setting 3, the points show no trend, but are spread more widely at both ends than in the middle.

The result of the model at the first 300 of the new points, against each setting.
```

**How to read the figure.** Each point is one run and appears in all three plots. Look for a pattern in
the middle of the cloud, and for changes of its width. For the settings 1 and 2, the middle moves. For
the setting 3, it does not move, but the cloud becomes wider at the ends. A look at the averages alone
would miss this setting.

#### The degrees and the shares

```{figure} assets/polynomial_chaos_basis_advanced.svg
:alt: Two plots. Left, the mean square error against the degrees 4, 6, 8, and 10 for 300 runs on a logarithmic scale. At the used points, it falls from about 3 to one ten-millionth. At new points, it falls from 4 to 0.06 at the degree 8 and rises to 0.8 at the degree 10. Right, the total shares of the three settings for each degree, next to the exact values 0.56, 0.44, and 0.24. The degree 8 is closest.

Left: errors for 300 runs. Right: total shares of the settings for 300 runs, and the exact ones.
```

**How to read the figure.** On the left, follow both curves. As long as they fall together, a higher
degree helps. When the curve for new points turns up, the polynomials only pass through the used points
and move freely between them. On the right, compare each group of bars with the exact one.

**What this means for the product.**

- With 300 runs, the degree 8 is the best choice. Its mean square error at new points is below 1% of the
  variance.
- The degree 10 looks perfect at the used points, with an error of $10^{-7}$, and is more than ten times
  worse than the degree 8 at new ones. It has 286 polynomials for 300 runs.
- With 1000 runs, the degree 10 is the best one, and nearly exact.
- The setting 2 should be controlled better first, although the setting 1 has the largest total share,
  56%. Fixing the setting 2 reduces the variance by 6.125, and fixing the setting 1 only by 4.346 on
  average.
- The setting 3 is not harmless. Its effect is multiplied by $\sin X_1$. If the setting 1 is fixed at
  $\pi / 2$, the setting 3 causes the variance 6.75, even more than the setting 2. Its effect disappears
  only if the setting 1 is fixed where $\sin X_1 = 0$, for example at 0.
- The variance alone is no good test. For the degree 10 and 300 runs, it is 13.93 and looks right.

**Before you use this with your own data:**

- Convert all inputs, and check that each of them has the assumed distribution.
- Count the polynomials before you choose the number of runs. In this example, about two runs for each
  polynomial were just enough.
- Keep some runs aside, and choose the degree by the error there.
- Check whether the inputs are really independent.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Combining several models](../../tutorials/tutorial-17-combining-models.md): the uncertainty of an
  electric power from that of the voltage and the resistor, in the advanced notebook.

## References and Further Reading

Sudret explains the method with all steps and examples from engineering; the numbers of the equations
refer to the report of 2015. Xiu and Karniadakis extend it from the normal to other distributions.
Rahman stresses that there are many possible orders for polynomials of several variables, and uses the
same one inside each total degree (Table A.5 of the preprint) {footcite:p}`rahman-2017`. The exact
values for the Ishigami function are calculated on this page.

```{footbibliography}
```
