"""Benchmarks of probability methods.

Each ``setup`` creates its data as arrays and runs the method once, so that the import of
the backend is not measured.
"""

from importlib.util import find_spec

import numpy as np

from axilentra import probability

SEED = 20261231


class CumulantExpansions:
    """Expand a density from cumulants.

    Four cumulants at 200 points stand for a plot, and a million points for a large
    table. The time for many cumulants shows the cost of the coefficients. They belong
    to a sum of 100 waiting times, for which even 40 cumulants give an accurate result.
    """

    methods = {
        "edgeworth_expansion": lambda x, c: probability.edgeworth_expansion(x, c),
        "gram_charlier_expansion": lambda x, c: probability.gram_charlier_expansion(x, c),
    }
    params = [list(methods), [200, 1_000_000], [4, 8, 40]]
    param_names = ["method", "points", "cumulants"]

    def setup(self, method, points, cumulants):
        # The cumulant of order n is 100 times the factorial of n - 1.
        self.cumulants = 100 * np.cumprod(np.r_[1.0, np.arange(1.0, cumulants)])
        self.points = np.linspace(50, 150, points)
        self.run = self.methods[method]
        self.run(self.points[:1], self.cumulants)

    def time_method(self, method, points, cumulants):
        self.run(self.points, self.cumulants)

    def peakmem_method(self, method, points, cumulants):
        """Measure the peak of the whole process, including input and imports."""
        self.run(self.points, self.cumulants)


class GaussHermiteSeries:
    """Estimate a density at 200 points, as for a plot, for a low and a high degree."""

    params = [[100, 10_000, 1_000_000], [4, 40]]
    param_names = ["size", "degree"]

    def setup(self, size, degree):
        self.values = np.random.default_rng(SEED).gamma(4, size=size)
        self.points = np.linspace(0, 15, 200)
        probability.gauss_hermite_series(self.values[:10], self.points, degree)

    def time_series(self, size, degree):
        probability.gauss_hermite_series(self.values, self.points, degree)

    def peakmem_series(self, size, degree):
        """Measure the peak of the whole process, including input and imports."""
        probability.gauss_hermite_series(self.values, self.points, degree)


class ModelWeights:
    """Combine 5 or 50 models with a short and a very long history of errors.

    The last method combines as many predicted points instead of past errors.
    """

    methods = {
        "inverse_error_weighting": lambda e: probability.inverse_error_weighting(e),
        "bates_granger_combination": lambda e: probability.bates_granger_combination(e),
        "bayesian_model_averaging": lambda e: probability.bayesian_model_averaging(
            np.arange(e.shape[1]), e, np.abs(e)
        ),
    }
    params = [list(methods), [200, 100_000], [5, 50]]
    param_names = ["method", "rows", "models"]

    def setup(self, method, rows, models):
        generator = np.random.default_rng(SEED)
        self.errors = generator.normal(size=(rows, models)) + generator.normal(size=(rows, 1))
        self.run = self.methods[method]
        self.run(self.errors)

    def time_method(self, method, rows, models):
        self.run(self.errors)

    def peakmem_method(self, method, rows, models):
        """Measure the peak of the whole process, including input and imports."""
        self.run(self.errors)


class DistributionsAndIntervals:
    """Process cells or intervals: 100 for a histogram, and a million for a large table."""

    methods = {
        "hellinger_distance": lambda p, q: probability.hellinger_distance(p, q),
        "total_variation_distance": lambda p, q: probability.total_variation_distance(p, q),
        "bhattacharyya_distance": lambda p, q: probability.bhattacharyya_distance(p, q),
        "minkowski_distance": lambda p, q: probability.minkowski_distance(p, q, 3),
        "minkowski_distance (widths)": lambda p, q: probability.minkowski_distance(
            p, q, 3, widths=p + q
        ),
        "akaike_weights": lambda p, q: probability.akaike_weights(p),
        "interval_intersection": lambda p, q: probability.interval_intersection(p - 1, q),
        "interval_probability_expectation": lambda p, q: (
            probability.interval_probability_expectation(q, p / 2, np.minimum(1.5 * p, 1))
        ),
    }
    params = [list(methods), [100, 1_000_000]]
    param_names = ["method", "size"]

    def setup(self, method, size):
        self.p, self.q = np.random.default_rng(SEED).dirichlet(np.ones(size), size=2)
        self.run = self.methods[method]
        self.run(self.p, self.q)

    def time_method(self, method, size):
        self.run(self.p, self.q)


