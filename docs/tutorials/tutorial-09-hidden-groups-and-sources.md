# Hidden groups and sources

Find groups and signals that were never recorded.

Each notebook contains the data, the code, the plots, and their explanation. The data are simulated,
so you can compare the results with the truth. You can read the notebooks on GitHub or [run them
yourself](tutorials.md#run-the-notebooks). The notebooks need the `scikit-learn` extra: `pip install
"axilentra[scikit-learn]"`.

## Simple tutorial

**Notebook:** [Finding Hidden Groups And Separating Mixed Signals](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/simple/tutorial-09-hidden-groups-and-sources.ipynb)

You find groups of bike trips without labels, choose their number, and separate two signals that two
microphones recorded as mixtures.

## Advanced tutorial

**Notebook:** [Finding The States Of A Machine Behind Mixed Sensors](https://github.com/MateuszBala/axilentra/blob/main/tutorials/notebooks/notebooks/advanced/tutorial-09-hidden-groups-and-sources-advanced.ipynb)

A mixture model fails on the raw sensors of a machine with three states. You separate the sources
first, find the states in one of them, and recognize them in new readings.

## Theory

The theory pages explain the methods, their limits, and further examples:

- [Gaussian mixture model](../theory/statistics/gaussian_mixture.md): groups without labels, and
  their number.
- [Independent component analysis](../theory/statistics/independent_component_analysis.md): the
  signals behind mixed recordings.
- [Principal component analysis](../theory/statistics/principal_component_analysis.md): the number
  of sources in noisy sensors (advanced notebook).
