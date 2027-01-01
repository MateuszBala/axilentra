"""Experimental public result types."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Literal

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class OptimizationResult[T]:
    """Represent a successful optimization result.

    This result type is experimental and no optimization method is provided
    yet. Future methods must raise an exception for lack of convergence
    rather than return an unsuccessful instance. Fields cannot be reassigned,
    but a mutable ``value`` is not copied or made immutable.

    Parameters
    ----------
    value : T
        The solution; its type and meaning depend on the method.
    iterations : int
        Non-negative number of iterations performed.
    message : str
        Non-empty description of the outcome.

    Attributes
    ----------
    success : Literal[True]
        Always true: instances represent successful results only.

    Raises
    ------
    TypeError
        If ``iterations`` is not an integer or ``message`` is not a string.
    ValueError
        If ``iterations`` is negative or ``message`` is blank.
    """

    value: T
    iterations: int
    message: str
    success: Literal[True] = field(default=True, init=False)

    def __post_init__(self) -> None:
        """Validate the result's iteration count and message.

        Parameters
        ----------
        self : OptimizationResult
            Result instance to validate.
        """
        if not isinstance(self.iterations, int) or isinstance(self.iterations, bool):
            raise TypeError("iterations must be an integer")
        if self.iterations < 0:
            raise ValueError("iterations must be non-negative")
        if not isinstance(self.message, str):
            raise TypeError("message must be a string")
        if not self.message.strip():
            raise ValueError("message must not be blank")


@dataclass(frozen=True, slots=True, eq=False)
class SingularValueDecomposition:
    """Hold the singular value decomposition of a matrix.

    For a matrix with ``m`` rows and ``n`` columns, there are ``k = min(m, n)``
    singular values. The matrix equals
    ``(left_vectors * singular_values) @ right_vectors.T``, up to rounding.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the arrays are mutable. Compare the arrays, not
    the results: two results are equal only if they are the same object.

    Parameters
    ----------
    left_vectors : numpy.ndarray
        Left singular vectors as the columns of an array with shape ``(m, k)``.
    singular_values : numpy.ndarray
        The ``k`` singular values, from the largest to the smallest.
    right_vectors : numpy.ndarray
        Right singular vectors as the columns of an array with shape ``(n, k)``.
        `numpy.linalg.svd` returns them as rows instead.
    """

    left_vectors: NDArray[np.float64]
    singular_values: NDArray[np.float64]
    right_vectors: NDArray[np.float64]


@dataclass(frozen=True, slots=True, eq=False)
class PrincipalComponentAnalysis:
    """Hold the principal components of a table.

    For ``n`` observations of ``p`` variables, there are ``k = min(n, p)``
    components, ordered from the largest variance to the smallest. The table
    equals ``mean + scores @ components.T``, up to rounding. To keep only the
    first components, select the first columns of ``components`` and ``scores``.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the arrays are mutable. Compare the arrays, not
    the results: two results are equal only if they are the same object.

    Parameters
    ----------
    mean : numpy.ndarray
        Mean of each variable, with shape ``(p,)``.
    components : numpy.ndarray
        Directions of the components as the columns of an array with shape
        ``(p, k)``. They have length 1 and are perpendicular to one another.
    variances : numpy.ndarray
        Variance of the data along each component, with shape ``(k,)``.
    variance_shares : numpy.ndarray
        Each variance divided by the sum of all variances, with shape ``(k,)``.
        ``NaN`` if all variables are constant.
    scores : numpy.ndarray
        Coordinates of the observations along the components, with shape
        ``(n, k)``.
    """

    mean: NDArray[np.float64]
    components: NDArray[np.float64]
    variances: NDArray[np.float64]
    variance_shares: NDArray[np.float64]
    scores: NDArray[np.float64]


@dataclass(frozen=True, slots=True, eq=False)
class QuantileRegression:
    """Hold a linear model for a quantile of the response.

    For a table ``x`` with one observation per row, the model predicts
    ``intercept + x @ coefficients``.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the array is mutable. Compare the fields, not the
    results: two results are equal only if they are the same object.

    Parameters
    ----------
    intercept : float
        Prediction if all variables are 0, in the units of the response.
    coefficients : numpy.ndarray
        Change of the prediction per unit of each variable, with one element
        per variable.
    """

    intercept: float
    coefficients: NDArray[np.float64]


@dataclass(frozen=True, slots=True, eq=False)
class LedoitWolfCovariance:
    """Hold a covariance matrix that was moved towards a multiple of the identity.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the arrays are mutable. Compare the arrays, not
    the results: two results are equal only if they are the same object.

    Parameters
    ----------
    covariance : numpy.ndarray
        Estimated covariance matrix with one row and column per variable.
    shrinkage : float
        Weight of the multiple of the identity, between 0 and 1. The weight of
        the covariance matrix of the sample is ``1 - shrinkage``.
    """

    covariance: NDArray[np.float64]
    shrinkage: float


@dataclass(frozen=True, slots=True, eq=False)
class MinimumCovarianceDeterminant:
    """Hold a location and a covariance matrix that outliers hardly affect.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the arrays are mutable. Compare the arrays, not
    the results: two results are equal only if they are the same object.

    Parameters
    ----------
    location : numpy.ndarray
        Center of the data, with one element per variable.
    covariance : numpy.ndarray
        Covariance matrix with one row and column per variable.
    distances : numpy.ndarray
        Distance of each observation from the center, measured with the
        covariance matrix. Large values indicate outliers.
    support : numpy.ndarray
        For each observation, whether it was used for ``location`` and
        ``covariance``.
    """

    location: NDArray[np.float64]
    covariance: NDArray[np.float64]
    distances: NDArray[np.float64]
    support: NDArray[np.bool_]


@dataclass(frozen=True, slots=True, eq=False)
class RobustPrincipalComponentAnalysis:
    """Hold a matrix as the sum of a part of low rank and a sparse part.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the arrays are mutable. Compare the arrays, not
    the results: two results are equal only if they are the same object.

    Parameters
    ----------
    low_rank : numpy.ndarray
        Part of low rank, with the shape of the data.
    sparse : numpy.ndarray
        Errors in single elements, with the shape of the data. Elements without an
        error are exactly 0.
    """

    low_rank: NDArray[np.float64]
    sparse: NDArray[np.float64]


@dataclass(frozen=True, slots=True, eq=False)
class NonnegativeMatrixFactorization:
    """Hold a table as a sum of nonnegative parts.

    For ``n`` observations of ``p`` variables and ``k`` components, the table is
    approximately ``scores @ components.T``.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the arrays are mutable. Compare the arrays, not
    the results: two results are equal only if they are the same object.

    Parameters
    ----------
    scores : numpy.ndarray
        Amount of each component in each observation, with shape ``(n, k)`` and
        the units of the data.
    components : numpy.ndarray
        Components as the columns of an array with shape ``(p, k)``. Each has
        length 1. Rarely, an unused one contains only zeros.
    """

    scores: NDArray[np.float64]
    components: NDArray[np.float64]


@dataclass(frozen=True, slots=True, eq=False)
class GraphicalLasso:
    """Hold a covariance matrix whose inverse contains zeros.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the arrays are mutable. Compare the arrays, not
    the results: two results are equal only if they are the same object.

    Parameters
    ----------
    covariance : numpy.ndarray
        Covariance matrix, the inverse of ``precision``.
    precision : numpy.ndarray
        Inverse covariance matrix. A 0 means that two variables have no linear
        relation once the other variables are known, according to the estimate.
    """

    covariance: NDArray[np.float64]
    precision: NDArray[np.float64]


@dataclass(frozen=True, slots=True, eq=False)
class GaussianMixture:
    """Hold a mixture of normal distributions with independent variables.

    There are ``k`` components for ``n`` observations of ``d`` variables. The
    components are ordered from the largest weight to the smallest.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the arrays are mutable. Compare the arrays, not
    the results: two results are equal only if they are the same object.

    Parameters
    ----------
    weights : numpy.ndarray
        Share of each component, with shape ``(k,)``. The sum is 1.
    means : numpy.ndarray
        Mean of each component, with shape ``(k, d)``.
    variances : numpy.ndarray
        Variance of each variable in each component, with shape ``(k, d)``.
    responsibilities : numpy.ndarray
        Probability that an observation belongs to a component, with shape
        ``(n, k)``. Each row has the sum 1.
    log_likelihood : float
        Natural logarithm of the density of all observations.
    """

    weights: NDArray[np.float64]
    means: NDArray[np.float64]
    variances: NDArray[np.float64]
    responsibilities: NDArray[np.float64]
    log_likelihood: float


@dataclass(frozen=True, slots=True, eq=False)
class IndependentComponentAnalysis:
    """Hold sources that are as independent as possible and their mixture.

    For ``n`` observations of ``d`` variables, there are ``d`` sources. The
    table equals ``mean + sources @ mixing.T``, up to rounding. The sources are
    ordered: those that differ most from normal data come first.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the arrays are mutable. Compare the arrays, not
    the results: two results are equal only if they are the same object.

    Parameters
    ----------
    mean : numpy.ndarray
        Mean of each variable, with shape ``(d,)``.
    mixing : numpy.ndarray
        Effect of each source on the variables, as the columns of an array with
        shape ``(d, d)``.
    unmixing : numpy.ndarray
        Inverse of ``mixing``. The sources of other observations are
        ``(values - mean) @ unmixing.T``.
    sources : numpy.ndarray
        Value of each source for each observation, with shape ``(n, d)``. Each
        column has the mean 0 and the variance 1, with the divisor ``n``.
    """

    mean: NDArray[np.float64]
    mixing: NDArray[np.float64]
    unmixing: NDArray[np.float64]
    sources: NDArray[np.float64]


@dataclass(frozen=True, slots=True, eq=False)
class LocalPolynomialBandwidth:
    """Hold the selected bandwidth and the prediction errors of all candidates.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the array is mutable. Compare the fields, not the
    results: two results are equal only if they are the same object.

    Parameters
    ----------
    bandwidth : float
        Selected bandwidth, in the units of ``x``.
    prediction_errors : numpy.ndarray
        Root mean square prediction error of each candidate in the given order, in the
        units of the response. Infinity marks a bandwidth that leaves an observation
        without enough neighbors.
    """

    bandwidth: float
    prediction_errors: NDArray[np.float64]


@dataclass(frozen=True, slots=True, eq=False)
class BayesianModelAveraging:
    """Hold the weights of models and their combined prediction.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the arrays are mutable. Compare the fields, not the
    results: two results are equal only if they are the same object.

    Parameters
    ----------
    weights : numpy.ndarray
        Probability of each model after the data, with the sum 1.
    mean : float or numpy.ndarray
        Mean of the combined prediction: one number, or one number for each row of a
        table of means.
    variance : float or numpy.ndarray
        Variance of the combined prediction, in the same form.
    """

    weights: NDArray[np.float64]
    mean: float | NDArray[np.float64]
    variance: float | NDArray[np.float64]


@dataclass(frozen=True, slots=True, eq=False)
class Interval:
    """Hold the ends of one closed interval or of several.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but arrays are mutable. Compare the fields, not the
    results: two results are equal only if they are the same object.

    Parameters
    ----------
    lower : float or numpy.ndarray
        Lower end of the interval, or of each interval. ``NaN`` in both fields marks an
        interval without any number.
    upper : float or numpy.ndarray
        Upper end, in the same form.
    """

    lower: float | NDArray[np.float64]
    upper: float | NDArray[np.float64]


@dataclass(frozen=True, slots=True, eq=False)
class PolynomialChaosBasis:
    """Hold the polynomials of a polynomial chaos expansion.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the arrays are mutable. Compare the arrays, not the
    results: two results are equal only if they are the same object.

    Parameters
    ----------
    values : numpy.ndarray
        Value of each polynomial at each point, with one row per point and one column
        per polynomial.
    degrees : numpy.ndarray
        Degrees of each polynomial, with one row per polynomial, in the order of the
        columns of ``values``, and one column per variable. The elements are integers.
    """

    values: NDArray[np.float64]
    degrees: NDArray[np.int64]


@dataclass(frozen=True, slots=True, eq=False)
class DempsterShaferCombination:
    """Hold the combined evidence of several sources about the possible outcomes.

    This result type is experimental and may change between releases. Fields
    cannot be reassigned, but the arrays are mutable. Compare the fields, not the
    results: two results are equal only if they are the same object.

    The position ``j`` in each array stands for a set of outcomes: the outcome ``i`` belongs
    to it if the bit ``i`` of ``j`` is 1. For the outcome ``i`` alone, use the position
    ``2**i``.

    Parameters
    ----------
    masses : numpy.ndarray
        Part of the evidence that points to each set and to nothing more precise. The sum
        is 1, or that of the input for a single source, and the empty set has 0.
    belief : numpy.ndarray
        Evidence for each set: the sum of the masses of all its subsets.
    plausibility : numpy.ndarray
        Evidence that does not exclude each set: the sum of the masses of all sets with a
        common outcome.
    conflict : float
        Part of the evidence, from 0 to 1, that was removed because the sources contradict
        each other.
    """

    masses: NDArray[np.float64]
    belief: NDArray[np.float64]
    plausibility: NDArray[np.float64]
    conflict: float


@dataclass(frozen=True, slots=True)
class VinePair:
    """Describe how two variables depend on each other in a vine copula.

    This result type is experimental and may change between releases.

    Parameters
    ----------
    variables : tuple of int
        Column numbers of the two variables, in the order of the model. In a star, the first one
        is the center.
    given : tuple of int
        Columns whose influence has been removed. It is empty for a pair that the model describes
        directly.
    family : str
        Family of the copula: ``"independence"``, ``"gaussian"``, ``"student"``, ``"clayton"``,
        ``"gumbel"``, ``"frank"``, or ``"joe"``.
    rotation : int
        Angle by which the density is rotated. For positions ``u`` and ``v`` of the two variables,
        the density is ``c(u, v)`` for 0, ``c(1 - u, v)`` for 90, ``c(1 - u, 1 - v)`` for 180, and
        ``c(u, 1 - v)`` for 270. Only Clayton, Gumbel, and Joe copulas are rotated.
    parameters : tuple of float
        Parameters of the family: none for independence, the correlation for ``"gaussian"``, the
        correlation and the degrees of freedom for ``"student"``, and one parameter that grows
        with the strength of the relation for the others.
    """

    variables: tuple[int, int]
    given: tuple[int, ...]
    family: str
    rotation: int
    parameters: tuple[float, ...]


@dataclass(frozen=True, slots=True, eq=False)
class VineCopula:
    """Hold a model of the dependence of several variables, and its density.

    This result type is experimental and may change between releases. Fields cannot be
    reassigned, but the array is mutable. Compare the arrays, not the results: two results are
    equal only if they are the same object.

    Parameters
    ----------
    density : numpy.ndarray
        Density of the copula at each point, and ``NaN`` where it cannot be calculated accurately.
    structure : str
        ``"chain"`` or ``"star"``.
    order : tuple of int
        Column numbers in the order of the structure: neighbors in a chain, or the centers of a
        star one after the other.
    pairs : tuple of VinePair
        One entry for each pair of variables. First come the pairs that the model describes
        directly, then those with one given variable, and so on.
    log_likelihood : float
        Natural logarithm of the density of all observations, at their positions. It is ``NaN`` if
        the sum is unreliable.
    parameter_count : int
        Number of parameters of all pairs. For ``n`` rows, BIC is
        ``parameter_count * log(n) - 2 * log_likelihood``, and AIC is
        ``2 * parameter_count - 2 * log_likelihood``.
    """

    density: NDArray[np.float64]
    structure: str
    order: tuple[int, ...]
    pairs: tuple[VinePair, ...]
    log_likelihood: float
    parameter_count: int


@dataclass(frozen=True, slots=True, eq=False)
class MarkovChainSample:
    """Hold draws from the posterior distribution of a model, and how reliable they are.

    This result type is experimental and may change between releases. Fields cannot be
    reassigned, but the dictionaries and arrays are mutable.

    The keys of all dictionaries are the names of the variables of the model: first the unknown
    variables, then the values that the model derives from them with ``pymc.Deterministic``.

    Parameters
    ----------
    draws : dict of str to numpy.ndarray
        Draws of each variable, with the shape ``(chains, draws, *shape of the variable)``.
    divergences : numpy.ndarray
        Booleans with the shape ``(chains, draws)``. ``True`` marks a step whose calculation
        failed. Even a few can mean that a part of the distribution is missing.
    convergence_ratios : dict of str to numpy.ndarray
        R-hat of each element of a variable. It compares the chains with each other and is close
        to 1 if they agree. It is ``NaN`` for a derived value that is constant or not finite.
    effective_sizes : dict of str to numpy.ndarray
        Number of independent draws that would be equally accurate. It is the smaller one of two
        numbers, for the center and for the ends of the distribution.
    standard_errors : dict of str to numpy.ndarray
        Standard error of the mean of the draws. It comes only from the limited number of draws,
        and says how many digits of the mean are reliable.
    """

    draws: dict[str, NDArray[Any]]
    divergences: NDArray[np.bool_]
    convergence_ratios: dict[str, NDArray[np.float64]]
    effective_sizes: dict[str, NDArray[np.float64]]
    standard_errors: dict[str, NDArray[np.float64]]


@dataclass(frozen=True, slots=True, eq=False)
class HierarchicalNormalModel:
    """Hold draws from the posterior distribution of a hierarchical normal model.

    This result type is experimental and may change between releases. Fields cannot be
    reassigned, but the arrays are mutable. The same row of all arrays belongs together.

    Parameters
    ----------
    mean : numpy.ndarray
        Draws of the mean of all possible groups, with the shape ``(draws,)``.
    spread : numpy.ndarray
        Draws of the standard deviation of the true effects between groups, with the shape
        ``(draws,)``.
    effects : numpy.ndarray
        Draws of the true effect of each group, with the shape ``(draws, groups)``.
    spread_scale : float
        Expected spread that was used: the one of the caller, or the one from the data.
    effective_size : float
        Number of independent draws that would be equally accurate, from all internal draws. It is
        the smaller one of the numbers for ``mean`` and ``spread``.
    """

    mean: NDArray[np.float64]
    spread: NDArray[np.float64]
    effects: NDArray[np.float64]
    spread_scale: float
    effective_size: float


@dataclass(frozen=True, slots=True, eq=False)
class GaussianVariationalInference:
    """Hold an approximation of the posterior distribution of a model, and how good it is.

    This result type is experimental and may change between releases. Fields cannot be
    reassigned, but the dictionaries and arrays are mutable.

    The keys of all dictionaries are the names of the variables of the model: first the unknown
    variables, then the values that the model derives from them with ``pymc.Deterministic``.

    Parameters
    ----------
    means : dict of str to numpy.ndarray
        Mean of each variable in the approximation.
    standard_deviations : dict of str to numpy.ndarray
        Standard deviation of each variable in the approximation.
    draws : dict of str to numpy.ndarray
        Independent draws from the approximation, with the shape
        ``(draws, *shape of the variable)``.
    lower_bounds : numpy.ndarray
        Noisy estimate of the lower bound of the log evidence after each iteration, with the shape
        ``(iterations,)``. A plot shows whether the curve has become flat.
    correction : float
        Largest change of a mean or standard deviation of a variable of the model if the draws are
        weighted by the exact density, as a share of the standard deviation. Small is good. A
        large error can be larger than this number. It does not cover quantities that you calculate
        from ``draws``.
    pareto_shape : float
        Shape of the distribution of the weights, k-hat. Above 0.7, the approximation can miss a
        part of the distribution.
    relative_effective_size : float
        How equal the weights are, from 0 to 1. It is 1 if the approximation is exact.
    """

    means: dict[str, NDArray[np.float64]]
    standard_deviations: dict[str, NDArray[np.float64]]
    draws: dict[str, NDArray[Any]]
    lower_bounds: NDArray[np.float64]
    correction: float
    pareto_shape: float
    relative_effective_size: float


@dataclass(frozen=True, slots=True, repr=False)
class Distribution:
    """Describe a continuous distribution of one variable.

    This result type is experimental and may change between releases. Create a distribution
    with a function such as `axilentra.probability.student_t_distribution`, which checks the
    parameters. This class checks only the structure of its fields: if you create it yourself,
    wrong parameters can give wrong results without an error. Pass the distribution to
    `axilentra.probability.distribution_density`, `axilentra.probability.distribution_cumulative`,
    or `axilentra.probability.distribution_quantile`.

    Two distributions are equal if the function, all parameters, and the backend are the
    same. Different functions can describe the same distribution, but their results are not
    equal. A distribution can be copied, pickled, and used as a key of a dictionary. A pickled
    distribution may not work with another version of Axilentra.

    Parameters
    ----------
    name : str
        Name of the function that creates the distribution.
    items : tuple of tuple
        Name and value of each parameter, in the order of the function. A value is a
        ``float``, a string, or another distribution.
    backend : str
        Name of the backend that does the calculations.

    Raises
    ------
    TypeError
        If a field has the wrong type.
    ValueError
        If ``name`` does not end with ``"_distribution"``, a parameter is repeated, or a
        number is not finite.
    """

    name: str
    items: tuple[tuple[str, float | str | Distribution], ...]
    backend: str

    def __post_init__(self) -> None:
        """Validate the structure of the fields.

        Parameters
        ----------
        self : Distribution
            Distribution to validate.
        """
        for text, field_name in ((self.name, "name"), (self.backend, "backend")):
            if not isinstance(text, str):
                raise TypeError(f"{field_name} must be a string")
        if not self.name.endswith("_distribution"):
            raise ValueError(f"{self.name!r} is not the name of a distribution")
        if not isinstance(self.items, tuple) or not all(
            isinstance(pair, tuple) and len(pair) == 2 and isinstance(pair[0], str)
            for pair in self.items
        ):
            raise TypeError("items must be a tuple of pairs of a name and a value")
        if len(dict(self.items)) != len(self.items):
            raise ValueError("items must not repeat the name of a parameter")
        for parameter, value in self.items:
            if type(value) is float:
                if not math.isfinite(value):
                    raise ValueError(f"{parameter} must be finite, not {value}")
            elif not isinstance(value, str | Distribution):
                raise TypeError(f"{parameter} must be a float, a string, or a Distribution")

    @property
    def parameters(self) -> dict[str, float | str | Distribution]:
        """Return the value of each parameter by its name.

        Parameters
        ----------
        self : Distribution
            Distribution to describe.

        Returns
        -------
        dict
            New dictionary, so changing it does not change the distribution.
        """
        return dict(self.items)

    def __repr__(self) -> str:
        """Return the call that creates the distribution.

        Parameters
        ----------
        self : Distribution
            Distribution to describe.

        Returns
        -------
        str
            Python code of the call.
        """
        parameters = "".join(f"{parameter}={value!r}, " for parameter, value in self.items)
        return f"{self.name}({parameters}backend={self.backend!r})"
