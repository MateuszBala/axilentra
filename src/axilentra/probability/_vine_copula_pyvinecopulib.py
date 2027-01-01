"""Vine copula based on the pyvinecopulib package.

The package selects the model and calculates the functions of each pair. This module checks the
data, walks through the trees, and finds the results that the package cannot calculate accurately.
"""

from __future__ import annotations

from collections.abc import Sequence
from itertools import combinations, count
from typing import Any

import numpy as np
import pyvinecopulib as pv
from numpy.typing import ArrayLike, NDArray

from axilentra.array_tools import to_sample_and_points
from axilentra.probability._copula_tools import check_positions, find_ranks
from axilentra.results import VineCopula, VinePair

_FAMILIES = {
    pv.BicopFamily.indep: "independence",
    pv.BicopFamily.gaussian: "gaussian",
    pv.BicopFamily.student: "student",
    pv.BicopFamily.clayton: "clayton",
    pv.BicopFamily.gumbel: "gumbel",
    pv.BicopFamily.frank: "frank",
    pv.BicopFamily.joe: "joe",
}
# The package can return wrong densities for larger parameters of the Joe and Frank copulas. Its
# search stops at 20 for Gumbel, at 28 for Clayton, and at -35 for Frank, even if the data need a
# parameter beyond this end.
_LARGEST_PARAMETERS = {"joe": 15.0, "gumbel": 19.9, "frank": 20.0, "clayton": 27.9}
_SMALLEST_FRANK_PARAMETER = -34.9
_LARGEST_CORRELATION = 1 - 1e-6
# With fewer rows, the package always selects independence.
_SMALLEST_SAMPLE = 10
# The functions of a pair are not accurate if an argument is closer than this to 0 or 1.
_SMALLEST_DISTANCE = 1e-6
# The second check moves the conditional probabilities by a little. An accurate density hardly
# changes. Close to 0 or 1, the errors of the package are larger, and so is the shift.
_SHIFT = 1e-11
_EDGE = 1e-4
_EDGE_SHIFT = 1e-9
# Two sequences of multipliers without a period, so that they match no symmetry of a model.
_RATIOS = (0.618033988749895, 0.41421356237309515)
_LARGEST_CHANGE = 0.01
_LARGEST_TOTAL_CHANGE = 0.1
# The package replaces the density of a pair below about 1e-308 by this number.
_SMALLEST_LOGARITHM = -300.0


def vine_copula(
    values: ArrayLike, points: ArrayLike, order: Sequence[int], structure: str, criterion: str
) -> VineCopula:
    """Fit a copula for each pair of the structure and compute the density at the points.

    Parameters
    ----------
    values : array_like
        Table with one observation per row and one variable per column.
    points : array_like
        Table with one point per row, from 0 to 1.
    order : sequence of int
        Column numbers in the order of the structure.
    structure : str
        ``"chain"`` or ``"star"``.
    criterion : str
        ``"bic"`` or ``"aic"``.

    Returns
    -------
    VineCopula
        Density at each point, and the fitted pairs.

    Raises
    ------
    TypeError
        If the elements are not supported real numbers.
    ValueError
        If the shapes do not match, the order does not contain each column once, a point is not
        from 0 to 1, or the data do not allow a reliable model.
    OverflowError
        If a Python integer exceeds the range of double precision.
    """
    sample, targets = to_sample_and_points(values, points)
    columns = sample.shape[1]
    if columns < 2:
        raise ValueError(
            "values must have at least two columns: a copula describes the relation of variables"
        )
    if sorted(order) != list(range(columns)):
        raise ValueError(
            f"order must contain each column number from 0 to {columns - 1} once, not {list(order)}"
        )
    check_positions(targets)
    positions = _rank_data(sample) / (len(sample) + 1)
    model = _fit_model(positions, order, structure, criterion)
    pairs = _read_pairs(model, order, structure)

    logarithms, distances, changes = _evaluate_model(model, targets[:, order], structure)
    with np.errstate(over="ignore", under="ignore"):
        density = np.exp(logarithms)
    reliable = (
        (distances >= _SMALLEST_DISTANCE) & (changes <= _LARGEST_CHANGE) & np.isfinite(density)
    )
    logarithms, _, changes = _evaluate_model(model, positions[:, order], structure)
    reliable_sum = changes.sum() <= _LARGEST_TOTAL_CHANGE and logarithms.min() > _SMALLEST_LOGARITHM
    return VineCopula(
        density=np.where(reliable, density, np.nan),
        structure=structure,
        order=tuple(order),
        pairs=pairs,
        log_likelihood=float(logarithms.sum()) if reliable_sum else float("nan"),
        parameter_count=sum(len(pair.parameters) for pair in pairs),
    )


