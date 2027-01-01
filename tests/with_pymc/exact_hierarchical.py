"""Exact distribution of the hierarchical normal model, without PyMC and without our code.

It integrates over the logarithm of the spread with equations (5.17), (5.20), and (5.21) of
Gelman et al. (2013), and a half-Cauchy prior.
"""

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import brentq
from scipy.special import logsumexp, ndtr

Array = NDArray[np.float64]


class Exact:
    """Posterior distribution for given estimates, standard errors, and scale of the prior."""

    def __init__(self, estimates: Array, standard_errors: Array, scale: float) -> None:
        self.center = float(np.average(estimates, weights=standard_errors**-2.0))
        self.unit = float(np.median(standard_errors))
        self.y, self.s = (estimates - self.center) / self.unit, standard_errors / self.unit
        scale = scale / self.unit
        low = np.log(min(self.s.min(), scale)) - 7 * np.log(10)
        high = np.log(max(self.s.max(), scale, np.ptp(self.y))) + 14 * np.log(10)
        logs = np.linspace(low, high, 20001)
        self.spread = np.exp(logs)
        variances = self.s**2 + self.spread[:, np.newaxis] ** 2
        precision = (1 / variances).sum(axis=1)
        self.mean = (self.y / variances).sum(axis=1) / precision
        self.mean_variance = 1 / precision
        misfit = np.log(variances) + (self.y - self.mean[:, np.newaxis]) ** 2 / variances
        density = logs - np.log1p((self.spread / scale) ** 2)
        density -= (np.log(precision) + misfit.sum(axis=1)) / 2
        density[[0, -1]] -= np.log(2)
        self.weights = np.exp(density - logsumexp(density))
        keep = self.s**2 / variances
        self.effects = (1 - keep) * self.y + keep * self.mean[:, np.newaxis]
        self.effect_variances = keep * self.spread[:, np.newaxis] ** 2
        self.effect_variances += keep**2 * self.mean_variance[:, np.newaxis]

    def spread_quantile(self, probability: float) -> float:
        cumulative = np.cumsum(self.weights) - self.weights / 2
        return self.unit * float(np.exp(np.interp(probability, cumulative, np.log(self.spread))))

    def mean_quantile(self, probability: float) -> float:
        return self._quantile(self.mean, self.mean_variance, probability)

    def effect_quantile(self, group: int, probability: float) -> float:
        return self._quantile(self.effects[:, group], self.effect_variances[:, group], probability)

    def _quantile(self, means: Array, variances: Array, probability: float) -> float:
        def excess(point: float) -> float:
            return float(self.weights @ ndtr((point - means) / np.sqrt(variances))) - probability

        width = 1e6 * (np.ptp(self.y) + self.s.max())
        return self.center + self.unit * float(brentq(excess, -width, width, xtol=1e-12))
