"""Public interface of the polynomials for the polynomial chaos expansion."""

from __future__ import annotations

from typing import Literal, SupportsIndex, cast

from numpy.typing import ArrayLike

from axilentra._dispatch import resolve_backend
from axilentra.array_tools import check_declared_type, check_integer, count_dimensions
from axilentra.results import PolynomialChaosBasis


def polynomial_chaos_basis(
    points: ArrayLike,
    degree: SupportsIndex,
    *,
    polynomials: Literal["hermite", "legendre"] = "hermite",
    backend: str | None = None,
) -> PolynomialChaosBasis:
    r"""Compute the polynomials of a polynomial chaos expansion.

    This function is experimental and may change between releases.

    Parameters
    ----------
    points : array_like
        Points at which the polynomials are computed: a one-dimensional sequence for one
        variable, or a table with one point per row and one variable per column. There can
        be no points. Elements are finite booleans, integers or floating-point numbers of
        at most 64 bits; Python integers of any size are converted to ``float``. Masked
        arrays, and complex, text and object data are not accepted.
    degree : int
        Largest total degree, at least 0. The total degree is the sum of the degrees in
        all variables.
    polynomials : {"hermite", "legendre"}, default "hermite"
        ``"hermite"`` for variables with the standard normal distribution, or
        ``"legendre"`` for variables with the uniform distribution from -1 to 1. The
        choice applies to all variables.
    backend : str or None, default None
        ``"numpy"``, or ``None`` for the same. It is part of every installation.

    Returns
    -------
    axilentra.results.PolynomialChaosBasis
        Value of each polynomial at each point, and the degrees of each polynomial.

    Raises
    ------
    TypeError
        If an argument has an unsupported type.
    ValueError
        If a number is ``NaN`` or infinite, there are no variables, ``degree`` is
        negative, ``polynomials`` is unknown, or a point is outside -1 to 1 for
        ``"legendre"``.
    OverflowError
        If a Python integer, a value of a polynomial, or an intermediate result exceeds
        the range of double precision.
    MemoryError
        If the results need more memory than is available.
    axilentra.errors.UnknownBackendError
        If the backend does not exist.
    axilentra.errors.UnsupportedCapabilityError
        If the points have more than two dimensions.

    Notes
    -----
    For :math:`M` independent variables, each polynomial is a product

    .. math::

        \Psi_\alpha(x) = \prod_{j=1}^{M} \psi_{\alpha_j}(x_j), \qquad
        \alpha_1 + \dots + \alpha_M \le \text{degree} .

    Here, :math:`\psi_k(x) = He_k(x) / \sqrt{k!}` for ``"hermite"``, and
    :math:`\psi_k(x) = \sqrt{2k + 1} \, P_k(x)` for ``"legendre"``. With the assumed
    distribution, the mean square of each polynomial is 1, and the mean product of two
    different polynomials is 0.

    There are :math:`P = \binom{M + \text{degree}}{\text{degree}}` polynomials, ordered by
    their total degree. Within one total degree, higher degrees of the first variable come
    first. For two variables and the degree 2, the degrees are (0, 0), (1, 0), (0, 1),
    (2, 0), (1, 1), and (0, 2).

    This function does not fit a model. For the values :math:`y` of a model at the points,
    get the coefficients :math:`c`, for example, from
    ``numpy.linalg.lstsq(basis.values, y)``. Then, the mean of the model is approximately
    :math:`c_0`, and its variance is the sum of the other squared coefficients.

    The calculation takes :math:`O(n M P)` time and :math:`O((n + M) P)` memory for
    :math:`n` points. The number of polynomials grows quickly: 20 variables with the degree
    4 have 10,626.

    See :doc:`/theory/probability/polynomial_chaos_basis` for the theory and worked
    examples.

    Examples
    --------
    >>> from axilentra.probability import polynomial_chaos_basis
    >>> basis = polynomial_chaos_basis([[2, 3]], 2)
    >>> basis.values.round(4).tolist()
    [[1.0, 2.0, 3.0, 2.1213, 6.0, 5.6569]]
    >>> basis.degrees.tolist()
    [[0, 0], [1, 0], [0, 1], [2, 0], [1, 1], [0, 2]]
    """
    check_declared_type(points, "points")
    dimensions = count_dimensions(points, "points")
    degree = check_integer(degree, "degree", minimum=0)
    if not isinstance(polynomials, str):
        raise TypeError("polynomials must be a string")
    if polynomials not in ("hermite", "legendre"):
        raise ValueError(f"polynomials must be 'hermite' or 'legendre', not {polynomials!r}")
    run = resolve_backend(
        "probability.polynomial_chaos_basis",
        backend,
        dimensions=dimensions,
        parameters=("polynomials",) if polynomials != "hermite" else (),
    )
    return cast("PolynomialChaosBasis", run(points, degree, polynomials))
