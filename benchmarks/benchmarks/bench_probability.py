"""Benchmarks of probability methods.

Each ``setup`` creates its data as arrays and runs the method once, so that the import of
the backend is not measured.
"""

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
