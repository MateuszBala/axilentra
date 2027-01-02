"""Shared parts of the backends that use PyMC.

PyMC is imported only inside functions, so that tests without PyMC can import this module.
"""

from __future__ import annotations

import logging
import os
import threading
import warnings
from collections.abc import Callable, Iterable, Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from axilentra._warnings import hide_warnings
from axilentra.errors import ConvergenceError, ConvergenceWarning

# Limits of Vehtari et al. (2021) for a warning.
_LARGEST_RATIO = 1.01
_SMALLEST_EFFECTIVE_SIZE = 400
# Above this ratio, the draws are not returned as a result. The limit comes from our own trials.
_LARGEST_RATIO_OF_RESULT = 1.1

_PACKAGE = str(Path(__file__).parents[1])

# PyTensor changes settings of the whole program while it compiles a model, and then restores them.
# If two threads overlapped, the second one would restore the temporary settings of the first.
# PyTensor would then stay in a mode without machine code, which is several times slower.
_LOCK = threading.RLock()


def _renew_lock() -> None:
    """Replace the lock in a copied process, where the thread that holds it does not exist.

    The copy keeps the temporary settings of this thread.
    """
    global _LOCK
    _LOCK = threading.RLock()


if hasattr(os, "register_at_fork"):
    os.register_at_fork(after_in_child=_renew_lock)


@contextmanager
def exact_arithmetic() -> Iterator[None]:
    """Make the calculations of PyTensor repeatable in a block, for one thread at a time.

    With the setting `fastmath` of numba, the last bits of a result depend on whether the machine
    code is new or comes from the cache. The block also hides the floating-point warnings of NumPy
    for this thread, because PyMC itself has harmless underflows.

    Other threads wait at the start of their block, for minutes if a model is large. So do not
    start this block while you hold another lock.

    Yields
    ------
    None
        Nothing.
    """
    import pytensor

    with _LOCK:
        before = pytensor.config.numba__fastmath
        try:
            pytensor.config.numba__fastmath = False
            with np.errstate(all="ignore"):
                yield
        finally:
            pytensor.config.numba__fastmath = before


@contextmanager
def hide_log(name: str) -> Iterator[None]:
    """Hide the messages of one logger in a block, only for the current thread.

    Parameters
    ----------
    name : str
        Name of the logger.

    Yields
    ------
    None
        Nothing.
    """
    thread = threading.get_ident()

    def keep(record: logging.LogRecord) -> bool:
        """Keep the messages of other threads.

        Parameters
        ----------
        record : logging.LogRecord
            Message to judge.

        Returns
        -------
        bool
            Whether another thread wrote the message.
        """
        return record.thread != thread

    logger = logging.getLogger(name)
    logger.addFilter(keep)
    try:
        yield
    finally:
        logger.removeFilter(keep)


def warn_of_convergence(reasons: list[str], advice: str) -> None:
    """Give one warning with all reasons, at the line of the caller of the library.

    Parameters
    ----------
    reasons : list of str
        What was noticed; without reasons, there is no warning.
    advice : str
        What may help, without a period at the end.
    """
    if reasons:
        warnings.warn(
            f"{'; '.join(reasons)}. {advice}", ConvergenceWarning, skip_file_prefixes=(_PACKAGE,)
        )


def failure(problem: str, reasons: list[str], advice: str, result: object) -> ConvergenceError:
    """Create the error for a result that is not usable.

    Parameters
    ----------
    problem : str
        What is not usable, without a colon at the end.
    reasons : list of str
        What was noticed.
    advice : str
        What may help, without a period at the end.
    result : object
        Result to look at.

    Returns
    -------
    ConvergenceError
        Error that contains the result and says where it is.
    """
    return ConvergenceError(
        f"{problem}: {'; '.join(reasons)}. {advice}. The attribute 'result' of this error contains "
        "the result, to find out what went wrong",
        result=result,
    )


