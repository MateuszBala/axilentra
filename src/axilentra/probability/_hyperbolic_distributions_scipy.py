"""Generalized hyperbolic distributions, based on SciPy with a few corrections.

SciPy integrates the density. The corrections use the smaller tail instead of one minus the
other one, start the search for a quantile at the mean, and turn results that SciPy cannot
compute into errors.
"""

from __future__ import annotations

import warnings
from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy import stats
from scipy.optimize import elementwise
from scipy.special import kve

from axilentra.errors import ConvergenceError, UnsupportedCapabilityError
from axilentra.probability._distribution_backends import WHOLE_LINE, PointError, run_standard

# Range in which the results were compared with calculations in high precision.
_LARGEST_ORDER = 10.0
_SMALLEST_TAIL = 0.01
_LARGEST_TAIL = 1e4
_LARGEST_SKEW = 0.99
_LARGEST_DEVIATION = 5000.0
# Both tails at the mean must have the sum 1 up to this error.
_LARGEST_LOSS = 1e-9
# SciPy returns NaN for larger arguments of the Bessel function. The density is 0 there.
_LARGEST_ARGUMENT = 1e9


class _StandardDistribution:
    """Evaluate a generalized hyperbolic distribution with the location 0 and the scale 1.

    Parameters
    ----------
    order : float
        Order of the Bessel function.
    tail : float
        Tail parameter.
    skew : float
        Skewness parameter.

    Raises
    ------
    axilentra.errors.UnsupportedCapabilityError
        If SciPy is not accurate for these parameters.
    """

    def __init__(self, order: float, tail: float, skew: float) -> None:
        """Compute the mean and the standard deviation, and check the range.

        Parameters
        ----------
        self : _StandardDistribution
            Distribution to prepare.
        order : float
            Order of the Bessel function.
        tail : float
            Tail parameter.
        skew : float
            Skewness parameter.
        """
        self.shape = (order, tail, skew)
        for inside, limit in (
            (abs(order) <= _LARGEST_ORDER, f"order from -10 to 10, not {order}"),
            (
                _SMALLEST_TAIL <= tail <= _LARGEST_TAIL,
                f"tail from {_SMALLEST_TAIL} to {_LARGEST_TAIL:g}, not {tail}",
            ),
            (
                abs(skew) <= _LARGEST_SKEW * tail,
                f"skew up to {_LARGEST_SKEW} * tail = {_LARGEST_SKEW * tail:g} in size, not {skew}",
            ),
        ):
            if not inside:
                raise UnsupportedCapabilityError(f"the backend 'scipy' supports {limit}")
        root = np.sqrt(tail - abs(skew)) * np.sqrt(tail + abs(skew))
        with np.errstate(all="ignore"):
            bessel = [kve(order + step, root) for step in range(3)]
            first, second = bessel[1] / bessel[0], bessel[2] / bessel[0]
            self.mean = float(skew / root * first)
            self.deviation = float(np.sqrt(first / root + (skew / root) ** 2 * (second - first**2)))
        if not self.deviation <= _LARGEST_DEVIATION:
            raise UnsupportedCapabilityError(
                f"the backend 'scipy' supports distributions with a standard deviation up to "
                f"{_LARGEST_DEVIATION:g} at the scale 1, not {self.deviation:g}"
            )
        # SciPy can miss the peak of the density without a warning.
        lower, upper = self._find_tails(np.full(2, self.mean), np.array([False, True]))
        if not abs(lower + upper - 1) < _LARGEST_LOSS:
            raise UnsupportedCapabilityError(
                "the backend 'scipy' cannot integrate the density for these parameters"
            )
        self.lower_part = float(lower)

    def find_density(self, points: NDArray[np.float64]) -> NDArray[np.float64]:
        """Compute the density.

        Parameters
        ----------
        self : _StandardDistribution
            Distribution to evaluate.
        points : numpy.ndarray
            Standardized points.

        Returns
        -------
        numpy.ndarray
            Density at each point.
        """
        with np.errstate(all="ignore"):
            near = self.shape[1] * np.hypot(1, points) <= _LARGEST_ARGUMENT
            density = stats.genhyperbolic.pdf(np.where(near, points, 0), *self.shape)
        return np.asarray(np.where(near, density, 0), dtype=np.float64)

    def _find_tails(
        self, points: NDArray[np.float64], upper: NDArray[np.bool_], *, strict: bool = True
    ) -> NDArray[np.float64]:
        """Compute the probability on one side of each point.

        Parameters
        ----------
        self : _StandardDistribution
            Distribution to evaluate.
        points : numpy.ndarray
            Standardized points.
        upper : numpy.ndarray
            Whether to use the side above the point.
        strict : bool, default True
            Whether to raise an error for a wrong result, and not to return 0.

        Returns
        -------
        numpy.ndarray
            Probability of each side.

        Raises
        ------
        axilentra.errors.ConvergenceError
            If SciPy cannot integrate the density.
        """
        density = self.find_density(points)
        result = np.zeros(points.shape)
        with warnings.catch_warnings(), np.errstate(all="ignore"):
            warnings.simplefilter("ignore")
            for side, function in (
                (False, stats.genhyperbolic.cdf),
                (True, stats.genhyperbolic.sf),
            ):
                chosen = (density > 0) & (upper == side)
                if chosen.any():
                    result[chosen] = function(points[chosen], *self.shape)
            # A missed peak gives 0, although the density is not small.
            lost = np.isnan(density) | ((result == 0) & (density * self.deviation > 1e-15))
        if strict and lost.any():
            raise PointError(
                "SciPy cannot integrate the density at the point {point}", points[lost][0]
            )
        return np.where(lost, 0, result)

    def find_cumulative(self, points: NDArray[np.float64]) -> NDArray[np.float64]:
        """Compute the cumulative probability.

        Parameters
        ----------
        self : _StandardDistribution
            Distribution to evaluate.
        points : numpy.ndarray
            Standardized points.

        Returns
        -------
        numpy.ndarray
            Probability of a value up to each point.
        """
        upper = points > self.mean
        tails = self._find_tails(points, upper)
        return np.where(upper, 1 - tails, tails)

    def find_quantile(self, probabilities: NDArray[np.float64]) -> NDArray[np.float64]:
        """Search the quantiles on a logarithmic scale of the smaller tail.

        Parameters
        ----------
        self : _StandardDistribution
            Distribution to evaluate.
        probabilities : numpy.ndarray
            Probabilities between 0 and 1.

        Returns
        -------
        numpy.ndarray
            Quantile of each probability.

        Raises
        ------
        axilentra.errors.ConvergenceError
            If a quantile is not found.
        """
        upper = probabilities > self.lower_part
        levels = np.log(np.where(upper, 1 - probabilities, probabilities))
        signs = np.where(upper, 1.0, -1.0)

        def find_error(
            distances: NDArray[np.float64],
            levels: NDArray[np.float64],
            signs: NDArray[np.float64],
        ) -> NDArray[np.float64]:
            """Compare the tail beyond a point with the wanted probability.

            Parameters
            ----------
            distances : numpy.ndarray
                Distances from the mean toward the tail, in standard deviations.
            levels : numpy.ndarray
                Logarithms of the wanted probabilities.
            signs : numpy.ndarray
                Direction of each tail, 1 or -1.

            Returns
            -------
            numpy.ndarray
                Differences of the logarithms.
            """
            points = self.mean + signs * distances * self.deviation
            sides = np.broadcast_to(signs, distances.shape) > 0
            tails = self._find_tails(points.ravel(), sides.ravel(), strict=False)
            errors: NDArray[np.float64] = (
                np.log(np.maximum(tails, 1e-320)).reshape(distances.shape) - levels
            )
            return errors

        bracket = elementwise.bracket_root(
            find_error,
            np.full(levels.shape, -0.25),
            np.ones(levels.shape),
            xmin=-0.5,
            args=(levels, signs),
        )
        root = elementwise.find_root(
            find_error,
            bracket.bracket,
            args=(levels, signs),
            tolerances={"xatol": 1e-14, "xrtol": 1e-14},
        )
        # The search may pass points at which SciPy fails, so only the final point counts.
        wrong = ~(root.success & (np.abs(root.f_x) < 1e-8))
        if wrong.any():
            raise ConvergenceError(
                f"the quantile for the probability {probabilities[wrong][0]} did not converge"
            )
        return np.asarray(self.mean + signs * root.x * self.deviation, dtype=np.float64)


