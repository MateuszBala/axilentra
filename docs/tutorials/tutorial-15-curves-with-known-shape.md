# Fitting curves with known shape or chosen smoothness

Draw a curve through noisy points without a formula, and reduce noise without blurring jumps.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks).

## Simple tutorial

**Notebook:** [Drawing A Curve Through Noisy Measurements](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-15-curves-with-known-shape.ipynb)

You find out how plants respond to light, with three kinds of knowledge about the curve. The notebook needs the `scipy` extra:
`pip install "axilentra[scipy]"`.

## Advanced tutorial

**Notebook:** [Removing Noise But Keeping Jumps](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-15-curves-with-known-shape-advanced.ipynb)

You clean the power signal of a building that has jumps and calm parts. The notebook needs no extras.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Isotonic regression](../theory/statistics/isotonic_regression.md): a known direction.
- [Convex regression](../theory/statistics/convex_regression.md): a known shape.
- [Bandwidth for local polynomial regression](../theory/statistics/local_polynomial_bandwidth.md): only smoothness. It returns
  the width of the window; the notebook shows how to draw the curve.
- [Lepski's selection](../theory/statistics/lepski_selection.md): a window for each place.
