"""Isotonic and convex regression based on SciPy."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import scipy.linalg
import scipy.optimize
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import check_finite, check_overflow, scale_to_unit, to_sample
from axilentra.errors import ConvergenceError

# Pulls smaller than this share of the weight of a segment are rounding errors.
_SMALLEST_PULL = 2.0**-46
# Accepted increase of the loss in one step, relative to the total weight.
_ROUNDING = 1e-14
# Largest accepted distance of the loss from its minimum, relative to the total weight.
_GAP = 1e-11
_GAP_GROWTH = 1e-13

_Floats = NDArray[np.float64]
_Positions = NDArray[np.intp]


@dataclass(frozen=True, slots=True, eq=False)
class _Groups:
    """Hold the mean response of each different x.

    Parameters
    ----------
    points : numpy.ndarray
        Different values of x in increasing order.
    weights : numpy.ndarray
        Number of observations at each point.
    means : numpy.ndarray
        Mean scaled response at each point, with magnitudes of at most 1.
    positions : numpy.ndarray
        Position of the point of each observation.
    response : numpy.ndarray
        Response of each observation in its original units.
    center : float
        Number subtracted from the response after the first scaling.
    exponents : tuple of numpy.ndarray
        Exponents of the first and the second scaling.
    """

    points: _Floats
    weights: _Floats
    means: _Floats
    positions: _Positions
    response: _Floats
    center: np.float64
    exponents: tuple[NDArray[np.integer], NDArray[np.integer]]

    def restore(self, fitted: _Floats) -> _Floats:
        """Undo the scaling and give each observation the value of its point.

        Parameters
        ----------
        fitted : numpy.ndarray
            Fitted scaled value at each point.

        Returns
        -------
        numpy.ndarray
            Fitted values in the order of the observations.
        """
        first, second = self.exponents
        with np.errstate(over="ignore", under="ignore"):
            values: _Floats = np.ldexp(self.center + np.ldexp(fitted, second), first)
        return values[self.positions]


def isotonic_regression(x: ArrayLike, y: ArrayLike, increasing: bool) -> _Floats:
    """Fit the means of equal x with `scipy.optimize.isotonic_regression`.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of the same length.
    increasing : bool
        Whether the fitted values must not decrease; otherwise, they must not increase.

    Returns
    -------
    numpy.ndarray
        One fitted value per observation.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the samples are empty, have different lengths, or a value is not finite.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    # Means of blocks need no centering. It would remove the digits of small values.
    groups = _group(x, y, centered=False)
    solution = scipy.optimize.isotonic_regression(
        groups.means, weights=groups.weights, increasing=increasing
    )
    # The exact result lies in the range of the response, so this removes rounding errors only.
    return np.clip(groups.restore(solution.x), groups.response.min(), groups.response.max())


def convex_regression(x: ArrayLike, y: ArrayLike, convex: bool) -> _Floats:
    """Fit the means of equal x with an active-set method.

    The result is a broken line. The method looks for the points at which it bends, its
    knots, and solves a tridiagonal system for the values at them.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of the same length.
    convex : bool
        Whether the result is convex; otherwise, it is concave.

    Returns
    -------
    numpy.ndarray
        One fitted value per observation.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the samples are empty, have different lengths, or a value is not finite.
    OverflowError
        If a Python integer or a result exceeds the range of double precision.
    axilentra.errors.ConvergenceError
        If the result may be too far from the minimum.
    """
    groups = _group(x, y, centered=True)
    sign = 1.0 if convex else -1.0
    # Underflow is harmless here, whatever `numpy.seterr` says.
    with np.errstate(under="ignore"):
        fitted = sign * _fit_convex(groups.points, sign * groups.means, groups.weights)
    result = groups.restore(fitted)
    check_overflow(result, groups.response)
    return result


