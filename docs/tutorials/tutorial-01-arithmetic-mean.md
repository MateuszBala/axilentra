# Averaging measurements

Turn many readings into one number, and find out when you can trust it.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks).

## Simple tutorial

**Notebook:** [Averaging Measurements With `mean`](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-01-arithmetic-mean.ipynb)

Three temperature sensors give readings with a gap and a fault. You average them per day and per
sensor, choose a backend, handle the missing reading, and recognize the faulty one.

## Advanced tutorial

**Notebook:** [Averaging A Year Of Readings With Gaps](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-01-arithmetic-mean-advanced.ipynb)

A sensor often failed in the cold during a year, so the mean of the readings that exist is more than
two degrees too high. You correct a part of the error with weights, state limits for the rest, and
estimate how exact the mean is when readings depend on each other.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Arithmetic mean](../theory/statistics/arithmetic_mean.md): the mean along an axis, with weights,
  and with both backends.
