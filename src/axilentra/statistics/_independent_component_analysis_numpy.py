"""Independent component analysis based on NumPy."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import (
    check_finite,
    check_overflow,
    scale_deviations,
    sum_real_array,
    to_observations,
)
from axilentra.errors import ConvergenceError
from axilentra.results import IndependentComponentAnalysis
from axilentra.statistics._singular_value_decomposition_numpy import (
    find_signs,
    singular_value_decomposition,
)

# There can be several local maxima, so the best of several runs is used.
_STARTS = 10
_STEPS = 1000
# Angles in radians.
_LARGEST_ANGLE = 0.5
_SMALLEST_ANGLE = 1e-12
# For smaller angles, rounding hides the change of the sum.
_SMALL_ANGLE = 1e-6
# Smaller second derivatives are rounding errors.
_FLAT = 1e-12
# Smallest singular value, relative to the largest one, of independent variables.
_SMALLEST_SINGULAR_VALUE = 1e-10
# Weights of the asymmetry and of the shape in the approximation of the negentropy,
# from equation 9 of Hyvarinen (1998), https://proceedings.neurips.cc/paper/1997.
_ASYMMETRY_WEIGHT = 36 / (8 * math.sqrt(3) - 9)
_SHAPE_WEIGHT = 24 / (16 * math.sqrt(3) - 27)
# Mean of exp(-x^2 / 2) for a normal variable with mean 0 and variance 1.
_NORMAL_SHAPE = 1 / math.sqrt(2)


type _Climbed = tuple[NDArray[np.float64], NDArray[np.float64]] | None
type _Climb = Callable[[NDArray[np.float64], NDArray[np.float64]], _Climbed]


def independent_component_analysis(values: ArrayLike, seed: int) -> IndependentComponentAnalysis:
    """Find the sources with the largest sum of contrasts.

    Parameters
    ----------
    values : array_like
        Table with one observation per row.
    seed : int
        Seed of the random starts.

    Returns
    -------
    IndependentComponentAnalysis
        Solution whose sources differ most from normal data.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the table is empty, a value is not finite, or the variables are
        constant or linearly dependent.
    OverflowError
        If a result exceeds the range of double precision.
    ConvergenceError
        If no start reached a maximum.
    """
    return separate_sources(values, seed, _climb)


def separate_sources(values: ArrayLike, seed: int, climb: _Climb) -> IndependentComponentAnalysis:
    """Whiten the data and use the best rotation from several random starts.

    Parameters
    ----------
    values : array_like
        Table with one observation per row.
    seed : int
        Seed of the random starts.
    climb : callable
        Search that takes the whitened data and an orthogonal matrix. It returns
        a better matrix and the contrast of each source, or ``None`` if it does
        not converge. The best rotation has the largest sum of contrasts.

    Returns
    -------
    IndependentComponentAnalysis
        Solution for the best rotation.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the table is empty, a value is not finite, or the variables are
        constant or linearly dependent.
    OverflowError
        If a result exceeds the range of double precision.
    ConvergenceError
        If no start reached a maximum.
    """
    table = to_observations(values)
    check_finite(table)
    count, variables = table.shape
    dependent = ValueError(
        "the variables must not be constant or depend linearly on one another, and there "
        "must be more observations than variables; reduce the variables with "
        "principal_component_analysis first"
    )
    if count <= variables:
        raise dependent
    # Equal variances make the check of the rank independent of the units.
    deviations, scale = scale_deviations(table, axis=0)
    spread = np.sqrt(np.square(deviations).mean(axis=0))
    if not spread.all():
        raise dependent
    parts = singular_value_decomposition(deviations / spread)
    singular_values = parts.singular_values
    if singular_values[-1] < _SMALLEST_SINGULAR_VALUE * singular_values[0]:
        raise dependent
    # The columns are uncorrelated and have variance 1. Only a rotation is unknown.
    white = parts.left_vectors * math.sqrt(count)
    rotation = _find_rotation(white, np.random.default_rng(seed), climb)

    lengths = singular_values / math.sqrt(count)
    mixing = parts.right_vectors * lengths @ rotation.T
    signs = find_signs(mixing)
    mixing, rotation = mixing * signs, rotation * signs[:, np.newaxis]
    unit = (scale * spread)[0]
    with np.errstate(all="ignore"):
        mixing = mixing * unit[:, np.newaxis]
        unmixing = rotation / lengths @ parts.right_vectors.T / unit
        mean = sum_real_array(table, axis=0) / count
    for result in (mixing, unmixing):
        check_overflow(result, table)
    return IndependentComponentAnalysis(
        mean=mean, mixing=mixing, unmixing=unmixing, sources=white @ rotation.T
    )


def _find_rotation(
    white: NDArray[np.float64], generator: np.random.Generator, climb: _Climb
) -> NDArray[np.float64]:
    """Return the best rotation, sorted by the contrast of the sources.

    Parameters
    ----------
    white : numpy.ndarray
        Table with uncorrelated columns of variance 1.
    generator : numpy.random.Generator
        Source of random numbers.
    climb : callable
        Search from one start, as in `separate_sources`.

    Returns
    -------
    numpy.ndarray
        Orthogonal matrix with one source per row.

    Raises
    ------
    ConvergenceError
        If no start reached a maximum.
    """
    variables = white.shape[1]
    best: NDArray[np.float64] | None = None
    largest = -math.inf
    for _ in range(_STARTS if variables > 1 else 1):
        start, _ = np.linalg.qr(generator.normal(size=(variables, variables)))
        climbed = climb(white, start)
        if climbed is None:
            continue
        rotation, contrasts = climbed
        total = float(contrasts.sum())
        if total > largest:
            best, largest = rotation[np.argsort(-contrasts, kind="stable")], total
    if best is None:
        raise ConvergenceError(
            "no maximum was found; there may be too few observations for the number of "
            "variables, or several normal sources, such as noise; pass only the largest "
            "scores of principal_component_analysis, or try another backend"
        )
    return best


def _climb(
    white: NDArray[np.float64], rotation: NDArray[np.float64]
) -> tuple[NDArray[np.float64], NDArray[np.float64]] | None:
    """Increase the sum of the contrasts until it has a maximum.

    Each step turns all pairs of sources by the angles that a Newton step for
    each pair gives. A step that does not increase the sum is halved.

    Parameters
    ----------
    white : numpy.ndarray
        Table with uncorrelated columns of variance 1.
    rotation : numpy.ndarray
        Orthogonal matrix to start from.

    Returns
    -------
    tuple of numpy.ndarray or None
        Orthogonal matrix and the contrast of each source, or ``None`` if the
        number of steps is not enough.
    """
    sources = white @ rotation.T
    squares = np.square(sources)
    bells = np.exp(-squares / 2)
    asymmetries, shapes = _measure(sources, bells)
    contrasts = _combine(asymmetries, shapes)
    total = contrasts.sum()
    previous = math.inf
    for _ in range(_STEPS):
        # Derivatives of the sum for the angle between each pair of sources.
        gradient = np.zeros((len(rotation), len(rotation)))
        curvature = np.zeros_like(gradient)
        for weight, means, slopes, bends in (
            (_ASYMMETRY_WEIGHT, asymmetries, 1 - squares, (squares - 3) * sources),
            (_SHAPE_WEIGHT, shapes, -sources, squares - 1),
        ):
            products = (slopes * bells).T @ sources / len(white)
            factors = 2 * weight * means[:, np.newaxis]
            gradient += factors * products
            curvature += factors * (
                (bends * bells).T @ squares / len(white) - np.diag(products)[:, np.newaxis]
            )
            curvature += 2 * weight * np.square(products)
        gradient = gradient - gradient.T
        curvature = np.abs(curvature + curvature.T)
        # The magnitude of the curvature gives a step upwards also near a minimum.
        angles = np.divide(
            gradient, curvature, out=np.zeros_like(gradient), where=curvature > _FLAT
        )
        angles = np.clip(angles, -_LARGEST_ANGLE, _LARGEST_ANGLE)
        largest = np.abs(angles).max()
        # Close to the maximum, the angles must shrink instead.
        if largest <= _SMALLEST_ANGLE or previous / 2 < largest <= _SMALL_ANGLE:
            return rotation, contrasts
        while True:
            left, _, right = np.linalg.svd(np.eye(len(angles)) + angles)
            turn = left @ right
            candidate = sources @ turn.T
            squares = np.square(candidate)
            bells = np.exp(-squares / 2)
            asymmetries, shapes = _measure(candidate, bells)
            contrasts = _combine(asymmetries, shapes)
            if contrasts.sum() > total or largest <= _SMALL_ANGLE:
                break
            angles, largest = angles / 2, largest / 2
        previous = largest
        rotation = turn @ rotation
        sources, total = candidate, contrasts.sum()
    return None


def _measure(
    sources: NDArray[np.float64], bells: NDArray[np.float64]
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Compare two means of each source with those of a normal variable.

    Parameters
    ----------
    sources : numpy.ndarray
        Table with one source per column.
    bells : numpy.ndarray
        Values of ``exp(-sources**2 / 2)``.

    Returns
    -------
    tuple of numpy.ndarray
        Differences of the asymmetry and of the shape, one per source.
    """
    return (sources * bells).mean(axis=0), bells.mean(axis=0) - _NORMAL_SHAPE


def _combine(asymmetries: NDArray[np.float64], shapes: NDArray[np.float64]) -> NDArray[np.float64]:
    """Combine both differences into the contrast.

    Parameters
    ----------
    asymmetries : numpy.ndarray
        Differences of the asymmetry.
    shapes : numpy.ndarray
        Differences of the shape.

    Returns
    -------
    numpy.ndarray
        One contrast per source.
    """
    result: NDArray[np.float64] = _ASYMMETRY_WEIGHT * np.square(
        asymmetries
    ) + _SHAPE_WEIGHT * np.square(shapes)
    return result
