"""Public interface of the weights from inverse errors."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_table


def inverse_error_weighting(
    errors: ArrayLike, *, backend: str | None = None
) -> NDArray[np.float64]:
    r"""Compute weights of models in inverse proportion to their mean square errors.

    This function is experimental and may change between releases.

    Parameters
    ----------
    errors : array_like
        Table of past errors with two dimensions: each row is an observation and each
        column a model. An error is the prediction minus the observed value. It needs at
        least one row. All models need errors for the same observations. Elements are
        booleans, integers or floating-point numbers of at most 64 bits; Python integers
        of any size are converted to ``float``. Masked arrays, and complex, text and
        object data are not accepted. A pandas ``DataFrame`` is accepted if every value
        is such a number.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with the weight of each model, in the order of the columns. No
        weight is negative, and the sum is 1.

    Raises
    ------
    TypeError
        If the argument has an unsupported type.
    ValueError
        If there are no observations or no models, rows have unequal lengths, a number is
        ``NaN`` or infinite, or all errors of a model are 0.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the errors do not have two dimensions.

    See Also
    --------
    bates_granger_combination : Also use the relations between the errors.

    Notes
    -----
    For the error :math:`e_{ti}` of the model :math:`i` in the observation :math:`t`, the
    weights are

    .. math::

        w_i = \frac{\left(\sum_t e_{ti}^2\right)^{-1}}
                   {\sum_j \left(\sum_t e_{tj}^2\right)^{-1}} .

    The squares are not taken relative to the mean error, so a model that is always wrong
    by the same amount gets a small weight. The weights are the best possible ones if the
    errors of the models are not related. If the errors of all models are strongly related
    and the models differ clearly in quality, the best single model is often better. Errors
    from the data on which the models were fitted favor models that are too complex; use
    errors of predictions for new data.

    The calculation takes :math:`O(n K)` time and memory for :math:`n` observations and
    :math:`K` models.

    See :doc:`/theory/probability/inverse_error_weighting` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.probability import inverse_error_weighting
    >>> inverse_error_weighting([[1, 2], [-1, -2], [1, -2]]).round(12).tolist()
    [0.8, 0.2]
    """
    check_table(errors, "errors")
    run = resolve_backend("probability.inverse_error_weighting", backend, dimensions=2)
    return cast("NDArray[np.float64]", run(errors))
