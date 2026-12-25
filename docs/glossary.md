# Glossary

Terms used in the user guide, roadmap, and implementation checklist:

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

dtype
    The data type of the elements in an array, such as `float32` or
    `float64`. It is separate from the shape of the array.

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
```
