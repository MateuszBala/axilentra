# axilentra.probability

Methods for probability distributions, for combining models and intervals, and for uncertain
inputs. The functions are experimental and may change between releases. The tables list what each
method does, its backends, and the page that explains it. The identifier of a method is `probability.` followed by its name.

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

**Combining models and intervals**

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `akaike_weights` | Computes weights of models from an information criterion. | `"numpy"` | — | [Akaike weights](../theory/probability/akaike_weights.md) |
| `inverse_error_weighting` | Weights models in inverse proportion to their mean square errors. | `"numpy"` | — | [Inverse error weighting](../theory/probability/inverse_error_weighting.md) |
| `bates_granger_combination` | Finds the weights of models with the smallest mean square error together. | `"numpy"` | — | [Bates–Granger combination](../theory/probability/bates_granger_combination.md) |
| `bayesian_model_averaging` | Combines the predictions of models by their probabilities. | `"numpy"` | — | [Bayesian model averaging](../theory/probability/bayesian_model_averaging.md) |
| `interval_intersection` | Finds the numbers that belong to all given intervals. | `"numpy"` | — | [Interval intersection](../theory/probability/interval_intersection.md) |

**Which weights?**

- Choose `inverse_error_weighting` if you have past errors of the models and these errors are not
  strongly related. It is a good first choice.
- Choose `bates_granger_combination` if the errors of the models are strongly related and there are
  many observations: about three for each model is the minimum, and about ten is better. Compare it
  with the best single model on new data.
- Use the best single model if there are few observations, the errors of all models are strongly
  related, and the models differ clearly in quality. Both methods above are then often worse.
- Choose `akaike_weights` if you have the AIC, AICc, or BIC of models fitted to the same data.
- Choose `bayesian_model_averaging` if you know the evidence of each model and also need the
  uncertainty of the combined prediction.

**Deciding with incomplete knowledge of probabilities**

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `dempster_shafer_combination` | Combines the evidence of independent sources about sets of outcomes. | `"numpy"` | — | [Dempster–Shafer combination](../theory/probability/dempster_shafer_combination.md) |
| `interval_probability_expectation` | Finds the limits of an expected value if probabilities are known only as intervals. | `"numpy"` | — | [Interval probability expectation](../theory/probability/interval_probability_expectation.md) |

**Which knowledge do you have?**

- Choose `dempster_shafer_combination` if several sources point to groups of outcomes, such as "the
  bearing or the electrics". The part of the evidence that points to a group is its {term}`mass`. The
  sources must be independent. Give to the set of all outcomes the part in which a source says nothing. If
  you know how often a source is wrong, use only single outcomes for it, as the [theory
  page](../theory/probability/dempster_shafer_combination.md) shows.
- Choose `interval_probability_expectation` if you know a lower and an upper limit for the probability
  of each outcome. To compare two decisions that depend on the same outcomes, pass the differences of
  their values. Subtracting two results can give limits that are too wide.
- Choose `interval_intersection` if several sources give a range for the same number.

**Comparing distributions and describing uncertain inputs**

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `hellinger_distance` | Measures how much two discrete distributions differ. | `"numpy"` | — | [Hellinger distance](../theory/probability/hellinger_distance.md) |
| `polynomial_chaos_basis` | Computes the polynomials of a polynomial chaos expansion. | `"numpy"` | — | [Polynomial chaos basis](../theory/probability/polynomial_chaos_basis.md) |

These rules hold for every function:

- The input is not modified.
- `NaN` and masked arrays raise an error. Only `interval_intersection` accepts `NaN`, as an
  interval that is empty or unknown.
- The expansions of a density are approximations. They can be negative.
- Probabilities must have the sum 1, with a tolerance of 0.000001. A larger difference raises an error,
  because a wrong sum is usually a sign of wrong data. Within the tolerance, most functions use the
  numbers as they are. `dempster_shafer_combination` with two or more sources, and
  `interval_probability_expectation` if no distribution fits exactly, divide by the sum.
- Contradictory data raise an error in `dempster_shafer_combination` and
  `interval_probability_expectation`. In `interval_intersection`, they give `NaN`, so that the other
  columns of a table still have a result.

```{eval-rst}
.. autofunction:: axilentra.probability.edgeworth_expansion

.. autofunction:: axilentra.probability.gram_charlier_expansion

.. autofunction:: axilentra.probability.gauss_hermite_series

.. autofunction:: axilentra.probability.akaike_weights

.. autofunction:: axilentra.probability.inverse_error_weighting

.. autofunction:: axilentra.probability.bates_granger_combination

.. autofunction:: axilentra.probability.bayesian_model_averaging

.. autofunction:: axilentra.probability.interval_intersection

.. autofunction:: axilentra.probability.dempster_shafer_combination

.. autofunction:: axilentra.probability.interval_probability_expectation

.. autofunction:: axilentra.probability.hellinger_distance

.. autofunction:: axilentra.probability.polynomial_chaos_basis
```

## Result types

Methods with several results return one of these objects from `axilentra.results`.

```{eval-rst}
.. autoclass:: axilentra.results.BayesianModelAveraging

.. autoclass:: axilentra.results.DempsterShaferCombination

.. autoclass:: axilentra.results.Interval

.. autoclass:: axilentra.results.PolynomialChaosBasis
```