def _rank_data(sample: NDArray[np.float64]) -> NDArray[np.float64]:
    """Compute the ranks and check that they allow a reliable model.

    Parameters
    ----------
    sample : numpy.ndarray
        Table with one observation per row.

    Returns
    -------
    numpy.ndarray
        Ranks within each column. Equal values get the mean of their ranks.

    Raises
    ------
    ValueError
        If there are too few rows, a value is ``NaN``, a column is constant, several columns
        have many equal values, or two columns have nearly the same or the opposite order.
    """
    rows, columns = sample.shape
    if rows < _SMALLEST_SAMPLE:
        raise ValueError(f"values must have at least {_SMALLEST_SAMPLE} rows, not {rows}")
    if np.isnan(sample).any():
        raise ValueError("values must not contain NaN: remove these rows or fill the gaps first")
    ranks = find_ranks(sample)
    repeated = []
    for column in range(columns):
        counts = np.unique(ranks[:, column], return_counts=True)[1]
        if counts.size == 1:
            raise ValueError(
                f"column {column} of values is constant: remove it, because a constant has no "
                "relation to other variables"
            )
        ends = counts[[0, -1]]
        if counts.max() > 0.4 * rows or ends[ends > 1].sum() > 0.3 * rows:
            repeated.append(column)
    if len(repeated) > 1:
        raise ValueError(
            f"columns {_join(repeated)} of values have too many equal values for a reliable "
            "model: use less rounded data, or keep only one of these columns"
        )
    for first, second in combinations(range(columns), 2):
        same = np.mean(ranks[:, first] == ranks[:, second])
        opposite = np.mean(ranks[:, first] + ranks[:, second] == rows + 1)
        if max(same, opposite) > 0.75:
            raise ValueError(
                f"columns {first} and {second} of values have the same or the opposite order in "
                "most rows: remove one of them"
            )
    return ranks


def _join(numbers: Sequence[int]) -> str:
    """Write numbers as a list with commas.

    Parameters
    ----------
    numbers : sequence of int
        Numbers to write.

    Returns
    -------
    str
        Text such as ``"0, 2"``.
    """
    return ", ".join(map(str, numbers))


def _fit_model(
    positions: NDArray[np.float64], order: Sequence[int], structure: str, criterion: str
) -> Any:
    """Select the family and the parameters of each pair with the package.

    All settings are given, so that other defaults of the package do not change the result.

    Parameters
    ----------
    positions : numpy.ndarray
        Ranks divided by the number of rows plus 1.
    order : sequence of int
        Column numbers in the order of the structure.
    structure : str
        ``"chain"`` or ``"star"``.
    criterion : str
        ``"bic"`` or ``"aic"``.

    Returns
    -------
    pyvinecopulib.Vinecop
        Fitted model.
    """
    controls = pv.FitControlsVinecop(
        family_set=list(_FAMILIES),
        selection_criterion=criterion,
        parametric_method="mle",
        preselect_families=False,
        allow_rotations=True,
        num_threads=1,
    )
    # The package numbers the columns from 1, and the centers of a star from the end.
    numbers = [column + 1 for column in order]
    shape = pv.DVineStructure(numbers) if structure == "chain" else pv.CVineStructure(numbers[::-1])
    return pv.Vinecop.from_data(np.asfortranarray(positions), controls, structure=shape)


