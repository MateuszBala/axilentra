# Deciding with incomplete knowledge

Combine evidence that points to several answers at once, and make a decision although you know the probabilities only
as ranges.

Each notebook contains the data, the code, the plots, and their explanation. You can read the notebooks on GitHub or
[run them yourself](tutorials.md#run-the-notebooks). Both end with exercises and their solutions.

## Simple tutorial

**Notebook:** [Finding A Fault With Incomplete Evidence](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-18-incomplete-knowledge.ipynb)

Two sensors observe a motor, and each one points to several possible faults. You write down their evidence, combine it,
and read how strongly it points to each fault. Then you find the smallest and the largest expected profit of a contract
whose probabilities are known only as ranges. The notebook needs no extras.

## Advanced tutorial

**Notebook:** [Deciding When The Sources Contradict Each Other](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-18-incomplete-knowledge-advanced.ipynb)

A third source contradicts the sensors, and its reports are not always useful. You weaken it, see why "wrong" is not the
same as "says nothing" and why the conflict does not measure disagreement, and find out what happens if evidence is
counted twice. Then you compare orders of spare parts whose limits overlap, and check on simulated data why these limits
are not a confidence interval. The notebook needs no extras.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Dempster–Shafer combination](../theory/probability/dempster_shafer_combination.md): one result from several sources
  that each point to sets of outcomes.
- [Interval probability expectation](../theory/probability/interval_probability_expectation.md): the limits of an
  expected value if the probabilities are known only as ranges.
