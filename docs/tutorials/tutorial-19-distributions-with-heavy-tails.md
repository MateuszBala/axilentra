# Distributions with heavy tails

Find out how rare extreme values are, choose a distribution for your data, and see what happens if you add up
many values.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated, so you can
compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks). Both end with exercises and their solutions. The examples with
returns explain probabilities. They are no advice about real investments.

## Simple tutorial

**Notebook:** [Estimating How Rare A Large Loss Is](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-19-distributions-with-heavy-tails.ipynb)

Two distributions describe the same daily returns and have the same standard deviation. One says that a loss of
5% happens once in thousands of years, and the other one says once in a few years. You find limits, check them
with the data, and learn why the scale is usually not the standard deviation. The notebook needs the `scipy`
extra: `pip install "axilentra[scipy]"`.

## Advanced tutorial

**Notebook:** [Choosing A Distribution For Extreme Values](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-19-distributions-with-heavy-tails-advanced.ipynb)

Axilentra does not estimate the parameters of a distribution, so you write a short function that does, for data
in any unit, and learn how to notice a bad result. You compare seven distributions on new days and with weights,
and see where the data cannot decide between them. Then you go from days to a month, and add up insurance claims
whose sum never becomes normal. The notebook needs the `scipy` extra: `pip install "axilentra[scipy]"`.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Student's t-distribution](../theory/probability/student_t_distribution.md): two equal, heavy tails.
- [Skewed t-distribution](../theory/probability/skewed_student_t_distribution.md): two different sides, with the
  mean and the standard deviation as parameters.
- [Generalized error distribution](../theory/probability/generalized_error_distribution.md): from heavy tails to
  tails lighter than those of the normal distribution.
- [Johnson SU distribution](../theory/probability/johnson_su_distribution.md): different sides, and a formula
  that turns the data into normal values.
- [Generalized hyperbolic distribution](../theory/probability/generalized_hyperbolic_distribution.md): a large
  family with moderately heavy tails.
- [Normal inverse Gaussian distribution](../theory/probability/normal_inverse_gaussian_distribution.md): the
  member of this family whose sums stay in the family.
- [Stable distribution](../theory/probability/stable_distribution.md): sums of values without a finite variance.
- [Akaike weights](../theory/probability/akaike_weights.md): how strongly the data prefer one of several
  distributions.