def _read_pairs(model: Any, order: Sequence[int], structure: str) -> tuple[VinePair, ...]:
    """Describe the fitted pairs and check that the package can calculate them.

    Parameters
    ----------
    model : pyvinecopulib.Vinecop
        Fitted model.
    order : sequence of int
        Column numbers in the order of the structure.
    structure : str
        ``"chain"`` or ``"star"``.

    Returns
    -------
    tuple of VinePair
        Pairs of the first tree, then of the second one, and so on.

    Raises
    ------
    ValueError
        If two variables depend on each other too strongly.
    """
    pairs = []
    for tree, row in enumerate(model.pair_copulas):
        for place, copula in enumerate(row if structure == "chain" else row[::-1]):
            rotation = int(copula.rotation)
            other = order[place + tree + 1]
            if structure == "chain":
                variables, given = (order[place], other), order[place + 1 : place + tree + 1]
            else:
                variables, given = (order[tree], other), order[:tree]
                # The package names the center last, so the two rotations swap.
                rotation = {90: 270, 270: 90}.get(rotation, rotation)
            pair = VinePair(
                variables=variables,
                given=tuple(given),
                family=_FAMILIES[copula.family],
                rotation=rotation,
                parameters=tuple(map(float, copula.parameters.ravel())),
            )
            _check_strength(pair)
            pairs.append(pair)
    return tuple(pairs)


def _check_strength(pair: VinePair) -> None:
    """Reject a pair whose density the package cannot calculate accurately.

    Parameters
    ----------
    pair : VinePair
        Fitted pair.

    Raises
    ------
    ValueError
        If the parameter is beyond the limit of its family.
    """
    if not pair.parameters:
        return
    name = f"columns {pair.variables[0]} and {pair.variables[1]}"
    if pair.given:
        name += f", given column{'s' * (len(pair.given) > 1)} {_join(pair.given)},"
    parameter = pair.parameters[0]
    if pair.family in ("gaussian", "student") and abs(parameter) > _LARGEST_CORRELATION:
        raise ValueError(
            f"{name} carry almost the same information: remove one of them or add rows; "
            "another order or structure may also help"
        )
    limit = _LARGEST_PARAMETERS.get(pair.family, np.inf)
    if parameter < 0:  # Only Frank, because the limit of the correlation is checked above.
        limit = _SMALLEST_FRANK_PARAMETER if pair.family == "frank" else -np.inf
    if abs(parameter) > abs(limit):
        raise ValueError(
            f"{name} depend on each other too strongly for an accurate density: remove one of "
            "them; another order or structure may also help (the best family for this pair is "
            f"{pair.family} with the parameter {parameter:.4g}, and the limit is {limit:g})"
        )


