"""Public interface of Bayesian model averaging."""

from __future__ import annotations

from typing import cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_single_variable, count_dimensions
from axilentra.results import BayesianModelAveraging


def bayesian_model_averaging(
    log_evidences: ArrayLike,
    means: ArrayLike,
    variances: ArrayLike,
    *,
    prior: ArrayLike | None = None,
    backend: str | None = None,
) -> BayesianModelAveraging:
    r"""Combine the predictions of several models by their probabilities.

    This function is experimental and may change between releases.

    Parameters
    ----------
    log_evidences : array_like
        One-dimensional sequence with the natural logarithm of the evidence of each model.
        The evidence is the probability of the data given the model, averaged over its
        parameters. It is not the largest likelihood. A constant can be left out only if
        it is the same for all models. Minus infinity gives the weight 0. Elements are
        booleans, integers or floating-point numbers of at most 64 bits; Python integers
        of any size are converted to ``float``. Masked arrays, and complex, text and
        object data are not accepted.
    means : array_like
        Mean of the prediction of each model: one number for each model, or a table with
        one predicted point per row and one model per column. Numbers must be finite.
    variances : array_like
        Variances of the predictions, not standard deviations, with the same shape. They
        must be finite and not negative.
    prior : array_like or None, default None
        Probability of each model before the data, with the sum 1 and a tolerance of
        :math:`10^{-6}`. Booleans are not accepted. ``None`` gives all models the same
        probability.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    axilentra.results.BayesianModelAveraging
        Weight of each model, and the mean and the variance of the combined prediction.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If there are no models, a number is unsuitable, the numbers of models differ, the
        shapes of ``means`` and ``variances`` differ, the sum of ``prior`` is not 1, or no
        model with a positive ``prior`` has a finite evidence.
    OverflowError
        If a Python integer, a result, or an intermediate result exceeds the range of
        double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If ``log_evidences`` or ``prior`` does not have one dimension, or ``means`` has
        more than two.

    See Also
    --------
    akaike_weights : Weights of models from an information criterion.

    Notes
    -----
    For the evidence :math:`Z_k`, the prior probability :math:`\pi_k`, the mean
    :math:`\mu_k` and the variance :math:`v_k` of each model, the results are

    .. math::

        w_k = \frac{Z_k \pi_k}{\sum_l Z_l \pi_l}, \qquad
        \mu = \sum_k w_k \mu_k, \qquad
        \sigma^2 = \sum_k w_k v_k + \sum_k w_k (\mu_k - \mu)^2 .

    The first part of the variance is the uncertainty within the models, and the second
    part is their disagreement.

    The combined prediction is a mixture and can have several peaks, so the interval
    :math:`\mu \pm 2 \sigma` does not have to contain 95% of it. A model whose weight
    rounds to 0 has no effect. If the table of means has as many rows as models, the
    function cannot detect swapped rows and columns.

    Integers above :math:`2^{53}` are rounded to double precision, which can hide the
    differences of ``log_evidences``. Subtract the largest value from such integers first.

    The calculation takes :math:`O(m K)` time and memory for :math:`m` points and
    :math:`K` models.

    See :doc:`/theory/probability/bayesian_model_averaging` for the theory and worked
    examples.

    Examples
    --------
    >>> from math import log
    >>> from axilentra.probability import bayesian_model_averaging
    >>> result = bayesian_model_averaging([log(3), 0], means=[0, 4], variances=[1, 3])
    >>> result.weights.round(12).tolist()
    [0.75, 0.25]
    >>> round(result.mean, 12), round(result.variance, 12)
    (1.0, 4.5)
    """
    check_single_variable(log_evidences, "log_evidences")
    check_declared_type(means, "means")
    check_declared_type(variances, "variances")
    dimensions = count_dimensions(means, "means")
    count_dimensions(variances, "variances")
    if prior is not None:
        check_single_variable(prior, "prior")
    run = resolve_backend(
        "probability.bayesian_model_averaging",
        backend,
        dimensions=dimensions,
        parameters=("prior",) if prior is not None else (),
    )
    return cast("BayesianModelAveraging", run(log_evidences, means, variances, prior))
