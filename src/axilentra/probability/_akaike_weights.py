"""Public interface of the Akaike weights."""

from __future__ import annotations

from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_single_variable


def akaike_weights(criteria: ArrayLike, *, backend: str | None = None) -> NDArray[np.float64]:
    r"""Compute the weights of models from an information criterion.

    This function is experimental and may change between releases.

    Parameters
    ----------
    criteria : array_like
        One-dimensional sequence with one value of the Akaike information criterion (AIC)
        for each model, where a lower value is better. Values of similar criteria, such
        as AICc or BIC, are also suitable. All values must come from the same criterion
        and the same observations. Infinity gives the weight 0. Elements are booleans,
        integers or floating-point numbers of at most 64 bits; Python integers of any
        size are converted to ``float``. Masked arrays, and complex, text and object data
        are not accepted.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with the weight of each model, in the given order. The sum is 1.

    Raises
    ------
    TypeError
        If the argument has an unsupported type.
    ValueError
        If there are no models, a value is ``NaN`` or minus infinity, or no value is
        finite.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the criteria do not have exactly one dimension.

    See Also
    --------
    bayesian_model_averaging : Combine predictions by the probabilities of the models.

    Notes
    -----
    With the smallest value :math:`c_{\min}`, the weights are

    .. math::

        w_i = \frac{\exp(-(c_i - c_{\min}) / 2)}{\sum_k \exp(-(c_k - c_{\min}) / 2)} .

    A model that is worse by 2 has a weight that is :math:`e \approx 2.7` times smaller,
    and one that is worse by 10 a weight that is about 148 times smaller.

    The weights compare only the given models. The best of several bad models also gets a
    large weight. A log-likelihood is not suitable, because a higher value of it is better.

    Integers above :math:`2^{53}` are rounded to double precision, which can hide their
    differences. Subtract the smallest value from such integers first.

    The calculation takes :math:`O(K)` time and memory for :math:`K` models.

    See :doc:`/theory/probability/akaike_weights` for the theory and worked examples.

    Examples
    --------
    >>> from axilentra.probability import akaike_weights
    >>> akaike_weights([204, 202, 206]).round(3).tolist()
    [0.245, 0.665, 0.09]
    """
    check_single_variable(criteria, "criteria")
    run = resolve_backend("probability.akaike_weights", backend)
    return cast("NDArray[np.float64]", run(criteria))
