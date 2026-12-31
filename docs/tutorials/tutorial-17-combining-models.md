# Combining several models

Decide whether to trust the best model or to use several together, and find out how certain the combined answer is.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks). Both end with exercises and their solutions.

## Simple tutorial

**Notebook:** [Combining Three Weather Forecasts](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-17-combining-models.ipynb)

Three weather services were wrong by different amounts in the past. You compute weights for them with two methods, and
compare the combinations with the best service and with equal weights on new days. You also find the temperatures on which
the ranges of all services agree, and a day on which there are none. The notebook needs no extras.

## Advanced tutorial

**Notebook:** [Choosing Between Curves, Or Using All Of Them](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-17-combining-models-advanced.ipynb)

Several curves describe the same 30 measurements, but they disagree where nothing was measured. You weight the curves,
combine their predictions, and see how an assumption made before the data changes the result. Then you find out how many
past observations the weights for forecasts need, measure how much two predictions differ, and carry the uncertainty of two inputs to a result.
The notebook needs no extras.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Weights from inverse errors](../theory/probability/inverse_error_weighting.md): simple weights from the size of
  past errors.
- [Bates–Granger combination](../theory/probability/bates_granger_combination.md): weights that also use how the errors
  are related.
- [Intersection of intervals](../theory/probability/interval_intersection.md): the numbers on which several ranges agree.
- [Akaike weights](../theory/probability/akaike_weights.md): weights for models of different complexity.
- [Bayesian model averaging](../theory/probability/bayesian_model_averaging.md): one prediction from several models, with
  its uncertainty.
- [Hellinger distance](../theory/probability/hellinger_distance.md): how much two distributions differ.
- [Polynomial chaos basis](../theory/probability/polynomial_chaos_basis.md): the uncertainty of a result from that of
  its inputs.
