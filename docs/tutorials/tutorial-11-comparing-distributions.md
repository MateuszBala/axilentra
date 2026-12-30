# Choosing how to compare two samples

Compare two samples with distances and criteria that see different things, and decide whether a difference is more
than chance.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks). They need no extras.

## Simple tutorial

**Notebook:** [Choosing How To Compare Two Samples](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-11-comparing-distributions.ipynb)

You apply five methods to four changes of a server, see what each of them overlooks, and test a small slowdown with random
divisions.

## Advanced tutorial

**Notebook:** [Checking A Replacement For A River Sensor](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-11-comparing-distributions-advanced.ipynb)

A new sensor measured other days than the old one. You find its resolution, separate rounding from a real fault, test the
high levels, and use a second variable to find out whether the sensor or the river changed.

## Which method answers my question?

| Question | Method |
| --- | --- |
| What is the largest difference of a share? | Kolmogorov–Smirnov distance |
| Which sample is further away, even if they do not overlap? | Cramér distance |
| Is the difference small if small shifts are harmless? | Lévy distance |
| Do the samples come from the same distribution? | Cramér–von Mises criterion with random divisions |
| The same, but the shares in the tails matter most? | Anderson–Darling criterion with random divisions |
| Were the values rounded? | Empirical characteristic function |
| Do samples of several variables differ? | Energy distance, or kernel mean embedding if you know which distance matters |

The [tutorial on distances between observations](tutorial-06-distances-between-observations.md) uses the energy
distance.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Kolmogorov–Smirnov distance](../theory/statistics/kolmogorov_smirnov_distance.md): the largest difference of a share.
- [Cramér distance](../theory/statistics/cramer_distance.md): differences added up over all values.
- [Lévy distance](../theory/statistics/levy_distance.md): small shifts and small shares at the same time.
- [Cramér–von Mises criterion](../theory/statistics/cramer_von_mises_criterion.md): the evidence for a difference.
- [Anderson–Darling criterion](../theory/statistics/anderson_darling_criterion.md): the same with more weight for the tails.
- [Empirical characteristic function](../theory/statistics/empirical_characteristic_function.md): hidden steps and periods.
- [Kernel mean embedding](../theory/statistics/kernel_mean_embedding.md): samples as functions, also for several variables.
