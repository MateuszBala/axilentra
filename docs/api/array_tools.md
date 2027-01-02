# axilentra.array_tools

Functions that check and convert numerical input. The methods of Axilentra share
them, so that they accept and reject the same data. You can use them for your own
functions. They are experimental and may change between releases.

A *real number* here is a boolean, an integer or a floating-point number. NumPy
numbers can have at most 64 bits; Python integers can have any size.

```python
from axilentra.array_tools import to_real_array

to_real_array([[1, 2], [3, 4.5]])  # array of float64
to_real_array(["1", "2"])  # TypeError
```

The functions that work on separate Python objects are not vectorized; their
descriptions say so.

## Convert input

```{eval-rst}
.. autofunction:: axilentra.array_tools.to_real_array

.. autofunction:: axilentra.array_tools.to_observations

.. autofunction:: axilentra.array_tools.to_sample

.. autofunction:: axilentra.array_tools.to_sample_and_points

.. autofunction:: axilentra.array_tools.to_numbers

.. autofunction:: axilentra.array_tools.to_double_array
```

## Check input

These functions raise an error for unsuitable input.

```{eval-rst}
.. autofunction:: axilentra.array_tools.check_declared_type

.. autofunction:: axilentra.array_tools.check_real_elements

.. autofunction:: axilentra.array_tools.check_axis

.. autofunction:: axilentra.array_tools.check_integer

.. autofunction:: axilentra.array_tools.check_number

.. autofunction:: axilentra.array_tools.check_choice

.. autofunction:: axilentra.array_tools.check_single_variable

.. autofunction:: axilentra.array_tools.check_table

.. autofunction:: axilentra.array_tools.check_probabilities

.. autofunction:: axilentra.array_tools.check_distribution

.. autofunction:: axilentra.array_tools.check_distribution_pair

.. autodata:: axilentra.array_tools.PROBABILITY_TOLERANCE

.. autofunction:: axilentra.array_tools.check_finite

.. autofunction:: axilentra.array_tools.check_overflow

.. autofunction:: axilentra.array_tools.count_dimensions

.. autodata:: axilentra.array_tools.MAX_DIMENSIONS
```

## Inspect types and containers

```{eval-rst}
.. autofunction:: axilentra.array_tools.is_real_dtype

.. autofunction:: axilentra.array_tools.is_real_type

.. autodata:: axilentra.array_tools.REAL_TYPES
   :no-value:

.. autofunction:: axilentra.array_tools.is_real_scalar_array

.. autofunction:: axilentra.array_tools.is_masked_array

.. autofunction:: axilentra.array_tools.is_plain_sequence

.. autofunction:: axilentra.array_tools.declares_objects

.. autofunction:: axilentra.array_tools.find_nested_arrays
```

## Add numbers

```{eval-rst}
.. autofunction:: axilentra.array_tools.sum_real_numbers

.. autofunction:: axilentra.array_tools.sum_real_array
```

## Center and scale

```{eval-rst}
.. autofunction:: axilentra.array_tools.scale_deviations

.. autofunction:: axilentra.array_tools.scale_sample_and_points

.. autofunction:: axilentra.array_tools.normalize_deviations

.. autofunction:: axilentra.array_tools.scale_to_unit
```

## Combine moments

```{eval-rst}
.. autofunction:: axilentra.array_tools.moments_of_deviations

.. autofunction:: axilentra.array_tools.moments_to_cumulants

.. autofunction:: axilentra.array_tools.cumulants_to_moments
```

## Measure distances

```{eval-rst}
.. autofunction:: axilentra.array_tools.pairwise_distances

.. autofunction:: axilentra.array_tools.compare_distribution_functions

.. autofunction:: axilentra.array_tools.integrate_squared_difference
```

## Fit polynomials

```{eval-rst}
.. autofunction:: axilentra.array_tools.fit_local_polynomials
```