def find_hint(model: Any) -> str:
    """Return a sentence for messages about a model without data, and otherwise nothing.

    Parameters
    ----------
    model : pymc.Model
        Model given by the caller.

    Returns
    -------
    str
        Empty text, or a sentence that continues a text without a period.
    """
    if model.observed_RVs or model.potentials:
        return ""
    return (
        ". The model has no data, so check whether the argument 'observed' of a variable is missing"
    )


def _check_variables(model: Any) -> None:
    """Require continuous unknown variables.

    Parameters
    ----------
    model : pymc.Model
        Model given by the caller.

    Raises
    ------
    ValueError
        If the model has no unknown variables, or a discrete one.
    """
    if not model.free_RVs:
        raise ValueError("model has no unknown variables")
    discrete = [v.name for v in model.free_RVs if np.dtype(v.dtype).kind != "f"]
    if discrete:
        message = f"model has discrete unknown variables: {', '.join(discrete)}"
        hint = find_hint(model)
        if any(name.endswith("_unobserved") for name in discrete):
            message += ". PyMC adds a variable '..._unobserved' for missing (NaN) data; remove them"
        elif hint:
            message += hint
        else:
            message += ". Sum the density over their values, for example with pymc.Mixture"
        raise ValueError(message)


def _check_start(model: Any) -> None:
    """Require unknown numbers, and a density that can be calculated.

    Parameters
    ----------
    model : pymc.Model
        Model with continuous unknown variables.

    Raises
    ------
    ValueError
        If there are no unknown numbers, or if shapes do not fit together.
    """
    try:
        start = model.initial_point()
        model.point_logps(start)
    except Exception as error:  # PyTensor has several classes for this, without a common base
        raise _shape_error(error) from error
    if not sum(np.size(value) for value in start.values()):
        raise ValueError("all unknown variables of model are empty")


def describe_start(model: Any) -> str:
    """Name the variables that make the start of a checked model impossible.

    The no-U-turn sampler moves the start at random, so it can often use such a model.

    Parameters
    ----------
    model : pymc.Model
        Model that passed `check_model`.

    Returns
    -------
    str
        Message for an error, or an empty text if the density is finite at the start.
    """
    with exact_arithmetic(), hide_warnings():
        values = model.point_logps(model.initial_point())
    wrong = [name for name, value in values.items() if not np.isfinite(value)]
    if not wrong:
        return ""
    return (
        f"the density of model is not finite at the start because of {', '.join(wrong)}. Check "
        "that the data are possible, and that no standard deviation is 0 or negative, or choose "
        "another start with the argument initval of a variable"
    )


def _shape_error(error: Exception) -> ValueError:
    """Create the error for a density that cannot be calculated.

    Parameters
    ----------
    error : Exception
        Error of PyTensor.

    Returns
    -------
    ValueError
        Error with the first line of the original text, which names the shapes.
    """
    first = (str(error).splitlines() or [type(error).__name__])[0]
    return ValueError(
        f"the density of model cannot be calculated. PyTensor says: {first.rstrip('.')}. A "
        "frequent reason is that the data and the variables have shapes that do not fit together"
    )


def check_model(model: object) -> None:
    """Require a PyMC model with continuous unknown variables and a density with a slope.

    Parameters
    ----------
    model : object
        Model given by the caller.

    Raises
    ------
    TypeError
        If it is not a PyMC model.
    ValueError
        If it has no unknown numbers, if one is discrete, or if the density cannot be calculated,
        has no derivative, does not depend on one of the variables, or is random.
    """
    import pymc as pm
    import pytensor
    from pytensor.graph.traversal import ancestors
    from pytensor.tensor.random.type import RandomType

    if not isinstance(model, pm.Model):
        raise TypeError(f"model must be a pymc.Model, not {type(model).__name__}")
    _check_variables(model)
    with exact_arithmetic(), hide_warnings():
        try:
            density = model.logp()
        except Exception as error:  # as in _check_start
            raise _shape_error(error) from error
        try:
            slopes = pytensor.grad(
                density,
                model.value_vars,
                disconnected_inputs="ignore",
                return_disconnected="none",
            )
        except Exception as error:  # as in _check_start
            raise ValueError("the density of model has no derivative") from error
        free = [v.name for v, slope in zip(model.free_RVs, slopes, strict=True) if slope is None]
        if free:
            raise ValueError(
                f"the density of model does not depend on {', '.join(free)}. Give a prior "
                "distribution other than pymc.Flat, or connect the variable with the data"
            )
        if any(isinstance(part.type, RandomType) for part in ancestors([density])):
            raise ValueError(
                "the density of model is random, for example because of pymc.Minibatch. Use all "
                "data"
            )
        _check_start(model)


