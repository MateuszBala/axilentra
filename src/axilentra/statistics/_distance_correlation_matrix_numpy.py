"""Distance correlations based on NumPy."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import scale_to_unit, to_observations

# Number of distances computed at once. It limits the memory to a few MiB.
_BLOCK_SIZE = 2**17


def distance_correlation_matrix(values: ArrayLike) -> NDArray[np.float64]:
    """Correlate the distances within each pair of columns.

    Parameters
    ----------
    values : array_like
        Table of real numbers with one observation per row.

    Returns
    -------
    numpy.ndarray
        Symmetric ``float64`` matrix with one row and column per variable.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the input is not a table with values.
    """
    table = to_observations(values)
    finite = np.isfinite(table).all(axis=0)
    scaled, _ = scale_to_unit(np.where(finite, table, 0.0), axis=0)
    variables = scaled.T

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
        return np.abs(variables[:, rows, np.newaxis] - variables[:, np.newaxis, :])

    result = correlate_distances(measure, len(table), table.shape[1])
    result[~finite, :] = np.nan
    result[:, ~finite] = np.nan
    return result


def correlate_distances(
    measure: Callable[[slice], NDArray[np.float64]], count: int, variables: int
) -> NDArray[np.float64]:
    """Compute distance correlations without storing all distances.

    Parameters
    ----------
    measure : callable
        Function that takes a slice of observations and returns the distances
        from them to all observations, with the shape ``(variables, rows,
        count)``. The distances are at most of the order of 1.
    count : int
        Number of observations.
    variables : int
        Number of variables.

    Returns
    -------
    numpy.ndarray
        Symmetric matrix of the distance correlations. All results of a variable
        whose observations are equal are 0.
    """
    rows = max(_BLOCK_SIZE // (variables * count), 1)
    blocks = [slice(start, start + rows) for start in range(0, count, rows)]
    means = np.concatenate([measure(block).mean(axis=2) for block in blocks], axis=1)
    overall = means.mean(axis=1)

    products = np.zeros((variables, variables))
    for block in blocks:
        centered = measure(block)
        centered -= means[:, block, np.newaxis]
        centered -= (means - overall[:, np.newaxis])[:, np.newaxis, :]
        flat = centered.reshape(variables, -1)
        products += flat @ flat.T

    # The roots of the roots keep small products from underflowing.
    norms = np.sqrt(np.sqrt(np.diagonal(products)))
    varies = norms > 0
    norms[~varies] = 1.0
    # Rounding can make a small product negative and a large result exceed 1.
    result: NDArray[np.float64] = np.sqrt(np.maximum(products, 0.0)) / np.multiply.outer(
        norms, norms
    )
    np.minimum(result, 1.0, out=result)
    np.fill_diagonal(result, np.where(varies, 1.0, 0.0))
    return result
