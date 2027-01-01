"""Public interface of the vine copula."""

from __future__ import annotations

from collections.abc import Sequence, Set
from typing import Any, Literal, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_integer, check_table
from axilentra.results import VineCopula


def vine_copula(
    values: ArrayLike,
    points: ArrayLike,
    order: Sequence[int] | NDArray[np.integer[Any]],
    *,
    structure: Literal["chain", "star"] = "chain",
    criterion: Literal["bic", "aic"] = "bic",
    backend: str | None = None,
) -> VineCopula:
    r"""Describe how several variables depend on each other by a copula for each pair.

    The function selects a family of copulas for each pair and estimates its parameters. It
    returns this model and its density at the given points. It is experimental and may change
    between releases. It needs the extra ``pyvinecopulib``.

    Parameters
    ----------
    values : array_like
        Table with one observation per row and one variable per column. It needs at least 10 rows
        and two columns, without ``NaN``. Infinite values are the largest or smallest ones. Only the
        order within each column matters, so any units are suitable. Elements are booleans, integers
        or floating-point numbers of at most 64 bits. All are converted to ``float``, so different
        integers above 2**53 can become equal. Masked arrays, and complex, text and object data are
        not accepted. Leave out a column that repeats another one, such as the same quantity in a
        second unit. The function finds such a column only if most rows have exactly the same order,
        and not after rounding.
    points : array_like
        Table with one point per row and the same columns as ``values``, not in the order of
        ``order``. Each number is a position within a variable, from 0 to 1, like ``rank / (n + 1)``
        for your ``n`` rows, and not a value in its unit. Write a single point as
        ``[[0.1, 0.1]]``. There can be no points.
    order : sequence of int
        Each column number from 0 once. It determines which pairs the model describes directly.
    structure : {"chain", "star"}, default "chain"
        ``"chain"`` connects each column of ``order`` with the next one. ``"star"`` connects the
        first column of ``order`` with all others, then the second one with all that remain, and
        so on. Neither is always better. For two or three columns, both can describe the same
        models.
    criterion : {"bic", "aic"}, default "bic"
        Rule that selects the family of each pair. ``"bic"`` finds fewer relations that do not
        exist. ``"aic"`` misses fewer weak relations.
    backend : str or None, default None
        ``"pyvinecopulib"``, or ``None`` for the same.

    Returns
    -------
    axilentra.results.VineCopula
        The density of the copula at each point, the pairs with their families and parameters,
        and the logarithm of the likelihood.

        A density is ``NaN`` if it cannot be calculated accurately: for a point at the edge, for
        a point that the model makes almost impossible, or for many points if many columns are
        strongly related even after the others are taken into account. ``log_likelihood`` covers
        all rows, including those whose density would be ``NaN``. It is ``NaN`` if the sum is
        unreliable, and then the families and parameters are uncertain too.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If there are fewer than 10 rows or two columns, the numbers of columns differ, ``order``
        does not contain each column once, ``structure`` or ``criterion`` is unknown, or a point is
        ``NaN``, below 0, or above 1. Also if a value is ``NaN``, a column is constant, or two
        columns depend on each other too strongly for an accurate density. Also if at least two
        columns have many equal values, such as ratings from 1 to 5. This means that one value
        fills more than 40% of the rows, or that the rows with a repeated smallest or largest
        value fill more than 30%. The message names these columns.
    OverflowError
        If a Python integer exceeds the range of double precision.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.BackendUnavailableError
        If pyvinecopulib is not installed.
    axilentra.errors.UnsupportedCapabilityError
        If an argument does not have exactly two dimensions.

    See Also
    --------
    empirical_copula : Describe the relation without a model.

    Notes
    -----
    For a chain and the order 0, 1, 2, the density of the copula is

    .. math::

        c(u_0, u_1, u_2) = c_{01}(u_0, u_1) \, c_{12}(u_1, u_2) \,
        c_{02|1}(h(u_0, u_1), h(u_2, u_1)),

    where :math:`h(u, v)` is the probability of a position up to :math:`u` if the position of the
    other variable is :math:`v`. The last factor describes what relates the variables 0 and 2
    beyond the influence of the variable 1. The model assumes that the shape of this relation does
    not depend on :math:`u_1`.

    The density is not a probability. For independent variables, it is 1 everywhere. Larger numbers
    mean that the variables have such positions together more often. To get the density of the data
    in their own units, multiply it by the densities of the single variables.

    The families are the independence, normal (``"gaussian"``), t (``"student"``), Clayton,
    Gumbel, Frank, and Joe copulas. The package pyvinecopulib selects them and estimates their
    parameters. Each call fits the model
    again, so pass all points together. The rows should be independent observations.

    The calculation takes :math:`O(s \, n d^2 + m d^2)` time for :math:`n` rows, :math:`d` columns,
    :math:`m` points, and :math:`s` steps of the optimization.

    See :doc:`/theory/probability/vine_copula` for the theory and worked examples.

    Examples
    --------
    The second column depends on the first one, and the third one on the second.

    >>> import numpy as np
    >>> from axilentra.probability import vine_copula
    >>> rng = np.random.default_rng(1)
    >>> first = rng.normal(size=300)
    >>> second = first + rng.normal(size=300)
    >>> third = second + rng.normal(size=300)
    >>> values = np.column_stack([first, second, third])
    >>> result = vine_copula(values, [[0.1, 0.1, 0.1], [0.1, 0.9, 0.1]], [0, 1, 2])
    >>> [(pair.variables, pair.given, pair.family) for pair in result.pairs]
    [((0, 1), (), 'gaussian'), ((1, 2), (), 'gaussian'), ((0, 2), (1,), 'independence')]

    All three are low together much more often than in independent data, where the density is 1.
    If the second one is high, the others are hardly ever low:

    >>> result.density.round(1).tolist()
    [9.4, 0.0]
    """
    check_table(values, "values", "give a table with one variable per column")
    check_table(points, "points", "write a single point as [[0.5, 0.5]]")
    message = "order must be a list of whole column numbers, such as [0, 1, 2], and not of names"
    if isinstance(order, Set):  # A set does not keep the order.
        raise TypeError(message)
    try:
        columns = [check_integer(column, "order", minimum=0) for column in order]
    except TypeError as error:
        raise TypeError(message) from error
    for name, choice in (("structure", structure), ("criterion", criterion)):
        if not isinstance(choice, str):
            raise TypeError(f"{name} must be a string")
    if structure not in ("chain", "star"):
        raise ValueError(f"structure must be 'chain' or 'star', not {structure!r}")
    if criterion not in ("bic", "aic"):
        raise ValueError(f"criterion must be 'bic' or 'aic', not {criterion!r}")
    run = resolve_backend(
        "probability.vine_copula", backend, dimensions=2, parameters=("structure", "criterion")
    )
    return cast(VineCopula, run(values, points, columns, structure, criterion))
