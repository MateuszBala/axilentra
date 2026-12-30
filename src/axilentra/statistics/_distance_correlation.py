"""Public interface of the distance correlation."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, count_dimensions


def distance_correlation(x: ArrayLike, y: ArrayLike, *, backend: str | None = None) -> float:
    r"""Measure how strongly two data sets depend on each other, in any form.

    This function is experimental and may change between releases.

    Parameters
    ----------
    x, y : array_like
        Real numbers. One dimension holds the values of one variable. Two
        dimensions hold a table: each row is an observation and each column a
        variable. Both need the same number of observations, and row ``i`` of both
        belongs to the same observation. The numbers of variables can differ.
        Elements are booleans, integers or floating-point numbers of at most 64
        bits; Python integers of any size are converted to ``float``. Masked
        arrays, and complex, text and object data are not accepted. A pandas
        ``DataFrame`` is accepted if every value is such a number, even if its
        columns have nullable types.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    float
        Number from 0 to 1.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If there are no observations or no variables, the numbers of observations
        differ, or rows have unequal lengths.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If an argument does not have one or two dimensions.

    Notes
    -----
    Let :math:`A` be the matrix of the Euclidean distances between the observations
    of ``x``, from which the means of its rows and columns are subtracted and the
    overall mean is added, and :math:`B` the same for ``y``. The result is

    .. math::

        \sqrt{ \frac{\sum_{kl} A_{kl} B_{kl}}
        {\sqrt{\sum_{kl} A_{kl}^2 \sum_{kl} B_{kl}^2}} } .

    Some sources call the square of the result the distance correlation.

    The result has no sign and does not show the form of the dependence. For
    independent data, it is above 0 and becomes small only for many observations, so
    do not read a value from a small sample as proof of a dependence.

    If all observations of a data set are equal, the result is 0, as in the original
    definition; `correlation_matrix` gives ``NaN`` in this case. If a value is
    ``NaN`` or infinite, the result is ``NaN``.

    For :math:`n` observations of :math:`d` variables in total, the calculation
    compares all pairs. It takes :math:`O(n^2 d)` time but only :math:`O(n d)` memory.

    See :doc:`/theory/statistics/distance_correlation` for the theory and a worked
    example.

    Examples
    --------
    >>> from axilentra.statistics import distance_correlation
    >>> round(distance_correlation([-1, 0, 1], [1, 0, 1]), 6)
    0.562341
    """
    for name, sample in (("x", x), ("y", y)):
        check_declared_type(sample, name)
        run = resolve_backend(
            "statistics.distance_correlation", backend, dimensions=count_dimensions(sample, name)
        )
    return cast("float", run(x, y))