class DempsterShaferCombination:
    """Combine 2 or 20 sources with masses for all subsets of the outcomes.

    Four outcomes are typical, and 14 show how the time grows with their number.
    """

    params = [[2, 20], [4, 10, 14]]
    param_names = ["sources", "outcomes"]

    def setup(self, sources, outcomes):
        masses = np.random.default_rng(SEED).random((sources, 2**outcomes))
        masses[:, 0] = 0
        self.masses = masses / masses.sum(axis=1, keepdims=True)
        probability.dempster_shafer_combination(self.masses[:, :1] + [[0, 1]])

    def time_combination(self, sources, outcomes):
        probability.dempster_shafer_combination(self.masses)

    def peakmem_combination(self, sources, outcomes):
        """Measure the peak of the whole process, including input and imports."""
        probability.dempster_shafer_combination(self.masses)


class PolynomialChaosBasis:
    """Compute the basis at 1000 points for few and many variables.

    The three cases have 286, 1771, and 10,626 polynomials.
    """

    params = [["hermite", "legendre"], [(3, 10), (20, 3), (20, 4)]]
    param_names = ["polynomials", "variables and degree"]

    def setup(self, polynomials, shape):
        self.points = np.random.default_rng(SEED).uniform(-1, 1, (1000, shape[0]))
        probability.polynomial_chaos_basis(self.points[:1], shape[1], polynomials=polynomials)

    def time_basis(self, polynomials, shape):
        probability.polynomial_chaos_basis(self.points, shape[1], polynomials=polynomials)

    def peakmem_basis(self, polynomials, shape):
        """Measure the peak of the whole process, including input and imports."""
        probability.polynomial_chaos_basis(self.points, shape[1], polynomials=polynomials)


class Distributions:
    """Evaluate a distribution at 100 points for a plot, and at 10,000 for a table of data.

    The backend "scipy" of the last three distributions computes each point separately, so it
    gets at most 1000 points.
    """

    distributions = {
        "student_t": lambda: probability.student_t_distribution(4),
        "skewed_student_t": lambda: probability.skewed_student_t_distribution(5, -0.3),
        "generalized_error": lambda: probability.generalized_error_distribution(1.3),
        "johnson_su": lambda: probability.johnson_su_distribution(0.5, 1.5),
        "stable": lambda: probability.stable_distribution(1.7, 0.3),
        "stable (scipy)": lambda: probability.stable_distribution(1.7, 0.3, backend="scipy"),
        "generalized_hyperbolic": lambda: probability.generalized_hyperbolic_distribution(
            1, 1.5, 0.3
        ),
        "normal_inverse_gaussian": lambda: probability.normal_inverse_gaussian_distribution(
            1.5, 0.3
        ),
    }
    slow = ("stable (scipy)", "generalized_hyperbolic", "normal_inverse_gaussian")
    params = [list(distributions), ["density", "cumulative", "quantile"], [100, 1000, 10_000]]
    param_names = ["distribution", "quantity", "points"]

    def setup(self, distribution, quantity, points):
        if points > 1000 and distribution in self.slow:
            raise NotImplementedError  # ASV skips this case.
        if distribution == "stable (scipy)" and quantity == "quantile":
            raise NotImplementedError  # SciPy misses some of these quantiles, which is an error.
        self.distribution = self.distributions[distribution]()
        self.evaluate = getattr(probability, f"distribution_{quantity}")
        rng = np.random.default_rng(SEED)
        self.values = rng.random(points) if quantity == "quantile" else rng.normal(size=points)
        self.evaluate(self.distribution, self.values[:2])

    def time_evaluation(self, distribution, quantity, points):
        self.evaluate(self.distribution, self.values)