def _evaluate_standard(
    quantity: str, values: NDArray[np.float64], tail: float, skew: float, order: float = -0.5
) -> Any:
    """Evaluate a distribution with the location 0 and the scale 1.

    Parameters
    ----------
    quantity : {"density", "cumulative", "quantile", "support"}
        What to compute.
    values : numpy.ndarray
        Points or probabilities.
    tail : float
        Tail parameter.
    skew : float
        Skewness parameter.
    order : float, default -0.5
        Order of the Bessel function. The default is the normal inverse Gaussian
        distribution.

    Returns
    -------
    numpy.ndarray or tuple of float
        One result per value, or both ends.
    """
    standard = _StandardDistribution(order, tail, skew)
    if quantity == "support":
        return WHOLE_LINE
    functions = {
        "density": standard.find_density,
        "cumulative": standard.find_cumulative,
        "quantile": standard.find_quantile,
    }
    return functions[quantity](values)


def generalized_hyperbolic_distribution(
    quantity: str, values: NDArray[np.float64] | None, parameters: Mapping[str, float]
) -> Any:
    """Evaluate the generalized hyperbolic or the normal inverse Gaussian distribution.

    Parameters
    ----------
    quantity : {"density", "cumulative", "quantile", "support"}
        What to compute.
    values : numpy.ndarray or None
        Points, probabilities, or ``None`` for the support.
    parameters : mapping
        Parameters of the distribution. Without ``order``, it is the normal inverse Gaussian
        distribution.

    Returns
    -------
    numpy.ndarray or tuple of float
        One result per value, or both ends.
    """
    return run_standard(_evaluate_standard, quantity, values, parameters)
