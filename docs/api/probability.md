# axilentra.probability

Methods for probability distributions. The functions are experimental and may change between
releases. The table lists what each method does, its backends, and the page that explains it. The
identifier of a method is `probability.` followed by its name.

If you do not know which method you need, start with the [table of
questions](../tutorials/tutorials.md).

**Approximating a density**

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `edgeworth_expansion` | Approximates a density from cumulants, with terms sorted by their size. | `"numpy"` | — | [Edgeworth expansion](../theory/probability/edgeworth_expansion.md) |
| `gram_charlier_expansion` | Approximates a density from cumulants, with terms sorted by the degree of the polynomials. | `"numpy"` | — | [Gram–Charlier expansion](../theory/probability/gram_charlier_expansion.md) |
| `gauss_hermite_series` | Estimates a density from data by a sum of Hermite functions. | `"numpy"` | — | [Gauss–Hermite series](../theory/probability/gauss_hermite_series.md) |

**Which function?**

- Choose `edgeworth_expansion` for a sum or an average of many independent parts whose cumulants you
  know.
- Choose `gram_charlier_expansion` if you know only the skewness and the kurtosis of a nearly normal
  distribution, or have to reproduce results that were calculated with it.
- Choose `gauss_hermite_series` if you have the data and the distribution is smooth but not close to
  normal.

If you have the data and the density must never be negative, use [kernel density
estimation](../theory/statistics/kernel_density.md) in `axilentra.statistics`.

**From a density to a probability**

The functions return a density. A probability is the area below it. Calculate the density on a fine
grid and add up the areas of narrow strips. This example computes the probability that four waiting
times with the mean 1 take more than 6 minutes together:

```python
import numpy as np

from axilentra.probability import edgeworth_expansion

step = 0.01
minutes = np.arange(6, 30, step) + step / 2  # the middle of each strip
density = edgeworth_expansion(minutes, [4, 4, 8, 24])
print(round(density.sum() * step, 3))  # 0.149; the exact value is 0.151
```

The grid must reach far enough that the density at its end is practically 0. The argument order
differs: the expansions take the points first, and `gauss_hermite_series` takes the data first.

These rules hold for every function:

- The input is not modified.
- The results are approximations. They can be negative.

```{eval-rst}
.. autofunction:: axilentra.probability.edgeworth_expansion

.. autofunction:: axilentra.probability.gram_charlier_expansion

.. autofunction:: axilentra.probability.gauss_hermite_series
```