# Advice if only derived values are undefined. A comparison with NaN, for example, gives False.
UNDEFINED_ADVICE = (
    "Values that are calculated from such a value can be wrong, too. The checks found no problem "
    "with the other values"
)


def describe_undefined(
    values: Mapping[str, NDArray[Any]], names: Iterable[str], axes: int, *, draws: str = "draws"
) -> list[str]:
    """Describe the derived values that are infinite or ``NaN`` in some draws.

    Parameters
    ----------
    values : mapping of str to numpy.ndarray
        Draws of each variable.
    names : iterable of str
        Derived values to judge.
    axes : int
        Number of leading axes that count the draws.
    draws : str, default "draws"
        Name of the draws in the message.

    Returns
    -------
    list of str
        One reason for a warning for each such value.
    """
    return [
        f"the derived value {name!r} is infinite or NaN in {count} of "
        f"{np.prod(values[name].shape[:axes])} {draws}, so check its formula"
        for name, count in find_undefined(values, names, axes).items()
    ]


def find_undefined(
    values: Mapping[str, NDArray[Any]], names: Iterable[str], axes: int
) -> dict[str, int]:
    """Count the draws in which a variable is infinite or ``NaN``.

    Parameters
    ----------
    values : mapping of str to numpy.ndarray
        Draws of each variable.
    names : iterable of str
        Variables to judge.
    axes : int
        Number of leading axes that count the draws. The others belong to the variable.

    Returns
    -------
    dict of str to int
        Number of such draws for each variable that has any.
    """
    counts = {}
    for name in names:  # vectorization: ok - the variables have different shapes
        finite = np.isfinite(values[name])
        count = int((~finite.all(axis=tuple(range(axes, finite.ndim)))).sum())
        if count:
            counts[name] = count
    return counts


class _InterruptedChain(Exception):
    """Stop all chains after Ctrl+C.

    PyMC catches `KeyboardInterrupt`, ends only the current chain, and starts the next one.
    """


def run_chains(
    model: Any, draws: int, *, warmup: int, chains: int, target_accept: float, seed: int
) -> tuple[dict[str, NDArray[Any]], NDArray[np.bool_]]:
    """Draw with the no-U-turn sampler of PyMC, in one process and without any output.

    Parameters
    ----------
    model : pymc.Model
        Checked model.
    draws : int
        Number of draws of each chain.
    warmup : int
        Number of earlier steps of each chain that only adapt the sampler.
    chains : int
        Number of chains.
    target_accept : float
        Aim for the average acceptance probability, between 0 and 1.
    seed : int
        Non-negative seed of any size.

    Returns
    -------
    values : dict of str to numpy.ndarray
        Draws of each variable with the shape ``(chains, draws, *shape of the variable)``.
    divergences : numpy.ndarray
        Booleans with the shape ``(chains, draws)``.

    Raises
    ------
    ValueError
        If the density is not finite at the start.
    KeyboardInterrupt
        If the user stopped the calculation.
    """
    import pymc as pm
    from pymc.exceptions import SamplingError

    counts = [0] * chains

    def count_steps(trace: object, draw: Any) -> None:
        """Count the steps, and stop if the previous chain is incomplete.

        Parameters
        ----------
        trace : object
            Draws so far; not used.
        draw : Any
            Description of the last step by PyMC.
        """
        if counts[draw.chain] == 0 and any(0 < n < warmup + draws for n in counts):
            raise _InterruptedChain
        counts[draw.chain] += 1

    try:
        with exact_arithmetic():
            tree = pm.sample(
                draws,
                tune=warmup,
                chains=chains,
                cores=1,
                random_seed=np.random.default_rng(seed),
                model=model,
                nuts_sampler="pymc",  # the default would use nutpie if it is installed
                target_accept=target_accept,
                progressbar=False,
                quiet=True,
                compute_convergence_checks=False,
                callback=count_steps,
            )
    except _InterruptedChain:
        raise KeyboardInterrupt from None
    except SamplingError as error:
        reason = describe_start(model) or f"the sampler finds no possible start: {error}"
        raise ValueError(reason) from error
    if counts != [warmup + draws] * chains:
        raise KeyboardInterrupt
    variables = [*model.free_RVs, *model.deterministics]
    values = {v.name: np.array(tree["posterior"][v.name].values) for v in variables}
    return values, np.array(tree["sample_stats"]["diverging"].values, dtype=bool)


