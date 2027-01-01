# Learning from few data

Find out which values of an unknown number are still plausible after a few tests, and use this to decide.

Each notebook contains the data, the code, the plots, and their explanation. You can read the notebooks on GitHub or
[run them yourself](tutorials.md#run-the-notebooks). Both end with exercises and their solutions.

Both notebooks need the `pymc` extra: `pip install "axilentra[pymc]"`. It does not work with NumPy 2.6 yet, so the
installation replaces a newer NumPy with version 2.5. The
[installation guide](../guide/installation.md#requirements) explains how to avoid this.

## Simple tutorial

**Notebook:** [Will The New Seals Hold?](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-21-learning-from-few-data.ipynb)

A workshop tested ten seals at each of six pressures. May the factory use them at 3 bar? You write a small model
with PyMC, draw plausible failure curves, and check the draws. The result is a curve with a band of uncertainty, and
the probability that the rule of the factory is met. The data are invented.

## Advanced tutorial

**Notebook:** [Which School Has The Best Course?](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-21-learning-from-few-data-advanced.ipynb)

Eight schools measured the effect of a course, and one result is much better than the others. Is it luck? You
combine the schools with a ready function, and then write the same model yourself in two forms. One of them fails,
and you find the reason in the failed draws. At the end, you compare all results, and an approximation, with exact
numbers. The data are from a textbook.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [No-U-turn sampling](../theory/probability/no_u_turn_sampling.md): draw plausible values of the unknown numbers of
  your own model.
- [Hierarchical normal model](../theory/probability/hierarchical_normal_model.md): combine the estimates of similar
  groups.
- [Gaussian variational inference](../theory/probability/gaussian_variational_inference.md): an approximation for
  models that are too slow to sample, and how to judge it.

Three guides teach the same topics in small steps, with exercises: [Bayesian
sampling](../theory/guides/bayesian_sampling.md), [hierarchical models](../theory/guides/hierarchical_models.md), and
[variational inference](../theory/guides/variational_inference.md).
