# Comparing changes of shares

Find out how much a list of shares has changed, such as the shares of products in the sales or of waiting times in a
report.

Each notebook contains the data, the code, the plots, and their explanation. The data are invented or simulated, so you
can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks). Both end with exercises and their solutions. They need no extras.

## Simple tutorial

**Notebook:** [Which Shop Changed The Most?](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-22-changes-of-shares.ipynb)

Three shops sell the same products, and each of them changed in its own way. You compare them with three distances, and
each shop is the most changed one for some question. So you learn to choose the question first.

## Advanced tutorial

**Notebook:** [Two Clinics With Different Reports](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-22-changes-of-shares-advanced.ipynb)

Two clinics report their waiting times, one minute by minute and the other one in steps of 10 minutes. A simple
comparison prefers the wrong clinic. You correct it, find out how large a distance is by chance alone, and estimate how
many patients are needed to recognize from which of two known distributions they come.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Total variation distance](../theory/probability/total_variation_distance.md): which part of the probability moved.
- [Bhattacharyya distance](../theory/probability/bhattacharyya_distance.md): how easily two distributions can be told
  apart.
- [Minkowski distance](../theory/probability/minkowski_distance.md): differences with a chosen weight for large ones,
  also for densities.

To compare two samples of measured values without cells, see [Choosing how to compare two
samples](tutorial-11-comparing-distributions.md).
