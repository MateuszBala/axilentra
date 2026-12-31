"""Bandwidth of a local polynomial regression based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, fit_local_polynomials, scale_to_unit, to_sample
from axilentra.results import LocalPolynomialBandwidth

# Number of values in the tables of one block. It limits the memory to about 100 MB.
_BLOCK_SIZE = 2**21
# Differences of the errors below this share of the largest deviation are rounding errors.
_EQUAL_ERRORS = 2.0**-36


def local_polynomial_bandwidth(
    x: ArrayLike, y: ArrayLike, bandwidths: NDArray[np.float64], degree: int
) -> LocalPolynomialBandwidth:
    """Predict every observation from its neighbors for each bandwidth.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of the same length.
    bandwidths : numpy.ndarray
        Candidates in double precision, with one dimension.
    degree : int
        Degree of the polynomials, at least 0.

    Returns
    -------
    axilentra.results.LocalPolynomialBandwidth
        Selected bandwidth and the prediction error of each candidate.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the shapes or values are not suitable, or no candidate can predict every
        observation.
    OverflowError
        If a Python integer or a prediction error exceeds the range of double precision.
    """
    if not len(bandwidths):
        raise ValueError("bandwidths must contain at least one number")
    check_finite(bandwidths, "bandwidths")
    if (bandwidths <= 0).any():
        raise ValueError("bandwidths must be positive")
    places, response = to_sample(x, "x")[:, 0], to_sample(y, "y")[:, 0]
    if len(places) != len(response):
        raise ValueError("x and y must have the same number of observations")
    check_finite(places, "x")
    check_finite(response, "y")

    order = np.argsort(places, kind="stable")
    places = places[order]
    scaled, x_exponent = scale_to_unit(places)
    target, first = scale_to_unit(response[order])
    # Rounding, overflow and underflow in unused elements are harmless here.
    with np.errstate(all="ignore"):
        # Without the second scaling, a large constant in y would hide the differences.
        target, second = scale_to_unit(target - np.median(target))
        # A bandwidth of 0 would exclude neighbors with equal x.
        widths = np.maximum(np.ldexp(bandwidths, -x_exponent), 5e-324)
        residuals = [_predict(scaled, target, width, degree) for width in widths.tolist()]
        errors = np.array([np.sqrt(np.mean(rest * rest)) for rest in residuals])
        errors[np.isnan(errors)] = np.inf
        result = np.ldexp(errors, first + second)
    possible = np.isfinite(errors)
    if not possible.any():
        widest = int(np.argmax(bandwidths))
        place = places[np.flatnonzero(np.isnan(residuals[widest]))[0]]
        raise ValueError(
            f"no bandwidth has enough neighbors for every observation: with {bandwidths[widest]}, "
            f"the other observations near x = {place} do not determine a polynomial of degree "
            f"{degree}; add larger bandwidths or lower the degree, or remove isolated "
            "observations on purpose"
        )
    if np.isinf(result[possible]).any():
        raise OverflowError("a prediction error exceeds the range of double precision")
    best = errors <= errors.min() + _EQUAL_ERRORS * np.abs(target).max()
    return LocalPolynomialBandwidth(
        bandwidth=float(bandwidths[best].max()), prediction_errors=result
    )


def _predict(
    places: NDArray[np.float64], target: NDArray[np.float64], width: float, degree: int
) -> NDArray[np.float64]:
    """Subtract from each observation the value predicted by its neighbors.

    Parameters
    ----------
    places : numpy.ndarray
        Values of x in increasing order.
    target : numpy.ndarray
        Response of each observation.
    width : float
        Positive bandwidth in the units of ``places``.
    degree : int
        Degree of the polynomials.

    Returns
    -------
    numpy.ndarray
        One difference per observation; ``NaN`` where the neighbors do not determine the
        polynomial. If some windows clearly have too few observations, only these are
        ``NaN``, and the other differences are not calculated.
    """
    first = np.searchsorted(places, places - width, side="left")
    stop = np.searchsorted(places, places + width, side="right")
    scarce = stop - first < degree + 2
    if scarce.any():
        return np.where(scarce, np.nan, 0.0)
    # A neighbor at the distance of the bandwidth has the weight 0. This margin covers the
    # rounding errors of x and of the distance, so that they do not decide.
    margin = min(2.0**-40 + 2.0**-50 * float(np.abs(places).max()) / width, 0.5)
    residuals = np.empty(len(places))
    rows = max(_BLOCK_SIZE // (int((stop - first).max()) * (degree + 2)), 1)
    for start in range(0, len(places), rows):
        block = np.arange(start, min(start + rows, len(places)))
        index = first[block, np.newaxis] + np.arange((stop - first)[block].max())
        used = (index < stop[block, np.newaxis]) & (index != block[:, np.newaxis])
        index = np.minimum(index, len(places) - 1)
        offsets = places[index] - places[block, np.newaxis]
        relative = np.abs(offsets) / width
        weights = np.where(used & (relative < 1 - margin), (1 - relative) * (1 + relative), 0.0)
        predicted, _ = fit_local_polynomials(offsets, weights, target[index], degree)
        residuals[block] = target[block] - predicted
    return residuals