def _group(x: ArrayLike, y: ArrayLike, centered: bool) -> _Groups:
    """Sort the observations, average those with equal x, and scale the response.

    Parameters
    ----------
    x, y : array_like
        One-dimensional samples of the same length.
    centered : bool
        Whether to subtract the median of the response.

    Returns
    -------
    _Groups
        Different points with their weights and scaled means.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the samples are empty, have different lengths, or a value is not finite.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    places, response = to_sample(x, "x")[:, 0], to_sample(y, "y")[:, 0]
    if len(places) != len(response):
        raise ValueError("x and y must have the same number of observations")
    check_finite(places, "x")
    check_finite(response, "y")
    # Underflow is harmless here, whatever `numpy.seterr` says.
    with np.errstate(under="ignore"):
        if np.abs(places).max() > 2.0**1022:
            # Only then can a difference of two values overflow. Otherwise, keep x as it is,
            # because halving can make the smallest numbers equal.
            places = places * 0.5
        points, positions, counts = np.unique(places, return_inverse=True, return_counts=True)
        scaled, first = scale_to_unit(response)
        center = np.median(scaled) if centered else np.float64(0)
        # Without the second scaling, a large constant in y would hide the differences.
        scaled, second = scale_to_unit(scaled - center)
        means = np.bincount(positions, scaled) / counts
    return _Groups(
        points, counts.astype(np.float64), means, positions, response, center, (first, second)
    )


def _fit_convex(points: _Floats, target: _Floats, weights: _Floats) -> _Floats:
    """Find the convex values with the smallest weighted squared distance.

    Each step adds knots where the residuals pull the line into a convex bend and removes
    knots with a concave one. It first removes them all at once, and one after another if this
    does not reduce the loss. Without rounding, every step reduces the loss. An equal loss is
    accepted if the set of knots did not occur before, so the loop ends. The bound of the
    loss alone decides whether the result is accepted.

    Parameters
    ----------
    points : numpy.ndarray
        Different values of x in increasing order.
    target : numpy.ndarray
        Values to fit, with magnitudes of at most 1.
    weights : numpy.ndarray
        Weights of at least 1.

    Returns
    -------
    numpy.ndarray
        One fitted value per point.

    Raises
    ------
    axilentra.errors.ConvergenceError
        If the bound of the distance to the smallest loss is too large.
    """
    if len(points) <= 2:
        return target
    total = weights.sum()
    knots = np.array([0, len(points) - 1])
    line = _fit_line(points, target, weights, knots)
    loss = _loss(points, target, weights, knots, line)
    seen = {knots.tobytes()}
    smallest_gap, best = np.inf, (knots, line)
    for _ in range(1000 + 10 * len(points)):
        pulls, gap = _find_pulls(points, target, weights, knots, line)
        if gap < smallest_gap:
            smallest_gap, best = gap, (knots, line)
        new = _choose_knots(pulls, knots, weights)
        if not len(new):
            break
        for quick in (True, False):
            next_knots, next_line = _add_knots(
                points, target, weights, knots, line, new, quick=quick
            )
            next_loss = _loss(points, target, weights, next_knots, next_line)
            if next_loss < loss:
                break
        # Replacing a knot by a very close one can change the loss by less than rounding.
        if next_loss >= loss and (
            next_loss > loss + _ROUNDING * total or next_knots.tobytes() in seen
        ):
            break
        knots, line, loss = next_knots, next_line, next_loss
        seen.add(knots.tobytes())
    # The bound grows with the square root of the weight, because the pulls do.
    if smallest_gap > max(_GAP, _GAP_GROWTH * np.sqrt(total)) * total:
        raise ConvergenceError(
            "the squared error did not reach its minimum; "
            "if some values of x differ by less than their accuracy, round x first"
        )
    return _evaluate(points, *best)


def _choose_knots(pulls: _Floats, knots: _Positions, weights: _Floats) -> _Positions:
    """Choose the point with the strongest pull in every segment.

    Parameters
    ----------
    pulls : numpy.ndarray
        Pull at each point; negative values ask for a knot.
    knots : numpy.ndarray
        Positions of the present knots.
    weights : numpy.ndarray
        Weight of each point.

    Returns
    -------
    numpy.ndarray
        Positions of the new knots. Empty if all pulls are rounding errors.
    """
    segments = _find_segments(len(pulls), knots)
    limits = _SMALLEST_PULL * np.bincount(segments, weights)[segments]
    wanted = np.flatnonzero(pulls < -limits)
    wanted = wanted[np.argsort(pulls[wanted], kind="stable")]
    strongest: _Positions = wanted[np.unique(segments[wanted], return_index=True)[1]]
    return strongest


def _find_segments(count: int, knots: _Positions) -> _Positions:
    """Find the segment between two neighboring knots for each point.

    Parameters
    ----------
    count : int
        Number of points.
    knots : numpy.ndarray
        Positions of the knots, with the first and the last point.

    Returns
    -------
    numpy.ndarray
        Number of the segment, from 0. A knot belongs to the segment on its right, and the
        last point to the last segment.
    """
    lengths = np.diff(knots)
    lengths[-1] += 1
    segments: _Positions = np.repeat(np.arange(len(lengths)), lengths)
    return segments


def _interpolate(points: _Floats, knots: _Positions) -> tuple[_Positions, _Floats, _Floats]:
    """Find the shares of the two neighboring knots in the value at each point.

    Parameters
    ----------
    points : numpy.ndarray
        Different values of x in increasing order.
    knots : numpy.ndarray
        Positions of the knots, with the first and the last point.

    Returns
    -------
    segments : numpy.ndarray
        Number of the segment of each point.
    left, right : numpy.ndarray
        Shares of the knots on the left and on the right.
    """
    segments = _find_segments(len(points), knots)
    start, stop = points[knots[segments]], points[knots[segments + 1]]
    # One minus the other share would lose all digits very close to a knot.
    return segments, (stop - points) / (stop - start), (points - start) / (stop - start)


def _evaluate(points: _Floats, knots: _Positions, line: _Floats) -> _Floats:
    """Compute the values of a broken line.

    Parameters
    ----------
    points : numpy.ndarray
        Different values of x in increasing order.
    knots : numpy.ndarray
        Positions of the knots, with the first and the last point.
    line : numpy.ndarray
        Values at the knots.

    Returns
    -------
    numpy.ndarray
        One value per point.
    """
    segments, left, right = _interpolate(points, knots)
    values: _Floats = left * line[segments] + right * line[segments + 1]
    return values


def _loss(
    points: _Floats, target: _Floats, weights: _Floats, knots: _Positions, line: _Floats
) -> float:
    """Compute half of the weighted squared distance to the target.

    Parameters
    ----------
    points, target, weights : numpy.ndarray
        Points in increasing order, their values and their weights.
    knots : numpy.ndarray
        Positions of the knots.
    line : numpy.ndarray
        Values at the knots.

    Returns
    -------
    float
        Loss.
    """
    return float(0.5 * np.sum(weights * (target - _evaluate(points, knots, line)) ** 2))


def _fit_line(points: _Floats, target: _Floats, weights: _Floats, knots: _Positions) -> _Floats:
    """Fit a broken line with given knots by least squares.

    The unknowns are the values at the knots. The condition number of the tridiagonal
    system is at most the total weight, no matter how close the points are.

    Parameters
    ----------
    points, target, weights : numpy.ndarray
        Points in increasing order, their values and their weights.
    knots : numpy.ndarray
        Positions of the knots, with the first and the last point.

    Returns
    -------
    numpy.ndarray
        Values at the knots.
    """
    segments, left, right = _interpolate(points, knots)
    count = len(knots)
    bands = np.zeros((2, count))
    bands[1] = _add_shares(segments, weights * left * left, weights * right * right, count)
    bands[0, 1:] = np.bincount(segments, weights * left * right, count - 1)
    factor = scipy.linalg.cholesky_banded(bands)
    line = np.zeros(count)
    # The second turn corrects the rounding errors of the first one. They grow with the
    # number of points in a segment.
    for _ in range(2):
        rest = weights * (target - (left * line[segments] + right * line[segments + 1]))
        line += scipy.linalg.cho_solve_banded(
            (factor, False), _add_shares(segments, rest * left, rest * right, count)
        )
    return line


def _add_shares(segments: _Positions, left: _Floats, right: _Floats, count: int) -> _Floats:
    """Add numbers to the two knots at the ends of their segments.

    Parameters
    ----------
    segments : numpy.ndarray
        Number of the segment of each point.
    left, right : numpy.ndarray
        Numbers for the knots on the left and on the right.
    count : int
        Number of knots.

    Returns
    -------
    numpy.ndarray
        One sum per knot.
    """
    sums: _Floats = np.bincount(segments, left, count) + np.bincount(segments + 1, right, count)
    return sums


def _find_pulls(
    points: _Floats, target: _Floats, weights: _Floats, knots: _Positions, line: _Floats
) -> tuple[_Floats, float]:
    """Compute how much a knot at each point would reduce the loss, and bound the loss.

    The pull of a point is the sum of the weighted residuals between its neighboring knots,
    multiplied by a hat: 1 at the point, 0 at the knots, and straight in between. No
    negative pull and no residual along the present line mean that the loss is minimal.

    Parameters
    ----------
    points, target, weights : numpy.ndarray
        Points in increasing order, their values and their weights.
    knots : numpy.ndarray
        Positions of the knots, with the first and the last point.
    line : numpy.ndarray
        Values at the knots. The line is convex, and it is the best one for these knots;
        the bound needs both.

    Returns
    -------
    pulls : numpy.ndarray
        One number per point; 0 at the knots.
    gap : float
        Upper bound of the difference between the loss and the smallest possible loss.
    """
    segments, left, right = _interpolate(points, knots)
    rest = weights * (target - (left * line[segments] + right * line[segments + 1]))
    start, length = knots[:-1] + 1, np.diff(knots) - 1
    before = _sum_segments(rest * right, start, length)
    backwards = _sum_segments(
        (rest * left)[::-1], len(points) - (start + length)[::-1], length[::-1]
    )
    after = backwards[::-1] - rest * left
    inner = np.ones(len(points), dtype=np.bool_)
    inner[knots] = False
    pulls = np.zeros(len(points))
    # A share can only be 0 if the values of x differ by more than 300 orders of magnitude.
    # The bound is then infinite or NaN, so the line is not accepted.
    with np.errstate(divide="ignore", invalid="ignore"):
        pulls[inner] = before[inner] / right[inner] + after[inner] / left[inner]
        strongest = np.zeros(len(length))
        np.maximum.at(strongest, segments, -pulls)
    along = np.abs(_add_shares(segments, rest * left, rest * right, len(knots))).sum()
    size = np.sqrt(np.sum(weights * target * target))
    return pulls, float(2 * size * along + 4 * size * strongest.sum())


def _sum_segments(values: _Floats, start: _Positions, length: _Positions) -> _Floats:
    """Compute cumulative sums that start again in every segment.

    Subtracting the start of one long sum would leave its rounding errors, and the results
    are divided by distances to a knot, which can be tiny. Segments of a similar length are
    therefore summed together as the rows of a table. The number of turns of the loop is the
    logarithm of the longest length, and all tables together hold at most twice the values.

    Parameters
    ----------
    values : numpy.ndarray
        Numbers to add.
    start : numpy.ndarray
        Position of the first value of each segment.
    length : numpy.ndarray
        Number of values of each segment.

    Returns
    -------
    numpy.ndarray
        Sum from the start of the segment to each value; 0 outside of the segments.
    """
    sums = np.zeros(len(values))
    sizes = np.frexp(length)[1]
    for size in np.unique(sizes[length > 0]):
        chosen = np.flatnonzero(sizes == size)
        column = np.arange(length[chosen].max())
        index = start[chosen, np.newaxis] + column
        inside = column < length[chosen, np.newaxis]
        table = np.zeros(index.shape)
        table[inside] = values[index[inside]]
        sums[index[inside]] = np.cumsum(table, axis=1)[inside]
    return sums


def _add_knots(
    points: _Floats,
    target: _Floats,
    weights: _Floats,
    knots: _Positions,
    line: _Floats,
    new: _Positions,
    *,
    quick: bool,
) -> tuple[_Positions, _Floats]:
    """Add knots, then remove knots until the best line for the rest is convex.

    Parameters
    ----------
    points, target, weights : numpy.ndarray
        Points in increasing order, their values and their weights.
    knots : numpy.ndarray
        Positions of the present knots.
    line : numpy.ndarray
        Values of a convex line at the present knots.
    new : numpy.ndarray
        Positions of the points to add.
    quick : bool
        Whether to remove all concave knots at once. This needs fewer turns, but the loss
        can increase. Otherwise, it decreases, apart from rounding.

    Returns
    -------
    knots : numpy.ndarray
        Remaining knots.
    line : numpy.ndarray
        Values of the convex line at them.
    """
    together = np.union1d(knots, new)
    # `numpy.interp` divides by the distances, which overflows for the smallest ones.
    present = _evaluate(points, knots, line)[together]
    knots = together
    while True:
        wanted = _fit_line(points, target, weights, knots)
        after = _find_bends(points[knots], wanted)
        concave = after < 0
        if not concave.any():
            return knots, wanted
        keep = np.ones(len(knots), dtype=np.bool_)
        if quick:
            keep[1:-1] = ~concave
            knots = knots[keep]
            continue
        # Move towards the wanted line until the first bend vanishes, and remove that knot.
        before = np.maximum(_find_bends(points[knots], present), 0)
        shares = np.full(len(after), np.inf)
        shares[concave] = before[concave] / (before[concave] - after[concave])
        share = shares.min()
        present = present + share * (wanted - present)
        keep[1:-1] = shares > share
        knots, present = knots[keep], present[keep]


def _find_bends(places: _Floats, line: _Floats) -> _Floats:
    """Compute how far each inner knot lies below the line between its neighbors.

    Parameters
    ----------
    places : numpy.ndarray
        Values of x at the knots.
    line : numpy.ndarray
        Values at the knots.

    Returns
    -------
    numpy.ndarray
        One number per inner knot; negative if the line is concave there.
    """
    start, middle, stop = places[:-2], places[1:-1], places[2:]
    bends: _Floats = (stop - middle) / (stop - start) * (line[:-2] - line[1:-1]) + (
        middle - start
    ) / (stop - start) * (line[2:] - line[1:-1])
    return bends
