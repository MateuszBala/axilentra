"""Independent component analysis based on the Picard package."""

from __future__ import annotations

import warnings

import numpy as np
import picard
from numpy.typing import ArrayLike, NDArray

from axilentra.results import IndependentComponentAnalysis
from axilentra.statistics._independent_component_analysis_numpy import (
    measure_differences,
    separate_sources,
)

_STEPS = 1000
# Largest element of the gradient. Rounding prevents much smaller values.
_TOLERANCE = 1e-7


def independent_component_analysis(values: ArrayLike, seed: int) -> IndependentComponentAnalysis:
    """Find the sources with the Picard-O algorithm.

    Parameters
    ----------
    values : array_like
        Table with one observation per row.
    seed : int
        Seed of the random starts.

    Returns
    -------
    IndependentComponentAnalysis
        Solution with the largest likelihood found.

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
    return separate_sources(values, seed, _climb, power=1)


def _climb(
    white: NDArray[np.float64], rotation: NDArray[np.float64]
) -> tuple[NDArray[np.float64], NDArray[np.float64]] | None:
    """Run Picard-O from one start.

    Parameters
    ----------
    white : numpy.ndarray
        Table with uncorrelated columns of variance 1.
    rotation : numpy.ndarray
        Orthogonal matrix to start from.

    Returns
    -------
    tuple of numpy.ndarray or None
        Orthogonal matrix and the differences from the normal contrast, or
        ``None`` if the run did not converge.
    """
    with warnings.catch_warnings(), np.errstate(all="ignore"):
        # The only sign of a run without convergence is a warning.
        warnings.filterwarnings("error", message="Picard did not converge")
        try:
            _, found, sources = picard.picard(
                white.T,
                ortho=True,
                extended=True,
                whiten=False,
                centering=False,
                w_init=rotation,
                max_iter=_STEPS,
                tol=_TOLERANCE,
            )
        except UserWarning:
            return None
    # Remove the rounding errors that add up over the steps.
    left, _, right = np.linalg.svd(found)
    return left @ right, measure_differences(sources.T)
