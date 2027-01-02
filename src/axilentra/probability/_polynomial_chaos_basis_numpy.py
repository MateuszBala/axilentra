"""Polynomials for the polynomial chaos expansion based on NumPy."""

from __future__ import annotations

import math
import sys

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, to_real_array
from axilentra.results import PolynomialChaosBasis

# Number of elements that are calculated at once, so that the other arrays stay small.
_BLOCK_SIZE = 2**18


def _allocate(
    points: int, variables: int, degree: int
) -> tuple[NDArray[np.float64], NDArray[np.int64]]:
    """Reserve the memory for both results before any calculation.

    Parameters
    ----------
    points : int
        Number of points.
    variables : int
        Number of variables.
    degree : int
        Largest total degree.

    Returns
    -------
    values : numpy.ndarray
        Array with one row per point and one column per polynomial.
    degrees : numpy.ndarray
        Array with one row per polynomial and one column per variable.

    Raises
    ------
    MemoryError
        If there is not enough memory.
    """
    columns = math.comb(variables + degree, degree)
    needed = 8 * columns * (points + variables)
    if needed > sys.maxsize:
        # NumPy would raise a misleading exception. The message has no numbers, because
        # they can be too large to print.
        raise MemoryError(
            "the basis has more elements than an array can hold: reduce the degree or the "
            "number of variables"
        )
    try:
        return np.empty((points, columns)), np.empty((columns, variables), dtype=np.int64)
    except MemoryError as error:
        raise MemoryError(
            f"the basis has {columns} columns and needs {needed / 1e9:.3g} GB: reduce the "
            "degree, the number of variables, or the number of points"
        ) from error


def _fill_degrees(degrees: NDArray[np.int64], degree: int) -> None:
    """Write the degrees of all polynomials in the documented order.

    Parameters
    ----------
    degrees : numpy.ndarray
        Array to fill, with one row per polynomial and one column per variable.
    degree : int
        Largest total degree.
    """
    degrees[...] = 0
    variables = degrees.shape[1]
    start, stop = 0, 1
    # Last variable with a positive degree, for each polynomial of the previous degree.
    last = np.zeros(1, dtype=np.intp)
    for _ in range(degree):
        # Each polynomial gives new ones: raise the degree of its last variable, or of
        # any later one. In this way, none appears twice.
        counts = variables - last
        ends = np.cumsum(counts)
        raised = np.repeat(last - ends + counts, counts) + np.arange(ends[-1])
        origins = np.repeat(np.arange(stop - start), counts)
        new = degrees[stop : stop + len(raised)]
        # The mode "raise" would need a copy of all new rows.
        np.take(degrees[start:stop], origins, axis=0, out=new, mode="clip")
        new[np.arange(len(raised)), raised] += 1
        start, stop, last = stop, stop + len(raised), raised


def _evaluate(values: NDArray[np.float64], degree: int, polynomials: str) -> NDArray[np.float64]:
    """Compute the normalized polynomials of one variable.

    Parameters
    ----------
    values : numpy.ndarray
        One-dimensional array of points.
    degree : int
        Largest degree.
    polynomials : str
        ``"hermite"`` or ``"legendre"``.

    Returns
    -------
    numpy.ndarray
        Array with one row per point and one column per degree.
    """
    if polynomials == "legendre":
        table = np.polynomial.legendre.legvander(values, degree)
        return np.asarray(table * np.sqrt(2 * np.arange(degree + 1) + 1), dtype=np.float64)
    result = np.ones((len(values), degree + 1))
    if degree > 0:
        result[:, 1] = values
    # The recursion for normalized polynomials: without it, factorials would overflow.
    for number in range(2, degree + 1):
        result[:, number] = (
            values * result[:, number - 1] - math.sqrt(number - 1) * result[:, number - 2]
        ) / math.sqrt(number)
    return result


def polynomial_chaos_basis(
    points: ArrayLike, degree: int, polynomials: str
) -> PolynomialChaosBasis:
    """Compute products of normalized polynomials at points.

    Parameters
    ----------
    points : array_like
        Points of one variable, or a table with one point per row.
    degree : int
        Largest total degree, at least 0.
    polynomials : str
        ``"hermite"`` or ``"legendre"``.

    Returns
    -------
    axilentra.results.PolynomialChaosBasis
        Values and degrees of the polynomials.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If there are no variables, or a point is unsuitable.
    OverflowError
        If a value exceeds double precision.
    MemoryError
        If there is not enough memory.
    """
    table = np.asarray(to_real_array(points, "points"), dtype=np.float64)
    if table.ndim == 1:
        table = table[:, np.newaxis]
    variables = table.shape[1]
    if variables == 0:
        raise ValueError("points must have at least one variable")
    check_finite(table, "points")
    if polynomials == "legendre" and (np.abs(table) > 1).any():
        raise ValueError(
            'points must be between -1 and 1 for polynomials="legendre": convert a variable '
            "between a and b to 2 * ((x - a) / (b - a)) - 1"
        )
    values, degrees = _allocate(len(table), variables, degree)
    _fill_degrees(degrees, degree)
    values[...] = 1
    rows = max(1, _BLOCK_SIZE // len(degrees))
    with np.errstate(all="ignore"):
        for number in range(variables):
            for start in range(0, len(table), rows):
                block = slice(start, start + rows)
                factors = _evaluate(table[block, number], degree, polynomials)
                values[block] *= factors[:, degrees[:, number]]
    if not np.isfinite(values).all():
        raise OverflowError(
            "a value of a polynomial or an intermediate result exceeds double precision"
        )
    return PolynomialChaosBasis(values, degrees)
