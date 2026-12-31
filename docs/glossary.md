# Glossary

Terms used in the user guide, theory pages, roadmap, and implementation checklist:

```{glossary}
:sorted:

adapter
    An Axilentra wrapper that delegates a method to an external library and
    translates between the external interface and Axilentra's interface.

ADAPTER?
    A catalog label identifying an unverified candidate external library.
    It does not mean that an adapter exists.

AUDIT
    A catalog label used when no implementation candidate was assigned or the
    entry needs to be reconstructed before a decision can be made.

backend
    The implementation used to execute a method. In Axilentra's design, this
    can be a native implementation or a route through an adapter.

catalog entry
    A planned method, variant, or item to audit in the implementation
    checklist. `C` IDs identify entries from the original catalog and `E`
    IDs identify extensions. An entry is not necessarily a distinct or
    implemented algorithm.

cumulant
    A number that describes a distribution, like a moment. The first two are the
    mean and the variance. The cumulants of independent quantities add up.
    See [cumulants](theory/statistics/cumulant.md).

density
    A curve that shows where the values of a quantity are frequent. The area below it
    between two numbers is the probability of a value between them. See
    [kernel density estimation](theory/statistics/kernel_density.md).

dtype
    The data type of the elements in an array, such as `float32` or
    `float64`. It is separate from the shape of the array.

empirical distribution function
    For each number, the share of the values of a sample that are at most as large. See
    [Kolmogorov–Smirnov distance](theory/statistics/kolmogorov_smirnov_distance.md).

Hermite polynomials
    A sequence of polynomials that belongs to the normal distribution. Two forms are
    common, usually written $He_n$ and $H_n$. See
    [Edgeworth expansion](theory/probability/edgeworth_expansion.md) and
    [Gauss–Hermite series](theory/probability/gauss_hermite_series.md).

kurtosis
    A measure of heavy tails. Axilentra gives the *excess* kurtosis, which is 0
    for a normal distribution. See [kurtosis](theory/statistics/kurtosis.md).

moment
    The average of a power of the values. A *central* moment uses the deviations
    from the mean instead.

native implementation
    A method implemented within Axilentra rather than delegated to another
    library through an adapter. Here, *native* describes where the algorithm
    is implemented, not whether it uses compiled code.

NATIVE?
    A catalog label indicating that the audit did not identify an external
    package candidate. It is not proof that none exists or that the method
    has been implemented natively.

numerical tolerance
    An allowed difference when comparing computed and reference values.
    Absolute tolerances use the units of the values being compared; relative
    tolerances scale with their magnitude.

skewness
    A measure of asymmetry. It is 0 for symmetric distributions and usually
    positive if the longer tail is on the right. See [skewness](theory/statistics/skewness.md).
```
