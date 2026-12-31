# axilentra.probability

Methods for probability distributions. The functions are experimental and may change between
releases. The table lists what each method does, its backends, and the page that
explains it. The identifier of a method is `probability.` followed by its name.

If you do not know which method you need, start with the [table of
questions](../tutorials/tutorials.md).

**Approximating a density**

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `edgeworth_expansion` | Approximates a density from cumulants, with terms sorted by their size. | `"numpy"` | — | [Edgeworth expansion](../theory/probability/edgeworth_expansion.md) |
| `gram_charlier_expansion` | Approximates a density from cumulants, with terms sorted by the degree of the polynomials. | `"numpy"` | — | [Gram–Charlier expansion](../theory/probability/gram_charlier_expansion.md) |
| `gauss_hermite_series` | Estimates a density from data by a sum of Hermite functions. | `"numpy"` | — | [Gauss–Hermite series](../theory/probability/gauss_hermite_series.md) |

To estimate a density that is never negative, see
[kernel density estimation](../theory/statistics/kernel_density.md) in `axilentra.statistics`.

These rules hold for every function:

- The input is not modified.
- The results are approximations. They can be negative.

```{eval-rst}
.. autofunction:: axilentra.probability.edgeworth_expansion

.. autofunction:: axilentra.probability.gram_charlier_expansion

.. autofunction:: axilentra.probability.gauss_hermite_series
```
