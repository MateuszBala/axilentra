"""Distance correlation of two data sets based on NumPy."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import pairwise_distances, scale_to_unit, to_sample
from axilentra.statistics._distance_correlation_matrix_numpy import correlate_distances


def distance_correlation(x: ArrayLike, y: ArrayLike) -> float:
    """Correlate the distances within two data sets.

    Parameters
    ----------
    x, y : array_like
        Samples with one dimension, or tables with one observation per row. Row
        ``i`` of both belongs to the same observation.

    Returns
    -------
    float
        Distance correlation; ``NaN`` if a value is not finite.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the data sets are empty or have different numbers of observations.
    """
    samples = [to_sample(x, "x"), to_sample(y, "y")]
    count = len(samples[0])
    if len(samples[1]) != count:
        raise ValueError(
            f"both data sets must have the same number of observations, "
            f"not {count} and {len(samples[1])}"
        )
    if not all(np.isfinite(sample).all() for sample in samples):
        return math.nan
    scaled = [scale_to_unit(sample)[0] for sample in samples]

    def measure(rows: slice) -> NDArray[np.float64]:
        """Compute the distances from some observations to all of them.

        Parameters
        ----------
        rows : slice
            Observations to start from.

        Returns
        -------
        numpy.ndarray
            Distances with the shape ``(variables, rows, observations)``.
        """
        return np.stack([pairwise_distances(sample[rows], sample) for sample in scaled])

    return float(correlate_distances(measure, count, len(scaled))[0, 1])