def _evaluate_model(
    model: Any, positions: NDArray[np.float64], structure: str
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """Compute the logarithm of the density and how reliable it is.

    Parameters
    ----------
    model : pyvinecopulib.Vinecop
        Fitted model.
    positions : numpy.ndarray
        Table with one point per row and the columns in the order of the structure.
    structure : str
        ``"chain"`` or ``"star"``.

    Returns
    -------
    logarithms : numpy.ndarray
        Logarithm of the density at each point.
    distances : numpy.ndarray
        Smallest distance of an argument of a pair from 0 or 1.
    changes : numpy.ndarray
        Largest change of the logarithm if the conditional probabilities move by a little.
    """
    logarithms, distances = _walk_trees(model, positions, structure)
    if positions.shape[1] == 2:  # There are no conditional probabilities.
        return logarithms, distances, np.zeros(len(positions))
    shifts = np.where(distances < _EDGE, _EDGE_SHIFT, _SHIFT)
    with np.errstate(invalid="ignore"):
        first, second = (  # vectorization: ok - two steps
            np.abs(_walk_trees(model, positions, structure, shifts, ratio)[0] - logarithms)
            for ratio in _RATIOS
        )
    return logarithms, distances, np.maximum(first, second)


def _walk_trees(
    model: Any,
    positions: NDArray[np.float64],
    structure: str,
    shifts: NDArray[np.float64] | None = None,
    ratio: float = 0.0,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Add the logarithms of the densities of all pairs, tree by tree.

    Parameters
    ----------
    model : pyvinecopulib.Vinecop
        Fitted model.
    positions : numpy.ndarray
        Table with one point per row and the columns in the order of the structure.
    structure : str
        ``"chain"`` or ``"star"``.
    shifts : numpy.ndarray or None, default None
        Distance for each point by which the conditional probabilities move, if it is given.
    ratio : float, default 0.0
        Number that determines the sequence of the multipliers from 0.5 to 1 and their signs.

    Returns
    -------
    logarithms : numpy.ndarray
        Logarithm of the density at each point.
    distances : numpy.ndarray
        Smallest distance of an argument of a pair from 0 or 1.
    """
    logarithms = np.zeros(len(positions))
    distances = np.minimum(positions, 1 - positions).min(axis=1)
    if not len(positions):
        return logarithms, distances
    chain = structure == "chain"
    numbers = count(1)

    def move(values: NDArray[np.float64]) -> NDArray[np.float64]:
        """Move conditional probabilities, and stay between 0 and 1.

        Parameters
        ----------
        values : numpy.ndarray
            Conditional probabilities.

        Returns
        -------
        numpy.ndarray
            Values moved by a part of the shift, or the same values without a shift.
        """
        if shifts is None:
            return values
        part = next(numbers) * ratio % 1
        steps = shifts * (part + 0.5 if part < 0.5 else -part)
        moved = values + steps
        return np.where((moved < 0) | (moved > 1), values - steps, moved)

    # In a star, all pairs of a tree share the center, and the package names it last.
    columns = list(positions.T)
    left = columns[:-1] if chain else columns[:0:-1]
    right = columns[1:] if chain else columns[:1] * (len(columns) - 1)
    for row in model.pair_copulas:  # vectorization: ok - one step per pair
        results = [_evaluate_pair(*arguments) for arguments in zip(row, left, right, strict=True)]
        logarithms += sum(result[0] for result in results)
        left = [result[1] for result in results[:-1]]
        if not left:
            break
        right = [result[2] for result in results[1:]] if chain else [results[-1][1]]
        for values in (*left, *right):
            distances = np.minimum(distances, np.minimum(values, 1 - values))
        left, right = [move(values) for values in left], [move(values) for values in right]
        if not chain:
            right *= len(left)
    return logarithms, distances


def _evaluate_pair(
    copula: Any, first: NDArray[np.float64], second: NDArray[np.float64]
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """Evaluate the copula of one pair.

    Parameters
    ----------
    copula : pyvinecopulib.Bicop
        Copula of the pair.
    first, second : numpy.ndarray
        Arguments, from 0 to 1.

    Returns
    -------
    logarithms : numpy.ndarray
        Logarithm of the density.
    first_given_second : numpy.ndarray
        Probability of a value up to the first argument, if the second one is known.
    second_given_first : numpy.ndarray
        Probability of a value up to the second argument, if the first one is known.
    """
    # The package is accurate only for negative parameters of this family. The reflected copula
    # has the opposite parameter.
    reflect = copula.family == pv.BicopFamily.frank and copula.parameters[0, 0] > 0
    if reflect:
        copula, first = pv.Bicop(copula.family, 0, -copula.parameters), 1 - first
    arguments = np.asfortranarray(np.column_stack([first, second]))
    conditional = copula.hfunc2(arguments)
    with np.errstate(divide="ignore"):
        logarithms = np.log(copula.pdf(arguments))
    return logarithms, 1 - conditional if reflect else conditional, copula.hfunc1(arguments)