def diagnose_chains(
    values: NDArray[Any],
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """Measure how well the chains agree, and how accurate their mean is.

    Parameters
    ----------
    values : numpy.ndarray
        Draws of one variable with the shape ``(chains, draws, *shape of the variable)``.

    Returns
    -------
    ratio : numpy.ndarray
        R-hat of each element.
    size : numpy.ndarray
        Smaller one of the effective sizes for the center and for the ends.
    error : numpy.ndarray
        Standard error of the mean of the draws.
    """
    from arviz_stats.base import array_stats

    table = np.asarray(values, dtype=np.float64)
    axes = {"chain_axis": 0, "draw_axis": 1}
    with np.errstate(all="ignore"):
        ratio = array_stats.rhat(table, method="rank", **axes)
        bulk = array_stats.ess(table, method="bulk", **axes)
        tail = array_stats.ess(table, method="tail", prob=(0.05, 0.95), **axes)
        error = array_stats.mcse(table, method="mean", **axes)
    return np.asarray(ratio), np.asarray(np.minimum(bulk, tail)), np.asarray(error)


def judge_chains(
    ratios: Mapping[str, NDArray[Any]],
    sizes: Mapping[str, NDArray[Any]],
    divergences: int,
    can_be_constant: Callable[[str], bool],
) -> tuple[bool, list[str]]:
    """Decide whether chains failed, and list the reasons for a warning.

    Parameters
    ----------
    ratios : mapping of str to numpy.ndarray
        R-hat of each element of each variable.
    sizes : mapping of str to numpy.ndarray
        Effective sizes with the same keys and shapes.
    divergences : int
        Number of divergent draws.
    can_be_constant : callable
        Tells for the name of a variable whether ``NaN`` is allowed, because the variable can be
        constant. Values that are not finite need `find_undefined`.

    Returns
    -------
    failed : bool
        Whether the draws are not usable as a result.
    reasons : list of str
        Everything that the caller must know.
    """
    worst_ratio, worst_size = (0.0, ""), (np.inf, "")
    for name in ratios:  # vectorization: ok - the variables have different shapes
        ratio, size = np.ravel(ratios[name]), np.ravel(sizes[name])
        if can_be_constant(name):
            varies = ~np.isnan(ratio)
            ratio, size = ratio[varies], size[varies]
        if ratio.size:
            # NaN is the worst case: every chain stays at one place.
            worst_ratio = max(worst_ratio, (float(np.nan_to_num(ratio, nan=np.inf).max()), name))
            worst_size = min(worst_size, (float(np.nan_to_num(size, nan=0).min()), name))
    reasons = []
    if worst_ratio[0] > _LARGEST_RATIO:
        reasons.append(f"the chains disagree: R-hat is {worst_ratio[0]:.3f} for {worst_ratio[1]!r}")
    if worst_size[0] < _SMALLEST_EFFECTIVE_SIZE:
        reasons.append(
            f"the draws are worth only {worst_size[0]:.0f} independent ones for {worst_size[1]!r}"
        )
    if divergences:
        reasons.append(
            f"{divergences} draw(s) diverged, so a part of the distribution may be missing"
        )
    return worst_ratio[0] > _LARGEST_RATIO_OF_RESULT, reasons
