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

**Describing the distribution of a variable**

These distributions need the extra `scipy`, except for `stable_distribution` with its default backend.
Install it with `python -m pip install "axilentra[scipy]"`.

First, create a distribution. Then, pass it to one of the three functions for the results:

```python
from axilentra.probability import (
    distribution_cumulative,
    distribution_density,
    distribution_quantile,
    student_t_distribution,
)

distribution = student_t_distribution(4)
print(round(distribution_density(distribution, 0), 3))  # 0.375: how dense the values are at 0
print(round(distribution_cumulative(distribution, 1.5), 3))  # 0.896: probability up to 1.5
print(round(distribution_quantile(distribution, 0.95), 3))  # 2.132: 95% of the values are below
```

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `student_t_distribution` | Creates a distribution with two equal, heavy tails. | `"scipy"` | `scipy` | [Student's t-distribution](../theory/probability/student_t_distribution.md) |
| `skewed_student_t_distribution` | Creates a t-distribution with two different sides. Its location and scale are the mean and the standard deviation. | `"scipy"` | `scipy` | [Skewed t-distribution](../theory/probability/skewed_student_t_distribution.md) |
| `generalized_error_distribution` | Creates a symmetric distribution: from a sharp peak with heavy tails, over the Laplace and the normal one, to nearly the uniform one. | `"scipy"` | `scipy` | [Generalized error distribution](../theory/probability/generalized_error_distribution.md) |
| `johnson_su_distribution` | Creates a skewed, heavy-tailed distribution that a simple formula turns into the normal one. | `"scipy"` | `scipy` | [Johnson SU distribution](../theory/probability/johnson_su_distribution.md) |
| `generalized_hyperbolic_distribution` | Creates a member of a large family with moderately heavy tails. | `"scipy"` | `scipy` | [Generalized hyperbolic distribution](../theory/probability/generalized_hyperbolic_distribution.md) |
| `normal_inverse_gaussian_distribution` | Creates the member of this family whose sums stay in the family. | `"scipy"` | `scipy` | [Normal inverse Gaussian distribution](../theory/probability/normal_inverse_gaussian_distribution.md) |
| `stable_distribution` | Creates a distribution with very heavy tails. Sums of such values have the same form. | `"numpy"`, `"scipy"` | — or `scipy` | [Stable distribution](../theory/probability/stable_distribution.md) |

The functions `distribution_density`, `distribution_cumulative`, and `distribution_quantile` work with
all of these distributions. They use the backend that was selected when the distribution was created.

**Which distribution?**

- Choose `student_t_distribution` for data with extreme values and two equal sides. It is a good first
  choice.
- Choose `skewed_student_t_distribution` if one side has longer tails than the other, for example for
  returns of shares.
- Choose `generalized_error_distribution` if the tails can also be lighter than those of the normal
  distribution. For the normal distribution with the standard deviation `s`, use
  `generalized_error_distribution(2, scale=s * 2**0.5)`. The scale is not the standard deviation.
- Choose `johnson_su_distribution` if you also want to transform the data into normally distributed
  values. A positive `skew` makes the left tail longer here, unlike in the other distributions. The order
  of the arguments also differs: `skew` comes before `tail`.
- Choose `normal_inverse_gaussian_distribution` if you add up independent values, for example daily
  returns to monthly ones.
- Choose `generalized_hyperbolic_distribution` if you need a member of this family with another order,
  or have to reproduce results that were calculated with it.
- Choose `stable_distribution` for sums of many independent values with such heavy tails that the variance
  does not exist. The location has two common meanings, `parameterization="S1"` and `"S0"`. The default,
  `"S1"`, is right for sums.

**Which backend for the stable distribution?**

Keep the default, `"numpy"`. It is an own algorithm of Axilentra. For the other distributions, Axilentra
uses the established SciPy library. Here, SciPy 1.18.1 returns wrong numbers for ordinary parameters
without a warning. The cumulative probability is wrong by up to 0.002 near the center, and for some skewed
distributions also at ordinary points. Far in the tail, it can drop to 0, so that very large losses seem
impossible. The density can be wrong by a factor of more than 2, and for a stability close to 1, SciPy
calculates another distribution.

Choose `backend="scipy"` to compare results with other software that uses SciPy. This backend raises an
error when it detects a wrong result, but it cannot detect all of them, and it never checks a density. One
wrong result stops the calculation for the whole array, which is common for quantiles of small
probabilities. The [theory page](../theory/probability/stable_distribution.md) compares both backends with
numbers.

**Before you use the results**

- The functions do not estimate the parameters from data.
  [Tutorial 19](../tutorials/tutorial-19-distributions-with-heavy-tails.md) shows a simple way.
  `akaike_weights` compares distributions that were fitted to the same data.
- The scale is not the standard deviation, except for `skewed_student_t_distribution`. The theory pages give
  the formula for each distribution.
- Give a probability as a number from 0 to 1, also if your data are percentages: 1% is `0.01`, not `1`.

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

**Describing how variables depend on each other**

`vine_copula` needs the extra `pyvinecopulib`. Install it with
`python -m pip install "axilentra[pyvinecopulib]"`. If the topic is new to you, start with the guide
[Vine copulas, step by step](../theory/guides/vine_copulas.md).

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `empirical_copula` | Computes how often several variables are low at the same time. | `"numpy"` | — | [Empirical copula](../theory/probability/empirical_copula.md) |
| `vine_copula` | Describes the dependence of several variables by a copula for each pair. | `"pyvinecopulib"` | `pyvinecopulib` | [Vine copula](../theory/probability/vine_copula.md) |

**Which function?**

- Choose `empirical_copula` to ask how often variables are low together. It needs no model, but it can
  say little about events that are rarer than one in your number of rows.
- Choose `vine_copula` for a model of the dependence. It shows which variables are related, and how
  strongly, and it also describes points between and beyond your observations.

For both functions, the points are positions within each variable, from 0 to 1, and not values in their
units. For example, `[[0.1, 0.1]]` stands for the limit of the lowest 10% of two variables. The results
differ: `empirical_copula` returns a share of the rows, and `vine_copula` a density, which can be larger
than 1.

`vine_copula` gives you two choices. With `structure="chain"`, each column is connected with the next one,
which suits data with a natural order. With `structure="star"`, one main column is connected with all
others. With `criterion="bic"`, the model contains fewer relations that do not exist, and with
`criterion="aic"`, it misses fewer weak ones. The [theory page](../theory/probability/vine_copula.md)
compares them with examples.

**Learning unknown numbers from data**

These methods need the extra `pymc`. Install it with `python -m pip install "axilentra[pymc]"`. It does not
work with NumPy 2.6 yet, so pip and uv replace a newer NumPy with version 2.5. The
[installation guide](../guide/installation.md#requirements) explains how to avoid this.

If the topic is new to you, start with the guide
[Bayesian sampling, step by step](../theory/guides/bayesian_sampling.md). The guides to
[hierarchical models](../theory/guides/hierarchical_models.md) and
[variational inference](../theory/guides/variational_inference.md) continue from there.

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `no_u_turn_sampling` | Draws from the posterior distribution of a PyMC model. | `"pymc"` | `pymc` | [No-U-turn sampling](../theory/probability/no_u_turn_sampling.md) |
| `hierarchical_normal_model` | Combines estimates of similar groups with a hierarchical normal model. | `"pymc"` | `pymc` | [Hierarchical normal model](../theory/probability/hierarchical_normal_model.md) |
| `gaussian_variational_inference` | Approximates the posterior distribution of a PyMC model by normal ones. | `"pymc"` | `pymc` | [Gaussian variational inference](../theory/probability/gaussian_variational_inference.md) |

The posterior distribution says which values of an unknown number are plausible after the data are
known.

**Which function?**

- Choose `hierarchical_normal_model` if you have an estimate and its standard error for each of several
  similar groups, such as schools or studies. You do not have to write a model.
- Choose `no_u_turn_sampling` for any other model. You write it with PyMC.
- Choose `gaussian_variational_inference` only if `no_u_turn_sampling` takes too long for such a model.
  If draws diverge, use a larger `target_accept` or another form of the model instead. The approximation
  is not always faster, and it was clearly faster only for a model for which it warned.
  Its means are often good, but its standard deviations can be clearly wrong.

The number `draws` has a different meaning in each function. `no_u_turn_sampling` returns this many draws
for each chain, so the default of 4 chains gives four times as many. `hierarchical_normal_model` returns
exactly this many rows. In `gaussian_variational_inference`, it is the number of draws from the finished
approximation.

All three check their own result. A problem that may change the result gives an
`axilentra.errors.ConvergenceWarning`. If the result is not usable, they raise
`axilentra.errors.ConvergenceError`, and you find the result in the attribute `result` of the error to
see what went wrong. Without a warning, the result can still be wrong, for example if the distribution
has a second peak that was never visited.

The same `seed` gives the same result on the same computer with the same versions of the packages.
Another computer can give slightly different numbers.

**Comparing distributions and describing uncertain inputs**

| Method | What it does | Backends | Extra | Theory |
| --- | --- | --- | --- | --- |
| `hellinger_distance` | Measures how much two discrete distributions differ. | `"numpy"` | — | [Hellinger distance](../theory/probability/hellinger_distance.md) |
| `total_variation_distance` | Measures the share of probability that differs between two distributions. | `"numpy"` | — | [Total variation distance](../theory/probability/total_variation_distance.md) |
| `bhattacharyya_distance` | Measures how little two discrete distributions overlap. | `"numpy"` | — | [Bhattacharyya distance](../theory/probability/bhattacharyya_distance.md) |
| `minkowski_distance` | Measures how much two distributions differ, with a chosen weight for large differences. | `"numpy"` | — | [Minkowski distance](../theory/probability/minkowski_distance.md) |
| `polynomial_chaos_basis` | Computes the polynomials of a polynomial chaos expansion. | `"numpy"` | — | [Polynomial chaos basis](../theory/probability/polynomial_chaos_basis.md) |

**Which distance?**

- Choose `total_variation_distance` if you must explain the result: it is the smallest share of the
  probability that must move.
- Choose `hellinger_distance` if changes of rare cells matter more, and you need a metric.
- Choose `bhattacharyya_distance` to combine independent features, or to plan how many independent
  observations are enough to recognize one of two known distributions. It is not a metric.
- Choose `minkowski_distance` if large differences should count more, or to compare the densities of
  histograms with its argument `widths`.

These rules hold for every function:

- The input is not modified.
- `NaN` and masked arrays raise an error. There are three exceptions for `NaN`: `interval_intersection` accepts
  `NaN` as an interval that is empty or unknown, the three functions that evaluate a distribution
  return `NaN` for a point that is `NaN`, and `empirical_copula` returns only `NaN` if the data contain
  `NaN`.
- In a pandas `Series`, `pandas.NA` counts as `NaN`. A `DataFrame` with `pandas.NA` in one of several
  columns raises `TypeError`, also in the functions that accept `NaN`.
- The expansions of a density are approximations. They can be negative.
- Probabilities must have the sum 1, with a tolerance of 0.000001. A larger difference raises an error,
  because a wrong sum is usually a sign of wrong data. Within the tolerance, most functions use the
  numbers as they are. `dempster_shafer_combination` with two or more sources, and
  `interval_probability_expectation` if no distribution fits exactly, divide by the sum.
  `bhattacharyya_distance` removes the error of the sums from its result, if all numbers of a list have
  the same relative error.
- Contradictory data raise an error in `dempster_shafer_combination` and
  `interval_probability_expectation`. In `interval_intersection`, they give `NaN`, so that the other
  columns of a table still have a result.

```{eval-rst}
.. autofunction:: axilentra.probability.edgeworth_expansion

.. autofunction:: axilentra.probability.gram_charlier_expansion

.. autofunction:: axilentra.probability.gauss_hermite_series

.. autofunction:: axilentra.probability.student_t_distribution

.. autofunction:: axilentra.probability.skewed_student_t_distribution

.. autofunction:: axilentra.probability.generalized_error_distribution

.. autofunction:: axilentra.probability.johnson_su_distribution

.. autofunction:: axilentra.probability.generalized_hyperbolic_distribution

.. autofunction:: axilentra.probability.normal_inverse_gaussian_distribution

.. autofunction:: axilentra.probability.stable_distribution

.. autofunction:: axilentra.probability.distribution_density

.. autofunction:: axilentra.probability.distribution_cumulative

.. autofunction:: axilentra.probability.distribution_quantile

.. autofunction:: axilentra.probability.akaike_weights

.. autofunction:: axilentra.probability.inverse_error_weighting

.. autofunction:: axilentra.probability.bates_granger_combination

.. autofunction:: axilentra.probability.bayesian_model_averaging

.. autofunction:: axilentra.probability.interval_intersection

.. autofunction:: axilentra.probability.dempster_shafer_combination

.. autofunction:: axilentra.probability.interval_probability_expectation

.. autofunction:: axilentra.probability.empirical_copula

.. autofunction:: axilentra.probability.vine_copula

.. autofunction:: axilentra.probability.no_u_turn_sampling

.. autofunction:: axilentra.probability.hierarchical_normal_model

.. autofunction:: axilentra.probability.gaussian_variational_inference

.. autofunction:: axilentra.probability.hellinger_distance

.. autofunction:: axilentra.probability.total_variation_distance

.. autofunction:: axilentra.probability.bhattacharyya_distance

.. autofunction:: axilentra.probability.minkowski_distance

.. autofunction:: axilentra.probability.polynomial_chaos_basis
```

## Result types

Methods with several results return one of these objects from `axilentra.results`.

```{eval-rst}
.. autoclass:: axilentra.results.BayesianModelAveraging

.. autoclass:: axilentra.results.DempsterShaferCombination

.. autoclass:: axilentra.results.Distribution
   :members: parameters

.. autoclass:: axilentra.results.GaussianVariationalInference

.. autoclass:: axilentra.results.HierarchicalNormalModel

.. autoclass:: axilentra.results.Interval

.. autoclass:: axilentra.results.MarkovChainSample

.. autoclass:: axilentra.results.PolynomialChaosBasis

.. autoclass:: axilentra.results.VineCopula

.. autoclass:: axilentra.results.VinePair
```
