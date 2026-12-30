"""Benchmarks of statistical methods."""

import random

import numpy as np

from axilentra.statistics import (
    correlation_matrix,
    covariance_matrix,
    cumulant,
    distance_correlation,
    distance_correlation_matrix,
    energy_distance,
    expectile,
    gaussian_mixture,
    graphical_lasso,
    independent_component_analysis,
    interquartile_range,
    kernel_density,
    ledoit_wolf_covariance,
    mean,
    median_absolute_deviation,
    minimum_covariance_determinant,
    principal_component_analysis,
    quantile,
    quantile_regression,
    singular_value_decomposition,
    zscore,
)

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


class OrderAndScale:
    """Run the methods that work along an axis on float64 arrays.

    The shapes stand for a few measurements, a typical column, a large column,
    and a table whose columns are separate samples.
    """

    methods = {
        "quantile": lambda values, axis: quantile(values, [0.05, 0.5, 0.95], axis=axis),
        "interquartile_range": lambda values, axis: interquartile_range(values, axis=axis),
        "median_absolute_deviation": lambda values, axis: median_absolute_deviation(
            values, axis=axis
        ),
        "zscore": lambda values, axis: zscore(values, axis=axis),
        "cumulant": lambda values, axis: cumulant(values, 4, axis=axis),
        "expectile": lambda values, axis: expectile(values, 0.8, axis=axis),
    }
    params = [list(methods), [(10,), (10_000,), (1_000_000,), (10_000, 100)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        generator = random.Random(SEED)
        values = [generator.random() for _ in range(int(np.prod(shape)))]
        self.values = np.array(values).reshape(shape)
        self.run = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.run(self.values, 0)

    def time_method(self, method, shape):
        self.run(self.values, 0)

    def peakmem_method(self, method, shape):
        """Measure the peak of the whole process, including input and imports."""
        self.run(self.values, 0)


class Matrices:
    """Run the matrix methods on float64 tables.

    The shapes stand for a few measurements, a typical and a long table with few
    variables, and a table with many variables.
    """

    methods = {
        "covariance_matrix": covariance_matrix,
        "correlation_matrix": correlation_matrix,
        "singular_value_decomposition": singular_value_decomposition,
        "principal_component_analysis": principal_component_analysis,
    }
    params = [list(methods), [(10, 3), (10_000, 3), (1_000_000, 3), (10_000, 100)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        generator = random.Random(SEED)
        values = [generator.random() for _ in range(int(np.prod(shape)))]
        self.values = np.array(values).reshape(shape)
        self.run = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.run(self.values)

    def time_method(self, method, shape):
        self.run(self.values)

    def peakmem_method(self, method, shape):
        """Measure the peak of the whole process, including input and imports."""
        self.run(self.values)


class KernelDensity:
    """Estimate a density at 200 points, as for a plot."""

    params = [[(100, 1), (10_000, 1), (10_000, 3)]]
    param_names = ["shape"]

    def setup(self, shape):
        generator = random.Random(SEED)
        values = [generator.random() for _ in range(int(np.prod(shape)))]
        self.values = np.array(values).reshape(shape)
        self.points = self.values[:: shape[0] // 100].repeat(2, axis=0)
        # Load the backend now, so that the import is not measured.
        kernel_density(self.values, self.points)

    def time_density(self, shape):
        kernel_density(self.values, self.points)

    def peakmem_density(self, shape):
        """Measure the peak of the whole process, including input and imports."""
        kernel_density(self.values, self.points)


class Distances:
    """Run the methods that compare all pairs of observations.

    The energy distance of one variable sorts the values instead, so it also runs
    for a million values.
    """

    methods = {
        "energy_distance": lambda x, y: energy_distance(x, y),
        "distance_correlation": lambda x, y: distance_correlation(x, y),
        "distance_correlation_matrix": lambda x, y: distance_correlation_matrix(x),
    }
    params = [list(methods), [(100, 3), (1000, 3), (5000, 3), (1000, 30), (1_000_000, 1)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        if shape[0] > 5000 and method != "energy_distance":
            raise NotImplementedError("comparing all pairs would take too long")
        generator = random.Random(SEED)
        values = [generator.random() for _ in range(2 * int(np.prod(shape)))]
        self.x, self.y = np.array(values).reshape(2, *shape)
        self.run = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.run(self.x[:10], self.y[:10])

    def time_method(self, method, shape):
        self.run(self.x, self.y)

    def peakmem_method(self, method, shape):
        """Measure the peak of the whole process, including input and imports."""
        self.run(self.x, self.y)


class QuantileRegressions:
    """Fit the level 0.9 to linear data with normal noise."""

    params = [[(100, 3), (10_000, 3), (100_000, 3), (10_000, 30)]]
    param_names = ["shape"]

    def setup(self, shape):
        generator = random.Random(SEED)
        values = [generator.gauss(0, 1) for _ in range(int(np.prod(shape)))]
        self.x = np.array(values).reshape(shape)
        noise = [generator.gauss(0, 1) for _ in range(shape[0])]
        self.y = self.x.sum(axis=1) + np.array(noise)
        # Load the backend now, so that the import is not measured.
        quantile_regression(self.x[:50], self.y[:50], 0.9)

    def time_fit(self, shape):
        quantile_regression(self.x, self.y, 0.9)

    def peakmem_fit(self, shape):
        """Measure the peak of the whole process, including input and imports."""
        quantile_regression(self.x, self.y, 0.9)


class CovarianceEstimates:
    """Estimate covariance matrices of normal data with special methods."""

    methods = {
        "ledoit_wolf_covariance": ledoit_wolf_covariance,
        "minimum_covariance_determinant": minimum_covariance_determinant,
        "graphical_lasso": lambda table: graphical_lasso(table, 0.1),
    }
    params = [list(methods), [(100, 3), (1000, 3), (100_000, 3), (1000, 50)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        generator = random.Random(SEED)
        values = [generator.gauss(0, 1) for _ in range(int(np.prod(shape)))]
        self.table = np.array(values).reshape(shape)
        self.method = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.method(self.table[:60, :2])

    def time_method(self, method, shape):
        self.method(self.table)

    def peakmem_method(self, method, shape):
        """Measure the peak of the whole process, including input and imports."""
        self.method(self.table)


class LatentStructure:
    """Fit two groups or separate the variables of a table with uniform values."""

    methods = {
        "gaussian_mixture": lambda table: gaussian_mixture(table, 2),
        "independent_component_analysis": independent_component_analysis,
    }
    params = [list(methods), [(1000, 3), (100_000, 3), (10_000, 10)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        generator = random.Random(SEED)
        values = [generator.random() for _ in range(int(np.prod(shape)))]
        self.table = np.array(values).reshape(shape)
        # Move half of the rows, so that there are two groups.
        self.table[::2] += 2
        self.method = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.method(self.table[:60, :2])

    def time_method(self, method, shape):
        self.method(self.table)

    def peakmem_method(self, method, shape):
        """Measure the peak of the whole process, including input and imports."""
        self.method(self.table)
