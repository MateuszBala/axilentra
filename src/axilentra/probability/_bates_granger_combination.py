"""Public interface of the Bates-Granger combination."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_table


def bates_granger_combination(
    errors: ArrayLike, *, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Compute the weights of models with the smallest mean square error together.

    This function is experimental and may change between releases.

    Parameters
    ----------
    errors : array_like
        Table of past errors with two dimensions: each row is an observation and each
        column a model. An error is the prediction minus the observed value. It needs
        more rows than columns. For useful results, about three times as many are the
        minimum, and about ten times as many are better. All models need errors for the
        same observations. Elements are booleans, integers or floating-point numbers of at
        most 64 bits; Python integers of any size are converted to ``float``. Masked
        arrays, and complex, text and object data are not accepted. A pandas
        ``DataFrame`` is accepted if every value is such a number.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with the weight of each model, in the order of the columns. The
        sum is 1, but weights can be negative or larger than 1.

    Raises
    ------
    TypeError
        If the argument has an unsupported type.
    ValueError
        If there are no observations or no models, rows have unequal lengths, there are
        several models but not more observations than models, a number is ``NaN`` or
        infinite, all errors of a model are 0, or the errors of the models depend linearly
        on each other.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the errors do not have two dimensions.

    See Also
    --------
    inverse_error_weighting : Simpler weights that are never negative.

    Notes
    -----
    For the errors :math:`e_{ti}` of :math:`K` models in :math:`n` observations, the
    weights are

    .. math::

        w = \frac{S^{-1} \mathbf{1}}{\mathbf{1}^\mathsf{T} S^{-1} \mathbf{1}}, \qquad
        S_{ij} = \frac{1}{n} \sum_t e_{ti} e_{tj} .

    No other weights with the sum 1 give a smaller mean square error for the given
    observations. This is not true for new observations. With few observations, the best
    single model or `inverse_error_weighting` is often better.

    Errors count as linearly dependent if the smallest singular value of the table, with
    columns of the length 1, is at most :math:`2^{-22}` times the largest one. Weights in
    the hundreds are a sign of models that are almost the same: remove one of them. Use
    double precision for the predictions, because rounded predictions can hide such a
    dependence.

    The calculation takes :math:`O(n K^2)` time and :math:`O(n K)` memory. The last digits
    can depend on the number of threads.

    See :doc:`/theory/probability/bates_granger_combination` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.probability import bates_granger_combination
    >>> bates_granger_combination([[1, 2], [-1, -1], [1, 1], [-1, -2]]).round(12).tolist()
    [2.0, -1.0]
    """
    check_table(errors, "errors")
    run = resolve_backend("probability.bates_granger_combination", backend, dimensions=2)
    return cast("NDArray[np.float64]", run(errors))
