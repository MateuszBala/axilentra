"""Benchmarks of statistical methods."""

import random

import numpy as np

from axilentra.statistics import mean

SEED = 20261229


class Mean:
    """Average one-dimensional float64 data with each backend.

    The sizes stand for a few measurements, a typical column and a large
    column. A list and an array hold the same values, because the cost of a
    backend depends on whether it must convert the container.
    """

    params = [[10, 10_000, 1_000_000], ["list", "array"], ["native", "numpy"]]
    param_names = ["size", "container", "backend"]

    def setup(self, size, container, backend):
        generator = random.Random(SEED)
        values = [generator.random() for _ in range(size)]
        self.values = values if container == "list" else np.array(values)
        # Load the backend now, so that the import is not measured.
        mean(self.values, backend=backend)

    def time_mean(self, size, container, backend):
        mean(self.values, backend=backend)

    def peakmem_mean(self, size, container, backend):
        """Measure the peak of the whole process, including input and imports."""
        mean(self.values, backend=backend)


class MeanAlongAxis:
    """Average a C-ordered matrix along each axis with NumPy."""

    params = [[(1000, 100), (100, 1000)], [0, 1]]
    param_names = ["shape", "axis"]

    def setup(self, shape, axis):
        rows, columns = shape
        generator = random.Random(SEED)
        self.values = np.array([generator.random() for _ in range(rows * columns)]).reshape(shape)
        mean(self.values, axis=axis, backend="numpy")

    def time_mean(self, shape, axis):
        mean(self.values, axis=axis, backend="numpy")
