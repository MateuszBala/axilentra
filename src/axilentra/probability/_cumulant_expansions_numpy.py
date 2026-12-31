"""Expansions of a density around the normal density based on NumPy."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
from numpy.polynomial import hermite_e
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, to_real_array

# Largest accepted estimate of the rounding error, relative to the peak of the normal
# density with the same variance.
_LARGEST_ROUNDING_ERROR = 1e-4
# Factor of the estimate. It covers the errors of the powers of the standard deviation
# and of the factorials, which add up. In targeted trials, 1.7 was enough.
_SAFETY_FACTOR = 8.0
# Largest degree whose coefficient is accurate whenever its term matters. For higher
# degrees, the coefficient can underflow although the polynomial makes the term large.
_LARGEST_DEGREE = 280


def edgeworth_expansion(points: ArrayLike, cumulants: ArrayLike) -> NDArray[np.float64]:
    """Evaluate the Edgeworth expansion of a density.

    Parameters
    ----------
    points : array_like
        One-dimensional points.
    cumulants : array_like
        One-dimensional cumulants of the orders 1, 2, and so on.

    Returns
    -------
    numpy.ndarray
        Value of the expansion at each point.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If a number is not finite, there are fewer than two cumulants, the variance is
        not positive, or rounding errors can spoil the result.
    OverflowError
        If a result or an intermediate result exceeds double precision.
    """
    return _expand(points, cumulants, _edgeworth_coefficients)


def gram_charlier_expansion(points: ArrayLike, cumulants: ArrayLike) -> NDArray[np.float64]:
    """Evaluate the Gram-Charlier expansion of type A of a density.

    Parameters
    ----------
    points : array_like
        One-dimensional points.
    cumulants : array_like
        One-dimensional cumulants of the orders 1, 2, and so on.

    Returns
    -------
    numpy.ndarray
        Value of the expansion at each point.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If a number is not finite, there are fewer than two cumulants, the variance is
        not positive, or rounding errors can spoil the result.
    OverflowError
        If a result or an intermediate result exceeds double precision.
    """
    return _expand(points, cumulants, _gram_charlier_coefficients)


def _expand(
    points: ArrayLike,
    cumulants: ArrayLike,
    find_coefficients: Callable[[NDArray[np.float64]], NDArray[np.float64]],
) -> NDArray[np.float64]:
    """Multiply the normal density by a sum of Hermite polynomials.

    Parameters
    ----------
    points : array_like
        One-dimensional points.
    cumulants : array_like
        One-dimensional cumulants of the orders 1, 2, and so on.
    find_coefficients : callable
        Function that computes the coefficients of the polynomials from the normalized
        cumulants, divided by the factorials of their orders.

    Returns
    -------
    numpy.ndarray
        Value of the expansion at each point.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the numbers are unsuitable, or rounding errors can spoil the result.
    OverflowError
        If a result or an intermediate result exceeds double precision.
    """
    targets = np.asarray(to_real_array(points, "points"), dtype=np.float64)
    values = np.asarray(to_real_array(cumulants, "cumulants"), dtype=np.float64)
    check_finite(targets, "points")
    check_finite(values, "cumulants")
    if len(values) < 2:
        raise ValueError("cumulants must contain at least the mean and the variance")
    if values[1] <= 0:
        raise ValueError("the variance, which is the second cumulant, must be positive")
    with np.errstate(all="ignore"):
        deviation, normalized = _normalize(values)
        coefficients = find_coefficients(_divide_by_factorials(normalized))
        if not np.isfinite(coefficients).all():
            raise OverflowError(
                "a normalized cumulant or a coefficient exceeds the range of double precision"
            )
        # The condition is also false for NaN.
        error = _estimate_error(normalized, find_coefficients, len(coefficients))
        if not error <= _LARGEST_ROUNDING_ERROR:
            raise ValueError(
                f"rounding errors can spoil the expansion with {len(values)} cumulants: "
                "give fewer cumulants"
            )
        distances = (targets - values[0]) / deviation
        # Two equal factors of the exponential function reach farther into the tails
        # than one. Where they are 0, the density is 0 in double precision, and the
        # polynomial could overflow.
        factor = np.exp(-np.square(distances) / 4)
        polynomial = hermite_e.hermeval(np.where(factor > 0, distances, 0.0), coefficients)
        # Divide by a small standard deviation before the second factor, so that the
        # tails do not underflow, and by a large one at the end.
        result: NDArray[np.float64] = polynomial * factor * (factor / min(deviation, 1.0))
        result /= max(deviation, 1.0) * math.sqrt(2 * math.pi)
        result += 0.0  # Turn -0.0 into 0.0.
    # The check of the rounding error limits the result, so no input is known that fails here.
    if not np.isfinite(result).all():
        raise OverflowError("a density or an intermediate result exceeds double precision")
    return result


def _normalize(cumulants: NDArray[np.float64]) -> tuple[float, NDArray[np.float64]]:
    """Divide cumulants by powers of the standard deviation.

    Parameters
    ----------
    cumulants : numpy.ndarray
        Finite cumulants of the orders 1, 2, and so on, with a positive variance.

    Returns
    -------
    deviation : float
        Standard deviation.
    normalized : numpy.ndarray
        Normalized cumulants; the index is the order. The first three are 0 instead of 0,
        the ratio of the mean and the standard deviation, and 1.
    """
    orders = np.arange(len(cumulants) + 1)
    # Separate exponents avoid powers that underflow or overflow. An even exponent of
    # the variance has an exact half.
    variance, exponent = math.frexp(cumulants[1])
    if exponent % 2:
        variance, exponent = 2 * variance, exponent - 1
    root, half = math.sqrt(variance), exponent // 2
    mantissas, exponents = np.frexp(np.concatenate(([0.0], cumulants)))
    # `numpy.ldexp` accepts only C integers on Windows.
    normalized = np.ldexp(mantissas / root**orders, (exponents - half * orders).astype(np.intc))
    normalized[:3] = 0
    return math.ldexp(root, half), normalized


def _divide_by_factorials(
    normalized: NDArray[np.float64], unit: float = 1.0
) -> NDArray[np.float64]:
    """Divide the number of each order by the factorial of the order.

    Parameters
    ----------
    normalized : numpy.ndarray
        Numbers; the index is the order.
    unit : float, default 1.0
        Power of 2. The number of order ``n`` is also multiplied by ``unit**n``.

    Returns
    -------
    numpy.ndarray
        Results with the shape of ``normalized``.
    """
    terms = normalized.copy()
    # Divide step by step: the factorials alone would overflow.
    for order in range(1, len(terms)):
        terms[order:] /= order / unit
    return terms


def _edgeworth_coefficients(terms: NDArray[np.float64]) -> NDArray[np.float64]:
    """Compute the coefficients of the Hermite polynomials for the Edgeworth expansion.

    The terms of the series are polynomials whose powers stand for the Hermite
    polynomials. A recursion replaces the sum over partitions in the definition.

    Parameters
    ----------
    terms : numpy.ndarray
        Normalized cumulants divided by the factorials of their orders.

    Returns
    -------
    numpy.ndarray
        Coefficients; the index is the degree.
    """
    count = len(terms) - 2
    series = np.zeros((count, 3 * count - 2))
    series[0, 0] = 1
    for number in range(1, count):
        for step in range(1, number + 1):
            shift = step + 2
            series[number, shift:] += step * terms[shift] * series[number - step, :-shift]
        series[number] /= number
    return series.sum(axis=0)


def _gram_charlier_coefficients(terms: NDArray[np.float64]) -> NDArray[np.float64]:
    """Compute the coefficients of the Hermite polynomials for the Gram-Charlier expansion.

    Parameters
    ----------
    terms : numpy.ndarray
        Normalized cumulants divided by the factorials of their orders.

    Returns
    -------
    numpy.ndarray
        Coefficients; the index is the degree.
    """
    weighted = np.arange(len(terms)) * terms
    coefficients = np.zeros_like(terms)
    coefficients[0] = 1
    for degree in range(3, len(terms)):
        lower = coefficients[degree - 3 :: -1]
        coefficients[degree] = weighted[3 : degree + 1] @ lower / degree
    return coefficients


def _estimate_error(
    normalized: NDArray[np.float64],
    find_coefficients: Callable[[NDArray[np.float64]], NDArray[np.float64]],
    degrees: int,
) -> float:
    r"""Estimate the largest error of the calculation of an expansion at any point.

    The estimate follows from the inequality :math:`|He_j(z)| e^{-z^2/4} \le \sqrt{j!}`
    and the usual growth of rounding errors with the number of steps. The factor of the
    estimate rests on trials, not on a proof.

    Parameters
    ----------
    normalized : numpy.ndarray
        Normalized cumulants from `_normalize`.
    find_coefficients : callable
        Function that computes the coefficients of the expansion.
    degrees : int
        Number of the coefficients.

    Returns
    -------
    float
        Estimate relative to the peak of the normal density. It can be infinite or
        ``NaN``.
    """
    # The factor unit**n of the cumulant of order n multiplies the coefficient of degree
    # j by unit**j. It makes up for the square root of j!, so that no number that matters
    # underflows. A power of 2 causes no rounding.
    unit = 2.0 ** max(round(math.log2(degrees / math.e) / 2), 0)
    magnitudes = find_coefficients(_divide_by_factorials(np.abs(normalized), unit))
    ratios = np.sqrt(np.arange(degrees, dtype=np.float64)) / unit
    ratios[0] = 1
    sizes = magnitudes * np.cumprod(ratios)
    rounding = _SAFETY_FACTOR * (len(normalized) + 1) * 2.0**-53 * sizes.sum()
    return float(rounding + sizes[_LARGEST_DEGREE + 1 :].sum())
