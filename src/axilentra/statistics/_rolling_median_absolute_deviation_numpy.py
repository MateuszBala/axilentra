"""Rolling median absolute deviation based on NumPy."""

from __future__ import annotations

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import to_real_array
from axilentra.statistics._median_absolute_deviation_numpy import median_absolute_deviation

# Number of window values processed at once. It limits the memory to a few MiB.
_BLOCK_SIZE = 2**17


def rolling_median_absolute_deviation(
    values: ArrayLike, window: int, axis: int = 0
) -> NDArray[np.float64]:
    """Compute the deviations in blocks of windows.

    Parameters
    ----------
    values : array_like
        Real numbers with at least one dimension.
    window : int
        Number of consecutive values per window, at least 1.
    axis : int, default 0
        Valid axis along which the windows move.

    Returns
    -------
    numpy.ndarray
        ``float64`` array with one deviation per full window along ``axis``.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the window is longer than the axis or nested sequences are ragged.
    """
    array = np.moveaxis(np.asarray(to_real_array(values), dtype=np.float64), axis, 0)
    if len(array) == 0:
        raise ValueError("at least one value is required")
    if window > len(array):
        raise ValueError(
            f"window must be at most the length of axis {axis}, {len(array)}, not {window}"
        )
    windows = sliding_window_view(array, window, axis=0)
    result = np.empty(windows.shape[:-1])
    rows = max(_BLOCK_SIZE // max(windows[0].size, 1), 1)
    for start in range(0, len(windows), rows):
        block = slice(start, start + rows)
        result[block] = median_absolute_deviation(windows[block], axis=-1)
    return np.moveaxis(result, 0, axis)
