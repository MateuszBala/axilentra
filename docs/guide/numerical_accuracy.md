# Numerical accuracy and reproducibility

Axilentra publishes no library-wide accuracy, determinism, or cross-backend
equivalence guarantees. The reference and theory pages of a method describe its
accuracy; for example, the backends of the
[arithmetic mean](../theory/statistics/arithmetic_mean.md#rounding) round
differently. Use the guidance below when you evaluate a method or compare an
implementation against a reference.

## Compare the same mathematical operation

Check the definition and parameters first: differences in normalization,
degrees of freedom, boundary conditions, or interpolation rules can produce
different answers even in exact arithmetic. Use a reference result whose
definition matches the method, such as a known analytical result or an
independently validated implementation.

Check output shape, dtype, and the expected handling of undefined or
non-finite values separately from the comparison of finite values.

## Choose tolerances for the problem

Floating-point arithmetic introduces rounding error. `float32` has fewer
significant digits than `float64`; casting the result to `float64` later
does not recover lost precision. Changing the order of operations can also
change rounding, even at the same precision.

Use an absolute tolerance for errors at or near zero, and a relative
tolerance to account for the scale of larger values. Choose both based on
the method, precision, input scale, and reference quality. A tolerance that
accepts one well-conditioned example may be inappropriate near a singularity
or on inputs with very different scales. There are no default Axilentra
tolerances to rely on yet.

## Record how the result was produced

Record the package version and, for a source checkout, the commit. Include
the Python and dependency versions, backend if applicable, input data and
dtype, and all method parameters. For stochastic methods, record the random
generator and seed as well. A seed alone does not guarantee identical
results across versions, parallel schedules, or backends.

If you believe a result is incorrect, include the reference value, actual
value, tolerance, and a small reproducer when
[reporting an issue](../CONTRIBUTION.md#reporting-an-issue).
