"""Benchmarks of statistical methods.

Each ``setup`` creates its data as arrays. A temporary list of Python numbers
would need more memory than many methods and hide their peak.
"""

import numpy as np

from axilentra import statistics

# Look up each method when it runs, not during the import. So the other benchmarks also
# work for older versions, which have fewer methods.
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
        values = np.random.default_rng(SEED).random(size)
        self.values = values.tolist() if container == "list" else values
        # Load the backend now, so that the import is not measured.
        statistics.mean(self.values, backend=backend)

    def time_mean(self, size, container, backend):
        statistics.mean(self.values, backend=backend)

    def peakmem_mean(self, size, container, backend):
        """Measure the peak of the whole process, including input and imports."""
        statistics.mean(self.values, backend=backend)


class MeanAlongAxis:
    """Average a C-ordered matrix along each axis with NumPy."""

    params = [[(1000, 100), (100, 1000)], [0, 1]]
    param_names = ["shape", "axis"]

    def setup(self, shape, axis):
        self.values = np.random.default_rng(SEED).random(shape)
        statistics.mean(self.values, axis=axis, backend="numpy")

    def time_mean(self, shape, axis):
        statistics.mean(self.values, axis=axis, backend="numpy")


class OrderAndScale:
    """Run the methods that work along an axis on float64 arrays.

    The shapes stand for a few measurements, a typical column, a large column,
    and a table whose columns are separate samples.
    """

    methods = {
        "trimmed_mean": lambda values, axis: statistics.trimmed_mean(values, 0.1, axis=axis),
        "quantile": lambda values, axis: statistics.quantile(values, [0.05, 0.5, 0.95], axis=axis),
        "interquartile_range": lambda values, axis: statistics.interquartile_range(
            values, axis=axis
        ),
        "median_absolute_deviation": lambda values, axis: statistics.median_absolute_deviation(
            values, axis=axis
        ),
        "zscore": lambda values, axis: statistics.zscore(values, axis=axis),
        "cumulant": lambda values, axis: statistics.cumulant(values, 4, axis=axis),
        "expectile": lambda values, axis: statistics.expectile(values, 0.8, axis=axis),
        "skewness": lambda values, axis: statistics.skewness(values, axis=axis),
        "octosis": lambda values, axis: statistics.octosis(values, axis=axis),
    }
    params = [list(methods), [(10,), (10_000,), (1_000_000,), (10_000, 100)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        self.values = np.random.default_rng(SEED).random(shape)
        self.run = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.run(self.values, 0)

    def time_method(self, method, shape):
        self.run(self.values, 0)

    def peakmem_method(self, method, shape):
        """Measure the peak of the whole process, including input and imports."""
        self.run(self.values, 0)


class MomentConversion:
    """Convert moments of a normal distribution, for a few and for many orders."""

    params = [[4, 8, 30], ["cumulants", "moments"]]
    param_names = ["orders", "target"]

    def setup(self, orders, target):
        self.values = np.zeros(orders)
        self.values[1] = 1.0
        # Load the backend now, so that the import is not measured.
        statistics.moment_cumulant_conversion(self.values, target)

    def time_conversion(self, orders, target):
        statistics.moment_cumulant_conversion(self.values, target)


class Matrices:
    """Run the matrix methods on float64 tables.

    The shapes stand for a few measurements, a typical and a long table with few
    variables, and a table with many variables.
    """

    methods = {
        "covariance_matrix": lambda table: statistics.covariance_matrix(table),
        "correlation_matrix": lambda table: statistics.correlation_matrix(table),
        "singular_value_decomposition": lambda table: statistics.singular_value_decomposition(
            table
        ),
        "principal_component_analysis": lambda table: statistics.principal_component_analysis(
            table
        ),
    }
    params = [list(methods), [(10, 3), (10_000, 3), (1_000_000, 3), (10_000, 100)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        self.values = np.random.default_rng(SEED).random(shape)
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
        self.values = np.random.default_rng(SEED).random(shape)
        self.points = self.values[:: shape[0] // 100].repeat(2, axis=0)
        # Load the backend now, so that the import is not measured.
        statistics.kernel_density(self.values, self.points)

    def time_density(self, shape):
        statistics.kernel_density(self.values, self.points)

    def peakmem_density(self, shape):
        """Measure the peak of the whole process, including input and imports."""
        statistics.kernel_density(self.values, self.points)


class Distances:
    """Run the methods that compare all pairs of observations.

    The energy distance of one variable sorts the values instead, so it also runs
    for a million values.
    """

    methods = {
        "energy_distance": lambda x, y: statistics.energy_distance(x, y),
        "distance_correlation": lambda x, y: statistics.distance_correlation(x, y),
        "distance_correlation_matrix": lambda x, y: statistics.distance_correlation_matrix(x),
    }
    params = [list(methods), [(100, 3), (1000, 3), (5000, 3), (1000, 30), (1_000_000, 1)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        if shape[0] > 5000 and method != "energy_distance":
            raise NotImplementedError("comparing all pairs would take too long")
        self.x, self.y = np.random.default_rng(SEED).random((2, *shape))
        self.run = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.run(self.x[:10], self.y[:10])

    def time_method(self, method, shape):
        self.run(self.x, self.y)

    def peakmem_method(self, method, shape):
        """Measure the peak of the whole process, including input and imports."""
        self.run(self.x, self.y)


class DistributionComparisons:
    """Compare two samples of one variable by their distribution functions."""

    methods = {
        "kolmogorov_smirnov_distance": lambda x, y: statistics.kolmogorov_smirnov_distance(x, y),
        "cramer_distance": lambda x, y: statistics.cramer_distance(x, y),
        "levy_distance": lambda x, y: statistics.levy_distance(x, y),
        "cramer_von_mises_criterion": lambda x, y: statistics.cramer_von_mises_criterion(x, y),
        "anderson_darling_criterion": lambda x, y: statistics.anderson_darling_criterion(x, y),
    }
    params = [list(methods), [10, 10_000, 1_000_000]]
    param_names = ["method", "size"]

    def setup(self, method, size):
        self.x, self.y = np.random.default_rng(SEED).random((2, size))
        self.run = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.run(self.x[:10], self.y[:10])

    def time_method(self, method, size):
        self.run(self.x, self.y)

    def peakmem_method(self, method, size):
        """Measure the peak of the whole process, including input and imports."""
        self.run(self.x, self.y)


class SampleFunctions:
    """Compute functions of a sample at 200 points, as for a plot."""

    methods = {
        "empirical_characteristic_function": lambda values, points: (
            statistics.empirical_characteristic_function(values, points)
        ),
        "kernel_mean_embedding": lambda values, points: statistics.kernel_mean_embedding(
            values, points, 0.5
        ),
    }
    params = [list(methods), [(100, 1), (10_000, 1), (10_000, 3), (100_000, 1)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        generator = np.random.default_rng(SEED)
        self.values, self.points = generator.random(shape), generator.random((200, shape[1]))
        self.run = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.run(self.values[:10], self.points[:10])

    def time_method(self, method, shape):
        self.run(self.values, self.points)

    def peakmem_method(self, method, shape):
        """Measure the peak of the whole process, including input and imports."""
        self.run(self.values, self.points)


class RollingDeviations:
    """Compute the median absolute deviation of all windows."""

    params = [[1000, 100_000], [5, 101]]
    param_names = ["size", "window"]

    def setup(self, size, window):
        self.values = np.random.default_rng(SEED).normal(size=size)

    def time_rolling_deviation(self, size, window):
        statistics.rolling_median_absolute_deviation(self.values, window)

    def peakmem_rolling_deviation(self, size, window):
        """Measure the peak of the whole process, including input and imports."""
        statistics.rolling_median_absolute_deviation(self.values, window)


class ConditionalMethods:
    """Describe y at as many points as observations, with about 10 or 1000 neighbors."""

    methods = {
        "conditional_distribution": lambda *data, **options: statistics.conditional_distribution(
            *data, **options
        ),
        "conditional_quantile": lambda *data, **options: statistics.conditional_quantile(
            *data, **options
        ),
    }
    params = [list(methods), [10_000, 100_000], [10, 1000]]
    param_names = ["method", "size", "neighbors"]

    def setup(self, method, size, neighbors):
        self.x, self.y = np.random.default_rng(SEED).random((2, size))
        self.radius = neighbors / size / 2
        self.method = self.methods[method]

    def time_method(self, method, size, neighbors):
        self.method(self.x, self.y, self.x, [0.1, 0.5, 0.9], radius=self.radius)

    def peakmem_method(self, method, size, neighbors):
        """Measure the peak of the whole process, including input and imports."""
        self.method(self.x, self.y, self.x, [0.1, 0.5, 0.9], radius=self.radius)


class QuantileRegressions:
    """Fit the level 0.9 to linear data with normal noise."""

    params = [[(100, 3), (10_000, 3), (100_000, 3), (10_000, 30)]]
    param_names = ["shape"]

    def setup(self, shape):
        generator = np.random.default_rng(SEED)
        self.x = generator.normal(size=shape)
        self.y = self.x.sum(axis=1) + generator.normal(size=shape[0])
        # Load the backend now, so that the import is not measured.
        statistics.quantile_regression(self.x[:50], self.y[:50], 0.9)

    def time_fit(self, shape):
        statistics.quantile_regression(self.x, self.y, 0.9)

    def peakmem_fit(self, shape):
        """Measure the peak of the whole process, including input and imports."""
        statistics.quantile_regression(self.x, self.y, 0.9)


class CovarianceEstimates:
    """Estimate covariance matrices of normal data with special methods."""

    methods = {
        "ledoit_wolf_covariance": lambda table: statistics.ledoit_wolf_covariance(table),
        "minimum_covariance_determinant": lambda table: statistics.minimum_covariance_determinant(
            table
        ),
        "graphical_lasso": lambda table: statistics.graphical_lasso(table, 0.1),
    }
    params = [list(methods), [(100, 3), (1000, 3), (100_000, 3), (1000, 50)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        self.table = np.random.default_rng(SEED).normal(size=shape)
        # Relate neighboring variables. For unrelated ones, the graphical LASSO
        # knows the solution without a calculation.
        self.table[:, 1:] += 0.7 * self.table[:, :-1]
        self.method = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.method(self.table[:60, :2])

    def time_method(self, method, shape):
        self.method(self.table)

    def peakmem_method(self, method, shape):
        """Measure the peak of the whole process, including input and imports."""
        self.method(self.table)


class Dependence:
    """Relate two tables, earlier and later rows, or a mean and given numbers."""

    methods = {
        "cross_correlation_matrix": lambda table: statistics.cross_correlation_matrix(
            table, table[::-1]
        ),
        "lagged_correlation_matrix": lambda table: statistics.lagged_correlation_matrix(
            table, range(-10, 11)
        ),
        "hotelling_t_squared": lambda table: statistics.hotelling_t_squared(
            table, np.full(table.shape[1], 0.5)
        ),
    }
    params = [list(methods), [(100, 3), (100_000, 3), (100_000, 30)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        self.table = np.random.default_rng(SEED).random(shape)
        self.method = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.method(self.table[:60, :2])

    def time_method(self, method, shape):
        self.method(self.table)

    def peakmem_method(self, method, shape):
        """Measure the peak of the whole process, including input and imports."""
        self.method(self.table)


class LowRank:
    """Describe a matrix of rank 3 with noise by few components."""

    methods = {
        "low_rank_approximation": lambda table: statistics.low_rank_approximation(table, 3),
        "optimal_singular_value_threshold": lambda table: (
            statistics.optimal_singular_value_threshold(table)
        ),
        "singular_value_shrinkage": lambda table: statistics.singular_value_shrinkage(table),
        "robust_principal_component_analysis": lambda table: (
            statistics.robust_principal_component_analysis(table)
        ),
        "nonnegative_matrix_factorization": lambda table: (
            statistics.nonnegative_matrix_factorization(table, 3)
        ),
    }
    params = [list(methods), [(50, 20), (200, 100), (2000, 20)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        generator = np.random.default_rng(SEED)
        self.table = generator.random((shape[0], 3)) @ generator.random((3, shape[1]))
        self.table += 0.1 * generator.random(shape)
        self.method = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.method(self.table[:10, :5])

    def time_method(self, method, shape):
        self.method(self.table)

    def peakmem_method(self, method, shape):
        """Measure the peak of the whole process, including input and imports."""
        self.method(self.table)


class NonnegativeParts:
    """Divide data with noise into 10 parts, where one run takes a second or longer."""

    params = [["random", "low rank"]]
    param_names = ["data"]
    timeout = 300

    def setup(self, data):
        generator = np.random.default_rng(SEED)
        self.table = generator.random((200, 100))
        if data == "low rank":
            parts = generator.random((200, 10)) @ generator.random((10, 100))
            self.table = parts + 0.1 * self.table
        # Load the backend now, so that the import is not measured.
        statistics.nonnegative_matrix_factorization(self.table[:10, :5], 2)

    def time_factorization(self, data):
        statistics.nonnegative_matrix_factorization(self.table, 10)


class ConstrainedRegression:
    """Fit a rising or a convex curve to noisy observations."""

    methods = {
        "isotonic_regression": lambda x, y: statistics.isotonic_regression(x, y),
        "convex_regression": lambda x, y: statistics.convex_regression(x, y),
    }
    params = [list(methods), [1000, 10_000, 100_000]]
    param_names = ["method", "size"]

    def setup(self, method, size):
        generator = np.random.default_rng(SEED)
        self.x = generator.random(size)
        self.y = self.x**2 + 0.1 * generator.normal(size=size)
        self.method = self.methods[method]
        # Load the backend now, so that the import is not measured.
        self.method(self.x[:10], self.y[:10])

    def time_method(self, method, size):
        self.method(self.x, self.y)

    def peakmem_method(self, method, size):
        """Measure the peak of the whole process, including input and imports."""
        self.method(self.x, self.y)


class WindowSelection:
    """Select windows for many places, or one bandwidth for a sample."""

    params = [1000, 10_000]
    param_names = ["size"]

    def setup(self, size):
        generator = np.random.default_rng(SEED)
        self.x = generator.random(size)
        self.y = np.sin(6 * self.x) + 0.2 * generator.normal(size=size)
        self.estimates = generator.normal(size=(20, size))
        self.errors = np.geomspace(1, 0.1, 20)[:, np.newaxis] * np.ones(size)

    def time_lepski_selection(self, size):
        statistics.lepski_selection(self.estimates, self.errors, 2)

    def time_local_polynomial_bandwidth(self, size):
        statistics.local_polynomial_bandwidth(self.x, self.y, [0.05, 0.1])

    def peakmem_local_polynomial_bandwidth(self, size):
        """Measure the peak of the whole process, including input and imports."""
        statistics.local_polynomial_bandwidth(self.x, self.y, [0.05, 0.1])


class LatentStructure:
    """Fit two groups or separate the variables of a table with uniform values."""

    methods = {
        "gaussian_mixture": lambda table: statistics.gaussian_mixture(table, 2),
        "independent_component_analysis": lambda table: statistics.independent_component_analysis(
            table
        ),
        "independent_component_analysis_picard": lambda table: (
            statistics.independent_component_analysis(table, backend="picard")
        ),
    }
    params = [list(methods), [(1000, 3), (100_000, 3), (10_000, 10)]]
    param_names = ["method", "shape"]

    def setup(self, method, shape):
        self.table = np.random.default_rng(SEED).random(shape)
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
