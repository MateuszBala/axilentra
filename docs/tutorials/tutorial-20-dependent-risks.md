# Risks that come together

Find out how often several quantities are extreme on the same day, and build a model for days that are too rare to
count.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated, so you can
compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks). Both end with exercises and their solutions.

## Simple tutorial

**Notebook:** [Do Strong Wind And High Waves Come Together?](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-20-dependent-risks.ipynb)

A company cancels its boat trips if the wind is too strong or the waves are too high. You count how often both
happen on the same day, and compare the result with chance. You see that the relation is strong on stormy days and
weaker on calm ones, and avoid two common mistakes. The notebook needs no extra.

## Advanced tutorial

**Notebook:** [Planning For A Storm: How Many Ferries Are Late Together?](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-20-dependent-risks-advanced.ipynb)

One wind delays three ferry routes. Is a second bus worth its price if a storm is expected? You build a model of
four columns, and make two choices: a chain or a star, and BIC or AIC. You learn how to decide, check the model in
three ways, and find out whether another choice would change the answer. The usual normal model leads to the wrong
decision. The notebook needs two extras: `pip install "axilentra[pyvinecopulib,scipy]"`.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Empirical copula](../theory/probability/empirical_copula.md): count how often several quantities are low, or
  high, at the same time.
- [Vine copula](../theory/probability/vine_copula.md): a model of many related quantities, built from pairs.

Two guides explain the choices of the advanced notebook in small steps, with exercises: [chain or
star](../theory/guides/vine_copulas.md#chain-or-star), and [BIC or
AIC](../theory/guides/model_selection_criteria.md#which-one-should-you-use).
