"""Public interface of the hierarchical normal model."""

from __future__ import annotations

from typing import Any, SupportsIndex, cast

import numpy as np
from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import (
    check_finite,
    check_integer,
    check_number,
    check_single_variable,
    to_real_array,
)
from axilentra.results import HierarchicalNormalModel

# The squares of standard errors with a larger ratio exceed the range of double precision.
_LARGEST_RATIO = 1e100


def hierarchical_normal_model(
    estimates: ArrayLike,
    standard_errors: ArrayLike,
    draws: SupportsIndex,
    *,
    spread_scale: float | np.floating[Any] | None = None,
    seed: SupportsIndex = 0,
    backend: str | None = None,
) -> HierarchicalNormalModel:
    r"""Combine estimates of similar groups with a hierarchical normal model.

    The groups can be schools, laboratories, or studies of the same treatment. The model assumes
    that their true effects are similar but not equal. It estimates the common mean and the spread
    between groups, and improves the estimate of each group with the help of the others. It is
    experimental and may change between releases. It needs the extra ``pymc``.

    Parameters
    ----------
    estimates : array_like
        Estimate for each group, with one dimension and at least two groups. Elements are booleans,
        integers or floating-point numbers of at most 64 bits; Python integers of any size are
        converted to ``float``. Masked arrays, and complex, text and object data are not accepted.
    standard_errors : array_like
        Positive standard error of each estimate, in the same order and units. For a mean of ``n``
        values, it is their standard deviation divided by ``sqrt(n)``, and not the standard
        deviation itself. If both arguments are exchanged and all numbers are positive, the function
        cannot notice it.
    draws : int
        Number of rows of the result, at least 1. Use some thousands for intervals. The function
        always calculates at least 8000 draws, and checks all of them.
    spread_scale : float or None, default None
        Expected difference between groups, in the units of ``estimates``. ``None`` calculates it
        from the data. It matters most for two or three groups. If you know from other sources how
        much such groups differ, give a slightly larger number. A much too small number makes the
        groups almost equal and the intervals too short, often without a warning. To notice this,
        compare ``spread_scale`` of the result with the differences between the estimates.
    seed : int, default 0
        Non-negative seed of the random numbers. On the same computer, with the same versions of
        the packages, the same seed gives the same draws.
    backend : str or None, default None
        ``"pymc"``, or ``None`` for the same.

    Returns
    -------
    axilentra.results.HierarchicalNormalModel
        Draws of the mean, the spread, and the effect of each group, and the ``spread_scale`` that
        was used.

    Warns
    -----
    axilentra.errors.ConvergenceWarning
        If the draws may be inaccurate. This includes a small missing part of the distribution of
        the spread, usually from about 1%. After this warning, the ends of an interval of 95% can be
        completely wrong.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If there are fewer than two groups, the lengths differ, or a number is ``NaN``, infinite, or
        outside its limits. Also if the largest standard error is more than 1e100 times the
        smallest one, or if ``spread_scale`` is this far from the data.
    OverflowError
        If a number exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the draws are not usable, for example because more than about 10% of the distribution of
        the spread is missing. A frequent reason is a ``spread_scale`` in other units, which is
        thousands of times too small. The attribute ``result`` of the error contains the draws.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If PyMC is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If an array does not have exactly one dimension.

    See Also
    --------
    no_u_turn_sampling : Draw from a model that you write yourself.

    Notes
    -----
    The estimate :math:`y_j` of the group :math:`j` has the standard error :math:`s_j`. The model is

    .. math::

        y_j \sim N(\theta_j, s_j^2), \qquad \theta_j \sim N(\mu, \tau^2), \qquad
        \tau \sim \text{half-Cauchy}(A),

    with the effect :math:`\theta_j`, the mean :math:`\mu`, the spread :math:`\tau`, and
    ``spread_scale`` :math:`A`. Before the data are known, all values of :math:`\mu` are equally
    plausible. For a known mean and spread, the expected effect lies between the estimate and the
    mean:

    .. math::

        (1 - B_j) y_j + B_j \mu, \qquad B_j = \frac{s_j^2}{s_j^2 + \tau^2} .

    An inaccurate estimate moves most. PyMC draws the mean and the spread, and the function
    calculates the effects from them.

    With two groups, or with three of which one is at least about 10 times less precise, an interval
    of 95% can contain the true value in only about 85% of cases. With two groups, the standard
    deviations of ``mean`` and ``spread`` do not exist: use medians and intervals. If only one group
    is precise, the data do not determine the mean and the spread; then give ``spread_scale``.

    The model assumes normal effects. A group that is really different is moved too much.

    During the calculation, the function switches off the PyTensor setting ``numba__fastmath``, and
    then restores its previous value. The whole program shares the settings of PyTensor, so calls
    in several threads run one after the other. If another thread uses PyMC directly at the same
    time, its results can differ slightly, and PyTensor can stay slow until the program ends. Use
    separate processes in this case, and start them before the calculations. A process that is
    copied during a calculation keeps the temporary settings.

    The calculation takes :math:`O(S J + n J)` time and :math:`O(S + n J)` memory for :math:`J`
    groups, :math:`n` draws, and :math:`S` steps of the sampler.

    See :doc:`/theory/probability/hierarchical_normal_model` for the theory and worked examples.

    Examples
    --------
    Eight schools measured how much a course improves the result of a test. In school A, the
    estimate is 28 points with a standard error of 15. The other schools suggest that this is mostly
    luck:

    >>> import numpy as np
    >>> from axilentra.probability import hierarchical_normal_model
    >>> estimates = [28, 8, -3, 7, -1, 1, 18, 12]
    >>> standard_errors = [15, 10, 16, 11, 9, 11, 10, 18]
    >>> result = hierarchical_normal_model(estimates, standard_errors, 4000)
    >>> result.effects.shape
    (4000, 8)
    >>> bool(9 < result.effects[:, 0].mean() < 11.5)
    True
    """
    count = check_integer(draws, "draws", minimum=1)
    start = check_integer(seed, "seed", minimum=0)
    if spread_scale is not None:
        spread_scale = check_number(spread_scale, "spread_scale", above=0)
    for name, numbers in (("estimates", estimates), ("standard_errors", standard_errors)):
        check_single_variable(numbers, name, "give one number for each group")
    y = np.asarray(to_real_array(estimates, "estimates"), dtype=np.float64)
    s = np.asarray(to_real_array(standard_errors, "standard_errors"), dtype=np.float64)
    if len(y) != len(s):
        raise ValueError(f"estimates has {len(y)} elements, but standard_errors has {len(s)}")
    if len(y) < 2:
        raise ValueError("estimates must have at least two groups")
    check_finite(y, "estimates")
    check_finite(s, "standard_errors")
    if s.min() <= 0:
        raise ValueError("standard_errors must be positive")
    if s.max() / _LARGEST_RATIO > s.min():
        raise ValueError("the largest of standard_errors is more than 1e100 times the smallest")
    run = resolve_backend(
        "probability.hierarchical_normal_model",
        backend,
        dimensions=1,
        parameters=("spread_scale", "seed"),
    )
    return cast(HierarchicalNormalModel, run(y, s, count, spread_scale, start))