class StableDistributionMemory:
    """Compute many points in blocks, so that the memory for a block does not grow."""

    params = [10_000, 100_000]
    param_names = ["points"]

    def setup(self, points):
        self.points = np.random.default_rng(SEED).normal(size=points)
        self.distribution = probability.stable_distribution(1.7, 0.3)

    def peakmem_cumulative(self, points):
        """Measure the peak of the whole process, including input and imports."""
        probability.distribution_cumulative(self.distribution, self.points)


class EmpiricalCopula:
    """Count observations at many points. Time grows with the product of both numbers."""

    params = [[100, 10_000, 100_000], [1, 1000], [2, 5]]
    param_names = ["observations", "points", "variables"]

    def setup(self, observations, points, variables):
        rng = np.random.default_rng(SEED)
        self.values = rng.normal(size=(observations, variables))
        self.points = rng.random((points, variables))
        probability.empirical_copula(self.values[:2], self.points[:1])

    def time_copula(self, observations, points, variables):
        probability.empirical_copula(self.values, self.points)

    def peakmem_copula(self, observations, points, variables):
        """Measure the peak of the whole process, including input and imports."""
        probability.empirical_copula(self.values, self.points)


class VineCopula:
    """Fit a model and compute 1000 densities. The number of pairs grows with the square."""

    params = [["chain", "star"], [200, 1000], [2, 5, 10]]
    param_names = ["structure", "observations", "variables"]

    def setup(self, structure, observations, variables):
        rng = np.random.default_rng(SEED)
        cause = rng.normal(size=(observations, 1))
        self.values = cause + rng.normal(size=(observations, variables))
        self.points = rng.random((1000, variables))
        self.order = list(range(variables))
        probability.vine_copula(self.values[:, :2], self.points[:1, :2], [0, 1])

    def time_copula(self, structure, observations, variables):
        probability.vine_copula(self.values, self.points, self.order, structure=structure)


def _require_pymc():
    """Skip a benchmark without PyMC, which the environments of ASV do not contain."""
    if find_spec("pymc") is None:
        raise NotImplementedError("see README.md for the benchmarks with PyMC")


class BayesianMethods:
    """Run the methods with PyMC. A large part of the time is the compilation of the model."""

    timeout = 300

    def setup(self):
        _require_pymc()
        import pymc as pm

        rng = np.random.default_rng(SEED)
        with pm.Model() as self.model:
            x = pm.Normal("x", 0, 10, shape=5)
            pm.Normal("y", x, 1, observed=rng.normal(size=(100, 5)))
        # The first call of each method also fills the cache of the compiler.
        probability.no_u_turn_sampling(self.model, 1000)
        probability.gaussian_variational_inference(self.model)

    def time_sampling(self):
        probability.no_u_turn_sampling(self.model, 1000)

    def time_approximation(self):
        probability.gaussian_variational_inference(self.model)


class HierarchicalNormalModel:
    """Draw 8000 rows. Time and memory grow with the number of groups."""

    params = [2, 8, 300]
    param_names = ["groups"]
    timeout = 300

    def setup(self, groups):
        _require_pymc()
        rng = np.random.default_rng(SEED)
        self.errors = rng.uniform(1, 3, groups)
        self.estimates = rng.normal(0, 2, groups) + self.errors * rng.normal(size=groups)
        probability.hierarchical_normal_model(self.estimates, self.errors, 8000)

    def time_model(self, groups):
        probability.hierarchical_normal_model(self.estimates, self.errors, 8000)
